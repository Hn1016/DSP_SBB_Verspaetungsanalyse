import marimo

__generated_with = "0.25.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import math
    import re
    from html import escape

    import duckdb
    import folium
    import marimo as mo
    import polars as pl
    from folium.plugins import PolyLineOffset

    from sbb_delays import build, paths
    from sbb_delays.download import service_points_snapshot
    from sbb_delays.period import END, START
    from sbb_delays.sections import period_days

    return (
        END,
        PolyLineOffset,
        START,
        build,
        duckdb,
        escape,
        folium,
        math,
        mo,
        paths,
        period_days,
        pl,
        re,
        service_points_snapshot,
    )


@app.cell
def _(mo):
    mo.md("""
    # Interaktive Netzkarte der Verstärker und Absorber

    Issue #63. Entscheide und Erwartung im Projektlog (Einträge vom 1.12.2026, Commit `9d994ca`,
    vor dem Rechnen gepusht). Basis: die Ranglisten-Dateien der Abschnitte (#38) und Halte (#61)
    aus `uv run build`, Fenster «ganzer Zeitraum»; Namen und Koordinaten aus dem Schnappschuss
    der Dienststellen.

    Das Notebook schreibt die Karte nach `docs/karte.html`, auch als Skript:
    `uv run python notebooks/19_karte.py`.

    **Erwartung (schwagia):** so viele Linien je Klasse wie die Ranglisten-Datei der Abschnitte
    (142 Verstärker, 124 Absorber, 128 neutral, 130 ohne Wert) und so viele Punkte wie die der
    Halte (4 Verstärker, 15 Absorber, 133 neutral). Gezählt in der geschriebenen Datei.
    """)
    return


@app.cell
def _(build, duckdb, pl, service_points_snapshot):
    WINDOW = "ganzer Zeitraum"  # log 2026-12-01, issue #63: only the whole period

    names = (
        duckdb.connect()
        .sql(
            f"""
            select number::integer as BPUIC, designationOfficial as name,
                   wgs84North::double as lat, wgs84East::double as lon
            from read_csv('{service_points_snapshot()}', delim=';', header=true,
                          all_varchar=true)
            """
        )
        .pl()
        .unique("BPUIC")
    )
    sections = (
        pl.read_parquet(build.ranking_parquet())
        .filter(pl.col("fenster") == WINDOW)
        .join(names.rename(lambda c: f"a_{c}" if c != "BPUIC" else "a_id"), on="a_id", how="left")
        .join(names.rename(lambda c: f"b_{c}" if c != "BPUIC" else "b_id"), on="b_id", how="left")
    )
    stops = (
        pl.read_parquet(build.stop_ranking_parquet())
        .filter(pl.col("fenster") == WINDOW)
        .join(names, on="BPUIC", how="left")
    )
    return sections, stops


@app.cell
def _(mo):
    mo.md("""
    ## Darstellung

    Strichstärke und Punktgrösse nach der Wurzel des Betrags des Zuwachses, 1 bis 8 px, je für
    Abschnitte und Halte auf den grössten Betrag skaliert. Top 10 nach #45: V1–V10 die
    Verstärker-Abschnitte mit dem grössten Zuwachs, A1–A10 die Absorber-Abschnitte mit dem
    negativsten Zuwachs (Nachtrag nach der Stichprobe von Hand); dazu die Verstärker-Halte.
    """)
    return


@app.cell
def _(math, pl, sections, stops):
    COLOURS = {
        "Verstärker": "#c62828",
        "Absorber": "#1f5fa8",
        "neutral": "#c8c8c8",
        None: "#8a8a8a",
    }
    MIN_PX, MAX_PX = 1, 8

    def with_width(df: pl.DataFrame) -> pl.DataFrame:
        root_max = math.sqrt(df["zuwachs"].abs().max())
        return df.with_columns(
            px=(MIN_PX + (MAX_PX - MIN_PX) * pl.col("zuwachs").abs().sqrt() / root_max)
            .fill_null(MIN_PX)
            .round(1)
        )

    def with_top(df: pl.DataFrame, keys: list[str], n: int | None) -> pl.DataFrame:
        """Top n amplifiers (largest zuwachs) and absorbers (most negative), rule #45."""
        tops = [
            df.filter(pl.col("klasse") == klasse)
            .sort("zuwachs", descending=klasse == "Verstärker")
            .head(n if n is not None else df.height)
            .with_row_index("top", offset=1)
            .select(*keys, pl.col("top").cast(pl.Int32))
            for klasse in ("Verstärker", "Absorber")
        ]
        return df.join(pl.concat(tops), on=keys, how="left")

    section_map = with_top(with_width(sections), ["a_id", "b_id"], 10)
    # Stops: only the amplifiers are highlighted (decision 5).
    stop_map = with_top(with_width(stops), ["BPUIC"], None).with_columns(
        top=pl.when(pl.col("klasse") == "Verstärker").then("top")
    )
    top_sections = section_map.filter(pl.col("top").is_not_null()).sort("klasse", "top")
    top_sections.select(
        pl.concat_str(pl.col("klasse").str.head(1), "top").alias("nr"),
        pl.concat_str("a_name", pl.lit(" → "), "b_name").alias("abschnitt"),
        "rang",
        "fahrten",
        pl.col("mittel_referenz").round(2),
        pl.col("zuwachs").round(0),
    )
    return COLOURS, section_map, stop_map


