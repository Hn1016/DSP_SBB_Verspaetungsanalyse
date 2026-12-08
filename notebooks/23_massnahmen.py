import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import duckdb
    import marimo as mo
    import polars as pl

    from sbb_delays import build, ranking
    from sbb_delays.download import service_points_snapshot

    con = duckdb.connect()
    return build, con, mo, pl, ranking, service_points_snapshot


@app.cell
def _(mo):
    mo.md("""
    # Massnahme je Top-10-Abschnitt

    Issue #77. Regeln und Erwartung im Projektlog (Entscheidung und Hypothese vom 06.12.2026,
    Commit `1d45a8c`, vor dem Rechnen gepusht). Leserin ist die Fahrplanung (Log 2026-12-04).

    Je Abschnitt genau eine Art Massnahme, die erste, die zutrifft:

    1. **Nur relativ:** rohes Mittel ≤ 0. Keine zusätzliche Zeit nötig, Priorität tief: Die Züge
       verlieren dort gemessen keine Zeit, nur die Reserve ist kleiner als üblich (Text nach
       Review PR #78).
    2. **Fahrzeit und Haltezeit gemeinsam prüfen:** Halt A oder B ist ein Halt-Verstärker (#61).
    3. **Fahrzeit oder Reserve nur in bestimmten Zeitfenstern prüfen:** Verstärker in weniger als
       allen vier Tageszeitfenstern.
    4. **Fahrzeit oder Reserve ganztags prüfen:** alle übrigen.

    Voraussetzung für alle: |Steigung| < 0.2 min pro Minute (konstanter Betrag pro Fahrt, #53).

    - **(a)** Mindestens 7 der Top 10 sind in allen vier Tageszeitfenstern Verstärker.
    - **Rechenprobe:** Top 10, Fahrten und Zuwachs wie in der Tabelle des Befunds #53.

    Keine Minutenangabe und keine Wirkung: Die Tabelle sagt, welche Art Massnahme die Fahrplanung
    prüft, nicht wie viel Zeit und nicht, was sie bringt.
    """)
    return


@app.cell
def _(build, con, pl, service_points_snapshot):
    con.execute(
        f"""
        create or replace view stops as
        select number::integer as bpuic, designationOfficial as name
        from read_csv('{service_points_snapshot()}', delim=';', header=true, all_varchar=true)
        """
    )
    ranked = con.sql(
        f"""
        select r.*, a.name as name_a, b.name as name_b, a.name || ' → ' || b.name as abschnitt
        from read_parquet('{build.ranking_parquet()}') r
        join stops a on a.bpuic = r.a_id
        join stops b on b.bpuic = r.b_id
        """
    ).pl()
    base = ranked.filter(pl.col("fenster") == "ganzer Zeitraum", pl.col("grund").is_null())
    assert base.height == 394, base.height
    top10 = (
        base.filter(pl.col("klasse") == "Verstärker")
        .sort("zuwachs", descending=True)
        .head(10)
        .with_columns(rang_top=pl.int_range(1, 11))
    )
    return ranked, top10


@app.cell
def _(pl, top10):
    # Table of finding #53 (log 2026-11-22): section, trips, added delay in minutes.
    finding_53 = [
        ("Zürich HB → Zürich Oerlikon", 75_748, 70_872),
        ("Zürich Oerlikon → Zürich Hardbrücke", 73_486, 65_570),
        ("Zürich Flughafen → Zürich Oerlikon", 58_589, 47_814),
        ("Effretikon → Dietlikon", 36_704, 30_857),
        ("Zürich HB → Zürich Wiedikon", 41_688, 29_644),
        ("Winterthur → Stettbach", 26_710, 26_406),
        ("Thalwil → Zürich Enge", 13_398, 23_829),
        ("Uster → Zürich Stadelhofen", 27_321, 23_694),
        ("Zürich Stadelhofen → Stettbach", 56_560, 22_338),
        ("Zürich Stadelhofen → Uster", 26_986, 20_631),
    ]
    _now = list(
        top10.select("abschnitt", "fahrten", pl.col("zuwachs").round(0).cast(pl.Int64)).iter_rows()
    )
    assert _now == finding_53, _now
    return


