import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import math

    import marimo as mo
    import numpy as np
    import polars as pl
    import statsmodels.api as sm
    from pyproj import Geod

    from sbb_delays import build
    from sbb_delays.download import service_points_snapshot

    return Geod, build, math, mo, np, pl, service_points_snapshot, sm


@app.cell
def _(mo):
    mo.md("""
    # Zentrale Zahlen mit einem zweiten Rechenweg

    Issue #64. Erwartungen im Projektlog (Eintrag vom 01.12.2026, Commit `d9ff683`, vor dem
    Rechnen gepusht). Jede Zahl wird mit einem anderen Werkzeug oder einer anderen Formel
    gerechnet als im Original, ohne dessen Funktion aufzurufen.

    ## (2) Luftlinie der Top 3 Verstärker-Abschnitte

    Original (`notebooks/15_kennzahlen.py`): Grosskreis auf einer Kugel mit 6371 km, in SQL.
    Hier: dieselbe Kugel-Formel in Python nachgebaut und daneben `pyproj.Geod` auf dem
    Ellipsoid WGS84. Erwartung: Abweichung je Abschnitt höchstens 10 m; die Kugel gerundet
    gleich wie das Original (3.72 / 3.56 / 4.53 km).
    """)
    return


@app.cell
def _(pl, service_points_snapshot):
    stops = pl.read_csv(service_points_snapshot(), separator=";", infer_schema=False).select(
        "designationOfficial",
        pl.col("wgs84East").cast(pl.Float64),
        pl.col("wgs84North").cast(pl.Float64),
    )
    # The dictionary below needs unique names, otherwise a later row overwrites an earlier one.
    assert stops.height == stops["designationOfficial"].n_unique()
    p = {name: (lon, lat) for name, lon, lat in stops.iter_rows()}
    return (p,)


@app.cell
def _(Geod, math, p, pl):
    geod = Geod(ellps="WGS84")

    def kugel(a, b):
        """Great-circle distance in km on a sphere with radius 6371 km."""
        (lo1, la1), (lo2, la2) = p[a], p[b]
        h = (
            math.sin(math.radians(la2 - la1) / 2) ** 2
            + math.cos(math.radians(la1))
            * math.cos(math.radians(la2))
            * math.sin(math.radians(lo2 - lo1) / 2) ** 2
        )
        return 2 * 6371 * math.asin(math.sqrt(h))

    _original = {
        ("Zürich HB", "Zürich Oerlikon"): 3.72,
        ("Zürich Oerlikon", "Zürich Hardbrücke"): 3.56,
        ("Zürich Flughafen", "Zürich Oerlikon"): 4.53,
    }
    # Notebook 15, luftlinie_km ungerundet, über app.run() abgelesen 2026-12-01
    _original_ungerundet = {
        ("Zürich HB", "Zürich Oerlikon"): 3.720489759089,
        ("Zürich Oerlikon", "Zürich Hardbrücke"): 3.564732306613,
        ("Zürich Flughafen", "Zürich Oerlikon"): 4.533662355397,
    }
    _rows = []
    for (_a, _b), _orig in _original.items():
        _, _, _m = geod.inv(*p[_a], *p[_b])
        _rows.append(
            {
                "abschnitt": f"{_a} → {_b}",
                "original_km": _orig,
                "kugel_km": round(kugel(_a, _b), 4),
                "pyproj_km": round(_m / 1000, 4),
                "differenz_m": round(_m - kugel(_a, _b) * 1000, 1),
                "kugel_wie_original": round(kugel(_a, _b), 2) == _orig,
                "wie_original": abs(kugel(_a, _b) - _original_ungerundet[(_a, _b)]) <= 1e-6,
                "abweichung_mm": round((kugel(_a, _b) - _original_ungerundet[(_a, _b)]) * 1e6, 3),
                "gehalten": abs(_m - kugel(_a, _b) * 1000) <= 10,
            }
        )
    luftlinie = pl.DataFrame(_rows)
    luftlinie.head()
    return (luftlinie,)


@app.cell
def _(mo):
    mo.md("""
    ## (1) Spearman zwischen den Fahrplänen

    Original (`notebooks/13_stabilitaet.py`): `scipy.stats.spearmanr` über die Abschnitte mit
    Wert im ganzen Zeitraum und in beiden Fahrplänen, 390 Abschnitte, 0.979. Hier ohne scipy:
    Ränge mit polars (`rank("average")`), dann Pearson der Ränge mit numpy. Erwartung: 390
    Abschnitte und 0.979 auf 3 Nachkommastellen.
    """)
    return