@app.cell
def _(escape):
    def number(x: float, digits: int = 0) -> str:
        return f"{x:,.{digits}f}".replace(",", "'")

    # Note from #55 for the absorbers starting at these stops (log 2026-11-22, finding #55).
    DWELL_NOTE = {"Zürich Hardbrücke", "Zürich Wiedikon"}

    def tooltip(row: dict, name: str, total: int, top_label: str) -> str:
        lines = [f"<b>{escape(name)}</b>", f"Klasse: {row['klasse'] or 'ohne Wert'}"]
        if row["zuwachs"] is not None:
            lines += [
                f"Zuwachs: {number(row['zuwachs'])} min im Zeitraum",
                f"Mittel pro Fahrt: {number(row['mittel_referenz'], 2)} min",
            ]
        lines.append(f"Fahrten: {number(row['fahrten'])}")
        if row["rang"] is not None:
            lines.append(f"Rang: {row['rang']} von {total}")
        else:
            lines.append(f"Grund: {escape(row['grund'])}")
        if row["top"] is not None:
            lines.append(f"<b>{top_label} Nr. {row['top']}</b>")
        if row["klasse"] == "Absorber" and row.get("a_name") in DWELL_NOTE:
            lines.append(
                "<i>Ein Teil des Werts ist der Abbau der Haltezeit davor (etwa die Hälfte an"
                " Hardbrücke, ein Fünftel an Wiedikon).</i>"
            )
        return '<div style="max-width:300px;white-space:normal">' + "<br>".join(lines) + "</div>"

    return number, tooltip


