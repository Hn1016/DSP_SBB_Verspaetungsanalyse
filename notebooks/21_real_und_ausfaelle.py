import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import polars as pl
    from scipy import stats

    from sbb_delays import build, quality, ranking
    from sbb_delays.download import service_points_snapshot
    from sbb_delays.period import END, START
    from sbb_delays.sections import period_days

    return (
        END,
        START,
        build,
        mo,
        period_days,
        pl,
        quality,
        ranking,
        service_points_snapshot,
        stats,
    )


@app.cell
def _(mo):
    mo.md("""
    # Anteil `REAL` und Ausfälle je Abschnitt (A9)

    Issue #69. Erwartungen im Projektlog (Eintrag vom 03.12.2026, Commit `0f7fab7`, vor dem
    Rechnen gepusht):

    - **(a)** Keiner der Top 10 Verstärker und keiner der Top 10 Absorber liegt unter 80 % `REAL`.
    - **(b)** Kein Top-10-Absorber hat eine Ausfallquote über 2.5 %.
    - **(c)** Spearman zwischen Ausfallquote und `mittel_referenz` über die Abschnitte mit Wert
      liegt über −0.2.

    Basis: Zürcher Abschnitte mit Wert, Fenster «ganzer Zeitraum». Top 10 wie in Notebook 15 und
    auf der Karte (Notebook 19): Verstärker mit dem grössten, Absorber mit dem negativsten Zuwachs.

    **Geplante Durchfahrt:** zwei aufeinanderfolgende Zeilen derselben Fahrt nach `ZEILE`, über
    alle Zeilen der Tagesdateien, auch ausgefallene. Das ist dieselbe Nachbarschaft wie in
    `sections.sections()`, aber ohne die Bedingung, dass A und B gemessen und nicht ausgefallen
    sind. Darum kommt der Nenner aus den Tagesdateien und nicht aus der Abschnittsdatei.

    - **Ausfallquote:** Anteil der geplanten Durchfahrten, bei denen A oder B ausfällt.
    - **Anteil `REAL`:** Durchfahrten mit `REAL` an A (Abfahrt) und an B (Ankunft), geteilt durch
      alle nicht ausgefallenen Durchfahrten.
    """)
    return


@app.cell
def _(build, pl):
    base = pl.read_parquet(build.ranking_parquet()).filter(
        pl.col("fenster") == "ganzer Zeitraum", pl.col("grund").is_null()
    )
    assert base.height == 394, base.height
    return (base,)


@app.cell
def _(base, pl):
    def tops(df: pl.DataFrame) -> pl.DataFrame:
        """Top 10 amplifiers (largest zuwachs) and absorbers (most negative), as in notebook 19."""
        return pl.concat(
            df.filter(pl.col("klasse") == klasse)
            .sort("zuwachs", descending=klasse == "Verstärker")
            .head(10)
            .with_row_index("top", offset=1)
            .select("a_id", "b_id", "klasse", "zuwachs", top=pl.col("top").cast(pl.Int32))
            for klasse in ("Verstärker", "Absorber")
        )

    top = tops(base)
    return top, tops