@app.cell
def _(build, np, pl):
    t = pl.read_parquet(build.ranking_parquet())
    KEY = ["a_id", "b_id"]

    basis = t.filter((pl.col("fenster") == "ganzer Zeitraum") & pl.col("grund").is_null()).select(
        KEY
    )
    f25 = t.filter((pl.col("fenster") == "Fahrplan 2025") & pl.col("grund").is_null()).join(
        basis, on=KEY
    )
    f26 = t.filter((pl.col("fenster") == "Fahrplan 2026") & pl.col("grund").is_null()).join(
        basis, on=KEY
    )
    beide = f25.join(f26, on=KEY, suffix="_2026")

    r = beide.select(
        pl.col("zuwachs").rank("average").alias("r25"),
        pl.col("zuwachs_2026").rank("average").alias("r26"),
    )
    rho = np.corrcoef(r["r25"], r["r26"])[0, 1]
    # Notebook 13, spearmanr(...).statistic ungerundet, abgelesen 2026-12-01
    _original = 0.9787982220082365
    spearman = pl.DataFrame(
        {
            "abschnitte": [beide.height],
            "spearman": [round(rho, 3)],
            "ungerundet": [rho],
            "wie_original": [abs(rho - _original) <= 1e-6],
            "abweichung": [rho - _original],
            # Distinct values per timetable: equal to the number of sections means no tied ranks.
            "verschieden_2025": [beide["zuwachs"].n_unique()],
            "verschieden_2026": [beide["zuwachs_2026"].n_unique()],
            "gehalten": [beide.height == 390 and round(rho, 3) == 0.979],
        }
    )
    spearman.head()
    return KEY, spearman, t


@app.cell
def _(mo):
    mo.md("""
    ## (3) Steigung innerhalb der Abschnitte

    Original (`notebooks/15_kennzahlen.py`): DuckDB `regr_slope` nach Zentrieren je Abschnitt,
    7'738'519 Fahrten, −0.017 Minuten pro Minute. Hier: Filter, Referenzwert je Klasse und
    Zentrieren mit polars, Steigung mit `statsmodels` OLS. x = Abfahrtsverspätung an A,
    y = Streckenverspätung minus Referenzwert der Klasse (Soll-Fahrzeit 0 bis 4, 5 und mehr).
    Erwartung: 7'738'519 Fahrten und −0.017 auf 3 Nachkommastellen.
    """)
    return


@app.cell
def _(KEY, build, pl, service_points_snapshot, sm, t):
    zh_halte = (
        pl.read_csv(service_points_snapshot(), separator=";", infer_schema=False)
        .filter(pl.col("cantonAbbreviation") == "ZH")
        .get_column("number")
        .cast(pl.Int64)
        .to_list()
    )
    fahrten = (
        pl.scan_parquet(build.sections_parquet())
        .select("a_id", "b_id", "BETRIEBSTAG", "ab_delay_a", "section_delay", "scheduled_min")
        .filter(pl.col("a_id").is_in(zh_halte) & pl.col("b_id").is_in(zh_halte))
        .with_columns(klasse=pl.col("scheduled_min").clip(upper_bound=5))
        .collect()
    )
    referenz = fahrten.group_by("klasse").agg(m=pl.col("section_delay").mean())
    mit_wert = t.filter(
        (pl.col("fenster") == "ganzer Zeitraum") & pl.col("grund").is_null()
    ).select(KEY)
    d = (
        fahrten.join(referenz, on="klasse")
        .join(mit_wert, on=KEY, how="semi")
        .with_columns(x=pl.col("ab_delay_a"), y=pl.col("section_delay") - pl.col("m"))
        .with_columns(
            xc=pl.col("x") - pl.col("x").mean().over(KEY),
            yc=pl.col("y") - pl.col("y").mean().over(KEY),
        )
    )
    modell = sm.OLS(d["yc"].to_numpy(), d["xc"].to_numpy()).fit()
    # Notebook 15, _within ungerundet, zweiter Lauf 2026-12-01; DuckDB summiert parallel,
    # darum ändern sich die letzten Stellen zwischen Läufen
    _original = -0.016629730425876826
    steigung = pl.DataFrame(
        {
            "fahrten": [d.height],
            "abschnitte": [d.select(KEY).n_unique()],
            # Empty x or y would make OLS return nan; DuckDB would skip them instead.
            "leer_x": [d["x"].null_count()],
            "leer_y": [d["y"].null_count()],
            "steigung": [round(modell.params[0], 3)],
            "ungerundet": [modell.params[0]],
            "wie_original": [abs(modell.params[0] - _original) <= 1e-6],
            "abweichung": [modell.params[0] - _original],
            "gehalten": [d.height == 7_738_519 and round(modell.params[0], 3) == -0.017],
        }
    )
    steigung.head()
    return fahrten, referenz, steigung