@app.cell
def _(COLOURS, PolyLineOffset, folium, pl, section_map, stop_map, tooltip):
    OFFSET_PX = 3  # positive: right of the direction of travel (Leaflet.PolylineOffset)

    def css_class(prefix: str, klasse: str | None) -> str:
        return f"{prefix}-{(klasse or 'ohne-wert').lower().replace('ä', 'ae')}"

    zurich = [stop_map["lat"].mean(), stop_map["lon"].mean()]
    # CartoDB Positron (decision 7) needs an API key since 2026; Esri Light Gray instead
    # (schwagia, 2026-12-01, log «Befund» issue #63).
    fmap = folium.Map(location=zurich, zoom_start=10, tiles=None)
    folium.TileLayer("Esri.WorldGrayCanvas", name="Hintergrund (Esri Light Gray)").add_to(fmap)
    no_value = folium.FeatureGroup(name="Abschnitte ohne Wert", show=False)
    section_layer = folium.FeatureGroup(name="Abschnitte")
    stop_layer = folium.FeatureGroup(name="Halte")

    n_sections = section_map["rang"].max()
    for row in section_map.sort("px").iter_rows(named=True):
        coords = [row["a_lat"], row["a_lon"], row["b_lat"], row["b_lon"]]
        if any(c is None for c in coords):
            continue  # no line; the count below then fails
        line = [coords[:2], coords[2:]]
        name = f"{row['a_name']} → {row['b_name']}"
        layer = section_layer if row["klasse"] else no_value
        if row["top"] is not None:  # dark border under the line
            PolyLineOffset(
                line, offset=OFFSET_PX, color="#222", weight=row["px"] + 3, class_name="rand"
            ).add_to(layer)
        PolyLineOffset(
            line,
            offset=OFFSET_PX,
            color=COLOURS[row["klasse"]],
            weight=row["px"],
            opacity=0.9,
            dash_array=None if row["klasse"] else "4 4",
            class_name=css_class("abschnitt", row["klasse"]),
            tooltip=tooltip(row, name, n_sections, f"Top 10 {row['klasse']}"),
        ).add_to(layer)
        if row["top"] is not None:  # label V1-V10 or A1-A10 in the middle of the line
            mid = [(coords[0] + coords[2]) / 2, (coords[1] + coords[3]) / 2]
            folium.Marker(
                mid,
                icon=folium.DivIcon(
                    class_name="nr-abschnitt",
                    html=(
                        '<div style="font:bold 10px sans-serif;color:#fff;'
                        f"background:{COLOURS[row['klasse']]};border:1.5px solid #222;"
                        "border-radius:8px;width:24px;height:15px;line-height:15px;"
                        'text-align:center;margin:-9px 0 0 -13px">'
                        f"{row['klasse'][0]}{row['top']}</div>"
                    ),
                ),
            ).add_to(section_layer)

    n_stops = stop_map["rang"].max()
    for row in stop_map.sort("px").iter_rows(named=True):
        if row["lat"] is None or row["lon"] is None:
            continue  # no point; the count below then fails
        big = row["top"] is not None
        folium.CircleMarker(
            [row["lat"], row["lon"]],
            radius=12 if big else row["px"],
            color="#222" if big else "#555",
            weight=2 if big else 0.5,
            fill=True,
            fill_color=COLOURS[row["klasse"]],
            fill_opacity=0.9,
            class_name=css_class("halt", row["klasse"]),
            tooltip=tooltip(row, row["name"], n_stops, "Verstärker-Halt"),
        ).add_to(stop_layer)
        if big:
            folium.Marker(
                [row["lat"], row["lon"]],
                icon=folium.DivIcon(
                    class_name="name-halt",
                    html=(
                        '<div style="font:bold 12px sans-serif;white-space:nowrap;'
                        'margin:-8px 0 0 15px;text-shadow:0 0 3px #fff,0 0 3px #fff">'
                        f"{row['name']}</div>"
                    ),
                ),
            ).add_to(stop_layer)

    # Grey names of the large nodes for orientation, independent of the class: the background has
    # no place names at these zoom levels (schwagia, after the check by hand). Above the node with
    # a white halo, above lines and labels V/A (z-index), no mouse events (hides no tooltip).
    ORIENTATION = [
        "Zürich HB",
        "Zürich Oerlikon",
        "Zürich Stadelhofen",
        "Zürich Altstetten",
        "Winterthur",
        "Uster",
    ]
    HALO = ",".join(
        [f"{x}px {y}px 0 #fff" for x in (-1, 0, 1) for y in (-1, 0, 1)] + ["0 0 3px #fff"] * 2
    )
    places = stop_map.filter(pl.col("name").is_in(ORIENTATION))
    assert places.height == len(ORIENTATION), places["name"].to_list()
    for row in places.iter_rows(named=True):
        folium.Marker(
            [row["lat"], row["lon"]],
            z_index_offset=1000,
            interactive=False,
            icon=folium.DivIcon(
                class_name="ort",
                icon_size=(1, 1),
                icon_anchor=(0, 0),
                # centred above the node, with a white halo so that it stays readable on lines
                html=(
                    '<div style="position:absolute;left:0;bottom:7px;transform:translateX(-50%);'
                    "font:10px sans-serif;color:#5f5f5f;white-space:nowrap;"
                    f'text-shadow:{HALO}">{row["name"]}</div>'
                ),
            ),
        ).add_to(stop_layer)

    for group in (no_value, section_layer, stop_layer):
        group.add_to(fmap)
    folium.LayerControl(collapsed=False).add_to(fmap)
    # Names of the amplifier stops only from NAME_ZOOM on, so that they do not cover the labels
    # V1-V10 / A1-A10 in the centre of Zurich (after the check by hand, schwagia).
    NAME_ZOOM = 12
    fmap.get_root().header.add_child(
        folium.Element(
            "<style>.leaflet-marker-icon.name-halt{visibility:hidden}"
            ".namen-sichtbar .leaflet-marker-icon.name-halt{visibility:visible}</style>"
        )
    )
    fmap.get_root().html.add_child(
        folium.Element(
            f"""<script>window.addEventListener("load", function () {{
              var m = {fmap.get_name()};
              function names() {{
                m.getContainer().classList.toggle("namen-sichtbar", m.getZoom() >= {NAME_ZOOM});
              }}
              m.on("zoomend", names); names();
            }});</script>"""
        )
    )
    fmap.fit_bounds(
        [
            [stop_map["lat"].min(), stop_map["lon"].min()],
            [stop_map["lat"].max(), stop_map["lon"].max()],
        ]
    )
    return NAME_ZOOM, fmap


