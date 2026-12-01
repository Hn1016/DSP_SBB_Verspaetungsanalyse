import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import math

    import marimo as mo
    import polars as pl
    from pyproj import Geod

    from sbb_delays.download import service_points_snapshot

    return Geod, math, mo, pl, service_points_snapshot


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
                "gehalten": abs(_m - kugel(_a, _b) * 1000) <= 10,
            }
        )
    luftlinie = pl.DataFrame(_rows)
    luftlinie.head()
    return (luftlinie,)


if __name__ == "__main__":
    app.run()