@app.cell
def _(END, START, base, period_days, quality):
    con = quality.connect()
    first, last = period_days(START, END)
    con.register("ranked", base.select("a_id", "b_id").to_arrow())
    # One pass over all rows of the daily files; the neighbour by ZEILE over the whole trip,
    # incl. cancelled and foreign rows, as in sections.sections().
    per_section = con.sql(
        f"""
        with r as (
            select BETRIEBSTAG, FAHRT_BEZEICHNER, ZEILE, BPUIC,
                   coalesce(FAELLT_AUS_TF, false) as aus,
                   -- whole trip cancelled (planned, e.g. construction) vs partly (short turn)
                   bool_and(coalesce(FAELLT_AUS_TF, false)) over (
                       partition by {quality.TRIP}
                   ) as ganz,
                   AB_PROGNOSE_STATUS, AN_PROGNOSE_STATUS
            from rail
            where BETRIEBSTAG between date '{first}' and date '{last}'
        ),
        pairs as (
            select BPUIC as a_id, aus as a_aus, ganz, AB_PROGNOSE_STATUS as a_status,
                   lead(BPUIC) over w as b_id, lead(aus) over w as b_aus,
                   lead(AN_PROGNOSE_STATUS) over w as b_status
            from r
            window w as (partition by {quality.TRIP} order by ZEILE)
        )
        select p.a_id, p.b_id,
               count(*) as geplant,
               count(*) filter (where a_aus or b_aus) as ausgefallen,
               count(*) filter (where (a_aus or b_aus) and not ganz) as ausgefallen_teil,
               count(*) filter (where not a_aus and not b_aus) as nicht_ausgefallen,
               count(*) filter (
                   where not a_aus and not b_aus and a_status = 'REAL' and b_status = 'REAL'
               ) as real_beide
        from pairs p
        join ranked using (a_id, b_id)
        group by all
        """
    ).pl()
    return con, first, last, per_section


@app.cell
def _(base, per_section, pl, service_points_snapshot, top):
    names = (
        pl.read_csv(service_points_snapshot(), separator=";", infer_schema=False)
        .select(pl.col("number").cast(pl.Int64).alias("id"), pl.col("designationOfficial"))
        .unique("id")
    )
    table = (
        base.select(
            "a_id", "b_id", "klasse", "fahrten", "mittel_referenz", "tagesmittel", "zuwachs", "rang"
        )
        .join(per_section, on=["a_id", "b_id"], how="left")
        .join(top.select("a_id", "b_id", "top"), on=["a_id", "b_id"], how="left")
        .join(names.rename({"id": "a_id", "designationOfficial": "a_name"}), on="a_id", how="left")
        .join(names.rename({"id": "b_id", "designationOfficial": "b_name"}), on="b_id", how="left")
        .with_columns(
            anteil_real=pl.col("real_beide") / pl.col("nicht_ausgefallen"),
            ausfallquote=pl.col("ausgefallen") / pl.col("geplant"),
            ausfallquote_teil=pl.col("ausgefallen_teil") / pl.col("geplant"),
            abschnitt=pl.concat_str("a_name", pl.lit(" → "), "b_name"),
        )
    )
    # Every ranked section has planned passages, and the measured trips of the ranking are a
    # subset of the non-cancelled passages with REAL at A and B.
    assert table["geplant"].null_count() == 0
    assert (table["fahrten"] <= table["real_beide"]).all()
    return (table,)


@app.cell
def _(mo):
    mo.md("""
    ## (a) Anteil `REAL` der Top 10
    """)
    return


@app.cell
def _(mo, pl, table):
    _top = table.filter(pl.col("top").is_not_null()).sort("klasse", "top", descending=[True, False])
    _min = _top["anteil_real"].min()
    a_holds = _min >= 0.8
    mo.vstack(
        [
            mo.md(
                f"Tiefster Anteil `REAL` unter den 20 Top-Abschnitten: **{_min:.2%}**. "
                f"Erwartung (a): {'gehalten' if a_holds else 'widerlegt'}."
            ),
            _top.select(
                "klasse",
                "top",
                "abschnitt",
                "fahrten",
                "nicht_ausgefallen",
                pl.col("anteil_real").round(4),
                pl.col("ausfallquote").round(4),
            ),
        ]
    )
    return (a_holds,)


@app.cell
def _(mo):
    mo.md("""
    ## (b) Ausfallquote der Top 10 Absorber

    Schwelle 2.5 %: Fällt ein Anteil c der Fahrten aus, die im Mittel 10 Minuten später gewesen
    wären, sieht das Mittel um etwa c × 10 min besser aus; ab 2.5 % ist das die ganze Schwelle
    von 0.25 min.
    """)
    return


