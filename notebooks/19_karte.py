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

    # Note from #55 per section (review Hn1016): mean per trip as the unit «arrival A -> arrival
    # B» and its class, copied from the table «Im Review ergänzt» in finding #55 (log 2026-11-22,
    # notebook 14), not recomputed here.
    DWELL_NOTE = {
        ("Zürich Hardbrücke", "Zürich HB"): (-0.32, "Absorber"),
        ("Zürich Hardbrücke", "Zürich Altstetten"): (-0.43, "Absorber"),
        ("Zürich Hardbrücke", "Zürich Oerlikon"): (-0.01, "neutral"),
        ("Zürich Wiedikon", "Zürich Enge"): (-1.09, "Absorber"),
        ("Zürich Wiedikon", "Zürich HB"): (-0.66, "Absorber"),
    }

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
        note = DWELL_NOTE.get((row.get("a_name"), row.get("b_name")))
        if row["klasse"] == "Absorber" and note is not None:
            unit, klasse = note
            lines.append(
                f"<i>Als Einheit Ankunft A → Ankunft B: {number(unit, 2).replace('-', '−')}"
                f" (Klasse {klasse}); ein Teil des Werts ist der Abbau der Haltezeit davor.</i>"
            )
        return '<div style="max-width:300px;white-space:normal">' + "<br>".join(lines) + "</div>"

    return DWELL_NOTE, number, tooltip


@app.cell
def _(mo):
    mo.md("""
    ## Lage der Beschriftungen V1–V10 und A1–A10

    Damit alle 20 Beschriftungen beim Öffnen lesbar sind, wird ihre Lage in Pixeln der
    Öffnungs-Zoomstufe gerechnet (Zoom 10, wie `fit_bounds` sie im Fenster 1400×1000 wählt).
    Zuerst entlang der Linie (Anteil `t` von A nach B); ist dort kein Platz, daneben mit
    einer feinen Hinweislinie zur Mitte der Linie, in festem Pixelabstand. Hindernisse: schon
    gesetzte Beschriftungen, die grossen Punkte der Verstärker-Halte und die grauen Namen.
    """)
    return