@app.cell
def _(mo):
    mo.md("""
    ## (1b) Spearman aus der Abschnittsdatei

    Review Hn1016 in PR #68: (1) liest dieselbe Ranglisten-Datei wie das Original und prüft
    darum nur die Formel. Hier wird der Zuwachs je Zürcher Abschnitt und Fahrplan selbst aus
    der Abschnittsdatei gerechnet (Referenzwert je Klasse aus (3), Fahrplan 2026 ab
    14.12.2025, mindestens 100 Fahrten und 30 Betriebstage im ganzen Zeitraum, 20 Betriebstage
    im Fahrplan), je Abschnitt mit der Rangliste verglichen und davon die Rangkorrelation
    genommen. Erwartung im Nachtrag zur Hypothese (Commit `bc0e409`): 390 Abschnitte,
    Zuwachs je Abschnitt und Spearman höchstens 1e-6 vom Original.
    """)
    return


@app.cell
def _(KEY, fahrten, pl, referenz):
    z = fahrten.join(referenz, on="klasse").with_columns(
        dr=pl.col("section_delay") - pl.col("m"),
        fahrplan=pl.when(pl.col("BETRIEBSTAG") < pl.date(2025, 12, 14))
        .then(pl.lit("Fahrplan 2025"))
        .otherwise(pl.lit("Fahrplan 2026")),
    )
    ganz = z.group_by(KEY).agg(fahrten=pl.len(), tage=pl.col("BETRIEBSTAG").n_unique())
    je_fahrplan = z.group_by([*KEY, "fahrplan"]).agg(
        zuwachs=pl.col("dr").sum(), tage=pl.col("BETRIEBSTAG").n_unique()
    )
    ok_ganz = ganz.filter((pl.col("fahrten") >= 100) & (pl.col("tage") >= 30)).select(KEY)
    ok_fp = je_fahrplan.filter(pl.col("tage") >= 20)
    beide_eigen = (
        ok_fp.filter(pl.col("fahrplan") == "Fahrplan 2025")
        .join(ok_fp.filter(pl.col("fahrplan") == "Fahrplan 2026"), on=KEY, suffix="_2026")
        .join(ok_ganz, on=KEY)
    )
    return (beide_eigen,)


@app.cell
def _(KEY, beide_eigen, np, pl, t):
    r25 = t.filter((pl.col("fenster") == "Fahrplan 2025") & pl.col("grund").is_null()).select(
        *KEY, zuwachs_rl=pl.col("zuwachs")
    )
    r26 = t.filter((pl.col("fenster") == "Fahrplan 2026") & pl.col("grund").is_null()).select(
        *KEY, zuwachs_rl_2026=pl.col("zuwachs")
    )
    beide_rl = r25.join(r26, on=KEY)
    vergleich = beide_eigen.join(beide_rl, on=KEY, how="full", coalesce=True)
    leer = vergleich.select("zuwachs", "zuwachs_2026", "zuwachs_rl", "zuwachs_rl_2026").null_count()
    max_abw_2025 = (vergleich["zuwachs"] - vergleich["zuwachs_rl"]).abs().max()
    max_abw_2026 = (vergleich["zuwachs_2026"] - vergleich["zuwachs_rl_2026"]).abs().max()

    _r = beide_eigen.select(
        pl.col("zuwachs").rank("average").alias("r25"),
        pl.col("zuwachs_2026").rank("average").alias("r26"),
    )
    rho_eigen = np.corrcoef(_r["r25"], _r["r26"])[0, 1]
    # Notebook 13, spearmanr(...).statistic ungerundet, abgelesen 2026-12-01
    _original = 0.9787982220082365
    _nur_eine_seite = sum(leer.row(0))
    spearman_b = pl.DataFrame(
        {
            "abschnitte": [vergleich.height],
            "nur_eine_seite": [_nur_eine_seite],
            "max_abw_2025": [max_abw_2025],
            "max_abw_2026": [max_abw_2026],
            "spearman": [round(rho_eigen, 3)],
            "ungerundet": [rho_eigen],
            "abweichung": [rho_eigen - _original],
            "gehalten": [
                vergleich.height == 390
                and _nur_eine_seite == 0
                and max_abw_2025 <= 1e-6
                and max_abw_2026 <= 1e-6
                and abs(rho_eigen - _original) <= 1e-6
            ],
        }
    )
    spearman_b.head()
    return (spearman_b,)


if __name__ == "__main__":
    app.run()