@app.cell
def _(mo, pl, table):
    _abs = table.filter(pl.col("klasse") == "Absorber", pl.col("top").is_not_null()).sort("top")
    _max = _abs["ausfallquote"].max()
    b_holds = _max <= 0.025
    _median_all = table["ausfallquote"].median()
    mo.vstack(
        [
            mo.md(
                f"Höchste Ausfallquote unter den Top 10 Absorbern: **{_max:.2%}** "
                f"(Median der Top 10 {_abs['ausfallquote'].median():.2%}, Median aller "
                f"{table.height} Abschnitte {_median_all:.2%}). "
                f"Erwartung (b): {'gehalten' if b_holds else 'widerlegt'}."
            ),
            _abs.select(
                "top",
                "abschnitt",
                "zuwachs",
                "mittel_referenz",
                "geplant",
                "ausgefallen",
                pl.col("ausfallquote").round(4),
            ),
        ]
    )
    return (b_holds,)


@app.cell
def _(mo):
    mo.md("""
    ### Nach dem Lauf ergänzt: Abstand zur Klassengrenze

    Nicht Teil der Hypothese (Befund vom 03.12.2026, Review PR #70). Die Schwelle von 2.5 % in (b)
    vergleicht c × 10 min mit 0.25 min. Ob ein Absorber an den Ausfällen hängt, entscheidet aber,
    ob das Tagesmittel plus c × D noch unter −0.25 min liegt.

    - **D** ist der Zuwachs, den die ausgefallenen Durchfahrten auf genau diesem Abschnitt mehr
      gehabt hätten als die gemessenen, nicht ihre Verspätung. 10 min ist eine obere Annahme.
    - **c** zählt hier nur Teilausfälle (Kurzwenden): Fällt eine Fahrt ganz aus, ist sie meist
      geplant (Bau, Ersatzbus) und hat mit der Verspätung nichts zu tun.
    - **d_kritisch:** das D, ab dem der Abschnitt neutral würde, (−0.25 − Tagesmittel) / c_teil.
    """)
    return