@app.cell
def _(math, pl, section_map, stop_map):
    OPEN_ZOOM = 10  # zoom of fit_bounds in a window of 1400 x 1000
    NAME_ZOOM = 12  # from here on: names of the amplifier stops, second set of label positions
    BADGE_W, BADGE_H = 30, 21  # label 27 x 18 px incl. border, plus a gap
    BIG_RADIUS = 13  # point of an amplifier stop: radius 12 plus half of the 2 px border
    ALONG = (0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.12, 0.88)
    ON_LINE_PENALTY = 30  # px of leader length a spot off other top-10 lines is worth
    # Grey names for orientation and their side of the node (schwagia, after the check by hand):
    # «Zürich Altstetten» above, so that it does not cover the point of Dietikon Stoffelbach
    # (review Hn1016). «Zürich HB» right: on the left (and above) it covers the point of Zürich
    # Hardbrücke at zoom 10 and 11 (agent, after the check below; to be confirmed by schwagia).
    ORIENTATION = {
        "Zürich HB": "rechts",
        "Zürich Oerlikon": "oben",
        "Zürich Stadelhofen": "unten",  # above: into «Zürich HB»; right: on the line to Uster
        "Zürich Altstetten": "oben",
        "Winterthur": "oben",
        "Uster": "oben",
    }

    def name_box(x: float, y: float, name: str, side: str) -> tuple[float, float, float, float]:
        w, h = 5.6 * len(name) + 4, 13  # 10 px sans-serif
        if side == "links":
            return x - 8 - w / 2, y, w, h
        if side == "rechts":
            return x + 8 + w / 2, y, w, h
        if side == "unten":
            return x, y + 7 + h / 2, w, h
        return x, y - 7 - h / 2, w, h

    def placements(zoom: int) -> dict:
        """(a_id, b_id) -> (t, dx, dy) for the 20 labels, in pixels of zoom."""

        def to_px(lat: float, lon: float) -> tuple[float, float]:
            size = 256 * 2**zoom
            y = math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat)))
            return (lon + 180) / 360 * size, (1 - y / math.pi) / 2 * size

        big_stops = [  # centre x, centre y, width, height
            (*to_px(r["lat"], r["lon"]), 28, 28)
            for r in stop_map.filter(pl.col("top").is_not_null()).iter_rows(named=True)
        ]
        grey_names = {
            r["name"]: name_box(*to_px(r["lat"], r["lon"]), r["name"], ORIENTATION[r["name"]])
            for r in stop_map.filter(pl.col("name").is_in(list(ORIENTATION))).iter_rows(named=True)
        }
        # The points of the amplifier stops are obstacles for the grey names (review Hn1016):
        # drawn circle, radius 12 plus half of the 2 px border, against the box of the name.
        covered = [
            name
            for name, (nx, ny, nw, nh) in grey_names.items()
            for ox, oy, _, _ in big_stops
            if math.hypot(max(abs(ox - nx) - nw / 2, 0), max(abs(oy - ny) - nh / 2, 0)) < BIG_RADIUS
        ]
        assert not covered, f"zoom {zoom}: grey name over an amplifier stop: {covered}"
        obstacles = big_stops + list(grey_names.values())
        if zoom >= NAME_ZOOM:  # bold names right of the amplifier stops (12 px, 15 px out)
            for r in stop_map.filter(pl.col("top").is_not_null()).iter_rows(named=True):
                x, y = to_px(r["lat"], r["lon"])
                w = 7.2 * len(r["name"])
                obstacles.append((x + 15 + w / 2, y, w, 16))
        lines = []  # (length, row, ax, ay, bx, by), short lines first
        for r in section_map.filter(pl.col("top").is_not_null()).iter_rows(named=True):
            ax, ay = to_px(r["a_lat"], r["a_lon"])
            bx, by = to_px(r["b_lat"], r["b_lon"])
            lines.append((math.dist((ax, ay), (bx, by)), r, ax, ay, bx, by))
        lines.sort(key=lambda item: item[0])
        spots = {}

        def free(x: float, y: float) -> bool:
            return all(
                abs(x - ox) >= (BADGE_W + ow) / 2 or abs(y - oy) >= (BADGE_H + oh) / 2
                for ox, oy, ow, oh in obstacles
            )

        def off_lines(x: float, y: float, own: dict) -> bool:
            """At least 8 px from every other top-10 line (no wrong reading)."""

            def dist(ax: float, ay: float, bx: float, by: float) -> float:
                length2 = (bx - ax) ** 2 + (by - ay) ** 2
                u = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / length2))
                return math.dist((x, y), (ax + u * (bx - ax), ay + u * (by - ay)))

            return all(
                dist(ax, ay, bx, by) >= 8
                for _, o, ax, ay, bx, by in lines
                if {o["a_id"], o["b_id"]} != {own["a_id"], own["b_id"]}
            )

        def put(r: dict, x: float, y: float, spot: tuple[float, float, float]) -> None:
            obstacles.append((x, y, BADGE_W, BADGE_H))
            spots[(r["a_id"], r["b_id"])] = spot

        # First pass: every label on its own line, where there is room.
        for _, r, ax, ay, bx, by in lines:
            t = next((t for t in ALONG if free(ax + t * (bx - ax), ay + t * (by - ay))), None)
            if t is not None:
                put(r, ax + t * (bx - ax), ay + t * (by - ay), (t, 0, 0))
        # Second pass: the rest beside the middle of the line, with a leader. Longer lines
        # first: their middle lies further out, so they take the outer spots and the short
        # lines around Zürich HB keep the near ones.
        for _, r, ax, ay, bx, by in reversed(lines):
            if (r["a_id"], r["b_id"]) in spots:
                continue
            mx, my = (ax + bx) / 2, (ay + by) / 2
            fits = [
                (0.5, round(d * math.cos(a), 1), round(d * math.sin(a), 1))
                for d in range(20, 121, 4)
                for a in (math.radians(deg) for deg in range(0, 360, 20))
                if free(mx + d * math.cos(a), my + d * math.sin(a))
            ]
            # shortest leader, with a penalty for a spot on another top-10 line
            spot = min(
                fits,
                key=lambda c: (
                    math.hypot(c[1], c[2])
                    + (0 if off_lines(mx + c[1], my + c[2], r) else ON_LINE_PENALTY)
                ),
            )
            put(r, mx + spot[1], my + spot[2], spot)
        assert len(spots) == 20, len(spots)
        return spots

    # One set of positions per zoom from OPEN_ZOOM to NAME_ZOOM; the map shows the set of its
    # zoom (below OPEN_ZOOM the first, above NAME_ZOOM the last).
    LABEL_ZOOMS = tuple(range(OPEN_ZOOM, NAME_ZOOM + 1))
    badges = {zoom: placements(zoom) for zoom in LABEL_ZOOMS}
    pl.DataFrame(
        [
            {"zoom": z, "a_id": a, "b_id": b, "t": t, "leader_px": round(math.hypot(dx, dy))}
            for z, spots in badges.items()
            for (a, b), (t, dx, dy) in spots.items()
        ]
    ).join(section_map.select("a_id", "b_id", "klasse", "top"), on=["a_id", "b_id"]).sort(
        "zoom", "klasse", "top"
    )
    return LABEL_ZOOMS, NAME_ZOOM, ORIENTATION, badges