@app.cell
def _(COLOURS, END, NAME_ZOOM, START, fmap, folium, number, period_days, section_map, stop_map):
    first, last = period_days(START, END)

    def swatch(colour: str, dashed: bool = False) -> str:
        style = "dashed" if dashed else "solid"
        return (
            f'<span style="display:inline-block;width:22px;border-top:4px {style} {colour};'
            'vertical-align:middle;margin-right:6px"></span>'
        )

    legend = f"""
    <div style="position:fixed;bottom:24px;left:12px;z-index:9999;background:#fff;
                padding:10px 12px;border:1px solid #bbb;border-radius:6px;max-width:330px;
                font:12px/1.45 sans-serif;color:#222">
      <b>Verspätungszuwachs im Kanton Zürich</b><br>
      Ranglisten-Fenster «ganzer Zeitraum» ({first:%-d.%-m.%Y}–{last:%-d.%-m.%Y})<br>
      {swatch(COLOURS["Verstärker"])}Verstärker<br>
      {swatch(COLOURS["Absorber"])}Absorber<br>
      {swatch(COLOURS["neutral"])}neutral<br>
      {swatch(COLOURS[None], dashed=True)}ohne Wert (zu wenige Fahrten)<br>
      <div style="margin-top:6px">
        Strichstärke bzw. Punktgrösse = Zuwachs (Minuten im Zeitraum), nach der Wurzel;
        8 px = {number(section_map["zuwachs"].abs().max())} min (Abschnitt) bzw.
        {number(stop_map["zuwachs"].abs().max())} min (Halt).
      </div>
      <div style="margin-top:6px">
        Verstärker bzw. Absorber: mehr bzw. weniger Verspätung als ein vergleichbarer Abschnitt
        gleicher Soll-Fahrzeit (bzw. Halt gleicher Soll-Haltezeit).
      </div>
      <div style="margin-top:6px">
        Dunkler Rand: Top 10, V1–V10 der Verstärker-Abschnitte (grösster Zuwachs), A1–A10 der
        Absorber-Abschnitte (negativster Zuwachs). Grosser Punkt: Verstärker-Halt, Name ab
        Zoomstufe {NAME_ZOOM}. Je Richtung eine Linie, rechts der Fahrtrichtung.
      </div>
      <div style="margin-top:6px">
        <span style="color:#6b6b6b">Graue Namen: Orientierung.</span>
      </div>
      <div style="margin-top:6px">
        Abschnitte ohne Wert sind ausgeblendet; einblenden über die Ebenen oben rechts.
      </div>
      <div style="margin-top:6px;color:#555">
        Gerade Linien von Halt zu Halt, keine Gleisgeometrie.
      </div>
    </div>
    """
    fmap.get_root().html.add_child(folium.Element(legend))
    return


@app.cell
def _(fmap, paths):
    out = paths.ROOT / "docs" / "karte.html"
    fmap.save(out)
    size_kb = out.stat().st_size / 1024
    print(f"{out.relative_to(paths.ROOT)}: {size_kb:,.0f} KB")
    return (out,)


@app.cell
def _(mo):
    mo.md("""
    ## Prüfung: Linien und Punkte je Klasse

    Gezählt wird in der geschriebenen Datei an der CSS-Klasse jeder Linie bzw. jedes Punkts
    (`class_name`), nicht an der Tabelle. Die dunklen Ränder der Top 10 haben die Klasse `rand`
    und zählen nicht mit.
    """)
    return


@app.cell
def _(out, pl, re, section_map, stop_map):
    found = re.findall(r'"className": "((?:abschnitt|halt)-[a-z-]+)"', out.read_text())
    drawn = pl.DataFrame({"objekt": found}).group_by("objekt").len().sort("objekt")

    expected = {
        "abschnitt-verstaerker": 142,
        "abschnitt-absorber": 124,
        "abschnitt-neutral": 128,
        "abschnitt-ohne-wert": 130,
        "halt-verstaerker": 4,
        "halt-absorber": 15,
        "halt-neutral": 133,
    }
    in_files = {
        **{
            f"abschnitt-{(k or 'ohne-wert').lower().replace('ä', 'ae')}": n
            for k, n in section_map.group_by("klasse").len().iter_rows()
        },
        **{
            f"halt-{(k or 'ohne-wert').lower().replace('ä', 'ae')}": n
            for k, n in stop_map.group_by("klasse").len().iter_rows()
        },
    }
    counts = dict(drawn.iter_rows())
    assert counts == expected, f"Karte {counts} ≠ Erwartung {expected}"
    assert in_files == expected, f"Ranglisten-Dateien {in_files} ≠ Erwartung {expected}"
    drawn.with_columns(
        erwartet=pl.col("objekt").replace_strict(expected, return_dtype=pl.Int64),
        datei=pl.col("objekt").replace_strict(in_files, return_dtype=pl.Int64),
    )
    return


if __name__ == "__main__":
    app.run()