@app.cell
def _(mo):
    mo.md("""
    ## Belege je Abschnitt

    - **Steigung:** Regression der Streckenverspätung nach Referenzwert auf die
      Abfahrtsverspätung an A, je Abschnitt, wie in Notebook 15 («Regression je Abschnitt»).
    - **Soll-Fahrzeit:** Median von `scheduled_min` der Abschnittsdatei, in Minuten.
    - **Tageszeitfenster:** `klasse` der Ranglistendatei je Fenster (Morgenspitze, Tag,
      Abendspitze, Abend/Nacht). Ohne Wert zählt als nicht Verstärker.
    - **Halt-Verstärker:** `klasse` der Halte-Rangliste, Fenster «ganzer Zeitraum» (#61).
    """)
    return


@app.cell
def _(build, con, pl, ranking, service_points_snapshot, top10):
    zh = ranking.zurich_sections(con, build.sections_parquet(), service_points_snapshot())
    _reference = ", ".join(f"('{k}', {m!r})" for k, m in ranking.class_means(zh).items())
    con.register("top_pairs", top10.select("a_id", "b_id"))
    fit = zh.query(
        "zh",
        f"""
        with reference(k, m) as (values {_reference}),
        trips as (
            select z.a_id, z.b_id, z.scheduled_min, z.ab_delay_a as x, z.section_delay - r.m as y
            from zh z
            join reference r
              on r.k = case when z.scheduled_min >= 5 then '5+' else z.scheduled_min::varchar end
            semi join top_pairs t on t.a_id = z.a_id and t.b_id = z.b_id
        )
        select a_id, b_id, regr_slope(y, x) as steigung,
               median(scheduled_min) as soll_fahrzeit_min
        from trips group by a_id, b_id
        """,
    ).pl()
    assert fit.height == 10, fit.height
    fit = fit.with_columns(pl.col("a_id", "b_id").cast(top10["a_id"].dtype))
    return (fit,)


@app.cell
def _(pl, ranked, top10):
    TAGESZEIT = ["Morgenspitze", "Tag", "Abendspitze", "Abend/Nacht"]
    _windows = ranked.filter(pl.col("fenster_typ") == "Tageszeit")
    assert sorted(_windows["fenster"].unique().to_list()) == sorted(TAGESZEIT)
    windows = (
        top10.select("a_id", "b_id")
        .join(
            pl.DataFrame({"fenster": TAGESZEIT}).with_row_index("fenster_nr"),
            how="cross",
        )
        .join(
            _windows.select("a_id", "b_id", "fenster", "klasse"),
            on=["a_id", "b_id", "fenster"],
            how="left",
        )
        .with_columns(verstaerker=pl.col("klasse") == "Verstärker")
        .with_columns(pl.col("verstaerker").fill_null(False))
        .sort("fenster_nr")
        .group_by("a_id", "b_id", maintain_order=True)
        .agg(
            fenster_verstaerker=pl.col("verstaerker").sum(),
            fenster_ohne=pl.col("fenster").filter(~pl.col("verstaerker")).str.join(", "),
        )
    )
    return TAGESZEIT, windows


@app.cell
def _(build, pl):
    stops_ranked = pl.read_parquet(build.stop_ranking_parquet()).filter(
        pl.col("fenster") == "ganzer Zeitraum"
    )
    stop_amplifiers = set(stops_ranked.filter(pl.col("klasse") == "Verstärker")["BPUIC"].to_list())
    assert len(stop_amplifiers) == 4, stop_amplifiers  # finding #61
    return (stop_amplifiers,)