@app.cell
def _(
    COLOURS,
    LABEL_ZOOMS,
    NAME_ZOOM,
    ORIENTATION,
    PolyLineOffset,
    badges,
    folium,
    math,
    pl,
    section_map,
    stop_map,
    tooltip,
):
    OFFSET_PX = 3  # positive: right of the direction of travel (Leaflet.PolylineOffset)
    # Stacking of the markers (Leaflet adds the pixel row, so the steps are large):
    # leaders under grey names under labels V/A.
    Z_LEADER, Z_NAME, Z_BADGE = 10_000, 50_000, 100_000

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
        if row["top"] is not None:  # label V1-V10 / A1-A10, two sets placed in the cell above
            for zoom, spots in badges.items():
                t, dx, dy = spots[(row["a_id"], row["b_id"])]
                point = [
                    coords[0] + t * (coords[2] - coords[0]),
                    coords[1] + t * (coords[3] - coords[1]),
                ]
                if dx or dy:  # thin line from the middle of the section to the label
                    leader = (
                        '<div style="position:absolute;left:0;top:0;height:1.5px;'
                        f"background:#222;width:{math.hypot(dx, dy):.1f}px;"
                        "transform-origin:0 50%;"
                        f'transform:rotate({math.degrees(math.atan2(dy, dx)):.1f}deg)"></div>'
                    )
                    folium.Marker(  # under the grey names and all labels V/A
                        point,
                        z_index_offset=Z_LEADER,
                        interactive=False,
                        icon=folium.DivIcon(
                            class_name=f"leader lage lage-{zoom}",
                            icon_size=(1, 1),
                            icon_anchor=(0, 0),
                            html=leader,
                        ),
                    ).add_to(section_layer)
                folium.Marker(
                    point,
                    z_index_offset=Z_BADGE,
                    icon=folium.DivIcon(
                        class_name=f"nr-abschnitt lage lage-{zoom}",
                        icon_size=(1, 1),
                        icon_anchor=(0, 0),
                        html=(
                            '<div style="position:absolute;font:bold 10px sans-serif;color:#fff;'
                            f"background:{COLOURS[row['klasse']]};border:1.5px solid #222;"
                            "border-radius:8px;width:24px;height:15px;line-height:15px;"
                            f'text-align:center;left:{dx - 13.5}px;top:{dy - 9}px">'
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
    # no place names at these zoom levels (schwagia, after the check by hand). White halo, above
    # lines (z-index), no mouse events (hides no tooltip); side of the node as in ORIENTATION.
    HALO = ",".join(
        [f"{x}px {y}px 0 #fff" for x in (-1, 0, 1) for y in (-1, 0, 1)] + ["0 0 3px #fff"] * 2
    )
    SIDE = {
        "oben": "left:0;bottom:7px;transform:translateX(-50%)",
        "links": "right:8px;top:0;transform:translateY(-50%)",
        "rechts": "left:8px;top:0;transform:translateY(-50%)",
        "unten": "left:0;top:7px;transform:translateX(-50%)",
    }
    places = stop_map.filter(pl.col("name").is_in(list(ORIENTATION)))
    assert places.height == len(ORIENTATION), places["name"].to_list()
    for row in places.iter_rows(named=True):
        folium.Marker(
            [row["lat"], row["lon"]],
            z_index_offset=Z_NAME,
            interactive=False,
            icon=folium.DivIcon(
                class_name="ort",
                icon_size=(1, 1),
                icon_anchor=(0, 0),
                html=(
                    f'<div style="position:absolute;{SIDE[ORIENTATION[row["name"]]]};'
                    "font:10px sans-serif;color:#5f5f5f;white-space:nowrap;"
                    f'text-shadow:{HALO}">{row["name"]}</div>'
                ),
            ),
        ).add_to(stop_layer)

    for group in (no_value, section_layer, stop_layer):
        group.add_to(fmap)
    folium.LayerControl(collapsed=False).add_to(fmap)
    # Names of the amplifier stops only from NAME_ZOOM on, so that they do not cover the labels
    # V1-V10 / A1-A10 in the centre of Zurich (after the check by hand, schwagia); from there on
    # also the second set of label positions.
    fmap.get_root().header.add_child(
        folium.Element(
            "<style>.leaflet-marker-icon.name-halt{visibility:hidden}"
            ".namen-sichtbar .leaflet-marker-icon.name-halt{visibility:visible}"
            # labels V/A and leaders: only the set of positions for the current zoom
            ".leaflet-marker-icon.lage{visibility:hidden}"
            + "".join(
                f".zoom-{z} .leaflet-marker-icon.lage-{z}{{visibility:visible}}"
                for z in LABEL_ZOOMS
            )
            + "</style>"
        )
    )
    fmap.get_root().html.add_child(
        folium.Element(
            f"""<script>window.addEventListener("load", function () {{
              var m = {fmap.get_name()};
              var first = {LABEL_ZOOMS[0]}, last = {LABEL_ZOOMS[-1]};
              function names() {{
                var c = m.getContainer(), z = Math.min(Math.max(m.getZoom(), first), last);
                c.classList.toggle("namen-sichtbar", m.getZoom() >= {NAME_ZOOM});
                for (var i = first; i <= last; i++) c.classList.toggle("zoom-" + i, i === z);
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
    return (fmap,)


@app.cell
def _(
    COLOURS,
    END,
    NAME_ZOOM,
    START,
    escape,
    fmap,
    folium,
    number,
    period_days,
    pl,
    section_map,
    stop_map,
):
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
      {swatch(COLOURS["neutral"])}neutral: im Mittel weniger als 0.25 min pro Fahrt über bzw.
      unter dem Vergleichswert, oder nicht sicher von 0 verschieden<br>
      {swatch(COLOURS[None], dashed=True)}ohne Wert (zu wenige Fahrten oder Betriebstage)<br>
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

    # Box «Top 10» (schwagia): every label V/A with its section and zuwachs, collapsible.
    def top_rows(klasse: str) -> str:
        top = section_map.filter(pl.col("klasse") == klasse).sort("top").drop_nulls("top")
        return "".join(
            f'<tr><td style="padding:0 6px 0 0"><b style="color:{COLOURS[klasse]}">'
            f"{klasse[0]}{r['top']}</b></td><td>{escape(r['a_name'])} → {escape(r['b_name'])}</td>"
            f'<td style="text-align:right;padding-left:8px;white-space:nowrap">'
            f"{number(r['zuwachs']).replace('-', '−')}</td></tr>"
            for r in top.iter_rows(named=True)
        )

    # third block (review Hn1016): the amplifier stops of #61 with name and zuwachs
    stop_rows = "".join(
        f"<tr><td></td><td>{escape(r['name'])}</td>"
        f'<td style="text-align:right;padding-left:8px;white-space:nowrap">'
        f"{number(r['zuwachs'])}</td></tr>"
        for r in stop_map.filter(pl.col("top").is_not_null()).sort("top").iter_rows(named=True)
    )
    head = '<tr><th colspan="3" style="text-align:left;padding-top:6px">{}</th></tr>'
    top_box = f"""
    <details open style="position:fixed;top:128px;right:12px;z-index:9999;background:#fff;
                padding:8px 10px;border:1px solid #bbb;border-radius:6px;max-width:330px;
                font:11px/1.4 sans-serif;color:#222">
      <summary style="cursor:pointer;font-weight:bold;font-size:12px">Top 10</summary>
      <table style="border-collapse:collapse">
        {head.format("Verstärker (Zuwachs in min)")}{top_rows("Verstärker")}
        {head.format("Absorber (Zuwachs in min)")}{top_rows("Absorber")}
        {head.format("Verstärker-Halte (Zuwachs in min)")}{stop_rows}
      </table>
    </details>
    """
    fmap.get_root().html.add_child(folium.Element(top_box))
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
def _(DWELL_NOTE, out, pl, re, section_map, stop_map):
    # every section of the note from #55 is found and is an absorber (review Hn1016)
    noted = section_map.filter(
        pl.struct("a_name", "b_name").map_elements(
            lambda r: (r["a_name"], r["b_name"]) in DWELL_NOTE, return_dtype=pl.Boolean
        )
    )
    assert noted["klasse"].to_list() == ["Absorber"] * len(DWELL_NOTE), noted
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
