# SBB Verspätungsanalyse — Verstärker und Absorber

Wo entstehen und wo verschwinden Verspätungen im Schweizer Bahnnetz? Aus den SBB IstDaten
werden Abschnitte (zwei aufeinanderfolgende Halte einer Fahrt) rekonstruiert und pro Abschnitt
bzw. Halt die Streckenverspätung und die Haltverspätung aggregiert. Ergebnis: eine Rangliste und
eine interaktive Netzkarte der Verstärker und Absorber.

Projekt 24, DS-Projekt HS 2026, ZHAW IWI. Anforderungen: [docs/requirements.md](docs/requirements.md),
Projektlog: [docs/log.md](docs/log.md).

## Setup

Voraussetzung: [uv](https://docs.astral.sh/uv/) (Python 3.13 wird von uv verwaltet).
uv 0.13.6 ist Pflicht (`required-version` in `pyproject.toml`, dieselbe Version wie in CI); aktualisieren mit `uv self update 0.13.6`.

```bash
git clone https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse.git
cd DSP_SBB_Verspaetungsanalyse
uv sync --locked  # Umgebung genau nach uv.lock; bricht ab, wenn uv.lock nicht zu pyproject.toml passt
uv run pytest     # ohne Daten: die Datentests werden übersprungen
uv run build      # Rohdaten laden und Parquet erzeugen (siehe Datenbeschaffung)
```

Bei jedem Pull Request und jedem Push auf `main` laufen die Tests automatisch (GitHub Actions, Check `tests`); die Datentests werden dort übersprungen.

### Windows

- Zeilenenden: `.gitattributes` legt LF für alle Textdateien fest (`* text=auto eol=lf`, Issue #66); ein neuer
  Clone hat darum auch unter Windows LF. Die Prüfsumme im Dateinamen (`build.rules_hash`) liest zudem CRLF als LF:
  Ab jetzt ergibt auch ein Clone mit `core.autocrlf` dieselben Dateinamen wie Mac und Linux. Wer unter Windows vor
  Issue #66 gebaut hat, hat Dateien mit der alten Prüfsumme (z. B. `stop_ranking_…_157bd6b0`); `uv run build` baut
  `sections`, `ranking` und `stop_ranking` einmal neu und löscht die alten Dateien desselben Zeitraums.
- `uv run pytest` läuft seit Issue #51 ohne `PYTHONUTF8`.

## Datenbeschaffung

Rohdaten liegen in `data/raw/` und werden nicht verändert und nicht versioniert. Jeder Download
wird mit Quelle, Abrufdatum und SHA-256-Prüfsumme in `data/raw/manifest.csv` protokolliert
(`src/sbb_delays/download.py`).

Ein Befehl baut alles aus den Rohdaten:

```bash
uv run build            # baut, was fehlt
uv run build --force    # baut data/processed für den Zeitraum neu; data/raw bleibt unangetastet
```

- Der Zeitraum steht nur in `src/sbb_delays/period.py` (1.8.2025 bis 31.7.2026, Issue #33).
- `build` führt fünf Schritte der Reihe nach aus und druckt pro Schritt eine Zeile, `gebaut` oder `übersprungen`:
  1. `download` lädt die Monatsarchive IstDaten (v2) und die Haltestellen (Service Points) nach `data/raw/`.
  2. `load` wandelt die Monatsarchive in Parquet um (eine Datei pro Betriebstag, nur Züge).
  3. `sections` bildet die Abschnittsfahrten des Zeitraums für die ganze Schweiz
     (`data/processed/sections_<Start>_<Ende>_<Prüfsumme>.parquet`, z. B.
     `sections_2025-08_2026-07_a62f7773.parquet`; Regeln in `src/sbb_delays/sections.py`, Issue #24).
  4. `ranking` schreibt für jeden Abschnitt im Kanton Zürich und jedes der 13 Zeitfenster eine Zeile mit Wert
     (Mittel, 95-%-Intervall, Klasse Verstärker/Absorber/neutral, Zuwachs, Rang) oder Grund
     (`data/processed/ranking_<Start>_<Ende>_<Prüfsumme>.parquet`; Regeln und Mindestzahlen in
     `src/sbb_delays/ranking.py`, Issue #38).
  5. `stop_ranking` schreibt dasselbe für jeden Halt im Kanton Zürich, mit der Haltverspätung und einem Referenzwert
     je Soll-Haltezeit (`data/processed/stop_ranking_<Start>_<Ende>_<Prüfsumme>.parquet`; Regeln in
     `src/sbb_delays/stop_ranking.py`, Schwellen und Zeitfenster aus `ranking.py`, Issues #46 und #61).
- Ein Schritt wird übersprungen, wenn alle seine Zieldateien für den Zeitraum existieren (ZIP und Haltestellen bzw.
  eine Parquet-Datei pro Tagesdatei im ZIP bzw. die Datei des Zeitraums und der Regeln). Die Prüfsumme (8 Zeichen)
  geht über den Inhalt der Regel-Dateien: bei `sections` über `sections.py` und `quality.py`, bei `ranking`
  zusätzlich über `ranking.py`, bei `stop_ranking` über `quality.py`, `ranking.py` und `stop_ranking.py`. Ändert sich
  eine dieser Dateien, baut der Schritt neu und löscht ältere Dateien desselben Zeitraums. `sections` und
  `stop_ranking` laufen auch, wenn `load` etwas gebaut hat; `ranking` läuft auch, wenn `sections` etwas gebaut hat.
  Fehlt im Archiv ein Kalendertag des Zeitraums, erscheint eine Warnung. Fortschrittsbalken und Warnungen erscheinen
  auf stderr.
- Ein zweiter Lauf lädt nichts neu und meldet fünfmal `übersprungen`.
- Nachbau aus einem frischen Clone (Issue #79, macOS, 2026-12-10): `uv run build` brauchte 21.6 min (Download
  7.3 min, `load` 13.7 min, `sections`, `ranking` und `stop_ranking` zusammen 41 s), höchstens 13 GB Arbeitsspeicher
  (`/usr/bin/time -l`) auf einem Mac mit 24 GB, DuckDB nimmt, was frei ist; die Referenz-Ranglisten sind auf einem
  Rechner mit 8 GB in Schritten gebaut (Hn1016: `load` monatsweise, dann `build_sections`, `build_ranking`); ein
  ganzer `uv run build` mit 8 GB ist nicht geprüft. Danach belegt der Ordner rund 17.4 GB: `data/raw` 15 GB, `data/processed` 1.5 GB, `.venv`
  0.9 GB. `uv sync --locked` dauerte mit gefülltem uv-Cache unter 1 s; ohne Cache länger (nicht gemessen).

- Quelle IstDaten: Monatsarchiv `https://archive.opentransportdata.swiss/istdaten/<Jahr>/ist-daten-v2-<Jahr>-<Monat>.zip`
  (v2-Format, verfügbar ab 2025-07). Die 12 Archive des Zeitraums sind je 1.17 bis 1.44 GB gross; `data/raw/` hat
  zusammen rund 16 GB (gemessen 2026-11-12).
- Haltestellen: ein fester Schnappschuss, Datum und Prüfsumme in `src/sbb_delays/period.py` (zurzeit 2026-10-05).
  Quelle ist der Permalink `https://data.opentransportdata.swiss/dataset/service-point-v2/permalink`; der Anbieter
  aktualisiert die Datei täglich und bietet frühere Fassungen nicht mehr an. Darum lädt `build` einen Auszug des
  Schnappschusses (Schweizer Halte, nur die verwendeten Spalten) aus dem Release
  [`service-points-2026-10-05`](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/releases/tag/service-points-2026-10-05)
  dieses Repositorys nach `data/raw/service_points/service-points-ch_<Datum>.csv` und prüft die Prüfsumme. Fehlt
  der Auszug oder weicht die Prüfsumme ab, bricht `build` mit einer Meldung ab. Erzeugt wurde der Auszug mit
  `download.extract_service_points` (Log 2026-11-08, Issue #26). Der Auszug ist ein fester Stand für die
  Reproduzierbarkeit der Analyse, keine laufend aktualisierte Publikation (vgl. §5.2 der Nutzungsbedingungen, offene
  Frage #28).
- Manifest: Ein Download fügt nur dann eine Zeile hinzu, wenn Datei und Prüfsumme noch nicht im Manifest stehen.
  Ein frischer Klon lässt `data/raw/manifest.csv` darum unverändert.
- `load` entpackt jeweils nur einen Tag temporär, filtert auf `PRODUKT_ID = 'Zug'` und schreibt
  typisierte Parquet-Dateien nach `data/processed/istdaten_rail/` (Zeitraum: 365 Dateien, zusammen 0.85 GB).
- Die Spalte `ZEILE` (Zeilennummer in der Tages-CSV) hält die Haltreihenfolge einer Fahrt fest.
- Prüfsummen vergleichen: `shasum -a 256 data/raw/istdaten/*.zip` gegen die Spalte `sha256` im Manifest.

## Befehle je Ergebnis

Die Notebooks lesen die Dateien aus `uv run build`. Erwartungen und Befunde stehen im Projektlog unter dem
jeweiligen Issue.

| Ergebnis | Befehl |
|---|---|
| Alles aus den Rohdaten bauen | `uv run build` (`--force`: `data/processed` neu) |
| Streckenverspätung nach Soll-Fahrzeit, Annahme 7 (Issue #18) | `uv run marimo edit notebooks/04_soll_fahrzeit.py` |
| Rangliste der Abschnitte mit Referenzwert (Issue #23) | `uv run marimo edit notebooks/07_rangliste_referenzwert.py` |
| Prüfung der Rangliste aus dem Build (Issue #38) | `uv run marimo edit notebooks/10_rangliste_pruefung.py` |
| Kennzahlen der Rangliste (Issue #53) | `uv run marimo edit notebooks/15_kennzahlen.py` |
| Zuordnung der Abschnitte zu data.sbb.ch (Issue #42) | `uv run marimo edit notebooks/11_zuordnung_data_sbb.py` |
| Stabilität der Rangliste (Issue #48) | `uv run marimo edit notebooks/13_stabilitaet.py` |
| Muster über Tageszeit, Wochentag und Jahreszeit (Issue #59) | `uv run marimo edit notebooks/17_zeitfenster.py` |
| Genug Betriebstage je Abschnitt und Zeitfenster, Annahme 10 (Issue #39) | `uv run marimo edit notebooks/08_a10_betriebstage.py` |
| Zweiter Rechenweg der zentralen Zahlen (Issue #64) | `uv run marimo edit notebooks/20_zweite_rechnung.py` |
| Rangliste ohne Abschnitte unter 80 % `REAL` und Ausfälle (Issue #69) | `uv run marimo edit notebooks/21_real_und_ausfaelle.py` |
| Zuwachs vor Teilausfällen (Issue #71) | `uv run marimo edit notebooks/22_zuwachs_vor_ausfall.py` (getestet mit DuckDB `memory_limit = 6GB` und auf einem MacBook mit 8 GB (92 s, höchstens 2.7 GB; Review PR #76); Zwischendateien in `.tmp/duckdb`) |
| Massnahme je Top-10-Abschnitt (Issue #77) | `uv run marimo edit notebooks/23_massnahmen.py` |
| Halte: Referenzwert je Soll-Haltezeit (Issue #46) | `uv run marimo edit notebooks/12_referenzwert_halte.py` |
| Halte: Prüfung der Rangliste aus dem Build (Issue #61) | `uv run marimo edit notebooks/18_halte_rangliste_pruefung.py` |
| Halt und folgender Abschnitt (Issue #55) | `uv run marimo edit notebooks/14_halt_und_abschnitt.py` |
| Interaktive Netzkarte `docs/karte.html` (Issue #63) | `uv run python notebooks/19_karte.py` |
| Datenqualität (H1–H5) | `uv run marimo edit notebooks/02_data_quality.py` |
| Halte im Zeitraum, die im Schnappschuss fehlen (Issue #54) | `uv run marimo edit notebooks/16_schnappschuss_abdeckung.py` |
| Abschlussbericht `docs/bericht.pdf` aus One-Pager und `docs/bericht/` (Issue #81; Chrome, Pfad über `CHROME_PATH`) | `uv run bericht` |
| Tests | `uv run pytest` |
| Linting | `uv run ruff check . && uv run ruff format --check .` |

## Struktur

```
data/raw/         Rohdaten (unverändert, nicht in git) + manifest.csv
data/processed/   Abgeleitete Daten (Parquet/DuckDB, nicht in git)
docs/             Anforderungen, Projektlog, Netzkarte (karte.html)
notebooks/        marimo-Notebooks (Exploration, Ergebnisdarstellung)
src/sbb_delays/   Wiederverwendbare Logik
tests/            pytest (Unit- und Datentests)
```

## Datenquellen und Lizenzen

Abgerufen am 2026-12-01.

| Datensatz | Anbieter, Quelle | Nutzungsbedingungen |
|---|---|---|
| IstDaten (Soll-/Ist-Zeiten je Halt) | opentransportdata.swiss, [Ist-Daten v2](https://data.opentransportdata.swiss/dataset/ist-daten-v2) | [Nutzungsbedingungen Open Data](https://opentransportdata.swiss/de/terms-of-use/) (keine Standardlizenz wie CC; auf der Seite ohne Version und Datum) |
| Haltestellen (Koordinaten, Kanton) | opentransportdata.swiss, [Dienststellen](https://data.opentransportdata.swiss/dataset/service-point-v2); Auszug im Release dieses Repositorys | wie IstDaten |
| Linie mit Betriebspunkten, Zugzahlen pro Streckenabschnitt (nur Notebooks 11 und 15, nicht im Build) | [data.sbb.ch](https://data.sbb.ch) (`linie-mit-betriebspunkten`, `zugzahlen`) | [Nutzungsbedingungen für die Überlassung von als Open Data definierten Daten der SBB AG](https://data.sbb.ch/page/licence/) (keine Standardlizenz) |

Aus den Nutzungsbedingungen Open Data von opentransportdata.swiss
(<https://opentransportdata.swiss/de/terms-of-use/>):

- §1: Die bezogenen Daten «dürfen aufbereitet, analysiert und publiziert werden, inkl. Einbezug weiterer Daten».
  Der Auszug der Haltestellen im Release ist eine solche Aufbereitung (Log 2026-11-08, Issue #26).
- §5.1: In Publikationen und Analysen ist «die URL opentransportdata.swiss als Bezugsort der Rohdaten anzugeben».
- §5.3: «Die Publikation der aufbereiteten Daten und der Analysen hat unter dem Namen der Datennutzerin/des
  Datennutzers zu erfolgen.»
- §5.2 verlangt, Daten «regelmässig» zu aktualisieren. Für die Auswertung eines festen vergangenen Zeitraums halten
  wir einen festen Schnappschuss für vertretbar; mit dem Anbieter geklärt ist das nicht (Log 2026-11-08, Frage #28).

Aus den Nutzungsbedingungen für die Überlassung von als Open Data definierten Daten der SBB AG
(<https://data.sbb.ch/page/licence/>):

- Ziff. 1: Die Daten dürfen aufbereitet, analysiert und publiziert werden.
- Ziff. 4.1: «In Publikationen und Analysen ist die URL data.sbb.ch als Bezugsort der Rohdaten anzugeben.»
- Ziff. 4.3: Publikation unter dem Namen der Datennutzerin bzw. des Datennutzers.

Stand der Daten von data.sbb.ch: Der Anbieter bietet nur den aktuellen Stand an. Darum liegt der Stand vom
2026-11-14 (Befund #42) als ganze, unveränderte Dateien im Release
[`data-sbb-2026-11-14`](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/releases/tag/data-sbb-2026-11-14)
dieses Repositorys (Issue #79, Bezugsort data.sbb.ch in den Release-Notizen). `download.fetch_sbb_dataset` nimmt nur
diesen Stand: Es lädt `<Datensatz>_2026-11-14.csv` aus dem Release nach `data/raw/data_sbb/`, wenn die Datei fehlt, und
prüft die SHA-256 aus `src/sbb_delays/period.py` (`linie-mit-betriebspunkten` `497f0e22…`, `zugzahlen` `5da2d8bf…`,
gleich wie in `data/raw/manifest.csv`). Weicht die Prüfsumme ab oder fehlt das Release, bricht es mit einer Meldung
ab; andere Stände in `data/raw/data_sbb/` werden nicht verwendet. Die Notebooks 11 und 15 zeigen zusätzlich einen
Hinweis «Anderer Stand als im Befund #42», falls doch ein anderer Stand ankommt.

Die Auslegung stammt vom Team und ist nicht rechtlich geprüft.
