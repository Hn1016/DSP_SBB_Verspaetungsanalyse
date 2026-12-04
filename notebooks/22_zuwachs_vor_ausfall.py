import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import math
    from datetime import date

    import marimo as mo
    import polars as pl
    from scipy import stats

    from sbb_delays import build, paths, quality, ranking
    from sbb_delays.download import service_points_snapshot
    from sbb_delays.period import END, START
    from sbb_delays.sections import period_days

    return (
        END,
        START,
        build,
        date,
        math,
        mo,
        paths,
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
    # Zuwachs vor Teilausfällen: D für A7

    Issue #71. Regeln und Erwartung im Projektlog, Einträge «Entscheidung: Zuwachs vor
    Teilausfällen, Durchführung» und «Hypothese: Zuwachs vor Teilausfällen, D für A7» vom
    04.12.2026 (Commit `f450712`, vor dem Rechnen gepusht).

    - **(b), geprüft:** Für A7 Zürich Hardbrücke → Zürich Oerlikon, Fall (i) (der Zug endet oder
      wendet vor Oerlikon), liegt D unter 6.6 min, und die obere Grenze des 95-%-Intervalls über
      die Tage liegt ebenfalls unter 6.6 min. Unter 20 Betriebstagen: «nicht entscheidbar».
    - **Nur beschrieben:** (a) D über alle Zürcher Abschnitte; A7, Fall (ii) (nur Hardbrücke oder
      Oerlikon fällt aus, der Zug fährt weiter); die Zahl der Fälle.

    **D je Fahrt, Schätzer (i):** Zuwachs nach Referenzwert auf dem letzten gemessenen Abschnitt
    vor dem ersten ausgefallenen Halt, minus das Mittel der Fahrten ohne Ausfall auf demselben
    Abschnitt über den ganzen Zeitraum. **Intervall:** D je Fahrt, Mittel je Betriebstag, Mittel
    der Tagesmittel, 95 % mit der t-Verteilung über die Tage wie in `ranking.py`.

    **Laufzeit und Speicher** (Review PR #72): etwa 12 s für das ganze Notebook, getestet mit
    `memory_limit = 6GB`, entspricht etwa einem Rechner mit 8 GB. Dafür zählt das Notebook nur
    Fahrten mit mindestens einem Halt im Kanton Zürich (ganze Fahrten) und legt die bereinigten
    Halte aus `quality.delays()` einmal als schmale Tabelle an. DuckDB lagert Zwischendateien
    nach `.tmp/duckdb` aus (in `.gitignore`).
    """)
    return


@app.cell
def _():
    A7 = (8503020, 8503006)  # Zürich Hardbrücke -> Zürich Oerlikon
    D_LIMIT = 6.6  # minutes, from the follow-up to finding #69, fixed in the hypothesis
    MIN_DAYS_B = 20  # below this, (b) is not decidable (same as ranking.MIN_DAYS_WINDOW)
    return A7, D_LIMIT, MIN_DAYS_B


@app.cell
def _(END, START, build, paths, period_days, pl, quality, ranking, service_points_snapshot):
    con = quality.connect()
    # Review PR #72: runs on a computer with 8 GB; DuckDB spills to disk instead of failing.
    con.execute("set memory_limit = '6GB'")
    con.execute(f"set temp_directory = '{paths.ROOT / '.tmp' / 'duckdb'}'")
    first, last = period_days(START, END)
    sp_file = service_points_snapshot()
    con.sql(
        f"""
        create or replace temp table zh as
        select number::integer as BPUIC
        from read_csv('{sp_file}', delim=';', header=true, all_varchar=true)
        where cantonAbbreviation = 'ZH'
        """
    )
    # All rows of the trips with at least one stop in the canton of Zurich (review PR #72: all
    # rows of Switzerland do not fit into 8 GB). Whole trips are kept, so the neighbours by ZEILE
    # (incl. cancelled and foreign rows, as in sections.sections()) and the pattern stay the same.
    con.sql(
        f"""
        create or replace temp table rows as
        with zh_trips as (
            select distinct BETRIEBSTAG, FAHRT_BEZEICHNER
            from rail
            where BETRIEBSTAG between date '{first}' and date '{last}'
              and BPUIC in (from zh)
        )
        select BETRIEBSTAG, FAHRT_BEZEICHNER, ZEILE, BPUIC,
               coalesce(FAELLT_AUS_TF, false) as aus,
               lag(coalesce(FAELLT_AUS_TF, false)) over w as prev_aus,
               lag(ZEILE) over w as prev_zeile,
               row_number() over w as rn,
               count(*) over (partition by {quality.TRIP}) as n
        from rail
        semi join zh_trips using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        where BETRIEBSTAG between date '{first}' and date '{last}'
        window w as (partition by {quality.TRIP} order by ZEILE)
        """
    )
    # Pattern per trip (decision 2): blocks of consecutive cancelled rows.
    con.sql(
        """
        create or replace temp table trips as
        with t as (
            select BETRIEBSTAG, FAHRT_BEZEICHNER,
                   count(*) as n_zeilen,
                   count(*) filter (where aus) as n_aus,
                   count(*) filter (where aus and not coalesce(prev_aus, false)) as bloecke,
                   bool_or(aus and rn = 1) as erste_aus,
                   bool_or(aus and rn = n) as letzte_aus,
                   min(ZEILE) filter (where aus) as zeile_aus
            from rows
            group by all
        )
        select t.*,
               case when n_aus = 0 then 'ohne'
                    when n_aus = n_zeilen then 'ganz'
                    when bloecke > 1 then 'Gemischt'
                    when letzte_aus then 'Ende'
                    when erste_aus then 'Anfang'
                    else 'Lücke' end as muster,
               r.BPUIC as bpuic_aus, r.prev_zeile as zeile_vor_aus
        from t
        left join rows r
          on r.BETRIEBSTAG = t.BETRIEBSTAG and r.FAHRT_BEZEICHNER = t.FAHRT_BEZEICHNER
         and r.ZEILE = t.zeile_aus
        """
    )
    # Reference value per class of the scheduled running time, as in the ranking.
    means = ranking.class_means(ranking.zurich_sections(con, build.sections_parquet(), sp_file))
    _ref = ", ".join(f"('{k}', {float(v)!r})" for k, v in means.items())
    con.sql(
        f"""
        create or replace temp table passages as
        with reference(klasse, mittel) as (values {_ref})
        select s.BETRIEBSTAG, s.FAHRT_BEZEICHNER, s.zeile_b, s.a_id, s.b_id,
               s.section_delay - r.mittel as delay_ref, t.muster
        from read_parquet('{build.sections_parquet()}') s
        join reference r
          on r.klasse = case when s.scheduled_min >= 5 then '5+' else s.scheduled_min::varchar end
        join trips t using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        """
    )
    # Comparison: trips without any cancelled row, whole period (decision 4).
    con.sql(
        """
        create or replace temp table vergleich as
        select a_id, b_id, avg(delay_ref) as mittel_ohne, count(*) as fahrten_ohne
        from passages where muster = 'ohne'
        group by all
        """
    )
    # Estimator (i) for every partly cancelled trip: last measured section with zeile_b before
    # the first cancelled row, also if it is not directly before it (decision 3).
    schaetzer = con.sql(
        """
        with last_section as (
            select p.*
            from passages p join trips t using (BETRIEBSTAG, FAHRT_BEZEICHNER)
            where t.muster not in ('ohne', 'ganz') and p.zeile_b < t.zeile_aus
            qualify row_number() over (
                partition by p.BETRIEBSTAG, p.FAHRT_BEZEICHNER order by p.zeile_b desc
            ) = 1
        )
        select t.BETRIEBSTAG, t.FAHRT_BEZEICHNER, t.muster, t.erste_aus, t.n_aus,
               t.bpuic_aus, t.bpuic_aus in (from zh) as aus_in_zh,
               p.a_id, p.b_id, p.zeile_b = t.zeile_vor_aus as direkt,
               p.delay_ref, v.mittel_ohne, v.fahrten_ohne,
               p.delay_ref - v.mittel_ohne as d
        from trips t
        left join last_section p using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        left join vergleich v using (a_id, b_id)
        where t.muster not in ('ohne', 'ganz')
        """
    ).pl()
    muster = con.sql("select muster, count(*) as fahrten from trips group by all").pl()
    return con, means, muster, schaetzer, sp_file


@app.cell
def _(build, pl, sp_file):
    base = pl.read_parquet(build.ranking_parquet()).filter(
        pl.col("fenster") == "ganzer Zeitraum", pl.col("grund").is_null()
    )
    assert base.height == 394, base.height
    names = (
        pl.read_csv(sp_file, separator=";", infer_schema=False)
        .select(pl.col("number").cast(pl.Int32).alias("id"), pl.col("designationOfficial"))
        .unique("id")
    )

    def with_names(df: pl.DataFrame) -> pl.DataFrame:
        """Add the column abschnitt (stop names of a_id and b_id)."""
        return (
            df.join(
                names.rename({"id": "a_id", "designationOfficial": "a_name"}), on="a_id", how="left"
            )
            .join(
                names.rename({"id": "b_id", "designationOfficial": "b_name"}), on="b_id", how="left"
            )
            .with_columns(abschnitt=pl.concat_str("a_name", pl.lit(" → "), "b_name"))
            .drop("a_name", "b_name")
        )

    return base, with_names


@app.cell
def _(math, pl, ranking, stats):
    def over_days(df: pl.DataFrame, col: str = "d") -> dict:
        """Mean of the daily means of col with a t interval over the operating days (ranking.py)."""
        df = df.filter(pl.col(col).is_not_null())
        days = df.group_by("BETRIEBSTAG").agg(pl.col(col).mean())
        n = days.height
        mean = days[col].mean() if n else math.nan
        if n >= 2:
            half = stats.t.ppf((1 + ranking.CONFIDENCE) / 2, n - 1) * days[col].std() / math.sqrt(n)
        else:
            half = math.nan
        return {
            "fahrten": df.height,
            "tage": n,
            "tagesmittel": mean,
            "ki_unten": mean - half,
            "ki_oben": mean + half,
            "mittel_fahrten": df[col].mean() if df.height else math.nan,
            "median_fahrten": df[col].median() if df.height else math.nan,
        }

    def row(label: str, df: pl.DataFrame, col: str = "d") -> pl.DataFrame:
        """over_days() as a one-row table with a label."""
        return pl.DataFrame([{"gruppe": label, **over_days(df, col)}]).with_columns(
            pl.col(pl.Float64).round(3)
        )

    return over_days, row


@app.cell
def _(mo):
    mo.md("""
    ## Fahrten nach Muster

    `ohne`: keine Zeile ausgefallen; `ganz`: alle Zeilen ausgefallen (nur gezählt). Teilausfälle:
    *Ende* (der Zug endet oder wendet früher), *Anfang* (beginnt später), *Lücke* (Halte fallen
    aus, der Zug fährt weiter), *Gemischt* (mehr als ein Block ausgefallener Zeilen).
    """)
    return


@app.cell
def _(muster, pl):
    muster.with_columns(anteil=(pl.col("fahrten") / pl.col("fahrten").sum()).round(4)).sort(
        "fahrten", descending=True
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## A7: geplante Durchfahrten mit Teilausfall

    Geplante Durchfahrt Zürich Hardbrücke → Zürich Oerlikon (direkt nacheinander nach `ZEILE`)
    einer Fahrt mit Teilausfall, bei der Hardbrücke oder Oerlikon ausfällt. Rechenprobe: Der
    Anteil an allen geplanten Durchfahrten muss die Teilausfallquote aus Notebook 21 treffen
    (1.93 %, Nachtrag zum Befund #69).
    """)
    return


@app.cell
def _(A7, con, pl):
    a7_all = con.sql(
        f"""
        with pairs as (
            select BETRIEBSTAG, FAHRT_BEZEICHNER, ZEILE, BPUIC, aus,
                   lag(BPUIC) over w as p_id, lag(ZEILE) over w as zeile_p,
                   lead(BPUIC) over w as next_id, lead(aus) over w as next_aus,
                   lead(ZEILE) over w as next_zeile,
                   lead(BPUIC, 2) over w as next2_id, lead(ZEILE, 2) over w as next2_zeile
            from rows
            window w as (partition by BETRIEBSTAG, FAHRT_BEZEICHNER order by ZEILE)
        )
        select p.*, t.muster, t.n_aus
        from pairs p join trips t using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        where p.BPUIC = {A7[0]} and p.next_id = {A7[1]}
        """
    ).pl()
    a7 = a7_all.filter(
        (pl.col("aus") | pl.col("next_aus")) & ~pl.col("muster").is_in(["ohne", "ganz"])
    ).with_columns(
        fall=pl.when(pl.col("muster") == "Ende")
        .then(pl.lit("(i) Ende"))
        .when((pl.col("muster") == "Lücke") & (pl.col("n_aus") == 1))
        .then(pl.lit("(ii) Lücke, ein Halt"))
        .when(pl.col("muster") == "Lücke")
        .then(pl.lit("andere: Lücke, mehr als ein Halt"))
        .otherwise(pl.concat_str(pl.lit("andere: "), "muster"))
    )
    a7_quote = a7.height / a7_all.height
    # arithmetic check against notebook 21 (1.93 % partial cancellations on A7)
    assert round(a7_quote * 100, 2) == 1.93, a7_quote
    return a7, a7_all, a7_quote


@app.cell
def _(a7, a7_all, a7_quote, mo, pl):
    mo.vstack(
        [
            mo.md(
                f"Geplante Durchfahrten A7: **{a7_all.height:,}**, davon mit Teilausfall "
                f"**{a7.height:,}** ({a7_quote:.2%}; Notebook 21: 1.93 %)."
            ),
            a7.group_by("fall")
            .agg(
                fahrten=pl.len(),
                tage=pl.col("BETRIEBSTAG").n_unique(),
                hardbruecke_aus=pl.col("aus").sum(),
                oerlikon_aus=pl.col("next_aus").sum(),
            )
            .sort("fall"),
        ]
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## (b) A7, Fall (i): der Zug endet oder wendet vor Oerlikon
    """)
    return


@app.cell
def _(a7, base, pl, schaetzer):
    a7_i = (
        a7.filter(pl.col("fall") == "(i) Ende")
        .select("BETRIEBSTAG", "FAHRT_BEZEICHNER")
        .join(schaetzer, on=["BETRIEBSTAG", "FAHRT_BEZEICHNER"], how="left")
        .join(base.select("a_id", "b_id", in_394=pl.lit(True)), on=["a_id", "b_id"], how="left")
        .with_columns(pl.col("in_394").fill_null(False))
        .with_columns(
            kategorie=pl.when(pl.col("erste_aus"))
            .then(pl.lit("erster Halt fällt aus"))
            .when(pl.col("a_id").is_null())
            .then(pl.lit("nichts davor gemessen"))
            .when(pl.col("d").is_null())
            .then(pl.lit("ohne Vergleich"))
            .otherwise(pl.lit("mit D")),
        )
    )
    return (a7_i,)


@app.cell
def _(D_LIMIT, MIN_DAYS_B, a7_i, means, mo, over_days, pl):
    _with_d = a7_i.filter(pl.col("kategorie") == "mit D")
    b_result = over_days(_with_d)
    if b_result["tage"] < MIN_DAYS_B:
        b_status = "nicht entscheidbar"
    elif b_result["tagesmittel"] < D_LIMIT and b_result["ki_oben"] < D_LIMIT:
        b_status = "gehalten"
    else:
        b_status = "widerlegt"
    mo.vstack(
        [
            mo.md(
                f"""
                D für A7, Fall (i): Tagesmittel **{b_result["tagesmittel"]:.2f} min**,
                95-%-Intervall über die Tage **{b_result["ki_unten"]:.2f} bis
                {b_result["ki_oben"]:.2f} min**, aus **{b_result["fahrten"]} Fahrten an
                {b_result["tage"]} Betriebstagen** (Mittel über die Fahrten
                {b_result["mittel_fahrten"]:.2f} min, Median {b_result["median_fahrten"]:.2f} min).
                Grenze {D_LIMIT} min, Mindestzahl {MIN_DAYS_B} Tage.
                Erwartung (b): **{b_status}**.
                """
            ),
            mo.md(f"Referenzwert je Klasse der Soll-Fahrzeit (min): {means}"),
            a7_i.group_by("kategorie")
            .agg(
                fahrten=pl.len(),
                tage=pl.col("BETRIEBSTAG").n_unique(),
                nicht_direkt=(~pl.col("direkt")).sum(),
                nicht_unter_394=(~pl.col("in_394") & pl.col("a_id").is_not_null()).sum(),
            )
            .sort("kategorie"),
        ]
    )
    return b_result, b_status


@app.cell
def _(mo):
    mo.md("""
    Welche Abschnitte den Schätzer tragen (letzter gemessener Abschnitt vor dem Ausfall) und wie
    sich D je Fahrt verteilt:
    """)
    return


@app.cell
def _(a7_i, mo, pl, with_names):
    _d = a7_i.filter(pl.col("kategorie") == "mit D")
    _by_section = with_names(
        _d.group_by("a_id", "b_id").agg(
            fahrten=pl.len(),
            tage=pl.col("BETRIEBSTAG").n_unique(),
            d_mittel=pl.col("d").mean().round(3),
            zuwachs_ref_mittel=pl.col("delay_ref").mean().round(3),
            mittel_ohne=pl.col("mittel_ohne").first().round(3),
            fahrten_ohne=pl.col("fahrten_ohne").first(),
            in_394=pl.col("in_394").first(),
        )
    ).sort("fahrten", descending=True)
    _q = _d.select(
        pl.col("d").quantile(q).round(2).alias(f"q{int(q * 100)}")
        for q in (0.05, 0.25, 0.5, 0.75, 0.95)
    )
    mo.vstack([_by_section.select("abschnitt", pl.exclude("abschnitt", "a_id", "b_id")), _q])
    return


@app.cell
def _(mo):
    mo.md("""
    ## Nur beschrieben: A7, Fall (ii), nur Hardbrücke oder Oerlikon fällt aus

    Ausgelassene Strecke P → N: Ankunftsverspätung am Halt danach minus Abfahrtsverspätung am
    Halt davor, beide `REAL` aus `quality.delays()`. Vergleich ohne Referenzwert: Fahrten ohne
    Ausfall auf derselben Folge P, B, N mit derselben Soll-Zeit von Abfahrt P bis Ankunft N.
    **Grenze:** Die Strecke enthält den gesparten Halt und einen zweiten Abschnitt, D fällt darum
    eher negativ aus (darum nicht in (b), Entscheid 1).
    """)
    return


@app.cell
def _(A7, a7, con, pl, quality):
    # Cleaned stop events only of the trips in `rows`, computed once and with the columns needed
    # here (review PR #72, memory: as a view it ran twice over all of Switzerland and failed
    # with memory_limit = 6GB).
    quality.delays(con).create_view("stops_all", replace=True)
    con.sql(
        """
        create or replace temp table stops as
        select BETRIEBSTAG, ZEILE, ABFAHRTSZEIT, ANKUNFTSZEIT, ab_delay, an_delay
        from stops_all semi join trips using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        """
    )
    # Triples P, B, N around Hardbrücke or Oerlikon for all trips, with the measured stretch.
    triples = con.sql(
        f"""
        with t as (
            select BETRIEBSTAG, FAHRT_BEZEICHNER, BPUIC as b_id, aus as b_aus,
                   lag(BPUIC) over w as p_id, lag(ZEILE) over w as zeile_p,
                   lead(BPUIC) over w as n_id, lead(ZEILE) over w as zeile_n
            from rows
            window w as (partition by BETRIEBSTAG, FAHRT_BEZEICHNER order by ZEILE)
        )
        select t.*, tr.muster, tr.n_aus,
               datediff('minute', p.ABFAHRTSZEIT, n.ANKUNFTSZEIT) as soll_min,
               n.an_delay - p.ab_delay as strecke
        from t
        join trips tr using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        left join stops p on p.BETRIEBSTAG = t.BETRIEBSTAG and p.ZEILE = t.zeile_p
        left join stops n on n.BETRIEBSTAG = t.BETRIEBSTAG and n.ZEILE = t.zeile_n
        where t.b_id in ({A7[0]}, {A7[1]})
          and (p.ABFAHRTSZEIT is null or n.ANKUNFTSZEIT is null
               or p.ABFAHRTSZEIT <= n.ANKUNFTSZEIT)
        """
    ).pl()
    _keys = ["p_id", "b_id", "n_id", "soll_min"]
    vergleich_ii = (
        triples.filter(pl.col("muster") == "ohne", pl.col("strecke").is_not_null())
        .group_by(_keys)
        .agg(mittel_ohne=pl.col("strecke").mean(), fahrten_ohne=pl.len())
    )
    # Case (ii) trips: the single cancelled stop B of the A7 passage
    _ii = a7.filter(pl.col("fall") == "(ii) Lücke, ein Halt").with_columns(
        b_id=pl.when(pl.col("aus")).then(pl.lit(A7[0])).otherwise(pl.lit(A7[1])).cast(pl.Int32)
    )
    a7_ii = (
        _ii.select("BETRIEBSTAG", "FAHRT_BEZEICHNER", "b_id")
        .join(
            triples.filter(pl.col("b_aus")),
            on=["BETRIEBSTAG", "FAHRT_BEZEICHNER", "b_id"],
            how="left",
        )
        .join(vergleich_ii, on=_keys, how="left")
        .with_columns(
            d=pl.col("strecke") - pl.col("mittel_ohne"),
            kategorie=pl.when(pl.col("strecke").is_null())
            .then(pl.lit("ohne REAL an P oder N"))
            .when(pl.col("mittel_ohne").is_null())
            .then(pl.lit("ohne Vergleichsschicht"))
            .otherwise(pl.lit("mit D")),
        )
    )
    assert a7_ii.height == _ii.height  # one triple per case (ii) trip
    return a7_ii, triples, vergleich_ii


@app.cell
def _(a7_ii, mo, pl, row, with_names):
    _d = a7_ii.filter(pl.col("kategorie") == "mit D")
    mo.vstack(
        [
            mo.md(
                f"Fahrten in Fall (ii): **{a7_ii.height}**, davon mit D **{_d.height}**. "
                "Bei 0 sind die Tabellen leer: Auf A7 fällt nie nur Hardbrücke oder nur "
                "Oerlikon aus, während der Zug davor und danach fährt."
            ),
            pl.concat(
                [
                    row("(ii) alle", _d),
                    row("(ii) Hardbrücke fällt aus", _d.filter(pl.col("b_id") == 8503020)),
                    row("(ii) Oerlikon fällt aus", _d.filter(pl.col("b_id") == 8503006)),
                ]
            ),
            a7_ii.group_by("kategorie")
            .agg(fahrten=pl.len(), tage=pl.col("BETRIEBSTAG").n_unique())
            .sort("kategorie"),
            with_names(
                _d.rename({"p_id": "a_id", "n_id": "b_id", "b_id": "ausgelassen"})
                .group_by("a_id", "b_id", "ausgelassen", "soll_min")
                .agg(
                    fahrten=pl.len(),
                    d_mittel=pl.col("d").mean().round(3),
                    fahrten_ohne=pl.col("fahrten_ohne").first(),
                )
            ).sort("fahrten", descending=True),
        ]
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## Nur beschrieben: (a) D über alle Zürcher Abschnitte

    Teilausfälle aller Muster, deren erster ausgefallener Halt im Kanton Zürich liegt. In D gehen
    die Fahrten, deren letzter gemessener Abschnitt vor dem Ausfall einer der 394 Abschnitte mit
    Wert ist. Nicht geprüft (Entscheidung, Punkt 10): Die Zahl kann scheitern, ändert aber keinen
    Satz; die nächste kritische Grenze nach A7 liegt bei 27 min (A10).
    """)
    return


@app.cell
def _(base, pl, schaetzer):
    zh_trips = (
        schaetzer.filter(pl.col("aus_in_zh"))
        .join(base.select("a_id", "b_id", in_394=pl.lit(True)), on=["a_id", "b_id"], how="left")
        # fill first: expressions in one with_columns all read the input frame
        .with_columns(pl.col("in_394").fill_null(False))
        .with_columns(
            kategorie=pl.when(pl.col("erste_aus"))
            .then(pl.lit("erster Halt fällt aus"))
            .when(pl.col("a_id").is_null())
            .then(pl.lit("nichts davor gemessen"))
            .when(pl.col("in_394").not_())
            .then(pl.lit("Abschnitt nicht unter den 394"))
            .when(pl.col("d").is_null())
            .then(pl.lit("ohne Vergleich"))
            .otherwise(pl.lit("in D")),
        )
    )
    return (zh_trips,)


@app.cell
def _(mo, pl, row, zh_trips):
    _d = zh_trips.filter(pl.col("kategorie") == "in D")
    a_table = pl.concat(
        [row("(a) alle", _d)]
        + [row(f"(a) {m}", _d.filter(pl.col("muster") == m)) for m in ("Ende", "Lücke", "Gemischt")]
    )
    mo.vstack(
        [
            a_table,
            zh_trips.group_by("kategorie")
            .agg(
                fahrten=pl.len(),
                tage=pl.col("BETRIEBSTAG").n_unique(),
                nicht_direkt=(pl.col("direkt") == False).sum(),  # noqa: E712
            )
            .sort("fahrten", descending=True),
            zh_trips.group_by("muster", "kategorie").len().sort("muster", "kategorie"),
        ]
    )
    return (a_table,)


@app.cell
def _(mo):
    mo.md("""
    ## Zusammenfassung
    """)
    return


@app.cell
def _(a7_ii, a_table, b_result, b_status, mo, over_days, pl):
    _ii = over_days(a7_ii.filter(pl.col("kategorie") == "mit D"))
    _a = a_table.row(0, named=True)
    summary = pl.DataFrame(
        {
            "zahl": [
                "(b) A7, Fall (i), geprüft",
                "A7, Fall (ii), beschrieben",
                "(a) alle Zürcher Abschnitte, beschrieben",
            ],
            "d_tagesmittel": [b_result["tagesmittel"], _ii["tagesmittel"], _a["tagesmittel"]],
            "ki_unten": [b_result["ki_unten"], _ii["ki_unten"], _a["ki_unten"]],
            "ki_oben": [b_result["ki_oben"], _ii["ki_oben"], _a["ki_oben"]],
            "fahrten": [b_result["fahrten"], _ii["fahrten"], _a["fahrten"]],
            "tage": [b_result["tage"], _ii["tage"], _a["tage"]],
            "ergebnis": [b_status, "–", "–"],
        }
    ).with_columns(pl.col(pl.Float64).round(2))
    mo.ui.table(summary, selection=None)
    return (summary,)


@app.cell
def _(mo):
    mo.md("""
    ## Nach dem Lauf ergänzt (Review PR #72, nicht Teil der Hypothese)

    ### Verschiebung des Tagesmittels von A7

    Die Klasse entsteht aus dem Mittel der Tagesmittel. Darum hier je Tag: Anteil der geplanten
    Durchfahrten über A7 mit Teilausfall aus Fall (i) × D des Tages, gemittelt über alle Tage mit
    einer geplanten Durchfahrt; Tage ohne Fall (i) tragen 0 bei. Daneben die Variante, in der auch
    die Fahrten unter «andere» (ohne eigenes D) das D ihres Tages bekommen.
    """)
    return


@app.cell
def _(a7, a7_all, a7_i, base, date, mo, pl):
    _day = (
        a7_all.group_by("BETRIEBSTAG")
        .agg(geplant=pl.len())
        .join(
            a7.group_by("BETRIEBSTAG").agg(
                teil=pl.len(), teil_i=(pl.col("fall") == "(i) Ende").sum()
            ),
            on="BETRIEBSTAG",
            how="left",
        )
        .join(
            a7_i.filter(pl.col("kategorie") == "mit D")
            .group_by("BETRIEBSTAG")
            .agg(d_tag=pl.col("d").mean()),
            on="BETRIEBSTAG",
            how="left",
        )
        .fill_null(0)
        .with_columns(
            quote_i=pl.col("teil_i") / pl.col("geplant"),
            beitrag=pl.col("teil_i") / pl.col("geplant") * pl.col("d_tag"),
            beitrag_alle=pl.col("teil") / pl.col("geplant") * pl.col("d_tag"),
        )
    )
    shift_day = _day["beitrag"].mean()
    _shift_all = _day["beitrag_alle"].mean()
    _a7 = base.filter(pl.col("a_id") == 8503020, pl.col("b_id") == 8503006).row(0, named=True)
    _may = [date(2026, 5, d) for d in (2, 3, 9, 10)]
    _may_share = _day.filter(pl.col("BETRIEBSTAG").is_in(_may))["beitrag"].sum() / (
        _day["beitrag"].sum()
    )
    mo.vstack(
        [
            mo.md(
                f"Verschiebung je Tag gemittelt über **{_day.height} Tage**: "
                f"**{shift_day:.4f} min** (mit «andere»: {_shift_all:.4f} min). Tagesmittel von A7 "
                f"damit {_a7['tagesmittel'] + shift_day:.3f} statt {_a7['tagesmittel']:.3f} min; "
                f"Grenze −0.25 min. Die vier Tage 2./3. und 9./10. Mai 2026 tragen "
                f"{_may_share:.0%} dazu bei."
            ),
            _day.sort("teil", descending=True).head(10).with_columns(pl.col(pl.Float64).round(3)),
        ]
    )
    return (shift_day,)


@app.cell
def _(mo):
    mo.md("""
    ### Welche Absorber würden mit D über alle Abschnitte neutral?

    Teilausfallquote je Abschnitt wie in Notebook 21 (Anteil der geplanten Durchfahrten, bei denen
    A oder B ausfällt, ohne ganz ausgefallene Fahrten), aus `rows` gezählt: Jede Fahrt über einen
    Zürcher Abschnitt hat einen Halt im Kanton. D ist die obere Grenze des Intervalls von (a).
    Neutral, wenn das verschobene Tagesmittel über −0.25 min liegt oder die verschobene obere
    Grenze des Abschnitts nicht mehr unter 0.
    """)
    return


@app.cell
def _(base, con, mo, over_days, pl, with_names, zh_trips):
    con.register("ranked", base.select("a_id", "b_id").to_arrow())
    _quota = con.sql(
        """
        with pairs as (
            select BETRIEBSTAG, FAHRT_BEZEICHNER, BPUIC as a_id, aus as a_aus,
                   lead(BPUIC) over w as b_id, lead(aus) over w as b_aus
            from rows
            window w as (partition by BETRIEBSTAG, FAHRT_BEZEICHNER order by ZEILE)
        )
        select a_id, b_id, count(*) as geplant,
               count(*) filter (where (a_aus or b_aus) and t.muster <> 'ganz') as teil
        from pairs p
        join trips t using (BETRIEBSTAG, FAHRT_BEZEICHNER)
        join ranked using (a_id, b_id)
        group by all
        """
    ).pl()
    # unrounded upper bound of (a)
    d_upper = over_days(zh_trips.filter(pl.col("kategorie") == "in D"))["ki_oben"]
    _abs = (
        base.filter(pl.col("klasse") == "Absorber")
        .join(_quota, on=["a_id", "b_id"], how="left")
        .with_columns(quote_teil=pl.col("teil") / pl.col("geplant"))
        .with_columns(
            tagesmittel_verschoben=pl.col("tagesmittel") + pl.col("quote_teil") * d_upper,
            ki_oben_verschoben=pl.col("ki_oben") + pl.col("quote_teil") * d_upper,
        )
        .with_columns(
            neutral=(pl.col("tagesmittel_verschoben") > -0.25) | (pl.col("ki_oben_verschoben") >= 0)
        )
    )
    # arithmetic check: A7 as in the count above and notebook 21
    _a7 = _quota.filter(pl.col("a_id") == 8503020, pl.col("b_id") == 8503006).row(0, named=True)
    assert (_a7["geplant"], _a7["teil"]) == (73967, 1431), _a7
    _top10 = set(
        base.filter(pl.col("klasse") == "Absorber")
        .sort("zuwachs")
        .head(10)
        .select(pl.concat_str("a_id", "b_id", separator="-"))
        .to_series()
    )
    neutral_abs = with_names(_abs.filter(pl.col("neutral"))).with_columns(
        top10=pl.concat_str("a_id", "b_id", separator="-").is_in(_top10)
    )
    mo.vstack(
        [
            mo.md(
                f"D = {d_upper:.3f} min (obere Grenze von (a)). Von **{_abs.height} Absorbern** "
                f"würden **{neutral_abs.height}** neutral."
            ),
            neutral_abs.select(
                "abschnitt",
                "rang",
                "top10",
                pl.col("quote_teil").round(4),
                pl.col("tagesmittel").round(3),
                pl.col("tagesmittel_verschoben").round(3),
                pl.col("ki_oben").round(3),
                pl.col("ki_oben_verschoben").round(3),
            ),
        ]
    )
    return d_upper, neutral_abs


if __name__ == "__main__":
    app.run()