@app.cell
def _(pl, table):
    table.filter(pl.col("klasse") == "Absorber", pl.col("top").is_not_null()).sort("top").select(
        "top",
        "abschnitt",
        pl.col("tagesmittel").round(3),
        pl.col("ausfallquote").round(4),
        pl.col("ausfallquote_teil").round(4),
        (pl.col("tagesmittel") + 10 * pl.col("ausfallquote"))
        .round(3)
        .alias("tagesmittel_plus_c_x_10"),
        (pl.col("tagesmittel") + 10 * pl.col("ausfallquote_teil"))
        .round(3)
        .alias("tagesmittel_plus_c_teil_x_10"),
        ((-0.25 - pl.col("tagesmittel")) / pl.col("ausfallquote_teil"))
        .round(1)
        .alias("d_kritisch_min"),
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## (c) Ausfallquote und Mittel über alle Abschnitte
    """)
    return


@app.cell
def _(mo, stats, table):
    _rho = stats.spearmanr(table["ausfallquote"], table["mittel_referenz"])
    rho = float(_rho.statistic)
    c_holds = rho > -0.2
    mo.md(
        f"Spearman zwischen Ausfallquote und `mittel_referenz` über {table.height} Abschnitte: "
        f"**{rho:.3f}** (p = {_rho.pvalue:.3g}). "
        f"Erwartung (c): {'gehalten' if c_holds else 'widerlegt'}."
    )
    return c_holds, rho


@app.cell
def _(mo, pl, table):
    _q = table.select(
        pl.col("ausfallquote").quantile(q).alias(f"q{int(q * 100)}") for q in (0.1, 0.5, 0.9)
    ).with_columns(pl.all() * 100)
    mo.vstack([mo.md("Verteilung der Ausfallquote über alle Abschnitte (in %):"), _q])
    return


@app.cell
def _(mo):
    mo.md("""
    ## Nur beschrieben: Abschnitte unter 80 % `REAL` und die Rangliste ohne sie

    Die Referenz je Klasse der Soll-Fahrzeit wird ohne diese Abschnitte neu berechnet, dann die
    Rangliste mit `ranking.ranking()` neu gebaut (keine Änderung an den Regeln).
    """)
    return


@app.cell
def _(mo, pl, table):
    low = table.filter(pl.col("anteil_real") < 0.8).sort("anteil_real")
    mo.vstack(
        [
            mo.md(f"**{low.height}** von {table.height} Abschnitten liegen unter 80 % `REAL`."),
            low.select(
                "abschnitt",
                "klasse",
                "rang",
                "fahrten",
                pl.col("anteil_real").round(4),
                "zuwachs",
            ),
        ]
    )
    return (low,)


@app.cell
def _(build, con, low, pl, ranking, service_points_snapshot):
    con.register("low", low.select("a_id", "b_id").to_arrow())
    _zh = ranking.zurich_sections(con, build.sections_parquet(), service_points_snapshot())
    _kept = _zh.filter("(a_id, b_id) not in (select (a_id, b_id) from low)")
    means_without = ranking.class_means(_kept)
    without = ranking.ranking(_kept, means_without).filter(
        pl.col("fenster") == "ganzer Zeitraum", pl.col("grund").is_null()
    )
    return means_without, without


@app.cell
def _(base, mo, pl, top, tops, without):
    def share(df: pl.DataFrame) -> float:
        _t = tops(df).filter(pl.col("klasse") == "Verstärker")["zuwachs"].sum()
        return _t / df.filter(pl.col("zuwachs") > 0)["zuwachs"].sum()

    top_without = tops(without)
    _cmp = top.join(
        top_without.rename({"top": "top_ohne", "zuwachs": "zuwachs_ohne"}),
        on=["a_id", "b_id", "klasse"],
        how="full",
        coalesce=True,
    ).sort("klasse", "top", descending=[True, False], nulls_last=True)
    _same = {
        k: _cmp.filter(
            pl.col("klasse") == k, pl.col("top").is_not_null(), pl.col("top_ohne").is_not_null()
        ).height
        for k in ("Verstärker", "Absorber")
    }
    _classes = (
        base.group_by("klasse")
        .len()
        .join(without.group_by("klasse").len(), on="klasse", suffix="_ohne")
    )
    mo.vstack(
        [
            mo.md(
                f"Anteil der Top 10 am positiven Zuwachs: **{share(base):.2%}** mit allen, "
                f"**{share(without):.2%}** ohne die Abschnitte unter 80 % `REAL`. "
                f"In beiden Top 10: Verstärker {_same['Verstärker']}, Absorber {_same['Absorber']}."
            ),
            _classes.sort("klasse"),
            _cmp,
        ]
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## Zusammenfassung
    """)
    return


@app.cell
def _(a_holds, b_holds, c_holds, mo, pl, rho, table):
    _abs = table.filter(pl.col("klasse") == "Absorber", pl.col("top").is_not_null())
    _top = table.filter(pl.col("top").is_not_null())
    summary = pl.DataFrame(
        {
            "pruefung": [
                "(a) Top 10 mindestens 80 % REAL",
                "(b) Top-10-Absorber Ausfallquote höchstens 2.5 %",
                "(c) Spearman Ausfallquote, Mittel über −0.2",
            ],
            "wert": [
                f"tiefster Anteil {_top['anteil_real'].min():.2%}",
                f"höchste Quote {_abs['ausfallquote'].max():.2%}",
                f"rho {rho:.3f}",
            ],
            "gehalten": [a_holds, b_holds, c_holds],
        }
    )
    mo.ui.table(summary, selection=None)
    return (summary,)


if __name__ == "__main__":
    app.run()