@app.cell
def _(TAGESZEIT, fit, pl, stop_amplifiers, top10, windows):
    _all = len(TAGESZEIT)
    table = (
        top10.join(fit, on=["a_id", "b_id"])
        .join(windows, on=["a_id", "b_id"])
        .with_columns(
            halt_a_verstaerker=pl.col("a_id").is_in(list(stop_amplifiers)),
            halt_b_verstaerker=pl.col("b_id").is_in(list(stop_amplifiers)),
            steigung_ok=pl.col("steigung").abs() < 0.2,
        )
        .with_columns(
            art=pl.when(pl.col("mittel_roh") <= 0)
            .then(pl.lit("1 Nur relativ"))
            .when(pl.col("halt_a_verstaerker") | pl.col("halt_b_verstaerker"))
            .then(pl.lit("2 Fahrzeit und Haltezeit"))
            .when(pl.col("fenster_verstaerker") < _all)
            .then(pl.lit("3 Nur in Zeitfenstern"))
            .otherwise(pl.lit("4 Ganztags")),
            halt=pl.when(pl.col("halt_a_verstaerker"))
            .then(pl.concat_str(pl.lit("A "), pl.col("name_a")))
            .when(pl.col("halt_b_verstaerker"))
            .then(pl.concat_str(pl.lit("B "), pl.col("name_b")))
            .otherwise(pl.lit("–")),
            belege=pl.when(pl.col("mittel_roh") <= 0)
            .then(pl.lit("#53"))
            .when(pl.col("halt_a_verstaerker") | pl.col("halt_b_verstaerker"))
            .then(pl.lit("#53, #61"))
            .otherwise(pl.lit("#53, #59")),
        )
        .sort("rang_top")
    )
    assert table.height == 10 and table["art"].null_count() == 0
    # Added in review PR #78: units ending at the stop and the absorbers after it, numbers from
    # finding #55 (log 2026-11-22), which covers only Zürich Hardbrücke and Zürich Wiedikon.
    _notes = {
        "Zürich Oerlikon → Zürich Hardbrücke": (
            "#55: bis Abfahrt Hardbrücke +1.15; die drei Abschnitte ab Hardbrücke sind Absorber, "
            "etwa die Hälfte davon ist Haltezeit. Reserve vom Abschnitt nach Hardbrücke in den "
            "Abschnitt davor oder die Haltezeit verschieben prüfen"
        ),
        "Zürich HB → Zürich Wiedikon": (
            "#55: bis Abfahrt Wiedikon +0.87; die zwei Abschnitte ab Wiedikon sind Absorber, "
            "etwa ein Fünftel davon ist Haltezeit. Reserve vom Abschnitt nach Wiedikon in den "
            "Abschnitt davor verschieben prüfen"
        ),
    }
    table = table.with_columns(
        hinweis=pl.col("abschnitt").replace_strict(_notes, default="–", return_dtype=pl.String)
    )
    assert (table["hinweis"] != "–").sum() == len(_notes)
    return (table,)


@app.cell
def _(mo):
    mo.md("""
    ## Tabelle: Art Massnahme je Abschnitt

    Mittel pro Fahrt in Minuten, über Referenz und roh; Zuwachs in Minuten im Zeitraum; Steigung
    in Minuten pro Minute; Fenster = Zahl der Tageszeitfenster, in denen der Abschnitt Verstärker
    ist (von 4), und die, in denen er es nicht ist. Hinweis = Muster aus #55 an Zürich Hardbrücke
    und Zürich Wiedikon (im Review PR #78 ergänzt; #55 deckt nur diese zwei Halte ab).
    """)
    return


@app.cell
def _(pl, table):
    table.select(
        "rang_top",
        "abschnitt",
        "fahrten",
        pl.col("zuwachs").round(0),
        pl.col("mittel_referenz").round(2),
        pl.col("mittel_roh").round(2),
        pl.col("steigung").round(3),
        "steigung_ok",
        "soll_fahrzeit_min",
        "fenster_verstaerker",
        "fenster_ohne",
        "halt",
        "art",
        "belege",
        "hinweis",
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## Prüfung (a) und Voraussetzung
    """)
    return


@app.cell
def _(TAGESZEIT, pl, table):
    _ganztags = int((table["fenster_verstaerker"] == len(TAGESZEIT)).sum())
    _slope_ok = int(table["steigung_ok"].sum())
    pl.DataFrame(
        {
            "pruefung": [
                "(a) Top 10, in allen vier Tageszeitfenstern Verstärker",
                "Voraussetzung: |Steigung| < 0.2",
            ],
            "ergebnis": [_ganztags, _slope_ok],
            "erwartung": [">= 7", "10"],
            "gehalten": [_ganztags >= 7, _slope_ok == 10],
        }
    )
    return


@app.cell
def _(pl, table):
    table.group_by("art").agg(abschnitte=pl.len()).sort("art")
    return


if __name__ == "__main__":
    app.run()
