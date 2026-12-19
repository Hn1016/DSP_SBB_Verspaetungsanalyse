# Projektlog

Einträge mit Datum, neueste unten. Typen: Entscheidung, Annahme, Hypothese, KI-Einsatz.

---

## 2026-09-27 — Entscheidung: Umgebung und Werkzeuge

- **Python-Umgebung: uv, Python 3.13 fixiert** (`.python-version`, `requires-python >=3.13,<3.14`).
  Alternativen: conda, pip + venv. Begründung: von den Richtlinien vorgegeben, Lockfile (`uv.lock`)
  garantiert identische Umgebungen bei beiden Teammitgliedern.
- **Datenverarbeitung: DuckDB (+ Polars).** Alternative: pandas. Begründung: ein Jahr IstDaten
  einer Region liegt im GB-Bereich; DuckDB liest CSV/Parquet direkt, out-of-core, per SQL auf dem Laptop.
- **Notebooks: marimo.** Alternative: Jupyter. Begründung: reine `.py`-Dateien, diffbar im PR, von den
  Richtlinien empfohlen.
- **Karte: folium** (vorläufig). Alternative: pydeck, kepler.gl. Wird beim ersten Kartenprototyp überprüft.
- **Qualität: pytest + ruff.**
- Noch nicht eingesetzt: DVC, dbt, GCP. Entscheidung, sobald Datenumfang und Pipeline-Struktur klar sind.

## 2026-09-27 — Entscheidung: Sprache

Code und Code-Kommentare Englisch, Dokumentation (README, Log, Bericht) Deutsch.

## 2026-09-27 — KI-Einsatz: Repository-Setup

- **Aufgabe:** Grundgerüst (uv-Projekt, Paketstruktur, `.gitignore`, README, AGENTS.md/CLAUDE.md,
  Download-Hilfsfunktion mit Manifest) von Claude Code erstellen lassen.
- **Reflektion:** Boilerplate mit geringem fachlichem Risiko, gut delegierbar.
- **Prüfung:** `uv sync`, `uv run pytest` und `ruff` laufen durch; Dateien manuell gelesen.
- **Übernommen/verworfen:** _(vom Team auszufüllen)_

## 2026-10-05 — Entscheidung: Datenbeschaffung über das Monatsarchiv

- **Entscheidung:** IstDaten werden als Monats-ZIP vom Archiv (`archive.opentransportdata.swiss`, v2-Format)
  geladen, nicht als Tagesdateien von `data.opentransportdata.swiss`.
- **Alternativen:** Tagesdateien (URL enthält eine zufällige Ressourcen-ID, nicht aus dem Datum ableitbar);
  CKAN-API (antwortet ohne Token mit 401/403).
- **Begründung:** Archiv-URL ist aus Jahr und Monat ableitbar, damit ist der Download ohne manuelle Schritte
  reproduzierbar. v2 deckt 2025-07 bis 2026-09 ab und enthält den Fahrplanwechsel Dezember 2025.
- **Beleg:** `uv run python -m sbb_delays.download --from 2026-09 --to 2026-09`, Eintrag in `data/raw/manifest.csv`.
- **Bereinigt:** Die am 4.10.2026 manuell geladenen Dateien (Tagesdateien 1.–3.10.2026, Haltestellenliste)
  wurden gelöscht und aus dem Manifest entfernt, da sie nicht per Skript abrufbar sind und nicht mehr verwendet werden.

## 2026-10-05 — Entscheidung: Haltestellen über Permalink, Schnappschuss mit Datum

- **Entscheidung:** Die Haltestellenliste (Service Points) wird über den Permalink des Datensatzes
  `service-point-v2` geladen und als `service-points_<Abrufdatum>.csv` gespeichert.
- **Alternative:** Direkte Ressourcen-URL. Verworfen: die am 4.10.2026 verwendete URL lieferte am 5.10.2026
  bereits 404, weil die Ressourcen-ID bei jeder Aktualisierung wechselt.
- **Einschränkung:** Der Inhalt ändert sich täglich (4.10. und 5.10. haben unterschiedliche Prüfsummen). Wer an
  einem anderen Tag lädt, erhält einen anderen Schnappschuss; das Manifest dokumentiert, welcher verwendet wurde.
- **Annahme:** Die täglichen Änderungen betreffen die Koordinaten der Bahnhalte im Analysezeitraum nicht
  wesentlich. Prüfung: beim Verknüpfen mit den IstDaten den Anteil der Halte ohne Koordinaten ausweisen.

## 2026-10-05 — Entscheidung: Parquet pro Betriebstag, nur Züge

- **Entscheidung:** Jede Tages-CSV wird einzeln entpackt, auf `PRODUKT_ID = 'Zug'` gefiltert, typisiert und als
  Parquet gespeichert (`src/sbb_delays/load.py`).
- **Alternativen:** Ganzen Monat entpacken (19 GB, passt nicht auf den Laptop); alle Verkehrsmittel behalten.
- **Begründung:** Züge sind ca. 7 % der Zeilen (1.9.2026: 182'143 von ca. 2.6 Mio.). September 2026 belegt als
  Parquet 61 MB.
- **Rechenprobe:** Zeilenzahl je Tag im Parquet = Zeilenzahl der gefilterten CSV (im Code erzwungen).
  September 2026: 5'327'156 Zeilen, 30 Betriebstage, Wochenenden mit weniger Zeilen.

## 2026-10-05 — Annahme: `PRODUKT_ID = 'Zug'` erfasst den relevanten Bahnverkehr

- Ausgeschlossen sind damit u. a. `Zahnradbahn` (1.9.2026: 1'796 Zeilen) und `Metro`.
- **Prüfung:** Bei der Eingrenzung des Raums (Phase 2) kontrollieren, ob im gewählten Raum relevante Linien fehlen.

## 2026-10-05 — Beobachtungen aus der Stichprobe (noch ungeprüft)

- Neben `REAL`, `PROGNOSE` gibt es den Status `UNBEKANNT` und leere Werte (erster/letzter Halt). `GESCHAETZT`
  kam am 1.9.2026 bei Zügen nicht vor.
- Am 1.9.2026 haben ca. 70 % der Zug-Zeilen `REAL` für Ankunft und Abfahrt (128'434 von 182'143).
- 34 Gruppen identischer Zeilen bezüglich (Betriebstag, Fahrt, Halt, Soll-Ankunft, Soll-Abfahrt) im September:
  vor der Abschnittsbildung klären.

## 2026-10-05 — KI-Einsatz: Download- und Ladeskript

- **Aufgabe:** Claude Code hat `download.py` um einen Monatsbereich erweitert, `load.py` (CSV → Parquet) und Tests
  geschrieben und den September 2026 geladen.
- **Reflektion:** Infrastruktur-Code, gut testbar; fachliche Entscheidung (nur Züge) ist oben als Annahme notiert.
- **Prüfung:** 8 pytest-Tests, Rechenprobe Zeilenzahl, Plausibilität Zeilen pro Wochentag.
- **Übernommen/verworfen:** _(vom Team auszufüllen)_

## 2026-10-06 — Hypothesen zur Datenqualität (vor der Analyse notiert)

Datenbasis: September 2026, nur Züge (`data/processed/istdaten_rail/`). Reihenfolge nach Tragweite: Scheitert H1
oder H2, ändert sich das Projekt am stärksten. Befunde und Entscheidungen folgen in einem eigenen Eintrag.

- **H1 — Abdeckung mit gemessenen Zeiten.** Von allen Ankünften und Abfahrten mit Soll-Zeit (nicht ausgefallen)
  haben mindestens 85 % den Status `REAL`. *Erwartung:* SBB über 90 %, einzelne Betreiber (v. a. ausländische und
  kleine Privatbahnen) deutlich darunter. *Vorwissen:* Am 1.9.2026 hatten ca. 70 % der Zeilen `REAL` für Ankunft
  und Abfahrt, darin sind aber erste/letzte Halte ohne Ankunft bzw. Abfahrt enthalten.
- **H2 — Fahrten sind rekonstruierbar.** (`BETRIEBSTAG`, `FAHRT_BEZEICHNER`) bezeichnet genau eine Fahrt (ein
  Betreiber, eine Linie), und die Halte lassen sich über die Soll-Zeit eindeutig ordnen. *Erwartung:* über 99 %
  der Fahrten ohne Mehrdeutigkeit; die 34 Duplikatgruppen sind Einzelfälle.
- **H3 — Ausfälle und Durchfahrten sind selten.** Weniger als 3 % der Zeilen sind `FAELLT_AUS_TF` oder
  `DURCHFAHRT_TF`. *Erwartung:* Ausfälle häufen sich an wenigen Tagen.
- **H4 — Halte haben Koordinaten.** Mindestens 99 % der Halte in der Schweiz (nach Zeilen gewichtet) finden über
  `BPUIC` einen Eintrag mit Koordinaten in der Haltestellenliste. *Erwartung:* fehlende Treffer vor allem im Ausland.
- **H5 — Verspätungswerte sind plausibel.** Für `REAL`-Zeilen liegt der Median der Ankunftsverspätung zwischen 0
  und 2 Minuten, weniger als 1 % der Werte liegen ausserhalb von ±60 Minuten, und Abfahrten mehr als 1 Minute vor
  Soll-Zeit sind selten (unter 1 %).

## 2026-10-06 — Befunde zu H1–H5 und Entscheidungen

Datenbasis: September 2026, nur Züge: 5'327'156 Zeilen, 463'995 Fahrten, 52 Betreiber. Nachvollziehbar mit
`notebooks/02_data_quality.py` (Logik in `src/sbb_delays/quality.py`).

**H1 — Abdeckung: gestützt für die Schweiz, widerlegt für das Ausland.**

- Über alle Halte haben 87.8 % der Ankünfte und Abfahrten den Status `REAL` (Erwartung: mindestens 85 %).
- Der Durchschnitt verdeckt eine Zweiteilung: Halte in der Schweiz 96.2 % `REAL`, Halte im Ausland 10.7 %.
- SBB 97.5 % an Schweizer Halten. Deutlich darunter (bei mehr als 50'000 Ereignissen): LEB 65 %, MBC 85 %, ZB 88 %;
  SBB GmbH und DB liefern fast nur `PROGNOSE`.
- Stabil über die Tage: Tageswerte Schweiz zwischen 95.5 % und 96.7 %.
- `GESCHAETZT` kommt bei Zügen nicht vor. `UNBEKANNT` ist kein Messwert; alle ausgefallenen Zeilen tragen diesen Status.
- **Entscheidung:** Analyse auf Halte in der Schweiz beschränken (BPUIC 85…), nur `REAL` verwenden. Betreiber mit
  tiefer Abdeckung werden bei der Eingrenzung des Raums (Phase 2) ausgeschlossen oder separat ausgewiesen.

**H2 — Fahrten rekonstruierbar: gestützt, aber nicht über die Soll-Zeit.**

- (`BETRIEBSTAG`, `FAHRT_BEZEICHNER`) ist eindeutig: keine Fahrt mit mehreren Betreibern oder Linien.
- Die Erwartung «über die Soll-Zeit eindeutig ordnen» ist widerlegt: Soll-Zeiten haben Minutenauflösung, bei
  32'338 Abschnitten (0.66 %) liegt die Soll-Ankunft in derselben Minute wie die Soll-Abfahrt davor.
- Die Zeilenreihenfolge der CSV ist die Fahrreihenfolge. Geprüft am 8.9.2026: alle 15'772 Fahrten stehen als
  zusammenhängender Block; bei Abschnitten in derselben Minute stimmen die Ist-Zeiten in 1'120 von 1'120 Fällen
  mit der Zeilenreihenfolge überein.
- **Entscheidung:** `load.py` speichert die Zeilennummer als Spalte `ZEILE`; Abschnitte werden nach `ZEILE` gebildet.
- Restfehler: 145 Abschnitte in der Schweiz (0.003 %) laufen in der Soll-Zeit rückwärts, fast alle SBB und gehäuft
  am 25.–27.9. (vermutlich Umleitungen). 34 exakt doppelte Zeilen in 4 Fahrten, 73 Fahrten mit nur einem Halt,
  1'436 Fahrten bedienen einen Halt mehrfach.
- **Entscheidung:** Doppelte Zeilen entfernen; Abschnitte mit rückwärts laufender Soll-Zeit verwerfen.

**H3 — Ausfälle und Durchfahrten selten: gestützt auf Zeilenebene, auf Fahrtebene relevant.**

- 2.15 % der Zeilen sind ausgefallen, 0.04 % Durchfahrten (zusammen 2.19 %, Erwartung unter 3 %).
- Auf Fahrtebene sind 4.98 % betroffen: 4'689 Fahrten ganz, 18'408 teilweise ausgefallen. Ein Teilausfall
  unterbricht die Kette der Abschnitte.
- Häufung an Wochenenden, Maximum 26./27.9. mit 5.5 % und 5.7 % (gleichzeitig am meisten Zusatzfahrten).
- Abweichung von der Aufgabenstellung: 83 % der Durchfahrten haben eine `REAL`-Zeit.
- **Entscheidung:** Abschnitte nur zwischen zwei nicht ausgefallenen Halten bilden. **Annahme:** Durchfahrten
  werden vorerst wie Halte ohne Fahrgastwechsel behandelt und nicht als Halt ausgewertet; Prüfung bei der
  Abschnittsbildung.

**H4 — Koordinaten: gestützt für die Schweiz.**

- Alle 1'677 Schweizer Halte haben Koordinaten in der Haltestellenliste (100 % der Zeilen).
- Keiner der 612 ausländischen Halte ist enthalten. Wegen H1 werden sie ohnehin nicht ausgewertet.

**H5 — Verspätungswerte plausibel: gestützt.**

- Median Ankunft 0.53 min, Abfahrt 1.00 min; 0.018 % der Werte ausserhalb ±60 min; Abfahrten mehr als 1 min vor
  Soll-Zeit 0.15 %. Ankünfte mehr als 1 min zu früh: 4.1 %.
- 448 Ankünfte und 456 Abfahrten weichen um mehr als 12 Stunden ab (Datumsfehler in der Quelle, z. B. Soll-Zeit
  um einen Tag verschoben).
- **Entscheidung:** Werte über ±12 Stunden als Datenfehler verwerfen.

**Nebenbefund mit Folgen für die Methode — Haltverspätung ist durch die Minutenauflösung verzerrt.**

- Bei 73 % der Halte liegen Soll-Ankunft und Soll-Abfahrt in derselben Minute. Dort ist die Haltverspätung
  gleich der tatsächlichen Haltezeit (Mittel 0.67 min) und zwangsläufig positiv. Bei Soll-Haltezeit ab 1 min liegt
  das Mittel bei 0.27 bis 0.44 min.
- Folge: Fast jeder Halt erscheint als «Verstärker», und der Abschnitt danach entsprechend als «Absorber». Die
  rohe Kennzahl aus der Aufgabenstellung misst teilweise die Fahrplanrundung, nicht den Betrieb.
- **Nächste Hypothese (noch zu prüfen):** Nach Abzug eines Referenzwerts je Soll-Haltezeit (bzw. bei gemeinsamer
  Betrachtung von Halt und folgendem Abschnitt) bleibt eine Rangliste, die sich von der rohen deutlich unterscheidet.

## 2026-10-06 — KI-Einsatz: Datenqualitätsprüfung

- **Aufgabe:** Claude Code hat die Hypothesen H1–H5 formuliert, die Abfragen geschrieben, `quality.py`, das
  Notebook und die Tests erstellt und `load.py` um `ZEILE` erweitert.
- **Reflektion:** Die Hypothesen wurden in einem eigenen Commit vor den Abfragen festgehalten («Log data quality hypotheses before analysis»). Schwellenwerte (85 %, 3 %,
  99 %) sind Setzungen des Agenten und fachlich zu hinterfragen.
- **Prüfung:** 22 pytest-Tests (davon 7 auf den echten Daten); zwei Fehler in den Abfragen des Agenten wurden beim
  Gegenprüfen gefunden und korrigiert (Duplikatzähler; Sortierung über Soll-Zeit).
- **Übernommen/verworfen:** _(vom Team auszufüllen)_

## 2026-10-17 — KI-Einsatz: One-Pager

- **Aufgabe:** Claude Code hat `docs/one-pager.md` (Abschnitte Warum, Was, Wie, Nicht-Ziele, Fertig, nach dem
  Tutorial `vp-82/ds-projekt-2026-tutorial`, Kapitel 1) erstellt.
- **Reflektion:** Quellen sind nur die Aufgabenstellung und Entscheidungen in diesem Log; nicht Entschiedenes ist als
  «offen» markiert und nicht vom Agenten ergänzt. Die offenen Entscheidungsregeln (u. a. Richtung, «systematisch»,
  Hauptkennzahl, Zeitfenster, Stabilitätsschwelle) werden vor der ersten Rangliste festgelegt.
- **Prüfung:** Jede Aussage gegen `docs/requirements.md` bzw. den zitierten Log-Eintrag gelesen.
- **Übernommen/verworfen:** _(vom Team auszufüllen)_

## 2026-10-25 — Hypothese H6: Fehlende `REAL`-Zeiten sind nicht systematisch (vor der Analyse notiert)

Anlass: Review-Frage zu PR #2, «Warum wird die PROGNOSE-Verspätung verworfen, wenn Annahme 2 sie braucht?».
Annahme 2 (`docs/assumptions.md`): Ob eine Zeit `REAL` ist, hängt nicht von der Verspätung oder vom Abschnitt ab.
`quality.delays()` setzt die Verspätung für alle Nicht-`REAL`-Zeilen auf leer; damit lässt sich die Annahme nicht prüfen.

- **H6a — Verteilung:** Die `PROGNOSE`-Verspätung an Schweizer Halten hat einen ähnlichen Median wie die
  `REAL`-Verspätung (Differenz unter 0.5 min). *Einschränkung:* `PROGNOSE` ist die letzte Prognose, keine Messung;
  sie dient nur als Näherung für die unbekannte Ist-Zeit.
- **H6b — Abhängigkeit von der Verspätung:** Der Anteil `REAL` an einem Halt hängt nicht von der gemessenen
  Abfahrtsverspätung am vorherigen Halt derselben Fahrt ab (Anteil `REAL` in allen Verspätungsklassen innerhalb
  von ±2 Prozentpunkten).
- **H6c — Abhängigkeit vom Ort:** Fehlende `REAL`-Zeiten verteilen sich auf viele Halte. *Erwartung:* Die zehn Halte
  mit den meisten Nicht-`REAL`-Ereignissen tragen weniger als 20 % davon.
- *Folge bei Widerlegung:* Annahme 2 gilt nicht; betroffene Abschnitte bzw. Halte werden ausgewiesen oder
  ausgeschlossen, und die Rangliste wird mit und ohne sie verglichen.

## 2026-10-25 — Befund H6 und Antwort auf die Review-Frage zu `PROGNOSE`

**Frage (Review PR #2):** Warum wird die `PROGNOSE`-Verspätung verworfen, wenn Annahme 2 sie braucht?

**Antwort:** Zu Recht kritisiert. `delays()` hat `PROGNOSE` verworfen, weil es keine Messung ist und nicht in die
Rangliste gehört. Damit fehlte aber die einzige Vergleichsgrösse, um Annahme 2 zu prüfen. Geändert: `delays()`
liefert die `PROGNOSE`-Verspätung jetzt getrennt (`an_delay_prognose`, `ab_delay_prognose`); für die Rangliste
zählen weiterhin nur `an_delay`/`ab_delay` aus `REAL`. Neue Prüfungen in `quality.py` und im Notebook (Abschnitt H6).

Befunde, September 2026, Halte in der Schweiz, ohne Ausfälle:

- **H6a — gestützt.** Median `PROGNOSE` gegenüber `REAL`: Ankunft 0.50 zu 0.53 min, Abfahrt 0.98 zu 1.00 min
  (Differenz unter 0.5 min). Der Mittelwert der Ankunft liegt bei `PROGNOSE` höher (1.17 zu 0.84 min). Für ca. 8'000
  `PROGNOSE`-Zeilen je Ereignisart fehlt auch die Prognosezeit.
- **H6b — gestützt.** Der Anteil `REAL` hängt kaum von der Verspätung am vorherigen Halt ab: 98.0 % bis 99.6 % über
  alle Klassen (Schwelle ±2 Prozentpunkte eingehalten). Leicht tiefer bei 15 min und mehr (98.0 %) und bei zu
  frühen Zügen (98.6 %).
- **H6c — formal gestützt, inhaltlich widerlegt.** Die zehn Halte mit den meisten Nicht-`REAL`-Ereignissen tragen
  17.4 % davon (Schwelle 20 %). Die Schwelle war aber das falsche Mass: Das Fehlen ist an bestimmte Halte gebunden.
  52 Schweizer Halte haben nie eine `REAL`-Zeit (36.9 % aller Nicht-`REAL`-Ereignisse), 108 Halte haben 20 bis 99 %
  Nicht-`REAL` (44.1 %). Betroffen sind v. a. Strecken mit deutschen Betreibern auf Schweizer Gebiet (Klettgau
  Neuhausen–Trasadingen, Basel Bad Bf, Riehen, Herblingen–Thayngen) sowie die BLM (Grütschalp–Mürren).
- **Folgerung für Annahme 2:** Der Teil «hängt nicht von der Verspätung ab» ist gestützt. Der Teil «hängt nicht vom
  Abschnitt ab» ist widerlegt.

**Entscheidungen:**

- Die 52 nie gemessenen Halte fehlen in Rangliste und Karte; sie werden im Bericht als Abdeckungslücke genannt,
  nicht als «unauffällig».
- Die Abdeckung je Halt bzw. Abschnitt wird bei der Abschnittsbildung als Spalte geführt. Die Rangliste wird mit
  und ohne Abschnitte unter 80 % `REAL` berechnet und verglichen (Stabilitätsprüfung).
- `PROGNOSE`-Werte fliessen nicht in die Rangliste ein.

## 2026-10-25 — KI-Einsatz: Antwort auf die Review-Frage

- **Aufgabe:** Claude Code hat H6 formuliert (Commit vor der Analyse), die Abfragen im laufenden Notebook ausgeführt
  (marimo pair), `quality.py` erweitert und diesen Eintrag geschrieben.
- **Prüfung:** 25 pytest-Tests, davon einer mit einer künstlichen `PROGNOSE`-Zeile; Notebook läuft.
- **Offen für das Team:** Ob die Schwelle von 80 % `REAL` für die Rangliste fachlich passt.

## 2026-10-28 — Entscheidung: Annahmen A1–A10 lösen die Hypothesen H1–H6 als Gliederung ab

- **Entscheidung:** Ab jetzt gliedern die Annahmen A1–A10 (`docs/assumptions.md`, Branch `docs/one-pager`,
  2026-10-17) die Prüfungen. H1–H6 werden nicht weitergeführt; ihre Einträge bleiben als Nachweis im Log stehen.
- **Begründung:** H1–H5 wurden vor dem Tutorial aus der Datensicht formuliert. Die Annahmen A1–A10 sind aus dem
  One-Pager abgeleitet und nach Wichtigkeit sortiert; so wird zuerst geprüft, was das Projekt gefährdet.
- **Was weiter gilt:** Die Entscheidungen aus H1–H6 bleiben in Kraft: nur Züge, nur Halte in der Schweiz, nur `REAL`
  als Messung, Reihenfolge nach `ZEILE`, doppelte Zeilen, rückwärts laufende Soll-Zeiten und Werte über ±12 Stunden
  verwerfen, `PROGNOSE` getrennt führen. Der One-Pager stützt sich darauf («Eingrenzung», Log 2026-10-06).
- **Zuordnung:**

| Hypothese | Annahme | Was der Befund für die Annahme bedeutet |
|---|---|---|
| H1 Abdeckung | A2, A3 | Abdeckung im September 96.2 % an Schweizer Halten; für A3 nur ein Monat |
| H2 Fahrten rekonstruierbar | A4, A5 | `ZEILE` ordnet die Halte (September); rückwärts laufende Abschnitte am 25.–27.9. deuten auf Umleitungen (A5) |
| H3 Ausfälle | A9 | Ausfälle häufen sich an Wochenenden; ob sie die Rangliste verschieben, prüft erst A9 |
| H4 Koordinaten | – | reine Datenprüfung ohne eigene Annahme; bleibt bestehen |
| H5 Verspätungswerte | A1 | Werte plausibel; Datumsfehler verworfen |
| Nebenbefund Haltverspätung | A7, A8 | Minutenauflösung verzerrt die Haltverspätung; Grundlage für A8, Hinweis auf A7 |
| H6 Fehlende `REAL`-Zeiten | A2 | gestützt für «unabhängig von der Verspätung», widerlegt für «unabhängig vom Ort» |

- **Offen:** Die Spalte «Evidenz» in `docs/assumptions.md` gibt den Stand vom 2026-10-17 wieder, vor diesen Befunden.
  Sie wird nachgeführt, sobald `docs/assumptions.md` auf `main` liegt.

## 2026-10-28 — Entscheidung: Bereinigungsregeln zentral in `delays()` (Review PR #2, Frage 1)

- **Frage (schwagia, `quality.py`):** Warum werden die Bereinigungen vom 6.10. in `delays()` nicht gemacht, und wo
  sollen sie zentral sein, damit die Rangliste sie sicher bekommt?
- **Befund:** Die Regeln waren verteilt. `delays()` filterte nur auf Schweiz und Ausfälle; die doppelten Zeilen
  blieben drin; Datumsfehler (über ±12 h: 448 Ankünfte, 456 Abfahrten) waren in `delay_summary()` nur aus dem
  Mittelwert ausgeschlossen, nicht aus Quantilen und Anteilen.
- **Entscheidung:** Alle Regeln, die je Halt gelten, stehen jetzt in `delays()`: nur Schweiz, ohne Ausfälle, ohne
  doppelte Zeilen, Datumsfehler ohne Verspätung (markiert in `an_date_error`/`ab_date_error`). Alle Prüfungen bauen
  darauf auf und filtern nicht mehr selbst. Rückwärts laufende Soll-Zeiten sind nur je Abschnitt erkennbar; die
  Abschnittsbildung verwirft sie und baut ebenfalls auf `delays()` auf. Regel in `AGENTS.md`.
- **Rechenprobe, September 2026:** gemessene Ankünfte 4'131'201 → 4'130'730; Anteil ausserhalb ±60 min 0.018 % →
  0.007 % (vorher zählten die Datumsfehler mit); 5-%-Quantil der Ankunft −0.92 → −0.90 min; Median und Mittelwert
  unverändert. Die Befunde vom 6.10. und 25.10. bleiben in der Aussage gleich.

## 2026-10-28 — Korrektur H6b: Vorhalte ohne Messung mitzählen (Review PR #2, Frage 2)

- **Frage (schwagia, `quality.py`):** H6b zählte nur Ankünfte nach einem gemessenen Vorhalt. Fallen damit nicht genau
  die Strecken weg, auf denen `REAL` systematisch fehlt, und sind die 98–99.6 % zu optimistisch?
- **Befund (September 2026, Schweizer Halte, nach den zentralen Regeln in `delays()`):**

| Vorhalt | Anteil der Ankünfte | davon gemessen | Spanne über die Verspätungsklassen |
|---|---|---|---|
| gemessen | 96.55 % | 99.49 % | 97.9 % bis 99.6 % |
| nur Prognose | 2.54 % | 16.09 % | 5.9 % bis 29.9 % (Klasse nach Prognose-Verspätung) |
| ohne Zeit | 0.91 % | 1.27 % | – |
| alle | 100 % | 96.48 % | |

- **Korrektur:** Die 98–99.6 % gelten nur für Ankünfte nach einem gemessenen Vorhalt, nicht für alle Ankünfte.
  Fehlt die Messung am Vorhalt, fehlt sie meist auch am nächsten Halt: Das Fehlen zieht sich über Streckenstücke
  (passend zu H6c).
- **Was bleibt:** Die Aussage von H6b, dass das Fehlen nicht von der Verspätung abhängt, bleibt bestehen. Auch bei
  Vorhalten mit nur Prognose sinkt der gemessene Anteil mit der Verspätung nicht (12.1 % bei 1–3 min, 29.9 % bei
  6–15 min). Einschränkung: Die Prognose ist nur eine Näherung der unbekannten Verspätung.
- **Folge für A2:** unverändert «teilweise»; das Fehlen ist an Orte und Streckenstücke gebunden, nicht an die
  Verspätung. `real_share_by_previous_delay()` weist jetzt alle Vorhalt-Klassen aus.

## 2026-10-29 — One-Pager Schritt 2 nachgeführt (Review PR #3, Frage 2)

- **Frage (schwagia, `one-pager.md`):** Warum werden Abschnitte nur aus `REAL`-Halten gebildet, ohne die Entscheidung
  vom 25.10.? Sonst fallen die 52 nie gemessenen Halte still weg, obwohl unter «Fertig» jeder Abschnitt einen Wert
  oder einen Grund bekommen soll.
- **Antwort:** Der One-Pager stammt vom 17.10., die Entscheidung vom 25.10.; Schritt 2 war veraltet. Nachgeführt:
  Anteil `REAL` als Spalte je Abschnitt und Halt, nie gemessene Halte als Abdeckungslücke im Bericht, Vergleich der
  Rangliste mit und ohne Abschnitte unter 80 % `REAL`, Verweis auf die zentralen Regeln in `quality.delays()`. Neu
  offen: ob die Schwelle von 80 % passt. Der offene Punkt unter «Fertig» bleibt offen; entschieden ist nur der
  Grund «nie gemessen».
- Es wurde nur übernommen, was im Log bereits entschieden ist; offene Punkte sind nicht vom Agenten gefüllt.

## 2026-10-29 — Evidenz von A9 und A10 ohne Grundlage (Review PR #3, Frage 1)

- **Frage (schwagia, `assumptions.md`):** Worauf stützt sich «Evidenz hoch» bei A9? H3 zeigt nur, dass Ausfälle
  selten sind und sich am Wochenende häufen.
- **Antwort:** Auf nichts Belastbares. Die Spalte «Evidenz» ist die Einschätzung des Teams vom 17.10., gemacht ohne
  die Daten zu öffnen (Kopf von `assumptions.md`). H3 hat Ausfälle nur gezählt; ob sie die Rangliste verschieben,
  wurde nicht geprüft (Zuordnung vom 28.10.: «prüft erst A9»). Dasselbe gilt für A10: Fahrten je Abschnitt und
  Zeitfenster wurden nie gezählt. Beide müssten «tief» sein und rückten damit in der Tabelle nach oben.
- **Entscheidung:** Die Tabelle bleibt in diesem PR, wie sie ist (Vorgabe: One-Pager-PR mit den offenen Punkten so,
  wie sie sind). Das geplante Paket «Evidenz nachführen» umfasst nicht nur A2, sondern die ganze Spalte, mindestens
  A2, A9 und A10, und sortiert die Tabelle danach neu.
- **Hinweis für dieses Paket:** Auf `feat/assumption-checks` (noch nicht auf `main`) gibt es inzwischen Prüfungen für
  A1–A10. A9 hielt dort nur knapp (7 von 10 Top-Abschnitten gleich, Schwelle 7), und das Kriterium für A10 erwies
  sich als zu schwach. Auch danach wäre «hoch» bei beiden nicht begründet.

## 2026-10-29 — KI-Einsatz: Issue-Formular «Paket»

- **Mine:** Ein Issue-Formular «Paket» mit fünf Pflicht-Textfeldern (Was am Ende existiert, Welcher Frage es dient,
  Fertig wenn, Art und Umfang, Nicht enthalten); leere Issues sind ausgeschaltet. Neue Regel: Ein Paket beginnt als
  Issue, das eine Person mit dem Formular schreibt, bevor der Branch existiert, und sein Pull Request schliesst dieses
  Issue. Vorlage sind `package.yml`, `config.yml` und die letzte Workflow-Regel aus dem Tutorial-Repository.
  Nach dem Review von PR #4: Das Feld «Art und Umfang» heisst «Art und Grösse», wörtlich wie «Kind and size» in der
  Vorlage. Der PR-Text beginnt mit «Closes #N» und enthält einen Abschnitt «Was vom Issue abweicht» (Regel in
  `AGENTS.md`).
- **Delegated:** Claude Code hat Feldnamen und Beschreibungen ins Deutsche übersetzt (die Vorlage hat keine
  Platzhalter, es wurden keine ergänzt), die Regel in `AGENTS.md` unter «Workflow» eingetragen (`CLAUDE.md`
  importiert nur `AGENTS.md`), die Begründung in Klammern aus der Vorlage weggelassen (die übrigen Regeln haben keine)
  und diesen Eintrag geschrieben.
- **Hinweis:** GitHub zeigt Issue-Formulare erst, wenn sie auf dem Standard-Branch liegen. Die Regel gilt deshalb ab
  dem Merge; dieses Paket selbst hat noch kein Issue.

## 2026-10-31 — Entscheidung: Formular «Package» an Richtlinien v3 angeglichen (Issue #5)

- **Entscheidung:** Das Issue-Formular heisst «Package» wie in den Richtlinien v3, Abschnitt 8, der Titel beginnt mit
  «Package: ». Das letzte Feld heisst «Nicht Teil davon» statt «Nicht enthalten». Das Feld «Fertig wenn» behält seinen
  Namen; «mit Erwartungswert» aus v3 steht in der Beschreibung, die den Erwartungswert jetzt verlangt statt nur «wo es
  einen gibt».
- **Begründung:** v3 nennt Formular und Felder so: «Was am Ende existiert, Welcher Frage es dient, Fertig wenn mit
  Erwartungswert, Art und Grösse, Nicht Teil davon». Die Vorlage im Tutorial führt «with the expected value» ebenfalls
  in der Beschreibung, nicht im Feldnamen.
- **Offen:** Die Regel in `AGENTS.md` spricht noch vom «Paket form»; sie war nicht Teil von Issue #5.

## 2026-10-31 — KI-Einsatz: Issue #5

- **Mine:** das Issue (schwagia) und die zwei Entscheide dazu (Haonan): Formular umbenennen in «Package»;
  «Fertig wenn» bleibt der Feldname, der Erwartungswert gehört in die Beschreibung.
- **Delegated:** die vier Zeilen in `package.yml`, der Titel «Package: » (aus der Tutorial-Vorlage übernommen) und
  diese Einträge.
- **Prüfung:** Feldnamen gegen Abschnitt 8 der Richtlinien v3 gelesen; YAML lädt; Tests und `ruff` laufen durch. Ob
  New issue das Formular so zeigt, lässt sich erst nach dem Merge von Hand prüfen.

## 2026-11-01 — Entscheidung: Regeln in `AGENTS.md` an Richtlinien v3 angeglichen (Issue #7)

- **Entscheidung:** Die Workflow-Regel nennt das Formular «Package». Die Regel zu den Prüfungen steht jetzt
  wörtlich in `AGENTS.md` (pro zentraler Zahl die eine Prüfung, deren Scheitern den Satz ändern würde, Erwartung vor
  dem Lauf, nicht alle fünf), mit Quelle «guidelines v3, section 3», statt auf «requirements section 6» zu verweisen.
- **Begründung:** `docs/requirements.md` gibt noch die Richtlinien v2 wieder, dort ist Abschnitt 6 die alte Regel
  («mindestens eine Prüfung»), und das PDF von v3 liegt nicht im Repository. Ein reiner Verweis auf v3 zeigte für
  den Agenten ins Leere; die zitierte Regel gilt auch ohne das Dokument.
- **Offen:** `docs/requirements.md` auf v3 nachführen (eigenes Issue).

## 2026-11-01 — KI-Einsatz: Issue #7

- **Mine:** das Issue (schwagia) und der Entscheid, die Regel zu zitieren statt zu verweisen (Haonan).
- **Delegated:** die englische Fassung der Regel aus Abschnitt 3 der Richtlinien v3, die zwei Änderungen in
  `AGENTS.md` und diese Einträge.
- **Prüfung:** Wortlaut gegen Abschnitt 3 der Richtlinien v3 gelesen; «Paket form» und «section 6» kommen in
  `AGENTS.md` nicht mehr vor; Tests und `ruff` laufen durch.
- **Übernommen/verworfen:** Die Kernregel ist fast wörtlich übernommen. In der ersten Fassung fehlte das Vorgehen
  aus Abschnitt 3 («für jede Prüfung fragen: kann sie hier scheitern, und ändert sich mein Satz; die erste mit
  zweimal ja wird gemacht, die anderen bekommen im Bericht eine Zeile, warum nicht»). Das war kein Entscheid,
  sondern eine Kürzung des Agenten; nach dem Review (schwagia, PR #8) steht es jetzt in `AGENTS.md`.

## 2026-11-01 — Entscheidung: `docs/requirements.md` gibt die Richtlinien v3 wörtlich wieder (Issue #9)

- **Entscheidung:** Der Teil «Arbeitsrichtlinien» ist ganz ersetzt, durch den Text von v3 (Version 3, 25. Oktober 2026)
  mit Titel, Einleitung, zehn Abschnitten, «Tutorial: …»-Hinweisen und allen Tabellen. Die Aufgabenstellung und der
  Dateikopf (Zeile 1–50) bleiben unverändert. Das PDF liegt weiterhin nicht im Repository.
- **Alternativen:** nur die geänderten Stellen nachführen (verworfen: dann stehen v2 und v3 gemischt in einer Datei);
  eine eigene Zusammenfassung (verworfen: der Text soll wörtlich sein).
- **Darstellung, nicht Wortlaut:** «Teil A/B/C» sind Fettzeilen, weil es zwischen «##» und «###» keine freie Ebene
  gibt: als «## Teil A» stünden sie auf derselben Ebene wie «Aufgabenstellung» und «Arbeitsrichtlinien», als «### Teil
  A» gäbe es dreizehn statt zehn Abschnitte. Entscheid des Agenten, nach Review (Hn1016) begründet. «Tutorial: …» steht
  kursiv unter dem Titel. Die über den Seitenumbruch laufende Tabelle in Abschnitt 3 ist eine Tabelle, ihre wiederholte
  Kopfzeile entfällt. Fettdruck wie im PDF; Backticks um Dateien und Befehle wie bisher in dieser Datei, das PDF hat
  keine.
- **Abweichung vom Issue:** Der Teil hat 153 Zeilen statt der geschätzten 80–120, weil v3 länger ist als v2 und nicht
  gekürzt wird.
- **Beleg:** Wortvergleich PDF gegen Markdown, siehe KI-Einsatz unten.
- **Erledigt:** der offene Punkt aus dem Eintrag zu Issue #7.
- **Offen:** `docs/one-pager.md`, Schritt 7, verweist noch auf «Abschnitt 6 der Richtlinien». Das stimmte für v2; in v3
  sind die Prüfungen Abschnitt 3. Die Datei ist nicht Teil von Issue #9 und braucht ein eigenes Issue.

## 2026-11-01 — KI-Einsatz: Issue #9

- **Aufgabe:** den Richtlinienteil von `docs/requirements.md` auf v3 nachführen.
- **Mine:** das Issue (Hn1016) und die Vorgaben dazu (schwagia): Text wörtlich, nicht umformuliert oder gekürzt;
  Aufgabenstellung unverändert; PDF nicht ins Repository; zuerst Plan, dann Go. Der Entscheid, den One-Pager in diesem
  Paket nicht anzufassen (schwagia, auf Vorschlag des Agenten).
- **Delegated:** Claude Code hat den Text aus dem PDF extrahiert (`pypdf`, Schriften mit `pymupdf`, beide nur in einer
  temporären Umgebung, keine neue Abhängigkeit), als Markdown gesetzt, die Darstellungsentscheide oben getroffen, den
  veralteten Verweis im One-Pager gefunden und diese Einträge geschrieben.
- **Prüfung:** Erwartungen vor dem Lauf im Plan notiert. Wortfolge PDF gegen Markdown (1733 Wörter): einziger
  Unterschied wie erwartet die wiederholte Kopfzeile «Prüfung Frage Beispiel». Zeile 1–50 byte-identisch mit `main`.
  Zehn `###`-Abschnitte in der Reihenfolge von v3. «mindestens eine der folgenden» kommt nicht mehr vor; «Package»,
  «Mine», «Delegated» und «die eine, deren Scheitern den Satz ändern würde» kommen vor. Tests und `ruff` laufen durch.
  Nicht geprüft: die Darstellung auf GitHub; Fettdruck und Zellgrenzen sind nicht Teil des Wortvergleichs.
- **Übernommen/verworfen:** Der Text ist unverändert übernommen. Verworfen: die reine Textextraktion als Grundlage für
  die Struktur, weil sie keine Hervorhebungen zeigt; die Schriften wurden deshalb einzeln ausgelesen. Der erste
  Wortvergleich meldete acht weitere Unterschiede; das war ein Fehler im Prüfskript (Backticks trennten Wörter), nicht
  im Text, und ist dort korrigiert. Den Verweis im One-Pager mitzuändern stand als Option im Plan; sie wurde nicht
  gewählt, weil die Datei ausserhalb des Issues liegt und reviewt ist.

## 2026-11-01 — Entscheidung: One-Pager an die Prüfregel der Richtlinien v3 angeglichen (Issue #11)

- **Entscheidung:** Schritt 7 verweist auf Abschnitt 3 der Richtlinien statt auf Abschnitt 6. Unter «Fertig» steht die
  Regel aus v3: pro zentraler Zahl die eine Prüfung, deren Scheitern den Satz ändern würde, mit der Erwartung vor dem
  Lauf. Die Zeile «Stand» nennt die Änderung vom 2026-11-01.
- **Begründung:** Seit `docs/requirements.md` v3 wiedergibt (Issue #9), widersprach der One-Pager den Richtlinien und
  `AGENTS.md`. Er ist Seite 1 des Abschlussberichts (v3, Abschnitt 4).
- **Klärung (Review PR #12):** Die Stabilität der Rangliste ist eine KPI der Aufgabenstellung und kommt in den
  Bericht, unabhängig von der Prüfauswahl. Die v3-Regel gilt zusätzlich für jede zentrale Zahl. Ob die Stabilität für
  die Rangliste auch die eine Prüfung ist, wird mit Erwartung vor dem Lauf festgelegt (offen, siehe One-Pager «Ab
  welcher Rangkorrelation die Rangliste als stabil gilt»).

## 2026-11-01 — KI-Einsatz: Issue #11

- **Aufgabe:** den One-Pager an die Prüfregel der Richtlinien v3 angleichen (Schritt 7, «Fertig», «Stand»).
- **Mine:** das Issue (schwagia) mit beiden Stellen und dem Datum in «Stand».
- **Delegated:** die drei Änderungen im One-Pager, diese Einträge und der Vorschlag für die Antwort zur Stabilität
  (Review PR #12), den Haonan übernommen hat.
- **Prüfung:** Die beiden Greps aus dem Issue finden nichts; «deren Scheitern den Satz ändern würde» steht unter
  «Fertig», «Abschnitt 3» in Schritt 7. Tests und `ruff` laufen durch.
- **Übernommen/verworfen:** Die Regel ist sinngemäss aus v3, Abschnitt 3 übernommen, in der Kurzform von `AGENTS.md`.
  Das Vorgehen «für jede Prüfung fragen …» steht nicht im One-Pager, weil der One-Pager das Ziel nennt, nicht das
  Vorgehen; es steht in `AGENTS.md` und `docs/requirements.md`. Verworfen nach Review (schwagia, PR #12): die
  Aufzählung der fünf Prüfarten wegzulassen. Der Agent hatte sie gestrichen, weil sie in `docs/requirements.md` steht;
  der One-Pager ist aber Seite 1 des Berichts, dessen Leserin das Repository nicht öffnet. Die fünf stehen jetzt als
  Auswahl in der Regel.

## 2026-11-01 — Entscheidung: Tests laufen in CI (Issue #13)

- **Entscheidung:** `.github/workflows/tests.yml` führt bei jedem Pull Request und jedem Push auf `main`
  `uv sync --locked` und `uv run pytest` aus. Job und Check heissen `tests`. Python kommt über uv aus `.python-version`.
- **uv-Version fest auf 0.13.6:** Alternative: immer die neueste uv-Version. Begründung: Der Check wird Pflicht; ein
  neues uv-Release soll keinen roten Check auslösen, der Merges blockiert. Das Issue verlangt das nicht. Die Version
  muss von Hand nachgezogen werden, im Workflow und in `pyproject.toml`.
- **uv-Version auch lokal Pflicht (Review PR #15, Hn1016):** `required-version = "==0.13.6"` unter `[tool.uv]` in
  `pyproject.toml`, damit lokal und in CI dieselbe uv-Version gilt; mit einer anderen Version bricht uv ab. Das README
  nennt die Version beim Setup und den Befehl `uv self update 0.13.6`. `pyproject.toml` war im Issue nicht genannt.
- **Wenn `main` rot wird (Review PR #15, Hn1016):** Wird `main` nach einem Merge rot, kümmert sich, wer zuletzt gemergt
  hat. Ist die Ursache nicht innerhalb eines Tages klar, wird der Merge über den Revert-Button auf GitHub
  zurückgenommen; die Korrektur kommt danach als Paket mit Issue.
- **Action-Versionen:** `actions/checkout@v7` und `astral-sh/setup-uv@v10.3.3`. Bei `setup-uv` gibt es seit v8 nur noch
  unveränderliche Release-Tags; ein Tag `v10` existiert nicht (Beleg: `git ls-remote --tags`, 2026-11-01), und der
  noch vorhandene Tag `v7` steht auf einer alten Version. Deshalb die neueste Major-Version mit vollem Tag.
- **Ruleset von `main` (`main-protection`, aktiv, von Haonan gesetzt):** Pull Request mit 1 Approval; Check `tests`
  (GitHub Actions) Pflicht; Bypass-Liste leer; «Require branches to be up to date» aus; Force Pushes und Löschen von
  `main` blockiert. Beleg: Regeln aus der GitHub-API (2026-11-01); die Bypass-Liste zeigt die API ohne Admin-Rechte
  nicht, sie steht hier nach Angabe von schwagia.
- **«Require branches to be up to date» aus:** Empfehlung an Haonan (schwagia), so umgesetzt. Das spart bei zwei
  Personen Rebases, und der Lauf bei jedem Push auf `main` zeigt, wenn zwei einzeln grüne PRs zusammen rot sind.
- **Prüfung, Erwartung vor dem Lauf:** Normaler PR: Check `tests` grün, 20 passed, 7 skipped. Test-PR gegen `main` mit
  einem absichtlich roten Test: Check rot, 1 failed, 20 passed, 7 skipped, Merge gesperrt; Schliessen ohne Merge.
- **Ergebnis:** Normaler PR #15: Check `tests` grün
  ([Lauf](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/actions/runs/41322544195/job/124895637850?pr=15)).
  Test-PR #16: Check `tests` rot, 1 failed, 20 passed, 7 skipped (der rote Test `test_ci_red`, die sieben Datentests
  übersprungen), im PR als «Required» markiert
  ([Lauf](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/actions/runs/41324264052/job/124900784171?pr=16)).
  Haonan hat #16 approvt, der Merge blieb trotzdem gesperrt; die Sperre kommt also vom Check, nicht vom fehlenden
  Approval. #16 ist ohne Merge geschlossen, der Branch gelöscht. Die Zahlen des grünen Laufs sind nur lokal auf
  demselben Commit belegt (`9b4682c`: 20 passed, 7 skipped), nicht aus dem CI-Log.

## 2026-11-01 — KI-Einsatz: Issue #13

- **Aufgabe:** die Tests als GitHub Action bei jedem Pull Request und jedem Push auf `main` laufen lassen.
- **Mine:** das Issue (Hn1016); die Vorgaben dazu (schwagia): uv mit Python aus `.python-version`, `uv sync --locked`,
  Job-Name `tests`, Tests unverändert. Von schwagia bewusst übernommen: die feste uv-Version (Vorschlag des Agenten)
  und «Require branches to be up to date» aus. Ruleset (Hn1016). Test-PR #16 geöffnet, beurteilt und geschlossen
  (schwagia, Hn1016). Nach Review Hn1016 (schwagia): uv 0.13.6 auch lokal über `required-version` in `pyproject.toml`
  mit Zeile im README; die Regel, wer sich um ein rotes `main` kümmert und wann per Revert zurückgenommen wird.
- **Delegated:** Claude Code hat den Workflow, die Zeilen im README, diese Einträge, den Ablauf des Test-PR und die Datei
  mit dem roten Test vorgeschlagen und geschrieben, die Tags geprüft und `setup-uv@v10.3.3` gewählt.
- **Prüfung:** In einem frischen Klon ohne Daten läuft `uv sync --locked`; `uv run pytest` ergibt 20 passed, 7 skipped
  (die sieben aus `tests/test_data.py`). Tags mit `git ls-remote --tags` geprüft. Auf GitHub: PR #15 grün, Test-PR #16
  rot und nicht mergebar trotz Approval (Ergebnis oben). Die Zahlen des roten Laufs hat schwagia aus dem CI-Log
  abgelesen; Claude Code hat ohne Admin-Rechte keinen Zugriff auf die Logs. Nicht abgelesen: die Zahlen des grünen Laufs.
- **Übernommen/verworfen:** Verworfen: ein eigener Python-Schritt im Workflow, weil uv die Version selbst aus
  `.python-version` liest; `ruff` als Pflicht-Check, weil das Issue ihn ausschliesst; `setup-uv@v10`, weil der Tag nicht
  existiert, und `setup-uv@v7`, der zwar als kurzer Tag existiert, aber drei Major-Versionen zurückliegt. Der Agent hatte
  `@v10` im Plan ungeprüft angenommen; die Prüfung vor dem Commit verlangte schwagia.


## 2026-11-01 — Hypothese: Erste Rangliste, eine Woche im Kanton Zürich (Issue #14, vor der Analyse notiert)

Anlass: erster Durchstich bis zu einer Rangliste (Richtlinien v3, Abschnitt 1, «Start»). Daten: Mo 7.9. bis
So 13.9.2026, Parquet in `data/processed/istdaten_rail/`, Haltestellenliste vom 2026-10-05.

- **Erwartung (schwagia, im Issue):** Zuoberst bei den Abschnitten steht Zürich Hardbrücke → Zürich HB, zuoberst bei
  den Halten steht Zürich HB. Gehalten heisst: der erwartete Eintrag steht auf Rang 1; jede Tabelle wird für sich
  bewertet.
- **Regeln aus dem Issue:**
  - Abschnitt = zwei aufeinanderfolgende Halte einer Fahrt, je Richtung getrennt (A→B ≠ B→A), beide Halte im Kanton
    Zürich laut Haltestellenliste.
  - Streckenverspätung = Ankunftsverspätung an B minus Abfahrtsverspätung an A, nur wenn beide `REAL` sind;
    Bereinigung über `quality.delays()`.
  - Haltverspätung nur an Halten mit geplanter Haltezeit von mindestens 1 Minute.
  - In die Tabelle kommt nur, wer in der Woche mindestens 20 gemessene Fahrten hat. Rangfolge nach Mittelwert.
- **Regeln, vom Team ergänzt (Haonan, 2026-11-01):**
  - «Aufeinanderfolgend» gilt in der ganzen Fahrt, nach `ZEILE`, auch über Halte ausserhalb des Kantons und Halte ohne
    `REAL`. Erst danach bleiben die Paare, bei denen beide Halte in Zürich liegen und gemessen sind. Ein Abschnitt über
    einen ausgefallenen Halt wird verworfen, ebenso einer mit rückwärts laufender Soll-Zeit.
  - Haltverspätung je Halt über beide Richtungen zusammen.
  - Die Schwelle von 1 Minute für die Haltverspätung genügt für diesen ersten Blick. Sie ersetzt nicht den
    Referenzwert je Soll-Haltezeit, den `AGENTS.md` vor einer Rangliste der Halte verlangt; das ist eine bekannte
    Grenze dieser Tabelle.
- *Folge bei Widerlegung:* kein Kurswechsel, sondern Hinweis, wo die Daten anders aussehen als erwartet; die
  Entscheidung trifft das Team nach dem Befund.

## 2026-11-01 — Befund: Erste Rangliste, eine Woche im Kanton Zürich (Issue #14)

Berechnet in `notebooks/03_erste_rangliste.py` nach den Regeln aus dem Hypothesen-Eintrag oben. Basis: 148'772
gemessene Abschnittsfahrten auf 400 Abschnitten, davon 373 mit mindestens 20 Fahrten; 69 Halte mit Soll-Haltezeit ab
1 Minute und mindestens 20 Fahrten.

**Top 10 Abschnitte nach mittlerer Streckenverspätung (min)**

| Rang | Abschnitt | Fahrten | Mittel | Median |
|---|---|---|---|---|
| 1 | Gibswil → Fischenthal | 206 | 1.45 | 1.47 |
| 2 | Thalwil → Zürich Enge | 257 | 1.09 | 0.75 |
| 3 | Zürich Oerlikon → Zürich Affoltern | 25 | 0.99 | 0.77 |
| 4 | Dietikon → Dietikon Schöneggstrasse | 511 | 0.95 | 0.93 |
| 5 | Pfungen → Winterthur Wülflingen | 284 | 0.87 | 0.87 |
| 6 | Zürich Enge → Thalwil | 252 | 0.74 | 0.63 |
| 7 | Eglisau → Glattfelden | 272 | 0.72 | 0.70 |
| 8 | Bauma → Steg | 210 | 0.72 | 0.73 |
| 9 | Winterthur → Zürich Stadelhofen | 25 | 0.62 | 0.37 |
| 10 | Turbenthal → Rämismühle-Zell | 331 | 0.62 | 0.62 |

**Top 10 Halte nach mittlerer Haltverspätung (min), Soll-Haltezeit ab 1 Minute**

| Rang | Halt | Fahrten | Mittel | Median |
|---|---|---|---|---|
| 1 | Oberwinterthur | 133 | 1.34 | 1.42 |
| 2 | Stammheim | 247 | 0.73 | 0.75 |
| 3 | Feuerthalen | 278 | 0.62 | 0.59 |
| 4 | Zürich Flughafen | 1978 | 0.62 | 0.50 |
| 5 | Rikon | 281 | 0.62 | 0.55 |
| 6 | Kloten | 273 | 0.61 | 0.63 |
| 7 | Samstagern | 266 | 0.58 | 0.51 |
| 8 | Saland | 554 | 0.53 | 0.15 |
| 9 | Dietikon | 1515 | 0.49 | 0.37 |
| 10 | Bassersdorf | 273 | 0.48 | 0.57 |

- **Befund Abschnitte: nicht gehalten.** Zürich Hardbrücke → Zürich HB steht auf Rang 326 von 373 (2'501 Fahrten,
  Mittel −1.31 min): Auf diesem Abschnitt nimmt die Verspätung im Mittel ab, er wirkt eher als Absorber.
- **Befund Halte: nicht gehalten.** Zürich HB steht auf Rang 13 von 69 (8'600 Fahrten, Mittel +0.30 min).
- **Grenzen dieses Befunds:**
  - Eine Woche, ein Kanton, nur Mittelwerte, keine Prüfung der Stabilität (laut Issue nicht Teil davon).
  - Zwei Abschnitte in den Top 10 haben nur 25 Fahrten (Rang 3 und 9). Es sind Haltemuster einzelner Linien zur
    Hauptverkehrszeit (Review PR #17): Zürich Oerlikon → Zürich Affoltern fährt nur die S21 ohne Halt in Seebach
    (Mo–Fr, 5 Züge, 16:50–18:50), Winterthur → Zürich Stadelhofen nur die S23 ohne Halt in Stettbach (Mo–Fr, 5 Züge,
    06:19–08:19). Die übrigen Züge (S6; S11, S12, S7) halten dazwischen und zählen zu kürzeren Abschnitten. Ein
    Abschnitt ist also durch die bedienten Halte bestimmt, nicht durch die Strecke; die zwei Mittelwerte gelten nur
    für diese Linien zur Spitzenzeit.
  - Durchfahrten können Halt A oder B sein (Prüfung, die am 6.10. für die Abschnittsbildung vorgemerkt war, Review
    PR #17): 22 von 148'772 Abschnittsfahrten; ohne sie ändert sich kein Mittel um mehr als 0.006 min, und die Top 10
    bleiben gleich. Sie bleiben drin, wie am 6.10. angenommen. Die zwei Abschnitte mit 25 Fahrten erklären sie nicht.
  - Verdacht, noch nicht geprüft (Review PR #17): Die Streckenverspätung könnte von der Soll-Fahrzeit abhängen
    (Annahme A7); kurze Soll-Fahrzeiten könnten wegen der Minutenrundung im Mittel positive Werte zeigen. Eine
    Auswertung dazu liegt nicht im Repository. Ob die Top 10 echte Verstärker oder kurze Abschnitte sind, ist offen.
  - Die Haltverspätung ist bei 1 Minute Soll-Haltezeit noch von der Rundung beeinflusst; ein Referenzwert je
    Soll-Haltezeit fehlt (Grenze, im Hypothesen-Eintrag notiert).
- **Entscheidung (Haonan und schwagia, 2026-11-03, Vorschlag schwagia im Review PR #17):** Die Rangliste wird noch
  nicht interpretiert, weil die Top 10 kurze Abschnitte sein könnten, deren Wert von der Minutenrundung kommt (A7).
  Nächstes Paket: prüfen, ob die Streckenverspätung von der Soll-Fahrzeit abhängt, und falls ja, einen
  Referenzwert je Soll-Fahrzeit einführen.

## 2026-11-01 — KI-Einsatz: Issue #14

- **Aufgabe:** die erste Rangliste der Abschnitte und Halte für eine Woche im Kanton Zürich berechnen.
- **Mine:** das Issue mit Erwartung, Regeln, Woche, Kanton und Schwelle (schwagia); die drei ergänzten Regeln
  (Haonan): «aufeinanderfolgend» über die ganze Fahrt mit Ausfällen als Lücke, Halte über beide Richtungen, 1 Minute
  als Schwelle für den ersten Blick. Die Entscheidung nach dem Befund.
- **Delegated:** das Notebook mit den Abfragen, der Hypothesen-Eintrag aus den Vorgaben, die Tabellen und der Befund
  samt Grenzen. Entscheide des Agenten: Nachbarn über alle Zeilen der Fahrt in `rail` (auch Ausland und Ausfälle),
  dann Abgleich mit `quality.delays()` über Betriebstag und `ZEILE`; Kanton direkt aus der Haltestellenliste gelesen,
  weil die gemeinsame Sicht `service_points` ihn nicht hat und `src/` laut Issue nicht geändert wird; Rang nach
  Mittelwert mit `rank()`, Median als zusätzliche Spalte.
- **Prüfung:** Die Woche enthält keine doppelten Zeilen und keinen Abschnitt mit rückwärts laufender Soll-Zeit; beide
  Rangfolgen einmal als Skript und einmal im Notebook gerechnet, gleiche Werte. Tests und `ruff` laufen durch.
  Nicht geprüft: Stabilität, Abhängigkeit von der Soll-Fahrzeit. Nach dem Review (2026-11-03, Fragen schwagia):
  zwei Zellen im Notebook, Durchfahrten als Abschnittsende und Linien der Abschnitte mit 25 Fahrten. Eine Erwartung
  stand vorher nur als Vermutung im Review («könnte die 25 Fahrten erklären»); sie hat sich nicht bestätigt.
- **Übernommen/verworfen:** Verworfen wurde eine «Rechenprobe» im Notebook, die nur dieselbe Summe zweimal rechnete
  und nicht scheitern konnte; die Zelle zeigt jetzt nur die Grösse der Basis.

## 2026-11-03 — Hypothese: Annahme A7, Streckenverspätung nach Soll-Fahrzeit (Issue #18, vor der Analyse notiert)

Anlass: Entscheidung zu Issue #14 (Rangliste noch nicht interpretieren) und Annahme A7 «Rundung neutral für
Abschnitte» (`docs/assumptions.md`). Basis wie Issue #14: Mo 7.9. bis So 13.9.2026, Kanton Zürich.

- **Erwartung (schwagia, im Issue):**
  - Abschnitte mit 1 Minute Soll-Fahrzeit haben im Mittel eine um mindestens 0.3 Minuten höhere Streckenverspätung als
    Abschnitte mit 5 Minuten und mehr.
  - Mindestens 5 der Top 10 Abschnitte aus Issue #14 haben eine Soll-Fahrzeit von höchstens 2 Minuten.
- **Klassen der Soll-Fahrzeit (aus dem Issue):** 1, 2, 3, 4, 5 und mehr Minuten, mit Anzahl Abschnittsfahrten je
  Klasse.
- *Folge bei Widerlegung:* Die Rangliste aus #14 braucht keinen Referenzwert je Soll-Fahrzeit. Sonst wird der
  Referenzwert ein eigenes Issue.

## 2026-11-05 — Befund: Annahme A7, Streckenverspätung nach Soll-Fahrzeit (Issue #18)

Berechnet in `notebooks/04_soll_fahrzeit.py` auf derselben Basis wie Issue #14 (148'772 gemessene Abschnittsfahrten,
Mo 7.9. bis So 13.9.2026, Kanton Zürich).

**Mittlere Streckenverspätung je Klasse der Soll-Fahrzeit (min)**

| Soll-Fahrzeit | Fahrten | Mittel | Median |
|---|---|---|---|
| 1 min | 9'801 | +0.24 | +0.30 |
| 2 min | 34'495 | −0.11 | −0.12 |
| 3 min | 46'803 | −0.53 | −0.52 |
| 4 min | 24'924 | −0.71 | −0.73 |
| 5 min und mehr | 32'749 | −0.79 | −0.85 |

**Soll-Fahrzeit der Top 10 Abschnitte aus Issue #14 (Median über die Fahrten der Woche)**

| Rang | Abschnitt | Fahrten | Mittel | Soll-Fahrzeit |
|---|---|---|---|---|
| 1 | Gibswil → Fischenthal | 206 | 1.45 | 1 |
| 2 | Thalwil → Zürich Enge | 257 | 1.09 | 6 |
| 3 | Zürich Oerlikon → Zürich Affoltern | 25 | 0.99 | 4 |
| 4 | Dietikon → Dietikon Schöneggstrasse | 511 | 0.95 | 1 |
| 5 | Pfungen → Winterthur Wülflingen | 284 | 0.87 | 2 |
| 6 | Zürich Enge → Thalwil | 252 | 0.74 | 6 |
| 7 | Eglisau → Glattfelden | 272 | 0.72 | 2 |
| 8 | Bauma → Steg | 210 | 0.72 | 4 |
| 9 | Winterthur → Zürich Stadelhofen | 25 | 0.62 | 17 |
| 10 | Turbenthal → Rämismühle-Zell | 331 | 0.62 | 2 |

- **Erwartung 1: gehalten.** Abschnitte mit 1 Minute Soll-Fahrzeit liegen im Mittel 1.03 Minuten über denen mit
  5 Minuten und mehr (Erwartung: mindestens 0.3). Das Mittel sinkt mit jeder Klasse, von +0.24 auf −0.79 min.
- **Erwartung 2: gehalten, genau an der Schwelle.** 5 der Top 10 haben eine Soll-Fahrzeit von höchstens 2 Minuten
  (Rang 1, 4, 5, 7, 10).
- **Befund A7: nicht gehalten.** Die Streckenverspätung hängt von der Soll-Fahrzeit ab. Die rohe Rangliste aus #14
  bevorzugt kurze Abschnitte.
- **Ursache offen (Review PR #19, schwagia):** Die Minutenrundung allein erklärt den Unterschied von gut einer Minute
  kaum; sie verschiebt eine Soll-Fahrzeit um höchstens eine halbe Minute, unabhängig von der Länge. Dass das Mittel
  auch von 3 über 4 zu 5 und mehr Minuten weiter sinkt, passt eher zu Fahrzeitreserven im Fahrplan, die auf langen
  Abschnitten grösser sind. Beides lässt sich mit diesen Daten nicht trennen. Für den Referenzwert ist die Ursache
  egal; im Bericht heisst «Absorber» darum vorerst «Abschnitt, auf dem Züge Zeit aufholen», nicht «Abschnitt mit
  Reserve» und nicht «Rundungseffekt».
- **Grenzen:** Eine Woche, ein Kanton. Die Rangliste aus #14 enthält keine Abschnitte mit 0 Minuten Soll-Fahrzeit;
  die Klassen decken alle 148'772 Fahrten ab.
- **Entscheidung (nach der Regel aus dem Issue):** Die Rangliste braucht einen Referenzwert je Soll-Fahrzeit. Er wird
  ein eigenes Issue. Evidenz von A7 in `docs/assumptions.md` auf «tief» gesetzt und die Tabelle neu sortiert.

## 2026-11-05 — KI-Einsatz: Issue #18

- **Aufgabe:** prüfen, ob die Streckenverspätung von der Soll-Fahrzeit abhängt (Annahme A7).
- **Mine:** das Issue mit Erwartung, Klassen und Basis (schwagia); Hypothese im Wortlaut des Issues, ohne Zusätze
  (Haonan).
- **Delegated:** das Notebook, der Hypothesen-Eintrag, beide Tabellen, Befund und dieser Eintrag. Entscheide des
  Agenten: Basis aus `03_erste_rangliste.py` im Notebook wiederholt, weil `src/` laut Issue nicht geändert wird;
  Mittel je Klasse über alle Abschnittsfahrten; Soll-Fahrzeit eines Abschnitts als Median über seine Fahrten.
- **Prüfung:** Die Summe der Fahrten über die Klassen ergibt die 148'772 aus #14, und die Top 10 stimmen mit dem
  Eintrag zu #14 überein (Abschnitte, Fahrten, Mittel). Tests, `ruff` und `marimo check` laufen durch.
- **Reihenfolge Hypothese und Analyse (Review PR #19, schwagia):** Der Hypothesen-Eintrag wurde am 3.11. geschrieben
  und am 4.11. auf den Wortlaut des Issues gekürzt, aber erst am 5.11. zusammen mit der Analyse committet; beide
  Commits tragen dieselbe Sekunde. Der Agent hat die Analyse gerechnet, bevor der Hypothesen-Commit bestand. Der
  eigene Commit belegt die Reihenfolge darum nicht. Beleg ist Issue #18 vom 3.11., 20:17 UTC, mit beiden Erwartungen;
  laut GitHub seither nicht bearbeitet. Ab dem nächsten Paket wird die Hypothese committet, bevor gerechnet wird.
- **Übernommen/verworfen:** Von `feat/assumption-checks` nichts übernommen: Die Prüfung dort rechnet über die ganze
  Schweiz und den ganzen September mit eigener Abschnittsbildung und wäre nicht dieselbe Basis wie #14.

## 2026-11-08 — Entscheidung: Status und Evidenz der Annahmen nachgeführt (Issue #20)

- **Entscheidung:** `docs/assumptions.md` hat eine Spalte «Status» (offen, gestützt, teilweise, widerlegt) mit Verweis
  auf den Log-Eintrag. Status und Evidenz stammen nur aus Einträgen in diesem Log auf `main`; wo keiner etwas belegt,
  gilt «offen» bzw. «tief». Evidenz heisst, wie stark das Log dafür spricht, dass die Annahme gilt (so verwendet in
  #18 für A7); der Status zeigt, ob «tief» «nicht geprüft» oder «widerlegt» bedeutet (Review PR #19).
- **Alternative:** Wo kein Log-Eintrag existiert, die Evidenz vom 17.10. stehen lassen. Verworfen: Diese Einschätzungen
  wurden ohne Daten gemacht (Kopf von `assumptions.md`, Eintrag 2026-10-29).
- **Änderungen (Evidenz bisher → neu, Status, Beleg):**

| # | Evidenz | Status | Beleg im Log |
|---|---|---|---|
| 1 | hoch → mittel | offen | 2026-10-06, H5: Werte plausibel; ob `REAL` gemessen und nicht interpoliert ist, nie geprüft |
| 2 | tief → mittel | teilweise | 2026-10-25, H6; 2026-10-28, Korrektur H6b: unabhängig von der Verspätung gestützt, vom Ort widerlegt |
| 3 | tief → tief | offen | 2026-10-28, Zuordnung: nur September |
| 4 | hoch → mittel | offen | 2026-10-06, H2: nur am 8.9.2026 geprüft; andere Monate nie |
| 5 | mittel → tief | offen | 2026-10-06, H2: 145 rückwärts laufende Abschnitte, «vermutlich Umleitungen», nur ein Hinweis |
| 6 | hoch → tief | offen | kein Eintrag |
| 7 | tief → tief | widerlegt | 2026-11-05, Befund A7 (#18): hängt von der Soll-Fahrzeit ab; Ursache offen |
| 8 | mittel → tief | offen | 2026-10-06, Nebenbefund: zeigt nur die Verzerrung, nicht dass ein Referenzwert sie behebt |
| 9 | hoch → tief | offen | 2026-10-29: H3 hat Ausfälle nur gezählt |
| 10 | hoch → tief | offen | 2026-10-29: Fahrten je Abschnitt und Zeitfenster nie gezählt |

- **Nicht verwendet:** die Prüfungen auf `feat/assumption-checks` (Hinweis im Eintrag 2026-10-29), weil sie nicht auf
  `main` liegen. Der Befund aus #14, dass ein Abschnitt durch die bedienten Halte bestimmt ist, betrifft verschiedene
  Haltepaare auf derselben Strecke und nicht A5.
- **Sortierung:** Wichtigkeit, Evidenz, Status («offen» zuerst), Nummer; A10, A9 und A5 (alle hoch, tief, offen) in der
  Prüfreihenfolge aus dem nächsten Eintrag. Die Wichtigkeit bleibt die Einschätzung vom 17.10.
- **Erledigt:** der offene Punkt aus dem Eintrag 2026-10-28 («Evidenz wird nachgeführt») und das Paket aus dem Eintrag
  2026-10-29.

## 2026-11-08 — Entscheidung: Reihenfolge der nächsten Prüfungen, zuerst «Regeln festlegen» (Issue #20)

- **Entscheidung (Team, nach Review PR #21):** Von den Annahmen mit hoher Wichtigkeit sind A10, A9 und A5 offen mit
  Evidenz «tief». Die Reihenfolge:
  1. Zeitraum und Zeitfenster festlegen, im Paket «Regeln festlegen».
  2. Beim Laden der zwölf Monate A3 und A4 mitprüfen; beide brauchen nur die neuen Monate.
  3. A10, dann A9, zuletzt A5.
- **Begründung:** A10 lässt sich erst prüfen, wenn Zeitraum und Zeitfenster festgelegt und die zwölf Monate geladen
  sind. Scheitert A10 (zu wenige gemessene Fahrten je Abschnitt und Zeitfenster), ändern sich Region oder Zeitfenster
  und damit die Regeln für die Rangliste; A10 ist danach günstig zu prüfen. A9 und A5 nach den Folgen eines
  Scheiterns: Scheitern A10 oder A9, betrifft es die ganze Rangliste; scheitert A5, betrifft es einzelne Abschnitte
  mit Umleitungen.
- Die Erwartung wird jeweils im eigenen Issue vor der Analyse notiert.
- **Abweichung vom Issue:** Das Issue verlangte, die oberste offene Annahme mit hoher Wichtigkeit als nächste
  Hypothese zu nennen. A10 bleibt die erste der drei, aber vor ihr kommen «Regeln festlegen» und A3 und A4.

## 2026-11-08 — KI-Einsatz: Issue #20

- **Aufgabe:** Status und Evidenz der zehn Annahmen in `docs/assumptions.md` nach dem Log nachführen und die Tabelle neu
  sortieren.
- **Mine:** das Issue (Hn1016); die Vorgaben (schwagia): Status und Evidenz nur aus Log-Einträgen auf `main`, pro
  Annahme der Eintrag, ohne Eintrag «offen»; Tabelle zuerst im Plan; Hypothesen-Hinweis und KI-Einsatz als eigene
  Einträge. Die Entscheide zum Plan (schwagia): Die Regel «nur aus dem Log» gilt, auch wenn A1, A4, A5, A6 und A8
  abgestuft werden, weil die Einschätzungen vom 17.10. ohne Daten waren; die vorgeschlagene Tabelle übernommen; nächste
  Hypothese A10, dann A9, dann A5, mit Begründung (der Agent hatte nur A5 und A9 als Gleichstand genannt und A10
  übersehen); Eintragstyp «Entscheidung» statt «Hypothese», weil v3 bei einer Hypothese eine Erwartung verlangt;
  Gleichstand nach dieser Prüfreihenfolge statt nach Nummer sortiert. Nach Review PR #21 (schwagia, nach Review
  Hn1016): zuerst Zeitraum und Zeitfenster im Paket «Regeln festlegen», dann A3 und A4 beim Laden der zwölf Monate,
  danach A10, A9, A5, weil A10 erst mit festgelegtem Zeitraum und geladenen Monaten prüfbar ist; Begründung für A5
  nach den Folgen eines Scheiterns statt nach den 145 rückwärts laufenden Abschnitten, die nur Umleitungen mit
  rückwärts laufender Zeit zeigen.
- **Delegated:** Claude Code hat die Regel für Status und Evidenz, die Tabelle mit Status, Evidenz und Begründung je
  Annahme, die Sortierschlüssel Status und Nummer, die Kopfzeile und diese Einträge vorgeschlagen und geschrieben.
- **Prüfung:** Jede Zeile gegen den zitierten Log-Eintrag gelesen (schwagia im Plan); jeder Verweis in der Tabelle
  steht als Eintrag im Log auf `main`; Fertig-Kriterien aus dem Issue (A2 teilweise, A7 widerlegt, A9 und A10 offen,
  alle zehn mit Status); Tests und `ruff` laufen durch.
- **Übernommen/verworfen:** Tabelle übernommen. Verworfen: die Sortierung des Gleichstands nach Nummer, die A5 zur
  nächsten Hypothese gemacht hätte; die Nummer ist kein fachlicher Grund. Gegenüber der Tabelle im Plan stehen A1 und A4
  vor A2: Das folgt aus dem Status als drittem Sortierschlüssel, den der Plan nannte, aber in der Tabelle nicht
  angewendet hatte.

## 2026-11-08 — Entscheidung: Ein Befehl `uv run build` baut alles aus den Rohdaten (Issue #22)

- **Entscheidung:** `uv run build` (`src/sbb_delays/build.py`) ruft die bestehenden Schritte `download` und `load`
  der Reihe nach auf, ohne deren Logik zu ändern. Der Zeitraum steht nur in `src/sbb_delays/period.py`
  (`START`, `END`), vorerst September 2026.
- **Gebaut oder übersprungen:** Vor jedem Schritt prüft `build`, ob alle Zieldateien des Zeitraums existieren:
  Haltestellen-Schnappschuss und ein ZIP pro Monat für `download`, eine Parquet-Datei pro Tagesdatei im ZIP für
  `load` (Namen aus der Dateiliste des ZIPs, ohne zu entpacken; Review PR #25).
  Existieren alle, wird der Schritt nicht aufgerufen («übersprungen»). Fehlt eine, läuft der Schritt («gebaut»), und
  die bestehenden Funktionen überspringen einzelne vorhandene Dateien selbst (`fetch`, `fetch_service_points`,
  `zip_to_rail_parquet`). Ein abgebrochener Lauf setzt so dort fort, wo er stand.
- **Ausgabe:** «Eine Zeile pro Schritt» gilt für stdout. Die Fortschrittsbalken der Schritte (tqdm) bleiben auf
  stderr, weil sie beim Download von 1.4 GB pro Monat nützlich sind und ein Ausblenden die Schritte ändern würde.
- **`--force`:** löscht nur die Parquet-Dateien der Tagesdateien im Zeitraum und baut sie neu. `data/raw` bleibt
  unangetastet; `download` meldet dann «übersprungen».
- **Fehlende Tage:** Fehlt im Monatsarchiv ein Kalendertag des Zeitraums, druckt `build` eine Warnung auf stderr;
  «übersprungen» stimmt trotzdem, weil die Zieldateien aus den Tagesdateien im ZIP kommen (Review PR #25). Für
  September 2026 liegen alle 30 Tage vor.
- **README:** nennt nur noch `uv run build` als Weg zu den Daten; die Einzelbefehle `download` und `load` stehen
  nicht mehr darin, damit der Zeitraum nur in `period.py` steht (Review PR #25). `download.py` und `load.py` bleiben
  unverändert und lassen sich weiterhin einzeln aufrufen.
- **Offen:** Lokale Downloads hängen Zeilen an das versionierte `data/raw/manifest.csv` an (zurzeit zwei
  uncommittete Zeilen vom 3.11.2026: ein neuer Haltestellen-Schnappschuss und das September-ZIP noch einmal, mit
  gleicher Prüfsumme). Wie wir damit umgehen, wird ein eigenes Paket; die Zeilen sind nicht Teil dieses Pakets.
  Ebenfalls Teil desselben Pakets: Ein frischer Klon lädt eine neue Haltestellenliste (2026-11-08 statt
  2026-10-05), damit hängt die Zuordnung zum Kanton vom Zeitpunkt des Klons ab (Review PR #25).

## 2026-11-08 — KI-Einsatz: Issue #22

- **Aufgabe:** Ein Befehl `uv run build`, der `download` und `load` für den Zeitraum der Reihe nach ausführt und
  vorhandene Ergebnisse überspringt, mit Test, Eintrag in `pyproject.toml`, README und Log.
- **Mine:** das Issue (Hn1016); die Vorgaben (schwagia): bestehende Funktionen aufrufen, ihre Logik nicht ändern,
  und im Plan zeigen, wo sie schon überspringen; Zeitraum an genau einer Stelle; pro Schritt genau eine Zeile;
  `--force` baut nur `data/processed` neu; Test ohne echte Daten und ohne Netzwerk, prüft Reihenfolge und
  Überspringen; im Log nur Verweise auf das Issue. Die Entscheide zum Plan (schwagia): Fortschrittsbalken bleiben auf
  stderr, «eine Zeile» gilt für stdout; das Beispiel `--from 2026-09` im README bleibt; `manifest.csv` wird nicht
  committet, der Umgang damit wird ein eigenes Paket; «gebaut/übersprungen» wird vorher an den Zieldateien erkannt,
  weil das direkter und leichter zu erklären ist. Nach Review PR #25 (schwagia, nach Review Hn1016): Zieldateien
  von `load` aus den Tagesdateien im ZIP statt aus allen Kalendertagen, fehlender Kalendertag als Warnung auf stderr,
  mit Test; im README nur noch `uv run build`, ohne Einzelbefehle; beim offenen Punkt zum Manifest die neue
  Haltestellenliste eines frischen Klons ergänzen. Ebenfalls nach Review PR #25 (schwagia): `AGENTS.md` nennt
  `uv run build` als Quelle der Parquet-Dateien, mit Hinweis auf `period.py`, und `notebooks/01_sample.py` nennt
  `uv run build` statt der Einzelbefehle, damit der Agent und das Notebook nicht auf die alten Befehle verweisen.
- **Delegated:** Claude Code hat den Plan mit den Stellen, an denen die Funktionen überspringen
  (`download.py:63`, `download.py:114`, `load.py:91`), `period.py`, `build.py`, `tests/test_build.py`, den Eintrag
  in `pyproject.toml`, die README-Abschnitte und diese Einträge vorgeschlagen und geschrieben; nach Review PR #25
  die Umsetzung der Korrekturen (`archive_days`, `missing_days`, Test mit fehlendem Tag, README, `AGENTS.md`,
  `notebooks/01_sample.py`, Log).
- **Prüfung:** Drei Tests (erster Lauf in Reihenfolge Haltestellen, ZIP, `load`; zweiter Lauf überspringt beide
  Schritte ohne Netzwerkaufruf, ohne neue Manifest-Zeile und ohne neu geschriebene Parquet-Dateien; `--force` baut
  `load` neu und lässt `data/raw` byte-gleich). Nur `requests.get` und die Pfade sind ersetzt, die bestehenden
  Funktionen laufen echt. Ob die Tests scheitern können: mit drei absichtlich eingebauten Fehlern (Prüfung vor `load`
  entfernt, `load` vor `download`, `download` nie übersprungen) schlug je mindestens ein Test fehl. `uv run build`
  auf den lokalen Septemberdaten: zweimal «übersprungen», Manifest unverändert. `--force` auf echten Daten nicht
  ausgeführt (entpackt den ganzen Monat); das deckt der Test ab. Tests und `ruff` laufen durch. Nach Review PR #25:
  vierter Test (Archiv ohne den 15.9.: zweiter Lauf «übersprungen» und eine Warnung); er schlägt mit der alten
  Fassung (Zieldateien aus allen Kalendertagen) fehl und läuft mit der neuen durch. `uv run build` auf den lokalen
  Daten: zweimal «übersprungen», keine Warnung.
- **Übernommen/verworfen:** Übernommen: Aufbau, Test und README. Verworfen: der Vorschlag im Plan, «gebaut» an einer
  neuen Zeile im Manifest bzw. an der Rückgabe von `zip_to_rail_parquet` zu erkennen und beide Schritte immer
  aufzurufen. Ersetzt durch die Prüfung der Zieldateien vor dem Schritt (Entscheid schwagia): Sie ist direkter, und
  ein übersprungener Schritt wird gar nicht aufgerufen. Dafür muss `build` die Dateinamen der Schritte kennen; der
  ZIP-Name wird aus `download.ISTDATEN_URL` abgeleitet, und der Test prüft, dass es dieselbe Datei ist, die
  `fetch_istdaten` schreibt. Die Grenze bei fehlenden Kalendertagen aus der ersten Fassung (`load` meldete bei jedem
  Lauf «gebaut») ist mit Review PR #25 behoben. Dafür liest `build` die Tagesdateien im ZIP mit derselben Regel wie
  `zip_to_rail_parquet` (Endung `.csv`, die ersten zehn Zeichen des Namens); ändert sich die Regel in `load.py`,
  muss `build.py` mitgehen.

## 2026-11-08 — Entscheidung: Haltestellenliste als fester Schnappschuss, Manifest ohne doppelte Zeilen (Issue #26)

- **Ausgangslage:** Der Permalink der Haltestellenliste liefert nur die Fassung des Tages
  (`actual-date-swiss-service-point.csv`); frühere Fassungen bietet der Anbieter nicht an. Ein frischer Klon lud darum
  eine andere Liste als die bisherigen Auswertungen (Review PR #25: 2026-11-08 statt 2026-10-05).
- **Entscheidung:** Der Build verwendet einen festen Schnappschuss. Datum und Prüfsumme stehen nur in
  `src/sbb_delays/period.py` (`SERVICE_POINTS_DATE`, `SERVICE_POINTS_SHA256`). Die Datei ist ein Auszug der Liste vom
  2026-10-05 (Schweizer Halte, `uicCountryCode` 85, nur die Spalten, die der Code liest, nach Nummer sortiert; 33'031
  Zeilen, 2.8 MB), erzeugt mit `download.extract_service_points` und als Release `service-points-2026-10-05` dieses
  Repositorys veröffentlicht. `build` lädt ihn von dort, prüft die Prüfsumme und bricht mit einer Meldung ab, wenn er
  fehlt oder abweicht. Die Prüfsumme steht auch im Manifest; ein Test prüft, dass beide übereinstimmen.
- **Alternativen:**
  - Rohdatei unverändert als Release: verworfen. Grundlage sind die Nutzungsbedingungen Open Data von
    opentransportdata.swiss (abgerufen 2026-11-08), im Wortlaut:
    - §1: «Der Zugang zu den Daten erfolgt über opentransportdata.swiss. Die bezogenen Daten dürfen aufbereitet,
      analysiert und publiziert werden, inkl. Einbezug weiterer Daten.»
    - §5.1: «In Publikationen und Analysen, die auf ODMCH-Daten basieren, ist die URL opentransportdata.swiss als
      Bezugsort der Rohdaten anzugeben.»
    - §5.2: «ODMCH-Daten müssen regelmässig aktualisiert werden, entsprechend dem zugrundeliegenden Aktualisierungstakt
      der Rohdaten.»

    Auslegung (vom Agenten, vom Team übernommen, nicht rechtlich geprüft): Eine unveränderte Kopie ist keine
    Aufbereitung nach §1 und umgeht den Zugang über opentransportdata.swiss; der Auszug ist eine Aufbereitung, mit
    opentransportdata.swiss als Bezugsort (§5.1, im README und im Release).
  - Gemeinsamer Ablageort nur für das Team (Richtlinien v3, Abschnitt 9) statt öffentlichem Release (Review PR #27):
    verworfen (Entscheid Haonan). Ein frischer Klon, auch der des Betreuers, bräuchte dann einen Zugang oder einen
    manuellen Schritt (Richtlinien v3, Abschnitt 6: «Keine manuellen Zwischenschritte»). Das Release lässt sich
    jederzeit löschen, falls die Auslegung nicht hält.
  - Versionsgeschichte des Anbieters (`full-swiss-service-point.csv`, alle Fassungen mit Gültigkeit), je Betriebstag
    die gültige Fassung: verworfen, weil auch sie nicht reproduzierbar ist. Abgerufen am 2026-11-08: 604 Fassungen von
    565 Halten, die vor dem 2026-10-05 gültig wurden, sind nach dem 2026-10-05 bearbeitet worden; für den 2026-10-05
    weicht sie vom Schnappschuss ab (219 Koordinaten, 76 Gültigkeiten, 2 Namen; 261 bzw. 53 Halte nur in einer der
    beiden). Einmalige Abfrage, nicht im Repository.
  - Nur die Prüfsumme der Tagesfassung prüfen: verworfen, weil danach jeder frische Klon abbricht.
- **Was die Wahl für die bisherigen Ergebnisse bedeutet:** nichts. Für die Bahnhalte im September 2026 ergibt die
  Versionsgeschichte keinen anderen Kanton als der Schnappschuss (0 von 48'609 Halt-Tagen); im Zeitraum Juli 2025 bis
  Juni 2026 wechseln nur 25 Halte in Moutier den Kanton (BE → JU), keiner in Zürich. Notebook 04 ergibt mit dem Auszug
  dieselben Zahlen wie im Befund zu #18. Die Koordinaten unterscheiden sich an 2'566 Halt-Tagen; das betrifft die Karte.
- **Annahme:** Ein Schnappschuss genügt für den ganzen Zeitraum ab 2025-07, solange nur der Kanton verwendet wird. Für
  die Karte wird das neu geprüft.
- **Offene Prüfung für das Paket «Zwölf Monate laden» (Review PR #27, schwagia):** Enthält der Schnappschuss vom
  Oktober 2026 alle Halte, die von Juli 2025 bis Juni 2026 bedient wurden, auch inzwischen aufgehobene? Fehlt ein Halt,
  fehlt sein Kanton, und seine Abschnitte fallen still weg. Prüfung auf den echten Daten: jede `BPUIC` der zwölf Monate
  steht im Auszug. Vorab aus der Versionsgeschichte (einmalige Abfrage, nicht im Repository): 229 Schweizer Halte waren
  im Zeitraum gültig und fehlen im Schnappschuss, davon ein Bahnhalt (Aigle-Hôpital, VD, gültig bis 13.12.2025), keiner
  im Kanton Zürich.
- **Grenze:** §5.2 der Nutzungsbedingungen verlangt, Daten «regelmässig» zu aktualisieren. Für eine Auswertung eines
  festen vergangenen Zeitraums halten wir einen festen Schnappschuss für vertretbar; geklärt mit dem Anbieter ist das
  nicht.
- **Manifest (offener Punkt aus Issue #22):** `append_manifest` fügt keine Zeile hinzu, wenn Datei und Prüfsumme schon
  im Manifest stehen. Ein frischer Klon lässt `data/raw/manifest.csv` so unverändert. Committet werden die Zeilen der
  Dateien, die der Build braucht, im Pull Request, der sie einführt; die Zeile der Rohdatei vom 2026-10-05 bleibt als
  Herkunft des Auszugs stehen.

## 2026-11-08 — KI-Einsatz: Issue #26

- **Aufgabe:** Der Build verwendet eine feste Haltestellenliste mit Prüfsumme; Entscheidung zum Manifest.
- **Mine:** das Issue (schwagia); die Entscheide (Haonan): ein eigener fester Schnappschuss statt nur Prüfsumme,
  zuerst als Rohdatei im Release, nach dem Befund zu den Nutzungsbedingungen als Auszug; doppelte Manifest-Zeilen
  überspringen; kein neues Issue, weil die Versionsgeschichte das Problem nicht löst; nach Review PR #27 das
  öffentliche Release behalten statt eines Ablageorts nur für das Team. Die Nutzungsbedingungen hat das Team nur in den
  vom Agenten zitierten Stellen gelesen, nicht die ganze Seite.
- **Delegated:** Claude Code hat die Quellen des Anbieters und die Nutzungsbedingungen gelesen und ausgelegt (Kopie
  keine Aufbereitung nach §1, Auszug schon; darauf baut das öffentliche Release auf), die Versionsgeschichte
  ausgewertet, die drei Wege vorgeschlagen und den Code, die Tests, den Auszug, den README-Abschnitt und diese
  Einträge geschrieben. Entscheide des Agenten: Spalten des Auszugs (die, die `quality.connect` und die Notebooks
  lesen, mit den Namen des Anbieters); Name `service-points-ch_<Datum>.csv`; `latest_service_points` ersetzt durch
  `service_points_snapshot`, auch in `quality.py`, `tests/test_data.py` und den Notebooks 03 und 04, weil sie sonst die
  neueste Datei im Ordner lesen statt den Schnappschuss.
- **Prüfung:** Fünf neue Tests ohne Netzwerk: Download des festen Schnappschusses, auch wenn eine neuere Liste im
  Ordner liegt, und kein zweiter Download und keine zweite Manifest-Zeile beim zweiten Lauf; Abbruch bei anderer
  Prüfsumme (keine Datei, kein `.part`, keine Manifest-Zeile); Abbruch, wenn das Release fehlt; Abbruch bei lokal
  geänderter Datei; Prüfsumme in `period.py` gleich der im Manifest. Die Tests scheitern, wenn die Prüfung der
  Prüfsumme oder das Überspringen doppelter Zeilen entfernt wird. Notebook 04 mit dem Auszug: Klassen, Top 10 und
  beide Erwartungen wie im Befund zu #18. Tests, `ruff` und `marimo check` laufen durch.
- **Übernommen/verworfen:** Verworfen: die Rohdatei als Release (Nutzungsbedingungen §1) und die Versionsgeschichte
  (nachträglich bearbeitet, siehe Entscheidung).

## 2026-11-08 — Entscheidung: Abschnitte als Pipeline-Schritt mit Fixture (Issue #24)

- **Entscheidung:** `sections.sections(con)` (`src/sbb_delays/sections.py`) bildet die Abschnittsfahrten aus der
  View `rail` der Verbindung, wie die Funktionen in `quality.py`, und gibt eine Tabelle zurück. Regeln wie in
  `notebooks/03_erste_rangliste.py` (Issue #14) und Review PR #17: Nachbarn nach `ZEILE` über die ganze Fahrt (alle
  Zeilen, auch ausländische und ausgefallene Halte), Halt A und B aus `quality.delays()`, Abfahrt an A und Ankunft
  an B gemessen (`REAL`), Abschnitte mit rückwärts laufender Soll-Zeit verworfen. Keine Einschränkung auf eine
  Region. Spalten: Betriebstag, Fahrt, Linie, `ZEILE` von A und B, Halt A und B, Abfahrtsverspätung A,
  Ankunftsverspätung B, Streckenverspätung, Soll-Fahrzeit (min), Durchfahrt an A oder B.
- **Durchfahrten zählen als Punkt (Regel a, wie #14):** Eine Durchfahrt (`DURCHFAHRT_TF`) kann Halt A oder B eines
  Abschnitts sein. Festgehalten in Fall 6 der Fixture (`tests/fixtures/sections_cases.csv`).
  - Alternative (b): Durchfahrten auslassen und über sie hinweg einen Abschnitt bilden (in Fall 6 8500120 →
    8500140). Verworfen, weil sonst die Prüfung gegen #14 nicht stimmt; laut Review PR #17 betrifft die Regel nur
    22 von 148'772 Abschnittsfahrten, und ohne sie ändert sich kein Mittel um mehr als 0.006 min.
- **Zeitraum:** `sections` filtert auf die Betriebstage von `START` bis `END` aus `period.py`, nicht auf alles in
  `data/processed/istdaten_rail/`. Sonst nähme der Schritt nach dem Laden der zwölf Monate auch den September 2026
  mit.
- **Build-Schritt:** `uv run build` hat am Ende einen dritten Schritt `sections`; `download` und `load` sind
  unverändert. Ziel ist `data/processed/sections_<Start>_<Ende>_<Prüfsumme>.parquet` (zurzeit
  `sections_2026-09_2026-09_0171af71.parquet`). Der Zeitraum steht im Namen, damit eine Änderung in `period.py` einen
  neuen Build auslöst, statt alte Abschnitte zu überspringen. Die Prüfsumme (die ersten 8 Zeichen von SHA-256 über den
  Inhalt von `src/sbb_delays/sections.py` und `src/sbb_delays/quality.py`) steht im Namen, damit der Build
  Regeländerungen selbst erkennt (Review PR #29); nach einem Neubau werden ältere Abschnittsdateien desselben
  Zeitraums gelöscht. `sections` wird übersprungen, wenn die Datei existiert, ausser bei `--force` oder wenn `load` im
  selben Lauf etwas gebaut hat (sonst blieben die Abschnitte nach neu geladenen Tagen veraltet).
  Grenze der Prüfsumme: Sie erkennt jede Änderung der zwei Dateien, auch Kommentare, und baut dann unnötig neu
  (1.4 s für September); Änderungen in anderen Dateien, die auf die Abschnitte wirken (z. B. die Typisierung in
  `load.py`), erkennt sie nicht.
- **Abweichung vom Issue:** Das Issue nennt `data/processed/sections.parquet`; der Name enthält jetzt den Zeitraum
  (siehe oben). Das README beschreibt den dritten Schritt, weil es sonst «zwei Schritte» nennen würde. `.gitignore`
  enthält neu `.tmp/`: Dorthin lagert DuckDB aus, wenn eine Abfrage den Speicher übersteigt (relativ zum
  Arbeitsverzeichnis). Ein abgebrochener Gegenversuch hatte dort 120 GB hinterlassen, und `git add -A` blieb daran
  hängen (siehe KI-Einsatz).
- **Prüfung gegen #14** (`notebooks/05_abschnitte_pruefung.py`, ausserhalb der Tests): Mo 7.9. bis So 13.9.2026,
  beide Halte im Kanton Zürich (Kanton aus `service_points_snapshot()`, fester Schnappschuss vom 2026-10-05).
  Erwartung vor dem Lauf, aus dem Issue und dem Befund zu #14: 148'772 Abschnittsfahrten auf 400 Abschnitten.
  Ergebnis: 148'772 Abschnittsfahrten, 400 Abschnitte, davon 22 Fahrten mit Durchfahrt (wie Review PR #17). Für den
  ganzen September 2026 und die ganze Schweiz ergibt der Schritt 4'094'329 Abschnittsfahrten an 30 Tagen.
- **Zeilenvergleich mit der Logik aus Notebook 03** (Review PR #29, im selben Notebook): Betriebstag, `ZEILE` von A
  und B, Halt A und B, Streckenverspätung, in beide Richtungen mit `except all`. Erwartung vor dem Lauf: 0
  Abweichungen in beiden Richtungen. Ergebnis: 148'772 Zeilen auf beiden Seiten, 0 nur im neuen Schritt, 0 nur in der
  Logik aus Notebook 03. Der Vergleich kann scheitern: Ohne Durchfahrten auf der Seite von Notebook 03 (Regel b)
  zeigt er 22 Zeilen nur im neuen Schritt.

## 2026-11-08 — KI-Einsatz: Issue #24

- **Aufgabe:** Abschnittsbildung aus Notebook 03 als Funktion in `src/sbb_delays/sections.py` und als Schritt
  `sections` in `uv run build`, mit handgeschriebener Fixture, Test, Prüfung gegen #14 und Log.
- **Mine:** das Issue (Hn1016). Die Vorgaben (schwagia): die sechs Fälle der Fixture; Erwartungswerte der Fixture von
  schwagia nachgerechnet und festgelegt; Regel a für Durchfahrten; Test vor der Funktion, zuerst rot, Erwartungswerte
  nicht ändern; Regeln wie Notebook 03 und Review PR #17, Bereinigung über `quality.delays()`; Funktion nimmt eine
  Tabelle und gibt eine Tabelle zurück; in `build.py` nur am Ende einen Schritt anhängen; Prüfung gegen #14
  ausserhalb der Tests mit dem Kanton aus dem festen Schnappschuss. Die Entscheide zum Plan (schwagia): Eingabe ist
  die View `rail` der Verbindung, wie in `quality.py`; ein Stub, damit der Test an den Erwartungswerten scheitert und
  nicht an einem fehlenden Modul; `sections` filtert auf den Zeitraum aus `period.py`, mit einem Test, dass ein Tag
  ausserhalb keine Abschnitte ergibt; der Zeitraum steht im Dateinamen. Nach der Umsetzung (schwagia): `sections`
  wird auch neu gebaut, wenn `load` im selben Lauf etwas gebaut hat (Vorschlag des Agenten, bewusst übernommen).
  Nach Review PR #29 (schwagia, nach Review Hn1016): eine Prüfsumme (8 Zeichen) über `sections.py` und `quality.py` im
  Dateinamen, damit der Build Regeländerungen selbst erkennt, ältere Dateien desselben Zeitraums werden gelöscht, mit
  Test und angepasstem README; in Notebook 05 der Zeilenvergleich mit der Logik aus Notebook 03, Abweichungen in beide
  Richtungen, Erwartung 0, statt der Grenze «vergleicht nur Anzahlen». Danach (schwagia): `.tmp/` in `.gitignore`
  aufnehmen, Vorschlag des Agenten nach den 120 GB DuckDB-Zwischendateien im Repository.
- **Delegated:** Claude Code hat den Plan, die Fixture-Datei aus den sechs Fällen (Spalten wie in
  `load.SELECT_TYPED`, Füllwerte für Betreiber, Linie und Namen), den Test, den Stub, `sections.py`, den
  Build-Schritt, die Anpassung von `tests/test_build.py`, Notebook 05, den README-Abschnitt und diese Einträge
  geschrieben. Entscheide des Agenten: Ausgabespalten; Fall-Namen als `FAHRT_BEZEICHNER` (z. B.
  `fall6_durchfahrt_zaehlt_als_punkt`) und Kommentarkopf in der Fixture; `sections` wird auch neu gebaut, wenn `load`
  etwas gebaut hat (von schwagia übernommen, siehe «Mine»); die 400 Abschnitte als zweite Zahl in der Prüfung gegen
  #14.
- **Prüfung:** Der Test lief zuerst gegen den Stub (leere Tabelle mit den Ausgabespalten) und schlug in beiden Fällen
  an den Erwartungswerten fehl; mit `sections.py` lief er durch, ohne dass ein Erwartungswert geändert wurde. Ob er
  scheitern kann: mit drei eingebauten Fehlern (Nachbarn aus `delays()` statt aus `rail`, was in Fall 2 und 5
  Abschnitte über den ausgefallenen bzw. ausländischen Halt bildet; Regel zur rückwärts laufenden Soll-Zeit entfernt;
  Filter auf den Zeitraum entfernt) schlug je mindestens ein Test fehl. `tests/test_build.py`: die drei Zeilen auf
  stdout, 30 Abschnittsfahrten im Archiv des Tests, Überspringen beim zweiten Lauf und eine neue Datei bei anderem
  Zeitraum. Prüfung gegen #14 auf den echten Daten: 148'772 und 400 wie erwartet (siehe Entscheidung). Tests, `ruff`
  und `marimo check` laufen durch. Nach Review PR #29: neuer Test (gleiche Regeln: übersprungen; geänderte Kopie von
  `quality.py`: neu gebaut, alte Datei gelöscht, danach wieder übersprungen); er schlägt fehl, wenn die Prüfsumme
  nicht im Namen steht oder die alte Datei nicht gelöscht wird. `uv run build` auf den lokalen Daten hat die Datei
  ohne Prüfsumme durch `sections_2026-09_2026-09_0171af71.parquet` ersetzt. Zeilenvergleich: 0 und 0 wie erwartet,
  Gegenprobe ohne Durchfahrten 22 (siehe Entscheidung). Ein erster Gegenversuch (Notebook 03 ohne die Regel zur
  rückwärts laufenden Soll-Zeit) lief nach über 15 CPU-Minuten nicht durch und wurde abgebrochen.
- **Übernommen/verworfen:** Verworfen im Plan: ein `ModuleNotFoundError` als erstes Scheitern (ersetzt durch den Stub,
  Entscheid schwagia) und `data/processed/sections.parquet` ohne Zeitraum (Entscheid schwagia). Der Vorschlag, die
  Ordnergrenze nur im Log zu nennen, ist durch den Filter auf den Zeitraum ersetzt.

## 2026-11-08 — Hypothese: Zwölf Monate, Annahmen A3 und A4, Halte im Schnappschuss (Issue #30, vor der Analyse notiert)

Anlass: Entscheidung zu Issue #20 (A3 und A4 beim Laden der zwölf Monate prüfen) und offene Prüfung aus PR #27. Daten:
1.7.2025 bis 30.6.2026 (`period.py`), Parquet aus `uv run build`. Fahrplan 2025 bis 13.12.2025, Fahrplan 2026 ab
14.12.2025. Kanton aus dem festen Schnappschuss der Haltestellenliste (2026-10-05).

- **Erwartung (schwagia, im Issue):**
  - (A3) Der `REAL`-Anteil im Kanton Zürich liegt in jedem Monat über 95 % und unterscheidet sich zwischen den beiden
    Fahrplänen um weniger als 1 Prozentpunkt (H1: September 2026 Schweiz 96.2 %, Tage 95.5–96.7 %).
  - (A4) In jedem Monat widerspricht die `ZEILE`-Reihenfolge bei weniger als 0.1 % der Fahrten der Soll-Zeit (H2:
    0 Widersprüche am 8.9.2026).
  - (Halte) Kein im Kanton Zürich bedienter Halt fehlt im Schnappschuss (Vorprüfung mit der Versionsgeschichte in
    PR #27, jetzt auf den echten Daten).
- **Wie gezählt wird (Entscheid des Agenten, im Review zu bestätigen):**
  - (A3) wie H1 (`quality.status_coverage`): je Ankunft und Abfahrt mit Soll-Zeit an einem nicht ausgefallenen Halt
    eine Zeile, Anteil mit Status `REAL`; nur Halte, die im Schnappschuss im Kanton Zürich liegen. Der Vergleich der
    Fahrpläne nimmt alle Ereignisse je Fahrplan zusammen.
  - (A4) Eine Fahrt widerspricht, wenn bei zwei aufeinanderfolgenden Zeilen (nach `ZEILE`) die erste Soll-Zeit der
    späteren Zeile vor der letzten Soll-Zeit der früheren liegt. Gezählt über alle Fahrten des Monats, wie geladen.
  - (Halte) Ob ein Halt, der im Schnappschuss fehlt, in Zürich liegt, steht gerade nicht im Schnappschuss. Darum wird
    geprüft, ob jede Schweizer `BPUIC` (85…) der zwölf Monate im Schnappschuss steht; fehlende Halte stehen mit Anzahl
    Fahrten und Name im Befund, und es wird dort festgestellt, ob einer davon in Zürich liegt.

## 2026-11-08 — Entscheidung: Zeitraum 13.7.2025 bis 30.6.2026 (Issue #30)

- **Entscheidung:** `period.py` setzt die Monate Juli 2025 bis Juni 2026. Die Daten beginnen am 13.7.2025: Das
  Monatsarchiv Juli 2025 enthält nur die Tage 13. bis 31. Juli (Beleg: Dateiliste des ZIPs und die Warnung von
  `uv run build` aus PR #25: «im Archiv fehlen Tage des Zeitraums: 2025-07-01, …, 2025-07-12»). Die Lücke liegt im
  Archiv, nicht beim Laden. Damit 353 Tage, Fahrplan 2025 vom 13.7. bis 13.12.2025 (154 Tage), Fahrplan 2026 vom 14.12.2025 bis
  30.6.2026 (199 Tage). Das Issue nannte 166 Tage für den Fahrplan 2025, ausgehend vom 1.7.
- **Begründung:** Beide Fahrpläne mit dem Fahrplanwechsel vom 14.12.2025 und alle Jahreszeiten, jeder Monat einmal.
- **Alternativen:** Juli bis Juli (Juli doppelt) und Juli bis Mai (nur elf Monate), beide im Issue verworfen.
  August 2025 bis Juli 2026 (zwölf volle Monate, 365 Tage) verworfen (Entscheid Haonan): grössere Abweichung vom
  Issue und ein weiterer Download von 1.4 GB.

## 2026-11-08 — Entscheidung: `load` liest auch Tagesdateien ohne `SLOID` (Issue #30)

- **Befund:** Die Tagesdateien vom 13.7. bis 12.10.2025 haben 21 Spalten, ab dem 13.10.2025 22: Die Spalte `SLOID`
  kam am 13.10.2025 dazu (Beleg: Kopfzeilen aller Tagesdateien der zwölf Archive). `load` brach am ersten Tag ab.
- **Entscheidung:** Fehlt `SLOID`, schreibt `load` die Spalte leer (`NULL`), damit alle Tage dasselbe Schema haben
  (`load.select_typed`, ein Test mit einer Datei ohne `SLOID`). Keine Auswertung verwendet `SLOID`.
- **Abweichung vom Issue:** Das Issue schloss Änderungen an `load` aus. Ohne die Änderung lassen sich die Monate vor
  dem 13.10.2025 nicht laden (Entscheid Haonan: im selben PR statt als eigenes Paket).

## 2026-11-08 — Befund: Zwölf Monate, Annahmen A3 und A4, Halte im Schnappschuss (Issue #30)

Berechnet in `notebooks/06_zwoelf_monate.py` nach der Hypothese oben (Commit `ed40418`, gepusht 2026-11-08 17:55 UTC,
vor dem Laden). Daten aus `uv run build`, 13.7.2025 bis 30.6.2026.

| Monat | Tage | `REAL` Kanton Zürich | Fahrten | Fahrten mit Widerspruch | Anteil |
|---|---|---|---|---|---|
| 2025-07 | 19 | 99.50 % | 303'785 | 257 | 0.085 % |
| 2025-08 | 31 | 99.22 % | 491'961 | 336 | 0.068 % |
| 2025-09 | 30 | 99.62 % | 475'348 | 316 | 0.066 % |
| 2025-10 | 31 | 99.62 % | 475'898 | 469 | 0.099 % |
| 2025-11 | 30 | 99.70 % | 458'800 | 86 | 0.019 % |
| 2025-12 | 31 | 99.72 % | 475'180 | 250 | 0.053 % |
| 2026-01 | 31 | 99.71 % | 484'098 | 237 | 0.049 % |
| 2026-02 | 28 | 99.61 % | 444'274 | 231 | 0.052 % |
| 2026-03 | 31 | 99.56 % | 487'669 | 436 | 0.089 % |
| 2026-04 | 30 | 99.55 % | 468'966 | 309 | 0.066 % |
| 2026-05 | 31 | 99.25 % | 484'176 | 756 | 0.156 % |
| 2026-06 | 30 | 99.48 % | 470'809 | 877 | 0.186 % |

- **(A3) gehalten.** Jeder Monat liegt über 95 % (tiefster Wert 99.22 %, August 2025). Fahrplan 2025: 99.55 % von
  7'027'903 Ereignissen, Fahrplan 2026: 99.55 % von 9'046'132; Unterschied 0.00 Prozentpunkte. Der Kanton Zürich liegt
  damit deutlich über dem Schweizer Wert aus H1 (96.2 %), mit dem die Erwartung begründet war.
- **(A4) nicht gehalten.** Zehn Monate liegen unter 0.1 %, Mai 2026 (0.156 %) und Juni 2026 (0.186 %) darüber. Die
  Erwartung stützte sich auf H2 («0 Widersprüche am 8.9.2026»); H2 hatte nur Halte in derselben Soll-Minute mit den
  Ist-Zeiten verglichen, nicht jede Soll-Zeit, die Zahlen sind also nicht direkt vergleichbar. Was die Widersprüche
  sind (beschreibend, nach dem Befund gerechnet, nicht im Notebook):
  - 4'614 Schritte in 4'560 Fahrten im ganzen Zeitraum, an jedem Tag im Mai und Juni mindestens einer. Etwa die
    Hälfte betrifft Halte im Ausland (SNCF, vor allem RB und TER bei Neuenburg (Baden): 1'974 Fahrten); 2'379 Schritte
    liegen zwischen zwei Schweizer Halten, 1'316 zwischen zwei Halten im Kanton Zürich, davon 1'029 im Mai und Juni,
    am häufigsten S7 bei Zürich Flughafen.
  - Median 2 Minuten rückwärts, 90 % bis 15 Minuten.
  - Bei 186 Schritten sind beide Zeiten gemessen; bei 108 davon laufen auch die Ist-Zeiten rückwärts. Dort stimmt die
    `ZEILE`-Reihenfolge nicht mit der gefahrenen Reihenfolge überein, nicht nur die Soll-Zeit.
  - Der Schritt `sections` verwirft Abschnitte mit rückwärts laufender Soll-Zeit bereits: Im Abschnitts-File des
    Zeitraums hat keine Abschnittsfahrt eine negative Soll-Fahrzeit. Ob eine falsche Reihenfolge andere Abschnitte
    erzeugt, deren Soll-Zeit vorwärts läuft, ist im Review nachgeprüft (Eintrag 2026-11-10).
  - Der Datentest zur Reihenfolge (`tests/test_data.py`, höchstens 1 von 10'000 Schweizer Abschnitten rückwärts)
    zeigt dasselbe Muster: pro Monat 0.05 bis 0.5 von 10'000, im Mai 2026 1.1 und im Juni 2026 1.5. Er läuft jetzt pro
    Monat und führte Mai und Juni zuerst mit einer eigenen Obergrenze von 2 von 10'000 (Entscheid Haonan); im Review
    ersetzt (Eintrag 2026-11-10).
- **(Halte) gehalten.** Jede Schweizer `BPUIC` des Zeitraums steht im Schnappschuss vom 2026-10-05, auch ausserhalb
  von Zürich; es fehlt kein Halt. Die Vorprüfung in PR #27 (Aigle-Hôpital) betraf keinen Halt in den Bahndaten.
- **Status in `docs/assumptions.md`:** A3 «gestützt», Evidenz «hoch» (für den Kanton Zürich); A4 «teilweise»,
  Evidenz «mittel» (10 von 12 Monaten). Die Tabelle ist neu sortiert.
- **Entscheidung (Haonan, 2026-11-08, Vorschlag des Agenten übernommen):** Die Rangliste bleibt auf den Abschnitten
  nach `ZEILE`; Abschnitte mit rückwärts laufender Soll-Zeit verwirft `sections` schon. Die Häufung im Mai und Juni
  2026 (S7 bei Zürich Flughafen) wird bei A5 («Gleicher Weg») geprüft, weil sie nach geänderten Laufwegen aussieht.

## 2026-11-08 — KI-Einsatz: Issue #30

- **Aufgabe:** zwölf Monate laden, A3, A4 und die Halte im Schnappschuss prüfen, Zeitraum festlegen.
- **Mine:** das Issue mit den drei Erwartungen (schwagia); die Entscheide (Haonan): `SLOID`-Korrektur im selben PR;
  Zeitraum als Monate Juli 2025 bis Juni 2026 mit Beginn am 13.7.; Hypothese vor dem Laden gepusht; Platz für den
  Download (ZIP September 2026 gelöscht, Neustart des Rechners); Mai und Juni 2026 im Datentest als bekannter Befund
  mit Obergrenze statt einer Prüfung über den ganzen Zeitraum, die die zwei Monate verdeckt hätte; die Entscheidung im
  Befund (Vorschlag des Agenten übernommen).
- **Delegated:** Claude Code hat den Hypothesen-Eintrag aus dem Issue, `period.py`, die Korrektur in `load.py` mit
  Test, die Anpassung von `tests/test_build.py`, das Notebook 06, die Beschreibung der Widersprüche, die Einträge in
  `assumptions.md` und diese Einträge geschrieben. Entscheide des Agenten: wie gezählt wird (im Hypothesen-Eintrag,
  vor dem Lauf); die Prüfung «Halte» über alle Schweizer `BPUIC`, weil der Kanton eines fehlenden Halts nicht
  bekannt ist; `tests/test_build.py` setzt den Zeitraum auf September 2026, weil die Tests sonst vom Zeitraum in
  `period.py` abhängen; die Datentests prüfen Lücken nur im Zeitraum (im Ordner liegen weiter die Tage vom September
  2026 für die Notebooks 03 bis 05) und die Reihenfolge pro Monat, weil die Abfrage über den ganzen Zeitraum mehr als
  10 GB Platz auf der Festplatte brauchte und mit «No space left on device» abbrach; der Vorschlag zur Entscheidung.
- **Prüfung:** Der neue Test in `tests/test_load.py` schlägt mit dem alten `load` fehl und läuft mit der Korrektur
  durch. Die Tage je Monat stimmen mit den Dateilisten der Archive überein (19 im Juli, sonst Kalendertage). Tests,
  `ruff` und `marimo check` laufen durch.
- **Übernommen/verworfen:** Nicht übernommen: die Widersprüche nach dem Befund nur zwischen Schweizer Halten zu
  zählen; das hätte die Regel an das Ergebnis angepasst. Die Aufteilung steht nur beschreibend im Befund.

## 2026-11-10 — Entscheidung: A4-Widersprüche sind meist Umleitungen, Datentest ohne eigene Obergrenze (Review PR #31)

Anlass: zwei Fragen von schwagia im Review. Gerechnet nach dem Befund, beschreibend, in `notebooks/06_zwoelf_monate.py`
(Abschnitt «A4: Widersprüche und Abschnitte»); keine neue Erwartung, darum keine Hypothese.

- **Befund:** Die Widersprüche sind fast alle Umleitungen. Beispiel S7 Winterthur–Rapperswil am 14.6.2026: Zürich
  Flughafen (Soll 10:27) steht als zusätzlicher Halt in der Fahrt, die ausgelassenen Halte Kloten (10:24) und Kloten
  Balsberg (10:26) bleiben als ausgefallene Zeilen dahinter stehen. Von den 1'316 rückwärts laufenden Schritten
  zwischen zwei Halten im Kanton Zürich haben 1'306 eine ausgefallene Zeile (im ganzen Zeitraum 2'351 von 4'614).
  `sections` bildet über ausgefallene Halte keinen Abschnitt; die übrigen Abschnitte dieser Fahrten folgen dem
  gefahrenen Weg. Von 7'510'318 Zürcher Abschnittsfahrten liegen 1'225 an einem solchen Schritt, davon 22 an einem
  Schritt ohne ausgefallene Zeile (3 von 1 Mio.); nur diese 22 könnten in falscher Reihenfolge gebildet sein.
- **Entscheidung (Haonan, Vorschlag des Agenten übernommen):** `sections` bleibt, wie es ist. Fahrten mit Widerspruch
  auszuschliessen würde 15'383 Zürcher Abschnittsfahrten entfernen, fast nur die umgeleiteten S7-Fahrten im Mai und
  Juni und damit gerade gestörte Fahrten, um 22 möglicherweise falsche zu vermeiden. Die Prüfung bei A5 («Gleicher
  Weg») bleibt.
- **Entscheidung (Haonan, Vorschlag des Agenten übernommen):** Der Datentest zur Reihenfolge hat für jeden Monat
  dieselbe Grenze von 1 von 10'000. Die eigene Obergrenze von 2 von 10'000 für Mai und Juni war erst nach dem Befund
  festgelegt und hätte den Test an das Ergebnis angepasst. Mai und Juni 2026 sind jetzt als erwarteter Fehlschlag
  markiert (`xfail`, `strict`), mit Verweis auf diesen Eintrag. Läuft einer der beiden Monate wieder durch, wird der
  Test rot; liegt ein anderer Monat über der Grenze, ebenfalls. Eine weitere Ausnahme gibt es nur mit Log-Eintrag
  und Review. Die Prüfung «eine Fahrt hat einen Betreiber und eine Linie» ist ein eigener Test, damit die Markierung
  sie nicht verdeckt.
- **Status A4:** bleibt «teilweise», Evidenz «mittel»; ergänzt, dass die Widersprüche meist Umleitungen sind.

## 2026-11-10 — KI-Einsatz: Review PR #31

- **Mine:** die Fragen im Review (schwagia); die beiden Entscheide (Haonan).
- **Delegated:** Claude Code hat die Zählungen, den Abschnitt im Notebook 06, die Änderung in `tests/test_data.py`,
  diese Einträge und die Antworten im Review geschrieben. Entscheid des Agenten: als Grenze für «möglicherweise
  falsch» gilt ein Abschnitt, dessen Halt A oder B an einem rückwärts laufenden Schritt ohne ausgefallene Zeile liegt.
- **Prüfung:** Die Zahlen im Notebook stimmen mit einer getrennten Zählung pro Monat überein. Mit der alten Grenze
  wären Mai und Juni rot; mit `xfail` laufen sie als erwarteter Fehlschlag, alle anderen Monate durch. Tests, `ruff`
  und `marimo check` laufen durch.

## 2026-11-10 — Hypothese: Rangliste mit Referenzwert je Soll-Fahrzeit (Issue #23, vor der Analyse notiert)

Anlass: Entscheidung zu Issue #18 (A7 widerlegt, die rohe Rangliste bevorzugt kurze Abschnitte). Basis: 13.7.2025 bis
30.6.2026 (`period.py`, Beginn laut Eintrag vom 2026-11-08), Abschnittsfahrten aus `uv run build`
(`sections.sections`, Regeln wie #14), beide Halte im Kanton Zürich laut Schnappschuss vom 2026-10-05.

- **Erwartung (schwagia, im Issue):**
  - (a) In der rohen Top 10 haben mindestens 4 Abschnitte eine Soll-Fahrzeit von höchstens 2 Minuten, in der Top 10
    mit Referenzwert höchstens 2.
  - (b) Höchstens 5 der Abschnitte aus der rohen Top 10 stehen auch in der Top 10 mit Referenzwert.
- **Regeln aus dem Issue und aus #14 und #18:**
  - Abschnitt = Paar (Halt A, Halt B), je Richtung getrennt. In die Rangliste kommt ein Abschnitt mit mindestens 20
    gemessenen Fahrten im Zeitraum (vorläufig wie #14, bis «Regeln festlegen» sie neu setzt). Rang nach Mittelwert,
    `rank()`, absteigend.
  - Roh: Mittel der Streckenverspätung je Abschnitt. Mit Referenzwert: von jeder Abschnittsfahrt wird das Mittel
    ihrer Klasse der Soll-Fahrzeit abgezogen, dann gemittelt. Klassen 1, 2, 3, 4, 5 und mehr Minuten; die
    Klassenmittel über alle Zürcher Abschnittsfahrten desselben Zeitraums.
  - Soll-Fahrzeit eines Abschnitts in den Tabellen und für (a): Median über seine Fahrten (wie #18).
- **Ergänzt vom Agenten (im Review zu bestätigen):** Fahrten mit 0 Minuten Soll-Fahrzeit (Ankunft B in derselben
  Minute wie Abfahrt A) kamen in der Woche von #18 nicht vor. Kommen sie im Zeitraum vor, bilden sie eine eigene
  Klasse 0 mit eigenem Mittel, statt mit der Klasse 1 vermischt zu werden; ihre Anzahl steht im Befund. Für (a)
  zählen sie zu «höchstens 2 Minuten».

## 2026-11-10 — Entscheidung: Raum (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Die Rangliste umfasst den Kanton Zürich; ein Abschnitt zählt, wenn beide
  Halte im Kanton liegen (Kanton aus dem festen Schnappschuss der Haltestellenliste). Bisher war der Kanton Zürich nur
  für einzelne Auswertungen gesetzt (Hypothese zu Issue #14, Befund zu Issue #30), nicht als Raum der Rangliste.
- **Betreiber mit tiefer `REAL`-Abdeckung:** Der Eintrag vom 2026-10-05 (H1) liess offen, ob LEB, MBC und ZB
  ausgeschlossen oder separat ausgewiesen werden. Beides entfällt: Laut Team fahren LEB, MBC und ZB nicht im Kanton
  Zürich, ein Ausschluss ist nicht nötig.
- **Alternativen:** keine erwogen.
- **Begründung (Team):** Der Kanton Zürich hat das dichteste S-Bahn-Netz der Schweiz mit dem Knoten Zürich HB, also
  viele kurze Abschnitte, auf denen Verspätungen entstehen und verschwinden. Zwölf Monate bleiben lokal rechenbar. Die
  Region ist in Issue #14 und #30 geprüft: In jedem Monat sind über 99 % der Ankünfte und Abfahrten `REAL` (Befund zu
  Issue #30).

## 2026-11-10 — Entscheidung: Zeitraum (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** 1.8.2025 bis 31.7.2026: zwölf volle Monate ohne fehlende Tage (365 Tage),
  jede Jahreszeit genau einmal, mit dem Fahrplanwechsel vom 14.12.2025. Fahrplan 2025 vom 1.8. bis 13.12.2025
  (135 Tage), Fahrplan 2026 vom 14.12.2025 bis 31.7.2026 (230 Tage).
- **Alternativen:**
  - 13.7.2025 bis 30.6.2026 (Entscheidung zu Issue #30, zurzeit in `period.py`): verworfen, weil der 1. bis 12.7.2025
    fehlen.
  - 1.8.2025 bis 30.6.2026: verworfen, weil dann der Juli ganz fehlt.
- **Umsetzung in `period.py`:** Issue #33. Bis dahin rechnen `uv run build` und `sections` mit 13.7.2025 bis
  30.6.2026.
- **Abweichung vom Issue:** Das Issue verlangte, den Zeitraum 13.7.2025 bis 30.6.2026 aus Issue #30 zu übernehmen.

## 2026-11-10 — Entscheidung: Richtung (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** A→B und B→A sind verschiedene Abschnitte.
- **Alternative:** beide Richtungen zusammenlegen, verworfen, weil die Unterschiede zwischen den Richtungen
  verschwinden.
- **Begründung:** In der ersten Rangliste unterschieden sich die Richtungen deutlich (Befund zu Issue #14: Thalwil →
  Zürich Enge +1.09 min, Zürich Enge → Thalwil +0.74 min). Massnahmen wie Fahrzeitreserven gelten je Richtung.

## 2026-11-10 — Entscheidung: Positiver Zuwachs (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Pro Abschnitt zählt das Mittel der Streckenverspätung nach Referenzwert
  je Soll-Fahrzeit (A7, berechnet in Issue #23). Ist das Mittel positiv, trägt der Abschnitt Mittel × Fahrten bei. Das
  Total des positiven Verspätungszuwachses ist die Summe über alle Abschnitte mit positivem Mittel; der Anteil der
  Top 10 bezieht sich auf dieses Total.
- **Alternative:** pro Fahrt nur positive Werte zählen, verworfen, weil zufälliges Rauschen dann auch auf neutralen
  Abschnitten als Zuwachs erscheint.
- Für die Halte gilt der Referenzwert je Soll-Haltezeit (A8); er bleibt offen und gehört nicht zu Issue #23.

## 2026-11-10 — Entscheidung: Hauptkennzahl (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Die Rangliste ordnet absolut, nach Minuten Zuwachs im ganzen Zeitraum
  (Mittel × Fahrten).
- **Alternativen:** pro Fahrt oder pro Streckenkilometer als Hauptkennzahl. Beide kommen als Begleitspalten dazu, weil
  die absolute Rangliste sonst nur Volumen und Länge abbilden könnte. Ob sie das tut, prüft später der Vergleich mit
  der Baseline «sortiert nach Zugzahl».
- **Begründung:** Die Aufgabenstellung fragt nach dem grössten Netzeffekt.

## 2026-11-10 — Entscheidung: Systematisch (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016; Intervall und Mindestzahl nach Review Hn1016 korrigiert):**
  - Mindestzahl: Bewertet wird ein Abschnitt mit mindestens 100 gemessenen Fahrten und mindestens 30 Betriebstagen mit
    Messung im Zeitraum, in einem Zeitfenster mit mindestens 20 Betriebstagen mit Messung. Die Mindestzahlen sind
    vorläufig, bis A10 («Genug Fahrten») geprüft ist.
  - Schwelle: Pro Abschnitt und Betriebstag wird ein Tagesmittel der Streckenverspätung gebildet, das
    95-%-Konfidenzintervall des Mittels über die Tagesmittel gerechnet. Verstärker, wenn das Intervall ganz über 0
    liegt und das Mittel mindestens 0.25 min beträgt; Absorber, wenn es ganz unter 0 liegt und das Mittel höchstens
    −0.25 min beträgt; sonst neutral.
- **Begründung der Schwelle (Review Hn1016):** Fahrten am selben Tag sind nicht unabhängig, eine Störung trifft viele
  Züge. Über Fahrten gerechnet wäre das Intervall bei Hunderten Fahrten zu schmal, und fast jeder Abschnitt wäre
  Verstärker oder Absorber. Die 0.25 min verlangen einen praktisch relevanten Effekt.
- **Begründung der Mindestzahl:** Hn1016 hat in Issue #32 kommentiert (aus Notebook 07 zu Issue #23): Mit der
  vorläufigen Mindestzahl von 20 Fahrten aus Issue #14 kommen über ein Jahr 411 Zürcher Abschnitte in die Rangliste,
  und etwa die Hälfte der Top 10 hat nur 23 bis 122 Fahrten mit seltenen Haltemustern (z. B. Extrazüge, S7 ohne
  Zwischenhalt, Nacht-S-Bahn). Die 20 Fahrten waren für eine Woche gedacht. 100 Fahrten im Jahr sind im Mittel rund
  zwei pro Woche, darunter gibt es keinen regelmässigen Verkehr. Die Betriebstage braucht das Intervall über Tage.
  Die 100 wurden festgelegt, nachdem die beschreibende Top 10 aus Issue #23 bekannt war (Kommentar Hn1016 in
  Issue #32), vor der Interpretation, aber nicht ohne Blick auf ein Ergebnis.
- **Alternativen:**
  - Intervall über Fahrten: verworfen, siehe Begründung der Schwelle.
  - Bootstrap über Tage: erwogen, verworfen, weil das Tagesmittel einfacher ist und denselben Punkt behandelt.
  - Nur eine feste Schwelle (z. B. Mittel > 0.1 min): verworfen, weil sie allein nicht von der Zahl der Messungen
    abhängt. Die 0.25 min gelten darum nur zusätzlich zum Intervall.
  - Mindestzahl pro Zeitfenster in Fahrten (20 Fahrten, so im ersten Stand dieses Eintrags): ersetzt durch
    Betriebstage, weil das Intervall über Tage gerechnet wird.

## 2026-11-10 — Entscheidung: Zeitfenster (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016), vorläufig bis A10:** Zeitfenster nach der Soll-Abfahrt an A.
  - Tageszeit: Morgenspitze 6–9 Uhr, Tag 9–16, Abendspitze 16–19, Abend/Nacht 19–6.
  - Wochentag: Montag–Freitag und Samstag/Sonntag.
  - Jahreszeit, meteorologisch: Winter Dez–Feb, Frühling Mär–Mai, Sommer Jun–Aug, Herbst Sep–Nov.
  - Fahrplan: 2025 (bis 13.12.2025) und 2026.
- **Alternativen:** keine erwogen.

## 2026-11-10 — Entscheidung: Stabilität (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Die Rangliste gilt als stabil, wenn
  - die Spearman-Rangkorrelation zwischen den beiden Fahrplänen mindestens 0.7 beträgt und mindestens 7 der Top 10 in
    beiden vorkommen, und
  - über 20 Paare zufälliger 4-Wochen-Fenster der Median der Korrelation mindestens 0.7 beträgt.
- Hier wird nur die Schwelle festgelegt. Die Erwartung und wie die Fenster gezogen werden, gehören ins Paket
  Stabilitätsprüfung.
- **Alternativen:** keine erwogen.

## 2026-11-10 — Entscheidung: Wert oder Grund (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Jeder Abschnitt und Halt bekommt einen Wert oder einen genannten Grund,
  warum er nicht bewertet wird («nie gemessen», «zu wenige Fahrten»). Nichts fällt still weg. Bisher war nur der Grund
  «nie gemessen» entschieden (Log 2026-10-25).
- **Alternativen:** keine erwogen.

## 2026-11-10 — Entscheidung: Schwelle 80 % `REAL` (Issue #32)

- **Entscheidung (Team: schwagia, Hn1016):** Die Schwelle aus dem Log vom 2026-10-25 bleibt: Die Rangliste wird mit
  und ohne Abschnitte unter 80 % `REAL` verglichen.
- **Alternative:** die Schwelle streichen, weil im Kanton Zürich über 99 % der Ankünfte und Abfahrten `REAL` sind
  (Befund zu Issue #30). Verworfen, weil erst der Vergleich mit und ohne Schwelle belegt, dass sie nichts verändert.

## 2026-11-10 — KI-Einsatz: Issue #32

- **Aufgabe:** die Regeln für die Rangliste in den One-Pager und in je einen Log-Eintrag übernehmen, ohne Code.
- **Mine:** das Issue; alle Entscheide (schwagia, Hn1016): Raum, Zeitraum, Durchfahrten als Punkt (Verweis auf die
  Entscheidung zu Issue #24), Richtung, positiver Zuwachs, Hauptkennzahl, Systematisch, Zeitfenster, Stabilität, Wert
  oder Grund, Schwelle 80 % `REAL`, je mit Alternativen und Begründung; was offen bleibt (A8, A6, Hauptleserin); die
  Korrekturen am Plan (schwagia): Punkt «positiver Zuwachs» meint den Referenzwert je Soll-Fahrzeit (A7, Issue #23),
  nicht A8; zum Raum nur Alternativen aus dem Log; die Alternative zur Schwelle 80 % `REAL`; die Begründungen zu Raum
  und Mindestzahl (Kommentar Hn1016 in Issue #32).
  Nach Review Hn1016 (Entscheide des Teams): das Konfidenzintervall über Tagesmittel statt über Fahrten, mit
  mindestens ±0.25 min für Verstärker und Absorber; die Mindestzahl mit mindestens 30 Betriebstagen im Zeitraum und
  20 Betriebstagen pro Zeitfenster statt 20 Fahrten; der Satz, dass die 100 nach Kenntnis der beschreibenden Top 10
  aus Issue #23 festgelegt wurden.
- **Delegated:** Claude Code hat den Plan, die Änderungen im One-Pager und diese Einträge geschrieben, aus den Vorgaben
  des Teams. Entscheide des Agenten: Gliederung der Einträge (ein Eintrag pro Regel), die Tageszahlen je Fahrplan im
  Eintrag «Zeitraum» (nachgerechnet), der Hinweis, dass `period.py` bis Issue #33 den alten Zeitraum setzt.
- **Prüfung:** Im One-Pager steht unter «Was» und «Wie» keiner der Punkte aus dem Issue mehr als offen; offen sind nur
  A8, A6 und die Hauptleserin. Jeder Verweis im One-Pager hat einen Eintrag mit diesem Titel. Kein Code geändert.
  `ruff` läuft durch, die Tests ausser `tests/test_data.py` ebenfalls (34). Die Datentests scheitern lokal (23),
  weil auf diesem Rechner nur die Tagesdateien vom September 2026 gebaut sind, nicht die zwölf Monate aus
  `period.py`; mit diesem PR hat das nichts zu tun, er ändert nur `docs/`.
- **Übernommen/verworfen:** Verworfen im Plan: den Punkt «positiver Zuwachs» auf den Referenzwert je Soll-Haltezeit
  (A8) zu beziehen (Korrektur schwagia, siehe «Mine»); zum Raum die Alternative «ganzes Netz» zu nennen, weil sie
  nicht im Log steht.

## 2026-11-10 — Hypothese: Zeitraum August 2025 bis Juli 2026, A3 und A4 im Juli 2026 (Issue #33, vor der Analyse notiert)

Anlass: Entscheidung zum Analysezeitraum in Issue #32 (1.8.2025 bis 31.7.2026: zwölf volle Monate ohne fehlende
Tage, jede Jahreszeit genau einmal, Fahrplanwechsel vom 14.12.2025 enthalten). Neu dazu kommt nur Juli 2026; die
Monate August 2025 bis Juni 2026 sind im Befund vom 2026-11-08 (#30) schon geprüft. Gezählt wie dort
(`notebooks/06_zwoelf_monate.py`, Hypothese vom 2026-11-08).

- **Erwartung (schwagia, im Issue):**
  - Im Archiv fehlt kein Tag des Zeitraums; `uv run build` gibt keine Warnung über fehlende Tage aus.
  - (A3) Der `REAL`-Anteil im Kanton Zürich liegt im Juli 2026 über 99 %.
  - (A4) Im Juli 2026 laufen höchstens 1 von 10'000 Schweizer Abschnitten in der Soll-Zeit rückwärts (Grenze des
    Datentests in `tests/test_data.py`). Liegt der Monat darüber, kommt er als bekannter Befund mit Begründung im Log
    zu Mai und Juni 2026 (`KNOWN_BACK_IN_TIME`).

## 2026-11-10 — Befund: Zeitraum August 2025 bis Juli 2026, A3 und A4 im Juli 2026 (Issue #33)

Gerechnet nach der Hypothese oben (Commit `bc33848`, gepusht vor dem Laden und Zählen), gezählt wie in
`notebooks/06_zwoelf_monate.py` (A3) und im Datentest zur Reihenfolge (`quality.trip_structure`, A4). `period.py` setzt
August 2025 bis Juli 2026; `uv run build` hat Juli 2026 geladen und die Abschnitte für den neuen Zeitraum gebaut.

- **Reihenfolge (Review PR #35, schwagia):** Das ZIP von Juli 2026 wurde schon vor dem Hypothesen-Commit geladen
  (Manifest 18:50 UTC, also 19:50; Commit 19:54:03), direkt über `sbb_delays.download`, nicht über `uv run build`;
  dabei wurde nichts geöffnet oder gezählt. `period.py` und der erste Lauf von `uv run build` kamen nach dem Commit:
  Die Tagesdateien von Juli 2026 sind zwischen 19:54:23 und 19:56:35 geschrieben. Dieser Lauf und ein zweiter brachen
  beim Schritt `sections` mit «No space left on device» ab; gezählt wurde erst nach dem dritten Lauf.
- **Fehlende Tage: gehalten.** `uv run build` gibt keine Warnung aus; der Datentest verlangt neu, dass die Daten am
  1.8.2025 beginnen und am 31.7.2026 enden, und läuft durch (365 Tage).
- **(A3) gehalten.** Juli 2026: 99.37 % `REAL` im Kanton Zürich (1'352'797 Ankünfte und Abfahrten an 31 Tagen),
  Erwartung über 99 %.
- **(A4) gehalten, knapp.** Juli 2026: 456 von 4'995'800 Schweizer Abschnitten laufen in der Soll-Zeit rückwärts,
  0.91 von 10'000 (Grenze 1). Juli 2026 kommt darum nicht in `KNOWN_BACK_IN_TIME`. Zum Vergleich die übrigen Monate:
  August 2025 bis April 2026 0.05 bis 0.52, Mai 2026 1.06, Juni 2026 1.49 (beide weiter als bekannter Befund markiert).
  - Was die 456 sind (Review PR #35, beschreibend, nach dem Befund gezählt wie in Notebook 06, Abschnitt «A4:
    Widersprüche und Abschnitte», auf Juli 2026 eingeschränkt, nicht im Notebook): nicht dieselben Umleitungen wie im
    Mai und Juni. 417 der 456 Schritte haben eine ausgefallene Zeile; 331 davon sind IR Voralpen-Express (SOB)
    zwischen Rotkreuz und Küssnacht am Rigi, 62 RE33 Lancy-Pont-Rouge → Genève-Aéroport, beide ausserhalb des
    Kantons. Die 39 ohne ausgefallene Zeile liegen fast alle bei der RBS (S8 um Bern).
  - Im Kanton Zürich: 20 Schritte zwischen zwei Zürcher Halten, alle 20 mit ausgefallener Zeile (10 davon S7 Zürich
    Flughafen → Kloten, 8 S12 ab Zürich Oerlikon). Von 631'708 Zürcher Abschnittsfahrten im Juli liegen 20 an einem
    solchen Schritt, keine an einem Schritt ohne ausgefallene Zeile. Die Begründung aus dem Eintrag zu PR #31
    (`sections` bleibt unverändert) gilt damit auch für Juli 2026.
- **Abschnittsfahrten im Kanton Zürich** (beide Halte im Kanton, aus `uv run build`): 7'739'652 im Zeitraum, davon
  631'708 im Juli 2026. Für 13.7.2025 bis 30.6.2026 waren es 7'510'318 (Eintrag vom 2026-11-10 zu PR #31).
- **Status in `docs/assumptions.md`:** A3 bleibt «gestützt», A4 bleibt «teilweise»; beide mit Verweis auf diesen
  Eintrag.

## 2026-11-10 — KI-Einsatz: Issue #33

- **Aufgabe:** `period.py` auf August 2025 bis Juli 2026 setzen, Juli 2026 laden und prüfen.
- **Mine:** das Issue mit den Erwartungen (schwagia), der Zeitraum (Team, Issue #32); Hypothese vor dem Laden und Zählen gepusht;
  Platz für den Bau (Haonan): ZIP und Tagesdateien vom Juli 2025 und das alte Abschnitts-File gelöscht, weil sie
  nicht mehr im Zeitraum liegen, und Neustart des Rechners, nachdem `uv run build` zweimal mit «No space left on
  device» abbrach.
- **Delegated:** Claude Code hat den Hypothesen-Eintrag aus dem Issue, die Änderung in `period.py` und
  `tests/test_data.py`, die Zählungen und diese Einträge geschrieben, dazu im One-Pager den Satz zum Zeitraum
  nachgeführt (er nannte noch den alten Zeitraum in `period.py`, Stand PR #34).
- **Prüfung:** Tests (A4-Datentest pro Monat, Mai und Juni als erwarteter Fehlschlag), `ruff` und `marimo check`
  laufen durch. Die Zahl der Tage stimmt mit dem Kalender überein (365).

## 2026-11-10 — Hypothese, Nachtrag: Rangliste mit Referenzwert, zweiter Lauf (Issue #23, vor dem zweiten Lauf notiert)

Anlass: Der Zeitraum ist neu 1.8.2025 bis 31.7.2026 (Issue #33), die Mindestzahl ist neu festgelegt (Eintrag
«Systematisch», Issue #32), und schwagia hat im Issue #23 verlangt, erst auf den neuen Daten zu rechnen. Die Hypothese
vom 2026-11-10 oben (Commit `f9e690f`) nennt noch den alten Zeitraum und die Mindestzahl 20.

- **Was schon bekannt ist (erster Lauf, nach `f9e690f`):** Notebook 07 lief einmal auf 13.7.2025 bis 30.6.2026 mit
  mindestens 20 Fahrten. Klassenmittel 0 min +2.39 (22 Fahrten), 1 min +0.22, 2 min −0.13, 3 min −0.53, 4 min −0.71,
  5+ min −0.78; 411 Abschnitte. (a) roh 3 Abschnitte mit höchstens 2 Minuten (Erwartung mindestens 4), mit
  Referenzwert 0 (Erwartung höchstens 2); (b) 7 Abschnitte in beiden Top 10 (Erwartung höchstens 5). Etwa die Hälfte
  beider Top 10 waren seltene Haltemuster mit 23 bis 122 Fahrten (Kommentar in Issue #32). Die Mindestzahl 100 wurde
  in Kenntnis dieses Laufs festgelegt (Eintrag «Systematisch»). Der zweite Lauf ist nicht gerechnet.
- **Erwartung:** unverändert (a) und (b) aus dem Issue, nicht an den ersten Lauf angepasst.
- **Regeln für den zweiten Lauf:**
  - Zeitraum 1.8.2025 bis 31.7.2026 (`period.py`).
  - In die Rangliste kommt ein Abschnitt mit mindestens 100 gemessenen Fahrten und mindestens 30 Betriebstagen mit
    Messung im Zeitraum (Eintrag «Systematisch») statt mindestens 20 Fahrten.
  - Rang nach der Hauptkennzahl aus Issue #32 (Eintrag «Hauptkennzahl», Entscheid Haonan): Minuten Zuwachs im ganzen
    Zeitraum, Mittel × Fahrten, statt nach dem Mittelwert wie in #14. Roh: Mittel der Streckenverspätung × Fahrten.
    Mit Referenzwert: Mittel nach Abzug des Klassenmittels × Fahrten (Eintrag «Positiver Zuwachs»). Das Mittel pro
    Fahrt steht als Begleitspalte daneben; pro Streckenkilometer fehlt, weil die Zuordnung zu data.sbb.ch offen ist
    (A6).
  - Sonst wie in der Hypothese oben: Richtungen getrennt, Klassen 0, 1, 2, 3, 4, 5 und mehr Minuten, Klassenmittel
    über alle Zürcher Abschnittsfahrten des Zeitraums, Soll-Fahrzeit eines Abschnitts als Median.
- **Entscheide des Agenten (im Review zu bestätigen):**
  - Die Erwartungen (a) und (b) werden an den Top 10 nach der Hauptkennzahl geprüft. Geschrieben wurden sie für
    Ranglisten nach dem Mittelwert; der Befund sagt das dazu.
  - Verstärker und Absorber (Intervall über Tagesmittel, Eintrag «Systematisch») werden hier nicht bestimmt; das
    gehört zum Pipeline-Schritt.
  - Der Befund nennt beide Läufe, damit sichtbar bleibt, was der Wechsel von Zeitraum, Mindestzahl und Kennzahl
    verändert.

## 2026-11-10 — Befund: Rangliste mit Referenzwert je Soll-Fahrzeit (Issue #23)

Berechnet in `notebooks/07_rangliste_referenzwert.py` nach der Hypothese (Commit `f9e690f`) und dem Nachtrag (Commit
`0563070`, gepusht vor dem zweiten Lauf). Basis: 7'739'652 Abschnittsfahrten im Kanton Zürich, 1.8.2025 bis
31.7.2026; 394 Abschnitte mit mindestens 100 Fahrten und 30 Betriebstagen.

**Klassenmittel der Streckenverspätung je Soll-Fahrzeit (min)**

| Soll-Fahrzeit | Fahrten | Mittel | Median | Mittel #18 (eine Woche) |
|---|---|---|---|---|
| 0 min | 22 | +2.39 | +1.90 | – |
| 1 min | 546'012 | +0.22 | +0.30 | +0.24 |
| 2 min | 1'831'986 | −0.13 | −0.13 | −0.11 |
| 3 min | 2'426'507 | −0.53 | −0.53 | −0.53 |
| 4 min | 1'257'612 | −0.71 | −0.73 | −0.71 |
| 5 min und mehr | 1'677'513 | −0.78 | −0.83 | −0.79 |

**Top 10 roh, nach Minuten Zuwachs im Zeitraum (Mittel × Fahrten)**

| Rang | Abschnitt | Fahrten | Soll-Fahrzeit | Mittel pro Fahrt | Zuwachs (min) |
|---|---|---|---|---|---|
| 1 | Zürich Oerlikon → Zürich Hardbrücke | 73'486 | 4 | 0.25 | 18'640 |
| 2 | Zürich HB → Zürich Wiedikon | 41'688 | 2 | 0.45 | 18'565 |
| 3 | Zürich Oerlikon → Glattbrugg | 29'489 | 2 | 0.55 | 16'199 |
| 4 | Gibswil → Fischenthal | 10'926 | 1 | 1.45 | 15'813 |
| 5 | Adliswil → Sihlau | 23'984 | 1 | 0.60 | 14'305 |
| 6 | Zürich Enge → Zürich Wiedikon | 41'117 | 1 | 0.35 | 14'286 |
| 7 | Zürich Altstetten → Zürich Hardbrücke | 42'553 | 2 | 0.33 | 14'169 |
| 8 | Zürich HB → Zürich Oerlikon | 75'748 | 5 | 0.18 | 13'939 |
| 9 | Thalwil → Zürich Enge | 13'398 | 6 | 1.00 | 13'424 |
| 10 | Pfungen → Winterthur Wülflingen | 14'671 | 2 | 0.89 | 13'012 |

**Top 10 mit Referenzwert, nach Minuten Zuwachs im Zeitraum (Mittel nach Abzug des Klassenmittels × Fahrten)**

| Rang | Abschnitt | Fahrten | Soll-Fahrzeit | Mittel pro Fahrt | Zuwachs (min) |
|---|---|---|---|---|---|
| 1 | Zürich HB → Zürich Oerlikon | 75'748 | 5 | 0.94 | 70'872 |
| 2 | Zürich Oerlikon → Zürich Hardbrücke | 73'486 | 4 | 0.89 | 65'570 |
| 3 | Zürich Flughafen → Zürich Oerlikon | 58'589 | 4 | 0.82 | 47'814 |
| 4 | Effretikon → Dietlikon | 36'704 | 4 | 0.84 | 30'857 |
| 5 | Zürich HB → Zürich Wiedikon | 41'688 | 2 | 0.71 | 29'644 |
| 6 | Winterthur → Stettbach | 26'710 | 11 | 0.99 | 26'406 |
| 7 | Zürich HB → Zürich Hardbrücke | 128'172 | 2 | 0.19 | 24'095 |
| 8 | Thalwil → Zürich Enge | 13'398 | 6 | 1.78 | 23'829 |
| 9 | Uster → Zürich Stadelhofen | 27'321 | 11 | 0.87 | 23'694 |
| 10 | Zürich Stadelhofen → Stettbach | 56'560 | 4 | 0.39 | 22'338 |

- **Klassenmittel:** wie in #18. Über das ganze Jahr weicht keine Klasse um mehr als 0.02 min von der einen Woche ab;
  das Mittel sinkt von +0.22 (1 min) auf −0.78 (5 min und mehr). Die Klasse 0 hat 22 Fahrten auf fünf Abschnitten,
  je 2 bis 8 Fahrten.
- **(a) gehalten.** In der rohen Top 10 haben 7 Abschnitte eine Soll-Fahrzeit von höchstens 2 Minuten (Erwartung
  mindestens 4), in der Top 10 mit Referenzwert 2 (Erwartung höchstens 2, genau an der Grenze).
- **(b) gehalten.** 4 Abschnitte stehen in beiden Top 10 (Erwartung höchstens 5): Zürich Oerlikon → Zürich
  Hardbrücke, Zürich HB → Zürich Wiedikon, Zürich HB → Zürich Oerlikon, Thalwil → Zürich Enge.
- **Erster Lauf zum Vergleich** (13.7.2025 bis 30.6.2026, mindestens 20 Fahrten, Rang nach Mittelwert; Zahlen im
  Nachtrag): (a) roh 3 (nicht gehalten), mit Referenzwert 0 (gehalten); (b) 7 (nicht gehalten). Das alte
  Abschnitts-File ist gelöscht, der erste Lauf lässt sich aus dem Repository nur mit dem alten Zeitraum und dem
  Notebook-Stand von damals wiederholen (nicht committet).
- **Grenzen:**
  - Zwischen den Läufen haben sich Zeitraum, Mindestzahl und Kennzahl geändert. Die Erwartungen waren für Ranglisten
    nach dem Mittelwert geschrieben; nach Mittel × Fahrten bestimmen die viel befahrenen Abschnitte um Zürich HB und
    Oerlikon die Top 10. «Gehalten» ist darum nicht mit dem ersten Lauf vergleichbar. Was davon die Kennzahl und was
    die Mindestzahl bewirkt, ist nicht getrennt.
  - Der Zuwachs mit Referenzwert ist relativ: Abgezogen wird das Mittel aller Zürcher Abschnittsfahrten derselben
    Klasse, die Summe über alle Fahrten ist null. Das Total des positiven Zuwachses (1'675'940 min auf 213
    Abschnitten, Top 10 davon 21.8 %; roh 528'437 min auf 100 Abschnitten, Top 10 28.8 %) heisst «mehr Verspätung
    als ein durchschnittlicher Abschnitt gleicher Soll-Fahrzeit», nicht gemessene Minuten Zuwachs.
  - Rang 7 mit Referenzwert, Zürich HB → Zürich Hardbrücke, hat 0.19 min pro Fahrt, unter den 0.25 min für einen
    Verstärker (Eintrag «Systematisch»); der Rang kommt von 128'172 Fahrten. Verstärker und Absorber sind hier nicht
    bestimmt.
  - Die seltenen Haltemuster aus dem ersten Lauf fehlen: Der kleinste Abschnitt in beiden Top 10 hat 10'926 Fahrten.
  - Keine Prüfung der Stabilität, keine Zeitfenster, keine Ursache (laut Issue nicht Teil davon).
- **Entscheidung (Haonan, 2026-11-10, Vorschlag des Agenten übernommen):** Der Referenzwert je Soll-Fahrzeit gilt für
  die weitere Arbeit, mit den Regeln aus Issue #32. Ob die Rangliste vor allem Volumen abbildet, prüft der Vergleich
  mit der Baseline «sortiert nach Zugzahl» (Eintrag «Hauptkennzahl»).

## 2026-11-10 — KI-Einsatz: Issue #23

- **Aufgabe:** zwei Ranglisten der Abschnitte rechnen, roh und mit Referenzwert je Soll-Fahrzeit.
- **Mine:** das Issue mit den Erwartungen (a) und (b) (schwagia); die Entscheide (Haonan): Klasse 0 als eigene Klasse;
  das Paket nach dem ersten Lauf anhalten und zuerst die Regeln festlegen lassen (Issue #32); der zweite Lauf nach
  den Regeln aus Issue #32 mit Rang nach der Hauptkennzahl statt nach dem Mittelwert (Vorschlag des Agenten); die Entscheidung im Befund (Vorschlag des Agenten übernommen).
- **Delegated:** Claude Code hat die Hypothese aus dem Issue, den Nachtrag, das Notebook 07, die Tabellen, den Befund
  mit den Grenzen und diese Einträge geschrieben. Entscheide des Agenten: Soll-Fahrzeit eines Abschnitts als Median
  (wie #18); die Erwartungen an den Top 10 nach der Hauptkennzahl zu prüfen; Verstärker und Absorber nicht zu
  bestimmen; den Anteil der Top 10 am positiven Zuwachs zu zeigen; beide Läufe im Befund zu nennen.
- **Prüfung:** Die Summe der Fahrten über die Klassen ergibt die 7'739'652 Zürcher Abschnittsfahrten aus dem Befund
  zu #33. Die Klassenmittel stimmen mit #18 überein (Abweichung höchstens 0.02 min). Tests, `ruff` und `marimo
  check` laufen durch.
- **Reihenfolge:** Die Hypothese war vor dem ersten Lauf gepusht, der Nachtrag vor dem zweiten. Der erste Lauf war
  beim Nachtrag bekannt; das steht dort. Die Erwartungen sind nicht geändert.
- **Übernommen/verworfen:** Verworfen: die Mindestzahl innerhalb dieses Pakets nach dem ersten Lauf zu ändern; sie
  wurde in Issue #32 vom Team festgelegt. Verworfen (Haonan): der Vorschlag des Agenten, im zweiten Lauf weiter nach
  dem Mittelwert zu ordnen.

## 2026-11-10 — Hypothese, zweiter Nachtrag: (a) und (b) auch nach dem Mittel pro Fahrt (Review PR #37, vor dem Rechnen notiert)

Anlass: Frage von schwagia im Review. Die Erwartungen (a) und (b) betreffen die Bevorzugung kurzer Abschnitte beim
Mittel pro Fahrt (A7, #18); nach Mittel × Fahrten bestimmen die viel befahrenen Abschnitte die Top 10.

- **Regel:** (a) und (b) werden zusätzlich an den Top 10 nach dem Mittel pro Fahrt geprüft, roh und mit Referenzwert,
  auf derselben Basis wie der zweite Lauf (1.8.2025 bis 31.7.2026, mindestens 100 Fahrten und 30 Betriebstage). Die
  Erwartungen bleiben unverändert. Die Rangliste nach der Hauptkennzahl bleibt daneben stehen.
- **Was schon bekannt ist:** die Top 10 nach dem Mittel aus dem ersten Lauf (alter Zeitraum, mindestens 20 Fahrten;
  (a) 3 und 0, (b) 7). Einige dieser Abschnitte haben mehr als 100 Fahrten (z. B. Gibswil → Fischenthal, Thalwil →
  Zürich Enge, Zürich Oerlikon → Zürich Affoltern). Die Top 10 nach dem Mittel mit der neuen Mindestzahl sind nicht
  gerechnet.

## 2026-11-10 — Befund, Nachtrag: (a) und (b) nach dem Mittel pro Fahrt (Review PR #37)

Berechnet in `notebooks/07_rangliste_referenzwert.py` (Abschnitt «Beide Top 10 nach dem Mittel pro Fahrt») nach dem
zweiten Nachtrag (Commit `eb5b77f`, gepusht vor dem Rechnen). Basis wie der zweite Lauf: 394 Abschnitte mit mindestens
100 Fahrten und 30 Betriebstagen, 1.8.2025 bis 31.7.2026.

**Top 10 nach dem Mittel pro Fahrt (min), links roh, rechts mit Referenzwert**

| Rang | Abschnitt (roh) | Fahrten | Soll | Mittel | Abschnitt (mit Referenzwert) | Fahrten | Soll | Mittel |
|---|---|---|---|---|---|---|---|---|
| 1 | Gibswil → Fischenthal | 10'926 | 1 | 1.45 | Zürich Oerlikon → Zürich Affoltern | 1'200 | 4 | 1.84 |
| 2 | Zürich Oerlikon → Zürich Affoltern | 1'200 | 4 | 1.14 | Thalwil → Zürich Enge | 13'398 | 6 | 1.78 |
| 3 | Thalwil → Zürich Enge | 13'398 | 6 | 1.00 | Stettbach → Uster | 134 | 6 | 1.51 |
| 4 | Pfungen → Winterthur Wülflingen | 14'671 | 2 | 0.89 | Zürich Enge → Thalwil | 13'049 | 6 | 1.48 |
| 5 | Stettbach → Uster | 134 | 6 | 0.73 | Bauma → Steg | 10'932 | 4 | 1.40 |
| 6 | Eglisau → Glattfelden | 14'203 | 2 | 0.73 | Winterthur → Dietlikon | 375 | 9 | 1.30 |
| 7 | Wetzikon ZH → Aathal | 14'678 | 2 | 0.71 | Wädenswil → Zürich HB | 5'474 | 17 | 1.30 |
| 8 | Zürich Enge → Thalwil | 13'049 | 6 | 0.70 | Uster → Stettbach | 139 | 7 | 1.26 |
| 9 | Bauma → Steg | 10'932 | 4 | 0.70 | Winterthur → Kemptthal | 14'235 | 4 | 1.25 |
| 10 | Turbenthal → Rämismühle-Zell | 16'932 | 2 | 0.62 | Küsnacht ZH → Zürich Stadelhofen | 927 | 6 | 1.24 |

| Rang nach | (a) roh ≤ 2 min (Erwartung ≥ 4) | (a) mit Referenzwert ≤ 2 min (≤ 2) | (b) in beiden Top 10 (≤ 5) |
|---|---|---|---|
| Mittel pro Fahrt | 5, gehalten | 0, gehalten | 5, gehalten (an der Grenze) |
| Mittel × Fahrten (Befund oben) | 7, gehalten | 2, gehalten (an der Grenze) | 4, gehalten |

- **(a) gehalten, an der Grösse, für die sie geschrieben war.** Roh haben 5 der Top 10 eine Soll-Fahrzeit von
  höchstens 2 Minuten, mit Referenzwert keiner. Gibswil → Fischenthal (1 min), roh auf Rang 1, fällt mit Referenzwert
  auf Rang 11. Der Referenzwert hebt die Bevorzugung kurzer Abschnitte beim Mittel pro Fahrt auf.
- **(b) gehalten, an der Grenze.** 5 Abschnitte stehen in beiden Top 10: Zürich Oerlikon → Zürich Affoltern, Thalwil →
  Zürich Enge, Zürich Enge → Thalwil, Stettbach → Uster, Bauma → Steg.
- **Grenze:** Mit Referenzwert stehen drei Abschnitte mit 134 bis 375 Fahrten in den Top 10 nach dem Mittel (Stettbach
  → Uster, Uster → Stettbach, Winterthur → Dietlikon). Sie erfüllen die Mindestzahl; nach Mittel × Fahrten fallen sie
  nicht ins Gewicht.
- **Entscheidung:** unverändert (Referenzwert je Soll-Fahrzeit gilt, Regeln aus Issue #32).
- **Offen (Review PR #37, schwagia):** Bezugsgrösse für den Anteil der Top 10 am positiven Zuwachs, roh (28.8 %) oder
  relativ zum Klassenmittel (21.8 %); als offener Punkt im One-Pager, Entscheid im Paket Kennzahlen.
- **KI-Einsatz:** Mine: die Frage und der Vorschlag im Review (schwagia), übernommen (Haonan). Delegated: Claude Code
  hat den zweiten Nachtrag, die Zellen im Notebook, diesen Eintrag und die Antworten im Review geschrieben. Prüfung:
  Tests, `ruff` und `marimo check` laufen durch.

## 2026-11-12 — Hypothese: A10, genug Betriebstage pro Abschnitt und Zeitfenster (Issue #39, vor der Analyse notiert)

Anlass: Die Mindestzahlen und die Zeitfenster aus Issue #32 sind «vorläufig bis A10» (Einträge «Systematisch» und
«Zeitfenster» vom 2026-11-10). Basis: Abschnittsfahrten aus `uv run build`, 1.8.2025 bis 31.7.2026, beide Halte im
Kanton Zürich; die 394 Abschnitte mit mindestens 100 Fahrten und 30 Betriebstagen aus dem Befund zu #23.

- **Erwartung (schwagia, im Issue):**
  - (1) Von den 394 Abschnitten erreichen mindestens 80 % in jedem Tageszeit-Fenster an Werktagen mindestens 20
    Betriebstage.
  - (2) In den Fenstern Abend/Nacht und Samstag/Sonntag sind es weniger, aber mindestens 60 %.
  - (3) Mindestens 90 % der 394 Abschnitte kommen in beiden Fahrplänen (2025 und 2026) mit mindestens 20 Betriebstagen
    vor.
- **Wie gezählt wird (Entscheid des Agenten, im Review zu bestätigen):**
  - Ein Betriebstag mit Messung in einem Fenster: ein `BETRIEBSTAG`, an dem der Abschnitt in diesem Fenster mindestens
    eine Abschnittsfahrt hat. Ein Abschnitt ohne Fahrt in einem Fenster zählt als «nicht erreicht»; der Nenner ist
    immer 394.
  - Tageszeit nach der Soll-Abfahrt an A (`ABFAHRTSZEIT` aus den Tagesdateien, über `BETRIEBSTAG` und `ZEILE`), Anfang
    eingeschlossen, Ende ausgeschlossen: Morgenspitze 06:00–09:00, Tag 09:00–16:00, Abendspitze 16:00–19:00,
    Abend/Nacht 19:00–06:00. Wochentag und Fahrplan nach dem `BETRIEBSTAG`, nicht nach dem Kalendertag der Abfahrt:
    Eine Fahrt nach Mitternacht gehört zum Betriebstag davor.
  - (1) gilt für Morgenspitze, Tag und Abendspitze, je Montag bis Freitag. Gehalten, wenn mindestens 80 % der
    Abschnitte in allen drei Fenstern mindestens 20 Betriebstage haben. Der Anteil je Fenster steht daneben.
  - (2) gilt für Abend/Nacht (Montag bis Freitag) und für Samstag/Sonntag (alle Tageszeiten zusammen). Gehalten, wenn
    beide Anteile mindestens 60 % betragen und unter jedem der drei Anteile aus (1) liegen.
  - (3) Fahrplan 2025 vom 1.8. bis 13.12.2025, Fahrplan 2026 vom 14.12.2025 bis 31.7.2026. Gehalten, wenn mindestens
    90 % der Abschnitte in jedem der beiden mindestens 20 Betriebstage haben.
  - Die Erwartungen kreuzen Tageszeit und Wochentag; Issue #32 nennt sie als getrennte Einteilungen. Der Befund
    nennt darum den Anteil auch für jedes Fenster aus Issue #32 einzeln (Tageszeit, Wochentag, Jahreszeit, Fahrplan),
    ohne eigene Erwartung.
- **Was schon bekannt ist:** aus #23 die Zahl der Fahrten für die Abschnitte der Top 10 und dass 394 Abschnitte die
  Mindestzahl im ganzen Zeitraum erreichen. Betriebstage je Fenster sind nicht gezählt.
- *Folge bei Widerlegung:* Die Mindestzahlen werden nicht automatisch geändert. Das Team entscheidet nach dem Befund,
  ob sie bleiben oder mit Begründung neu gesetzt werden.

## 2026-11-12 — Befund: A10, genug Betriebstage pro Abschnitt und Zeitfenster (Issue #39)

Berechnet in `notebooks/08_a10_betriebstage.py` nach der Hypothese oben (Commit `12fea26`, gepusht vor dem Zählen).
Basis: 394 Zürcher Abschnitte mit mindestens 100 Fahrten und 30 Betriebstagen (wie Befund #23), 7'738'519
Abschnittsfahrten, 1.8.2025 bis 31.7.2026; jede hat eine Soll-Abfahrt an A.

**Anteil der 394 Abschnitte mit mindestens 20 Betriebstagen je Fenster**

| Fenster | erreicht | Anteil | ohne Fahrt | 1–19 Tage | 20–39 Tage | Median Tage |
|---|---|---|---|---|---|---|
| Morgenspitze Mo–Fr | 376 | 95.4 % | 12 | 6 | 0 | 261 |
| Tag Mo–Fr | 362 | 91.9 % | 27 | 5 | 0 | 261 |
| Abendspitze Mo–Fr | 375 | 95.2 % | 12 | 7 | 0 | 261 |
| Abend/Nacht Mo–Fr | 373 | 94.7 % | 17 | 4 | 3 | 261 |
| Samstag/Sonntag | 370 | 93.9 % | 18 | 6 | 0 | 104 |
| Morgenspitze | 376 | 95.4 % | 12 | 6 | 0 | 365 |
| Tag | 363 | 92.1 % | 24 | 7 | 1 | 365 |
| Abendspitze | 375 | 95.2 % | 11 | 8 | 0 | 365 |
| Abend/Nacht | 377 | 95.7 % | 16 | 1 | 2 | 365 |
| Montag–Freitag | 390 | 99.0 % | 0 | 4 | 2 | 261 |
| Winter (Dez–Feb) | 391 | 99.2 % | 0 | 3 | 4 | 90 |
| Frühling (Mär–Mai) | 392 | 99.5 % | 0 | 2 | 5 | 92 |
| Sommer (Jun–Aug) | 392 | 99.5 % | 0 | 2 | 7 | 92 |
| Herbst (Sep–Nov) | 390 | 99.0 % | 0 | 4 | 3 | 91 |
| Fahrplan 2025 | 390 | 99.0 % | 0 | 4 | 0 | 135 |
| Fahrplan 2026 | 394 | 100.0 % | 0 | 0 | 2 | 230 |

Die ersten fünf Zeilen sind die gekreuzten Fenster aus den Erwartungen, die übrigen die Fenster aus Issue #32 einzeln.

- **(1) gehalten.** 91.9 % der Abschnitte haben in Morgenspitze, Tag und Abendspitze, je Montag bis Freitag,
  mindestens 20 Betriebstage (Erwartung mindestens 80 %).
- **(2) nicht gehalten.** Abend/Nacht (Mo–Fr) 94.7 % und Samstag/Sonntag 93.9 % liegen über 60 %, aber nicht unter
  den Tageszeit-Fenstern: Das schwächste Fenster ist «Tag Mo–Fr» mit 91.9 %. 27 Abschnitte haben dort keine Fahrt; es
  sind Haltemuster, die nur zu den Spitzenzeiten fahren (z. B. Langnau-Gattikon → Adliswil, 2'402 Fahrten, keine
  zwischen 09:00 und 16:00 an Werktagen).
- **(3) gehalten.** 99.0 % der Abschnitte haben in beiden Fahrplänen mindestens 20 Betriebstage (Erwartung mindestens
  90 %). Nicht in beiden: Opfikon → Zürich Flughafen (12 Tage im Fahrplan 2025, 46 im Fahrplan 2026), Winterthur →
  Zürich HB (2, 82), Uster → Stettbach (14, 26), Stettbach → Uster (13, 22).
- **Zur Mindestzahl pro Zeitfenster (20 Betriebstage):** Ein Abschnitt fährt in einem Fenster fast jeden Tag oder gar
  nicht. Je Fenster haben 0 bis 8 Abschnitte 1 bis 19 Betriebstage und 0 bis 7 Abschnitte 20 bis 39. Eine Mindestzahl
  zwischen etwa 10 und 40 ergäbe fast dasselbe Bild.
- **Zur Mindestzahl im Zeitraum (100 Fahrten, 30 Betriebstage):** Sie schliesst 130 Abschnitte mit zusammen 1'133
  Fahrten aus (0.015 % der Abschnittsfahrten). Der grösste ausgeschlossene Abschnitt hat 65 Fahrten und 25
  Betriebstage, der kleinste der Basis 134 Fahrten und 35 Betriebstage; kein Abschnitt hat genug Fahrten, aber zu
  wenige Betriebstage.
- **Grenzen:**
  - Gezählt sind Betriebstage. Das zeigt, dass die Mindestzahlen kaum einen Abschnitt nahe an der Grenze treffen. Es
    zeigt nicht, dass 20 Betriebstage genügen, um ein Muster von Zufall zu unterscheiden; das hängt von der Breite
    des Intervalls über die Tagesmittel ab und ist laut Issue nicht Teil davon. Es wird im Befund zu Issue #38
    geprüft (Review PR #40, schwagia): Bei 20 Betriebstagen ist die halbe Breite des Intervalls 2.093 · s / √20;
    ein Effekt von 0.25 min ist nur nachweisbar, wenn die Standardabweichung s der Tagesmittel höchstens etwa
    0.53 min beträgt. Geprüft wird der Anteil der Abschnitte je Fenster mit halber Breite unter 0.25 min.
  - Nur Abschnitte, keine Halte. Die gekreuzten Fenster (Tageszeit × Wochentag) stammen aus den Erwartungen; Issue
    #32 nennt die Einteilungen getrennt.
- **Entscheidung (Team: schwagia, Hn1016, 2026-11-12; Vorschlag des Agenten, Einverständnis schwagia im Review
  PR #40):** Die Mindestzahlen bleiben: mindestens 100
  gemessene Fahrten und 30 Betriebstage im Zeitraum, mindestens 20 Betriebstage pro Zeitfenster. Ein Abschnitt mit zu
  wenigen Betriebstagen in einem Fenster bekommt dort den Grund «zu wenige Betriebstage» (Eintrag «Wert oder Grund»).
  Die Zeitfenster aus Issue #32 bleiben; der Befund gibt keinen Anlass, sie zu ändern.
- **Status in `docs/assumptions.md`:** A10 «teilweise», Evidenz «mittel»: für Abschnitte gestützt; offen für Halte
  und für die Frage, ob 20 Betriebstage statistisch genügen (Issue #38). Im One-Pager steht bei «Systematisch» und
  «Zeitfenster» statt «vorläufig bis A10» neu «beibehalten» mit Verweis auf diesen Eintrag; «bestätigt» im ersten
  Stand widersprach dem Status «teilweise» (Review PR #40).

## 2026-11-12 — KI-Einsatz: Issue #39

- **Aufgabe:** für die Zürcher Abschnitte die Betriebstage je Zeitfenster zählen und die vorläufigen Mindestzahlen
  prüfen.
- **Mine:** das Issue mit den drei Erwartungen (schwagia); die Entscheidung im Befund (Team; Vorschlag des Agenten,
  von Haonan übernommen, Einverständnis schwagia im Review); aus dem Review (schwagia): «beibehalten» statt
  «bestätigt» im One-Pager und die Prüfung der Intervallbreite in Issue #38.
- **Delegated:** Claude Code hat den Hypothesen-Eintrag aus dem Issue, das Notebook 08, den Befund und diese Einträge
  geschrieben. Entscheide des Agenten: die Zählweise im Hypothesen-Eintrag (vor dem Zählen; (1) streng als «in allen
  drei Fenstern», (2) für Abend/Nacht an Werktagen und Samstag/Sonntag); die Soll-Abfahrt an A aus den Tagesdateien,
  weil sie im Abschnitts-File fehlt; nach dem Befund die beschreibenden Spalten «1–19 Tage» und «20–39 Tage» und die
  Tabelle, was die Mindestzahl im Zeitraum ausschliesst.
- **Prüfung:** Die Basis hat 394 Abschnitte wie im Befund zu #23. Basis und ausgeschlossene Abschnitte ergeben
  zusammen die 7'739'652 Zürcher Abschnittsfahrten aus dem Befund zu #33. Tests, `ruff` und `marimo check` laufen
  durch.

## 2026-11-12 — Entscheidung: Details der Rangliste (Issue #38)

Grundlage: die Regeln aus Issue #32 (Einträge vom 2026-11-10), der Referenzwert je Soll-Fahrzeit aus dem Befund zu
#23 und die beibehaltenen Mindestzahlen aus dem Befund zu #39. Die Einträge dort lassen Details offen, die der
Pipeline-Schritt `ranking` braucht.

- **Entscheidung (schwagia, nicht vom Agenten):**
  1. **Zwei Mittel.** Klasse und Intervall gehen über das Mittel der Tagesmittel nach Referenzwert; das
     95-%-Intervall wird mit der t-Verteilung (`scipy.stats.t`) über die Betriebstage gerechnet. Der Zuwachs ist das
     Mittel über die Fahrten nach Referenzwert × Fahrten (wie Notebook 07). Beide Mittel stehen als Spalten in der
     Ausgabe.
  2. **Referenzwert.** Klassenmittel der Soll-Fahrzeit (Klassen 0, 1, 2, 3, 4, 5+ Minuten) über alle Zürcher
     Abschnittsfahrten des ganzen Zeitraums, für alle Fenster gleich.
  3. **Zuordnung zu den Fenstern.** Tageszeit nach der Uhrzeit der Soll-Abfahrt an A, Anfang eingeschlossen, Ende
     ausgeschlossen; Wochentag, Jahreszeit und Fahrplan nach dem `BETRIEBSTAG` (wie Befund #39).
  4. **Wert oder Grund.** Eine Fensterzeile hat einen Wert nur, wenn der Abschnitt im ganzen Zeitraum `MIN_TRIPS` und
     `MIN_DAYS` erfüllt und im Fenster `MIN_DAYS_WINDOW` Betriebstage hat. Sonst steht ein Grund, in dieser
     Reihenfolge geprüft: «nie gemessen» (keine Fahrt im Fenster), «zu wenige Fahrten», «zu wenige Betriebstage».
     `fahrten` und `tage` stehen auch in Zeilen mit Grund. (Name und Reihenfolge ersetzt am 2026-11-14, Eintrag
     «Name und Reihenfolge der Gründe».)
  5. **Form der Ausgabe.** Eine Zeile pro Abschnitt (`a_id`, `b_id`) × Fenster, 13 Fenster mit den Spalten
     `fenster_typ` und `fenster`: ganzer Zeitraum; Tageszeit Morgenspitze 06–09, Tag 09–16, Abendspitze 16–19,
     Abend/Nacht 19–06; Wochentag Mo–Fr, Sa/So; Jahreszeit Winter (Dez–Feb), Frühling (Mär–Mai), Sommer (Jun–Aug),
     Herbst (Sep–Nov); Fahrplan 2025 (bis 13.12.2025), 2026 (ab 14.12.2025). Rang nach Zuwachs je Fenster, nur für
     Zeilen mit Wert.
  6. **Konstanten.** `MIN_TRIPS = 100`, `MIN_DAYS = 30`, `MIN_DAYS_WINDOW = 20`, `MIN_EFFECT = 0.25` stehen an einer
     Stelle in `ranking.py`; die Funktionen nehmen sie als Parameter.
  - **Klasse.** Verstärker, wenn das Intervall ganz über 0 liegt und das Mittel der Tagesmittel mindestens
    `MIN_EFFECT` beträgt; Absorber, wenn es ganz unter 0 liegt und das Mittel höchstens −`MIN_EFFECT` beträgt; sonst
    neutral. Frühe Ankünfte werden nicht gekappt.
- **Auslegung (Agent, von schwagia im Plan bestätigt):**
  - «zu wenige Fahrten» heisst weniger als `MIN_TRIPS` Fahrten im ganzen Zeitraum; «zu wenige Betriebstage» heisst
    weniger als `MIN_DAYS` Betriebstage im ganzen Zeitraum oder weniger als `MIN_DAYS_WINDOW` im Fenster.
  - Der Filter auf den Kanton Zürich (beide Halte, wie Notebook 07) steht in einer eigenen Funktion
    `zurich_sections()`; `class_means()` und `ranking()` nehmen die schon gefilterten Abschnittsfahrten. So kann die
    Fixture erfundene Halte verwenden.
  - Fehlt für eine vorkommende Klasse der Soll-Fahrzeit ein Klassenmittel, bricht `ranking()` mit einer Meldung ab,
    statt die Fahrten still wegzulassen.
- **Begründung zu 1:** Das Intervall über Tagesmittel folgt dem Eintrag «Systematisch» (Fahrten am selben Tag sind
  nicht unabhängig). Der Zuwachs zählt Minuten über alle Fahrten und braucht darum das Mittel über die Fahrten; so
  bleibt er mit dem Befund zu #23 vergleichbar. Die beiden Mittel unterscheiden sich, wenn ein Abschnitt nicht an
  jedem Tag gleich viele Fahrten hat.
- **Alternativen:** keine weiteren erwogen; die Alternativen zum Intervall stehen im Eintrag «Systematisch».

## 2026-11-12 — Hypothese: Rangliste als Pipeline-Schritt, drei Prüfungen (Issue #38, vor der Analyse notiert)

Anlass: Der Schritt `ranking` in `uv run build` schreibt für jeden Zürcher Abschnitt und jedes der 13 Fenster eine
Zeile (Eintrag «Details der Rangliste» oben). Basis: Abschnittsfahrten aus `uv run build`, 1.8.2025 bis 31.7.2026,
beide Halte im Kanton Zürich. Die Prüfungen laufen nach dem Bau in `notebooks/10_rangliste_pruefung.py`.

- **Erwartung (schwagia):**
  - (a) Im Fenster «ganzer Zeitraum» sind Zuwachs und Rang der Top 10 gleich wie im Befund zu #23 (Notebook 07, Rang
    nach Mittel × Fahrten mit Referenzwert).
  - (b) Die Zahl der Abschnitte mit mindestens 20 Betriebstagen je Fenster stimmt mit der Tabelle im Befund zu #39
    überein.
  - (c) In jedem der 13 Fenster haben mindestens 90 % der Abschnitte mit Wert eine halbe Intervallbreite unter
    0.25 min. Begründung: Laut Befund zu #39 haben die meisten Fenster weit mehr als 20 Betriebstage (Median 90 bis
    365).
- **Wie geprüft wird (Entscheid des Agenten, im Review zu bestätigen):**
  - (a) Verglichen werden die zehn Zeilen mit Rang 1 bis 10 im Fenster «ganzer Zeitraum» mit der Tabelle «Top 10 mit
    Referenzwert» im Befund zu #23: derselbe Abschnitt auf demselben Rang, dieselbe Zahl Fahrten und derselbe
    Zuwachs, auf ganze Minuten gerundet. Gehalten, wenn alle zehn Zeilen übereinstimmen.
  - (b) Der Befund zu #39 zählt unter den 394 Abschnitten, die die Mindestzahl im ganzen Zeitraum erfüllen. Gezählt
    werden darum je Fenster die Abschnitte, die im ganzen Zeitraum mindestens 100 Fahrten und 30 Betriebstage und im
    Fenster mindestens 20 Betriebstage haben (Spalten `fahrten` und `tage`); das sind die Zeilen mit Wert. Erwartet
    aus der Spalte «erreicht»: ganzer Zeitraum 394; Morgenspitze 376, Tag 363, Abendspitze 375, Abend/Nacht 377;
    Mo–Fr 390, Sa/So 370; Winter 391, Frühling 392, Sommer 392, Herbst 390; Fahrplan 2025 390, Fahrplan 2026 394.
    Gehalten, wenn alle 13 Zahlen übereinstimmen. Die gekreuzten Fenster aus dem Befund zu #39 (Tageszeit × Mo–Fr)
    gibt es in der Rangliste nicht.
  - (c) Halbe Intervallbreite = (obere − untere Grenze) / 2 des 95-%-Intervalls über die Tagesmittel nach
    Referenzwert. Der Nenner je Fenster sind die Abschnitte mit Wert. Gehalten, wenn der Anteil mit halber Breite
    unter 0.25 min in jedem der 13 Fenster mindestens 90 % beträgt; der Anteil je Fenster steht im Befund.
  - Ohne Erwartung, beschreibend: je Fenster die Zahl der Verstärker, Absorber und neutralen Abschnitte und die
    Verteilung der Gründe.
- **Was schon bekannt ist:** die Top 10 und die Klassenmittel aus dem Befund zu #23, die Betriebstage je Fenster aus
  dem Befund zu #39. Tagesmittel, Intervalle und Klassen sind für keinen Abschnitt gerechnet. (a) und (b) sind
  Rechenproben gegen zwei unabhängig geschriebene Notebooks; sie können scheitern, wenn `ranking.py` anders filtert,
  zuordnet oder zählt.
- *Folge bei Widerlegung:* (a), (b): Die Abweichung wird gesucht und im Befund genannt, bevor die Rangliste weiter
  verwendet wird. (c): Das Team entscheidet, ob `MIN_DAYS_WINDOW` erhöht oder Fenster zusammengelegt werden; nichts
  wird automatisch geändert.

## 2026-11-12 — Befund: Rangliste als Pipeline-Schritt, drei Prüfungen (Issue #38)

Gebaut mit `uv run build` (Schritt `ranking`, `src/sbb_delays/ranking.py`), geprüft in
`notebooks/10_rangliste_pruefung.py` nach der Hypothese oben (Commit `a2d5dcc` von 19:40:29 MEZ, von schwagia
gepusht um 19:42:56, vor dem Bau; die ganze Reihenfolge mit Uhrzeiten steht im Eintrag «KI-Einsatz» unten).
Basis: 7'739'652 Abschnittsfahrten im Kanton Zürich, 1.8.2025 bis 31.7.2026, auf 524 Abschnitten. Die Datei hat 6'812
Zeilen = 524 Abschnitte × 13 Fenster, jede mit Wert oder Grund. Die Klassenmittel sind die aus dem Befund zu #23
(+2.39, +0.22, −0.13, −0.53, −0.71, −0.78).

**Je Fenster: Abschnitte mit Wert, halbe Breite des 95-%-Intervalls, Klassen und Gründe**

| Fenster | mit Wert | Befund #39 | halbe Breite < 0.25 min | Anteil | Verstärker | Absorber | neutral | keine Fahrt im Fenster | zu wenige Fahrten | zu wenige Betriebstage |
|---|---|---|---|---|---|---|---|---|---|---|
| ganzer Zeitraum | 394 | 394 | 391 | 99.2 % | 142 | 124 | 128 | 0 | 130 | 0 |
| Morgenspitze | 376 | 376 | 376 | 100.0 % | 131 | 119 | 126 | 12 | 130 | 6 |
| Tag | 363 | 363 | 363 | 100.0 % | 125 | 120 | 118 | 24 | 130 | 7 |
| Abendspitze | 375 | 375 | 374 | 99.7 % | 121 | 124 | 130 | 11 | 130 | 8 |
| Abend/Nacht | 377 | 377 | 376 | 99.7 % | 137 | 118 | 122 | 16 | 130 | 1 |
| Mo–Fr | 390 | 390 | 388 | 99.5 % | 141 | 125 | 124 | 0 | 130 | 4 |
| Sa/So | 370 | 370 | 368 | 99.5 % | 123 | 116 | 131 | 18 | 130 | 6 |
| Winter | 391 | 391 | 390 | 99.7 % | 140 | 124 | 127 | 0 | 130 | 3 |
| Frühling | 392 | 392 | 389 | 99.2 % | 137 | 125 | 130 | 0 | 130 | 2 |
| Sommer | 392 | 392 | 389 | 99.2 % | 141 | 122 | 129 | 0 | 130 | 2 |
| Herbst | 390 | 390 | 387 | 99.2 % | 141 | 125 | 124 | 0 | 130 | 4 |
| Fahrplan 2025 | 390 | 390 | 388 | 99.5 % | 140 | 123 | 127 | 0 | 130 | 4 |
| Fahrplan 2026 | 394 | 394 | 392 | 99.5 % | 142 | 126 | 126 | 0 | 130 | 0 |

Die drei Spalten der Gründe stehen nach dem Review mit Namen und Reihenfolge vom 2026-11-14 (Eintrag «Name und
Reihenfolge der Gründe», Datei `ranking_2025-08_2026-07_b176f2ef.parquet`). Vorher zählte die Spalte «nie gemessen»
0, 104, 77, 81, 90, 51, 62, 91, 69, 72, 60, 50, 41 und die Spalte «zu wenige Fahrten» 130, 38, 77, 60, 56, 79, 86,
39, 61, 58, 70, 80, 89; die Spalte «zu wenige Betriebstage» ist gleich geblieben. Alle anderen Spalten der Tabelle
sind unverändert.

- **(a) gehalten.** Im Fenster «ganzer Zeitraum» stimmen alle zehn Zeilen der Top 10 mit dem Befund zu #23 überein:
  derselbe Abschnitt auf demselben Rang, dieselbe Zahl Fahrten, derselbe Zuwachs auf ganze Minuten (Rang 1 Zürich HB →
  Zürich Oerlikon, 75'748 Fahrten, 70'872 min; Rang 10 Zürich Stadelhofen → Stettbach, 56'560 Fahrten, 22'338 min).
- **(b) gehalten.** In allen 13 Fenstern ist die Zahl der Abschnitte mit Wert gleich der Spalte «erreicht» im Befund
  zu #39 (Tabelle oben). Die Abschnitte mit Wert im ganzen Zeitraum haben zusammen 7'738'519 Fahrten, wie dort.
- **(c) gehalten.** In jedem Fenster haben mindestens 99.2 % der Abschnitte mit Wert eine halbe Intervallbreite unter
  0.25 min (Erwartung mindestens 90 %). Der Median der halben Breite liegt je Fenster zwischen 0.008 und 0.015 min,
  das 90. Perzentil zwischen 0.023 und 0.063 min. Über alle Fenster sind es 23 Zeilen mit halber Breite ab 0.25 min,
  auf sieben Abschnitten (Winterthur → Zürich HB, Zürich HB → Zürich Enge, Zürich HB → Winterthur, Stettbach → Uster,
  Winterthur → Dietlikon, Zürich Stadelhofen → Winterthur, Oberrieden Dorf → Horgen Oberdorf); die grösste ist
  1.69 min (Winterthur → Zürich HB im Sommer, 68 Fahrten an 22 Betriebstagen).
- **Klassen:** Im ganzen Zeitraum sind von 394 Abschnitten 142 Verstärker, 124 Absorber und 128 neutral; in den
  Fenstern ist die Verteilung ähnlich (121 bis 142 Verstärker, 116 bis 126 Absorber, 118 bis 131 neutral). Von den
  128 neutralen im ganzen Zeitraum haben 119 ein Intervall, das die 0 nicht enthält; sie sind neutral, weil das Mittel
  der Tagesmittel unter 0.25 min liegt (in den Fenstern 109 bis 122). In der Top 10 ist Rang 7, Zürich HB → Zürich
  Hardbrücke (0.19 min, Intervall [0.18, 0.19]), neutral; die anderen neun sind Verstärker.
- **Was über die Klasse entscheidet:** fast immer `MIN_EFFECT`, nicht das Intervall: 119 von 128 neutralen
  Abschnitten haben ein Intervall ohne 0. Für den Bericht heisst das: «systematisch» bedeutet hier praktisch «im
  Mittel der Tagesmittel mindestens 0.25 min». Rang 7 der Top 10 (Zürich HB → Zürich Hardbrücke, 0.19 min) ist
  neutral; ob die Top 10 nur aus Verstärkern gebildet wird, entscheidet das Team in einem eigenen Issue (Review
  Hn1016).
- **Gründe:** Im ganzen Zeitraum haben 130 Abschnitte den Grund «zu wenige Fahrten» (höchstens 65 Fahrten und 25
  Betriebstage, wie im Befund zu #39), keiner «zu wenige Betriebstage». Die Mindestzahlen des ganzen Zeitraums werden
  zuerst geprüft: Diese 130 Abschnitte haben in jedem der 13 Fenster «zu wenige Fahrten», auch in Fenstern ohne
  Fahrt. Von den 394 anderen haben je Fenster 0 bis 24 «keine Fahrt im Fenster» (Morgenspitze 12, Tag 24,
  Abendspitze 11, Abend/Nacht 16, Sa/So 18, sonst 0) und 0 bis 8 «zu wenige Betriebstage».
- **Nach dem Review geprüft (2026-11-14):** Die neue Reihenfolge der Gründe darf nur die Spalte `grund` ändern.
  Erwartung vor dem Lauf, aus der alten Tabelle gerechnet: «zu wenige Fahrten» 130 in jedem Fenster, «keine Fahrt im
  Fenster» = alte Spalte «nie gemessen» − (130 − alte Spalte «zu wenige Fahrten»), «zu wenige Betriebstage» gleich;
  alle 39 Zahlen sind eingetroffen. Nach `uv run build` (nur `ranking` gebaut) und neuem Lauf von Notebook 10: (a),
  (b) und (c) gehalten mit denselben Zahlen (10 von 10 Zeilen, 13 von 13 Fenstern, kleinster Anteil 99.2 %), und die
  Zahl der Verstärker, Absorber und neutralen ist in allen 13 Fenstern gleich. Vergleich aller 6'812 Zeilen der
  alten Datei (`…_27b2ff15`) mit der neuen (`…_b176f2ef`): `fahrten`, `tage`, `klasse` und `rang` sind in jeder
  Zeile gleich. `grund` ändert sich in 848 Zeilen: 767 von «nie gemessen» zu «zu wenige Fahrten», 81 zu «keine Fahrt
  im Fenster»; die 4'994 Zeilen mit Wert, die 923 mit «zu wenige Fahrten» und die 47 mit «zu wenige Betriebstage»
  bleiben. Die Mittel, Intervallgrenzen und der Zuwachs weichen in der letzten Stelle ab (Mittel und Grenzen
  höchstens 2 × 10⁻¹⁵ min, Zuwachs höchstens 2 × 10⁻¹⁰ min). Das kommt nicht von der Änderung: Zwei Läufe desselben
  Codes weichen gleich stark voneinander ab (höchstens 3 × 10⁻¹⁵ und 1.5 × 10⁻¹⁰ min), weil DuckDB parallel summiert.
- **Grenzen:**
  - (a) und (b) sind Rechenproben gegen die Notebooks 07 und 08. Sie zeigen, dass `ranking.py` gleich filtert,
    zuordnet und zählt, nicht, dass die Regeln selbst richtig sind. Tagesmittel, Intervall und Klasse haben keine
    zweite Rechnung; sie sind nur durch die Fixture mit den von Hand gerechneten Werten geprüft.
  - Das Intervall behandelt die Betriebstage als unabhängig. Eine Störung über mehrere Tage oder eine Baustelle über
    Wochen macht benachbarte Tage ähnlich; dann ist das Intervall zu schmal. Das ist nicht geprüft. Weil fast immer
    `MIN_EFFECT` entscheidet, ändert ein etwas breiteres Intervall die Klassen kaum; für die 23 Zeilen mit breitem
    Intervall gilt das nicht. Ob die Rangliste über die Zeit hält, prüft die Stabilitätsprüfung (Eintrag
    «Stabilität» vom 2026-11-10, eigenes Paket); sie hängt nicht von dieser Annahme ab.
  - (c) zeigt, dass das Intervall bei den vorhandenen Betriebstagen einen Effekt von 0.25 min eingrenzen kann. Die
    meisten Fenster haben weit mehr als 20 Betriebstage; ob genau 20 genügen würden, ist damit nicht gezeigt (die
    kleinste Zahl Betriebstage einer Zeile mit Wert ist 20, im Frühling).
  - Der Wert ist relativ zum Klassenmittel der Soll-Fahrzeit (Befund zu #23): Verstärker heisst «mehr Zuwachs als ein
    durchschnittlicher Zürcher Abschnitt gleicher Soll-Fahrzeit». Die Klassenmittel gelten für alle Fenster; ein
    Fenster, in dem alle Abschnitte später sind, hat darum mehr Verstärker.
  - Die Fenster einer Einteilung überschneiden sich mit denen der anderen: Der Sommer besteht aus August 2025 und
    Juni/Juli 2026, der Winter enthält die ersten 13 Dezembertage im Fahrplan 2025.
  - Nur Abschnitte, keine Halte; keine Stabilitätsprüfung, keine Ursache (laut Issue nicht Teil davon).
- **Entscheidung (Team: schwagia, Hn1016; bestätigt im Review), Status in `docs/assumptions.md`:**
  A10 bleibt «teilweise», Evidenz «mittel» (Vorschlag des Agenten übernommen). Für Abschnitte ist A10 jetzt auch bei
  der Intervallbreite gestützt, durch Prüfung (c); offen bleibt A10 für Halte.

## 2026-11-12 — KI-Einsatz: Issue #38

- **Aufgabe:** die Rangliste der Zürcher Abschnitte je Zeitfenster als Schritt `ranking` in `uv run build`, mit
  Fixture, Test und drei Prüfungen nach dem Bau.
- **Mine:** das Issue (Hn1016); die Detail-Entscheide im Eintrag «Details der Rangliste» (schwagia); die Fälle und
  die Erwartungswerte der Fixture, von Hand nachgerechnet und festgelegt (schwagia); die Erwartungen (a), (b), (c)
  mit der Schwelle von 90 % (schwagia); die Entscheidung zum Status von A10 und der Satz, was «systematisch» für
  den Bericht heisst (schwagia); der Auftrag «Test zuerst» und die Nummer des Notebooks (schwagia). Aus dem Review
  des PR (2026-11-14, Hn1016 und schwagia): die Uhrzeiten als Beleg für die Reihenfolge; der Name «keine Fahrt im
  Fenster» und die neue Reihenfolge der Gründe (Eintrag vom 2026-11-14); der Satz zu Rang 7 der Top 10 und dass
  das Team darüber in einem eigenen Issue entscheidet; A10 als Entscheidung des Teams und die Ergänzung «bei den
  vorhandenen Betriebstagen» in `docs/assumptions.md`.
- **Delegated:** Claude Code hat die Einträge im Log, `tests/fixtures/ranking_cases.csv` und `tests/test_ranking.py`
  nach den vorgegebenen Fällen, `src/sbb_delays/ranking.py`, die Spalte `abfahrt_a` in `sections.py`, den Schritt in
  `build.py` mit den Tests, die Stelle im README und das Notebook 10 geschrieben. Entscheide des Agenten: die drei
  Auslegungen im Eintrag «Details der Rangliste» (von schwagia im Plan bestätigt); wie (a), (b), (c) geprüft werden
  (Hypothesen-Eintrag); die Namen der Spalten und Fenster; Klassenmittel als Wörterbuch Klasse → Mittel;
  `min_days_window` unter 2 wird abgelehnt; zwei Tests ohne eigene Zahlen (Form der Ausgabe nach den Punkten 4 und 5,
  Abbruch bei fehlendem Klassenmittel); im Befund die beschreibenden Zahlen zur halben Breite und die Spalte «neutral
  nur wegen `MIN_EFFECT`»; der Vorschlag zum Status von A10 (von schwagia übernommen). Im Review (2026-11-14):
  Claude Code hat die vier Punkte umgesetzt, je ein Commit. Entscheide des Agenten, von schwagia im Plan bestätigt:
  `tests/test_build.py` und die Spalte `keine_fahrt` in Notebook 10 mit anpassen; den alten Punkt 4 im Eintrag
  «Details der Rangliste» stehen lassen und auf den neuen Eintrag verweisen; One-Pager und Log vom 2026-10-25 nicht
  ändern; die Erwartung für die neue Tabelle der Gründe vor dem Lauf aus der alten rechnen; der Vergleich aller
  Zeilen der alten mit der neuen Datei.
- **Prüfung:**
  - Der Test war zuerst rot (Commit `3f72f46` um 19:44:19 MEZ, nach dem Push, vor `ranking.py`): `uv run pytest tests/test_ranking.py` meldete
    0 failed, 1 error beim Sammeln, «ImportError: cannot import name 'ranking' from 'sbb_delays'». Rot heisst hier
    also nur, dass das Modul fehlte; kein einzelner Testfall lief.
  - Im ersten Lauf mit `ranking.py`: 19 passed, 1 failed. Gescheitert ist der Test zur Form der Ausgabe (vom
    Agenten), mit «TypeError: the truth value of a Series is ambiguous»: Der Test verglich eine polars-Series mit
    einer Liste. Korrigiert wurde der Test, nicht `ranking.py`; die Fälle mit den Erwartungswerten von schwagia waren
    im ersten Lauf grün und sind nicht angepasst worden.
  - Die Erwartungswerte hat der Agent vor dem Schreiben nachgerechnet (Intervalle mit t(0.975; 3) = 3.182,
    Wochentage, Fahrten je Fenster). Eine Abweichung: «in den übrigen 9 Fenstern» im Auftrag sind 8 (13 Fenster, 5
    mit Fahrten); von schwagia bestätigt.
  - Nach dem Bau: (a), (b), (c) im Befund oben; 6'812 Zeilen = 524 × 13, keine Zeile mit Wert und Grund zugleich
    oder ohne beides; die Summe der Fahrten ergibt die 7'739'652 aus dem Befund zu #33. Ein zweiter Lauf von
    `uv run build` meldet für alle vier Schritte «übersprungen». Tests, `ruff` und `marimo check` laufen durch.
  - Im Review (2026-11-14): Die Tests wurden vor `ranking.py` angepasst und waren rot (10 failed, 15 passed in
    `test_ranking.py` und `test_build.py`, alle wegen des alten Namens oder der alten Reihenfolge), danach 81 passed.
    `uv run build` baute nur `ranking`. Die 39 erwarteten Zahlen der Gründe sind eingetroffen; (a), (b), (c) und
    die Klassen sind unverändert (Befund, «Nach dem Review geprüft»). Der Vergleich aller Zeilen zeigte Abweichungen
    der Mittel in der letzten Stelle; der Agent hat denselben Code zweimal laufen lassen und dieselbe Streuung
    gefunden, sie kommt also nicht von der Änderung. Tests, `ruff` und `marimo check` laufen durch.
- **Reihenfolge:** Entscheidung und Hypothese waren committet (`a2d5dcc`) und von schwagia gepusht, bevor Fixture,
  Test und Code entstanden und bevor gebaut wurde. Die Erwartungen sind nicht geändert. Beleg, Uhrzeiten vom
  2026-11-12 in MEZ (Commit-Zeiten aus `git log`, Push aus dem Reflog von `origin/feat/issue-38-ranking`,
  Schreibzeiten der Dateien in `data/processed/`):
  - Plan ohne Änderung.
  - Hypothese `a2d5dcc` 19:40:29.
  - Push des Branches 19:42:56.
  - Danach `3f72f46` 19:44:19 (Test rot), `1c8ad28` 19:45:25, `af5856c` 19:45:57, `54d5c79` 19:46:46.
  - `sections_2025-08_2026-07_a62f7773.parquet` geschrieben 19:47:13.
  - `ranking_2025-08_2026-07_27b2ff15.parquet` geschrieben 19:47:15.
  - `7213af8` und `191d7ab` 19:49:38.
- **Grösse:** Das Issue schätzt 150–200 Zeilen in `ranking.py` und `build.py`. Es sind 191 Zeilen in `ranking.py`
  und rund 40 neue in `build.py`. Der Grund sind die 13 Fenster (Tabelle der Fenster, eine Zeile je Abschnitt und
  Fenster auch ohne Fahrt) und die Spalten mit beiden Mitteln, Intervall, Klasse, Rang und Grund.
- **Übernommen/verworfen:** Übernommen: der Plan des Agenten mit den Ergänzungen von schwagia (Erwartung für (c),
  Kommentar zu Bern im Build-Test, Halt nach dem ersten Commit). Verworfen (schwagia): Notebook-Nummer 09, sie ist
  für Issue #36 reserviert.

## 2026-11-14 — Entscheidung: Name und Reihenfolge der Gründe (Team: schwagia, Hn1016; Review PR zu Issue #38)

Anlass: Review von Hn1016 auf den PR zu Issue #38. Ersetzt im Eintrag «Details der Rangliste» vom 2026-11-12 in
Punkt 4 den Namen des ersten Grundes und die Reihenfolge der Prüfung.

- **Alte Regel:** Gründe in dieser Reihenfolge geprüft: «nie gemessen» (keine Fahrt im Fenster), «zu wenige Fahrten»
  (weniger als `MIN_TRIPS` im ganzen Zeitraum), «zu wenige Betriebstage» (weniger als `MIN_DAYS` im ganzen Zeitraum
  oder weniger als `MIN_DAYS_WINDOW` im Fenster).
- **Neue Regel:** Der Grund «nie gemessen» heisst «keine Fahrt im Fenster». Geprüft wird in dieser Reihenfolge:
  1. «zu wenige Fahrten»: weniger als `MIN_TRIPS` Fahrten im ganzen Zeitraum.
  2. «zu wenige Betriebstage»: weniger als `MIN_DAYS` Betriebstage im ganzen Zeitraum.
  3. «keine Fahrt im Fenster».
  4. «zu wenige Betriebstage»: weniger als `MIN_DAYS_WINDOW` Betriebstage im Fenster.
- **Grund (Review Hn1016):** «nie gemessen» bedeutet im One-Pager und im Log vom 2026-10-25 einen Halt ohne
  `REAL`-Zeit. Ein Abschnitt ohne Fahrt in einem Fenster ist etwas anderes; derselbe Name für beides führt im
  Bericht in die Irre.
- **Grund für die Reihenfolge (Team):** Zuerst wird geprüft, ob ein Abschnitt überhaupt zur Basis gehört
  (Mindestzahl im Zeitraum), erst dann, ob er in einem Fenster fährt. So zeigt die Tabelle getrennt, welche
  Abschnitte grundsätzlich zu selten befahren sind und welche nur zu bestimmten Zeiten nicht fahren.
- **Folge der Reihenfolge:** Ein Abschnitt, der die Mindestzahl im ganzen Zeitraum nicht erfüllt, hat in allen 13
  Fenstern denselben Grund. Die Spalte «zu wenige Fahrten» zählt darum in jedem Fenster 130. Werte, Klassen und
  Ränge ändern sich nicht (Befund zu Issue #38, «Nach dem Review geprüft»).
- **Umsetzung:** `src/sbb_delays/ranking.py`, Kopf von `tests/fixtures/ranking_cases.csv`, `tests/test_ranking.py`,
  `tests/test_build.py` (ein Abschnitt mit 30 Fahrten: 13 × «zu wenige Fahrten»), Spalte `keine_fahrt` in
  `notebooks/10_rangliste_pruefung.py`. Die Daten der Fixture und die Erwartungswerte der Fälle mit Wert sind nicht
  geändert.

## 2026-11-14 — Hypothese: LEB, MBC und ZB im Kanton Zürich (Issue #36, vor der Analyse notiert)

Anlass: Die Entscheidung «Raum» vom 2026-11-10 (Issue #32) hält fest, dass LEB, MBC und ZB laut Team nicht im Kanton
Zürich fahren; an den Daten ist das nicht geprüft. Die drei fielen im Befund zu H1 (2026-10-06) mit tiefer
`REAL`-Abdeckung auf (LEB 65 %, MBC 85 %, ZB 88 %). Basis: Abschnittsfahrten aus `uv run build`, 1.8.2025 bis
31.7.2026, beide Halte im Kanton Zürich (Kanton aus dem Schnappschuss der Haltestellenliste, `period.py`).

- **Erwartung (schwagia, im Issue):** 0 Abschnittsfahrten von LEB, MBC und ZB im Kanton Zürich.
- **Wie gezählt wird (Entscheid hasan8953):**
  - Betreiber einer Abschnittsfahrt: `BETREIBER_ABK` am Halt A, aus den Tagesdateien über `BETRIEBSTAG` und `ZEILE`,
    weil er im Abschnitts-File fehlt. Eine Fahrt hat nur einen Betreiber (Befund H2, 2026-10-06).
  - Gegenprobe Abkürzung: Dieselbe Zählung für die ganze Schweiz. Hat dort einer der drei 0 Abschnittsfahrten, ist
    die Abkürzung falsch und die Zürcher 0 sagt nichts.
  - Gegenprobe Messung: Zeilen der drei Betreiber an Zürcher Halten in den Tagesdateien, unabhängig vom Status.
    Gehalten ist die Erwartung nur, wenn auch diese Zahl 0 ist.
  - Dazu die fünf Betreiber mit den meisten Zürcher Abschnittsfahrten, mit Anteil am Total.
- **Was schon bekannt ist:** die Zahl der Zürcher Abschnittsfahrten im Zeitraum (Befund zu #33); nach Betreiber ist
  sie nicht gezählt.
- *Folge bei Widerlegung:* Der Befund nennt die betroffenen Abschnitte mit Zahl der Fahrten. Ob sie ausgeschlossen
  oder separat ausgewiesen werden, entscheidet das Team; die Aussage im One-Pager bleibt bis dahin stehen.

## 2026-11-14 — Befund: LEB, MBC und ZB im Kanton Zürich (Issue #36)

Berechnet in `notebooks/09_betreiber_zuerich.py` nach der Hypothese oben (Commit `5efaf1b`, gepusht am 2026-11-14 um
14:31:36 laut Aktivität des Branches auf GitHub; Notebook `6a20dc4` gepusht um 14:36:38).
Basis: 49'767'826 Abschnittsfahrten in der Schweiz, 1.8.2025 bis 31.7.2026, davon 7'739'652 mit beiden Halten im
Kanton Zürich (wie Befund zu #33). Jede Abschnittsfahrt hat über `BETRIEBSTAG` und `ZEILE` genau einen Betreiber an A.

**Gestützt: 0 Abschnittsfahrten von LEB, MBC und ZB im Kanton Zürich.**

| Betreiber | Abschnittsfahrten Schweiz | Abschnittsfahrten Kanton Zürich | Zeilen an Zürcher Halten, alle Status |
|---|---|---|---|
| LEB | 595'499 | 0 | 0 |
| MBC | 190'099 | 0 | 0 |
| ZB | 982'143 | 0 | 0 |

- Gegenprobe Abkürzung: Alle drei kommen in der Schweiz vor; die Abkürzungen gehören zu «Lausanne-Echallens-Bercher»,
  «Transports de la région Morges-Bière-Cossonay» und «Zentralbahn» (`BETREIBER_NAME`).
- Gegenprobe Messung: Auch ohne Bedingung `REAL` hat keiner der drei eine Zeile an einem Zürcher Halt.
- Betroffene Abschnitte: keine.

**Die fünf Betreiber mit den meisten Abschnittsfahrten im Kanton Zürich**

| Betreiber | Abschnittsfahrten | Anteil |
|---|---|---|
| SBB | 5'592'970 | 72.3 % |
| THURBO | 976'719 | 12.6 % |
| SZU | 871'212 | 11.3 % |
| AVA-bd | 188'234 | 2.4 % |
| SOB-sob | 110'456 | 1.4 % |

Die fünf decken 7'739'591 der 7'739'652 Zürcher Abschnittsfahrten ab; 61 entfallen auf weitere Betreiber.

- **Folge:** Die Aussage im One-Pager («LEB, MBC und ZB fahren nicht im Kanton Zürich; ein Ausschluss ist nicht
  nötig») ist an den Daten bestätigt. Keine Änderung am Raum.

## 2026-11-14 — KI-Einsatz: Issue #36

- **Aufgabe:** prüfen, ob LEB, MBC und ZB im Kanton Zürich Abschnittsfahrten haben.
- **Mine:** das Issue mit der Erwartung (schwagia); die Entscheide zur Zählweise (hasan8953): beide Gegenproben
  aufnehmen, Betreiber am Halt A.
- **Delegated:** Claude Code hat den Hypothesen-Eintrag, das Notebook 09, den Befund und diesen Eintrag geschrieben.
  Vorschläge des Agenten, von hasan8953 entschieden: die zwei Gegenproben und der Betreiber am Halt A. Entscheid des
  Agenten nach dem Lauf: die Zeile, wie viele Zürcher Abschnittsfahrten die fünf Betreiber abdecken.
- **Prüfung:** Die Verbindung mit den Tagesdateien ergibt so viele Abschnittsfahrten wie das Abschnitts-File
  (49'767'826), keine ohne Betreiber; die Zürcher Summe entspricht dem Befund zu #33. `ruff` und `marimo check`
  laufen durch. `uv run pytest` unter Windows: 61 bestanden, 1 fehlgeschlagen
  (`test_force_rebuilds_processed_but_not_raw`: `Path.rename` in `build.py` überschreibt unter Windows keine bestehende
  Datei); der Fehler liegt nicht in diesem Paket und ist nicht behoben.

## 2026-11-14 — Hypothese: A6, Zuordnung der Abschnitte zu data.sbb.ch (Issue #42, vor der Analyse notiert)

Anlass: A6 in `docs/assumptions.md` ist offen (mittel/tief, kein Log-Eintrag). Die Normierung pro Streckenkilometer
und die Baseline «sortiert nach Zugzahl» (Eintrag «Hauptkennzahl» vom 2026-11-10) brauchen die Zuordnung. Basis: die
394 Zürcher Abschnitte mit Wert im Fenster «ganzer Zeitraum» aus dem Pipeline-Schritt `ranking` (Befund zu #38),
1.8.2025 bis 31.7.2026.

- **Erwartung (schwagia, im Issue):**
  - (1) Mindestens 80 % der 394 Abschnitte lassen sich eindeutig einem Streckenabschnitt mit Länge in km zuordnen.
  - (2) Mindestens 9 der Top 10 aus dem Befund zu #23 lassen sich eindeutig zuordnen.
  - (3) Für mindestens 80 % der 394 Abschnitte gibt es eine Zugzahl.
- **Wie zugeordnet und gezählt wird (Entscheid des Agenten, im Review zu bestätigen):**
  - Datensätze von data.sbb.ch: `linie-mit-betriebspunkten` (Linie und Kilometer je Betriebspunkt, mit `bpuic`) für
    die Länge, `zugzahlen` (Züge pro Streckenabschnitt und Jahr, mit `von_bpuic` und `bis_bpuic`) für die Zugzahl.
    Geladen über `sbb_delays.download`, mit Prüfsumme in `data/raw/manifest.csv`. Der Schlüssel ist die `BPUIC`;
    Namen werden nicht verglichen.
  - Länge, je Abschnitt A→B: «eindeutig», wenn A und B auf genau einer gemeinsamen Linie liegen; die Länge ist dann
    der Betrag der Differenz der Kilometer. «mehrdeutig», wenn sie auf mehreren gemeinsamen Linien liegen oder ein
    Halt auf der gemeinsamen Linie mehrere Kilometerwerte hat. «nicht zuordenbar», wenn A oder B im Datensatz fehlt
    oder die beiden keine gemeinsame Linie haben (der Weg wechselt die Linie). Der Grund steht je Abschnitt dabei.
  - Zugzahl, je Abschnitt A→B, für das jüngste Jahr im Datensatz: «eindeutig», wenn die Kette der Streckenabschnitte
    von A bis B lückenlos gefunden wird und es nur eine solche Kette gibt (im einfachsten Fall ein Eintrag von A bis
    B). Führt der Abschnitt über mehrere Streckenabschnitte, stehen die kleinste und die grösste Zugzahl der Kette
    im Befund; welche gilt, wird hier nicht entschieden. «mehrdeutig» bei mehreren Ketten, «nicht zuordenbar» sonst.
    Die Richtung wird nicht verlangt: Ein Eintrag B→A zählt für A→B, der Befund nennt, wie oft das vorkommt.
  - (1) und (3): Der Nenner ist immer 394; gehalten, wenn der Anteil «eindeutig» mindestens 80 % beträgt.
    «mehrdeutig» zählt nicht als zugeordnet.
  - (2): die zehn Abschnitte mit Rang 1 bis 10 im Fenster «ganzer Zeitraum» (Rang nach Mittel × Fahrten mit
    Referenzwert, Tabelle im Befund zu #23). Gehalten, wenn mindestens 9 bei der Länge «eindeutig» sind. Die Zahl
    für die Zugzahl steht daneben, ohne eigene Erwartung.
- **Was schon bekannt ist:** Am 2026-11-14 wurden nur die Beschreibungen der Datensätze im Katalog gelesen (Namen,
  Felder, Zahl der Zeilen: `linie-mit-betriebspunkten` 1'900, `zugzahlen` 30'328); keine Zeile ist geladen, nichts
  ist zugeordnet. `zugzahlen` hat ein Feld für die Infrastrukturbetreiberin; ob die Datensätze die Strecken anderer
  Betreiberinnen im Kanton Zürich (zum Beispiel SZU) enthalten, ist nicht geprüft. Einen eigenen Datensatz
  «Kilometrierungspunkte» hat die Suche im Katalog nicht gefunden; die Kilometer kommen aus
  `linie-mit-betriebspunkten`.
- *Folge bei Widerlegung:* Nichts wird automatisch geändert. Das Team entscheidet nach dem Befund, ob die Zuordnung
  verwendet wird oder Plan B gilt (Fahrten aus den IstDaten statt Zugzahl, Luftlinie aus den Koordinaten der Service
  Points statt km). Plan B wird in diesem Paket nicht umgesetzt.

## 2026-11-14 — Hypothese, Nachtrag: A6, was eine «Kette» ist (Issue #42, vor dem Zuordnen notiert)

Anlass: Die beiden Datensätze sind geladen (`data/raw/manifest.csv`, Abruf 2026-11-14) und ihr Aufbau ist
angeschaut; die 394 Abschnitte sind noch mit keinem der beiden verbunden. Der Aufbau zeigt, dass der Eintrag oben bei
der Zugzahl nicht genau genug ist. Die Erwartungen (1), (2), (3) bleiben unverändert.

- **Was der Aufbau zeigt (ohne die 394 Abschnitte):**
  - `zugzahlen` ist ein Netz aus Kanten zwischen Betriebspunkten, auch solchen ohne Halt (Abzweigungen, Spurwechsel).
    Jüngstes Jahr 2025, je Kante bis zu vier Zeilen (Personen- und Güterverkehr, zwei Richtungen), in wenigen
    Fällen eine Zeile doppelt. 2025 im Personenverkehr: 1'570 Kanten, Betreiberinnen SBB, BLS, SOB, TPF, TRAVYS,
    HBL, HBS, DB. 10 Zeilen je Jahr haben keine `BPUIC`.
  - Die Nummern der Strecken in `zugzahlen` und der Linien in `linie-mit-betriebspunkten` sind verschiedene
    Nummernkreise (nur 8 gleiche Nummern, mit anderen Namen). Die Zugzahl kann darum nicht über die Linie gesucht
    werden, nur über die `BPUIC` im Netz.
  - `linie-mit-betriebspunkten`: 1'900 Zeilen, 1'358 Betriebspunkte auf 324 Linien; 409 Betriebspunkte liegen auf
    mehr als einer Linie; kein Betriebspunkt hat auf derselben Linie zwei Kilometerwerte.
- **Präzisierung (Entscheid des Agenten, im Review zu bestätigen):**
  - Netz: die Kanten des Jahres 2025 im Personenverkehr, ohne Richtung, über `von_bpuic` und `bis_bpuic`.
  - Kette von A nach B: der kürzeste Weg im Netz, gemessen an der Zahl der Kanten. In einem Netz mit Maschen gibt es
    fast immer mehrere Wege; «nur eine Kette» heisst darum: genau ein kürzester Weg. «mehrdeutig»: mehrere gleich
    kurze Wege. «nicht zuordenbar»: A oder B ist kein Knoten im Netz, oder es gibt keinen Weg.
  - Zugzahl einer Kante: Summe der beiden Richtungen im Personenverkehr 2025; eine doppelte Zeile zählt einmal. Im
    Befund stehen je Abschnitt die Zahl der Kanten der Kette und die kleinste und grösste Zugzahl.
  - Der kürzeste Weg kann ein anderer sein als der gefahrene. Der Befund nennt darum die Verteilung der Zahl der
    Kanten und Beispiele mit langen Ketten; eine Schwelle dafür gibt es nicht.
  - Länge: unverändert (genau eine gemeinsame Linie, Differenz der Kilometer).
- **Was schon bekannt ist:** nur das oben Genannte und die Top 10 aus dem Befund zu #23. Ob ein Abschnitt in einem
  der Datensätze vorkommt, ist nicht nachgeschaut.

## 2026-11-14 — Befund: A6, Zuordnung der Abschnitte zu data.sbb.ch (Issue #42)

Berechnet in `notebooks/11_zuordnung_data_sbb.py` nach der Hypothese oben (Commit `d451249`) und dem Nachtrag
(Commit `80e83dc`), beide gepusht vor dem Zuordnen. Basis: die 394 Zürcher Abschnitte mit Wert im Fenster «ganzer
Zeitraum» (`ranking_2025-08_2026-07_b176f2ef.parquet`), zusammen 7'738'519 Abschnittsfahrten, wie im Befund zu #38.
Datensätze von data.sbb.ch, Abruf 2026-11-14, Prüfsummen in `data/raw/manifest.csv`: `linie-mit-betriebspunkten`
(1'900 Zeilen) und `zugzahlen` (30'328 Zeilen, jüngstes Jahr 2025).

| Ziel | eindeutig | mehrdeutig | nicht zuordenbar | Anteil eindeutig | Anteil der Fahrten eindeutig |
|---|---|---|---|---|---|
| Länge (km) | 275 | 2 | 117 | 69.8 % | 66.5 % |
| Zugzahl | 340 | 4 | 50 | 86.3 % | 85.9 % |

- **(1) nicht gehalten.** 275 von 394 Abschnitten (69.8 %) haben genau eine gemeinsame Linie und damit eine Länge
  (Erwartung mindestens 80 %). Die Längen liegen zwischen 0.93 und 15.55 km, Median 2.85 km.
- **(2) nicht gehalten.** 5 der Top 10 haben eine Länge (Erwartung mindestens 9): Rang 2, 4, 7, 8 und 10. Ohne Länge
  sind Rang 1 (Zürich HB → Zürich Oerlikon), 3 (Zürich Flughafen → Zürich Oerlikon), 5 (Zürich HB → Zürich Wiedikon),
  6 (Winterthur → Stettbach) und 9 (Uster → Zürich Stadelhofen), alle mit dem Grund «keine gemeinsame Linie». Eine
  Zugzahl haben alle 10.
- **(3) gehalten.** 340 von 394 Abschnitten (86.3 %) haben genau einen kürzesten Weg im Netz und damit eine Zugzahl
  (Erwartung mindestens 80 %).
- **Gründe bei der Länge (117 Abschnitte, 2'505'371 Fahrten):**
  - «keine gemeinsame Linie», 61 Abschnitte mit 1'359'274 Fahrten: A und B stehen im Datensatz, aber auf
    verschiedenen Linien; der Weg wechselt die Linie, oft in einem Knoten. Beispiele: Zürich HB ↔ Zürich Stadelhofen
    (je rund 127'700 Fahrten), Zürich HB ↔ Zürich Oerlikon, Zürich Oerlikon ↔ Zürich Flughafen, Winterthur ↔
    Winterthur Grüze.
  - A oder B fehlt im Datensatz, 56 Abschnitte mit 1'146'097 Fahrten (50 mit beiden Halten, je 3 mit A oder B). Nach
    der Linie der Fahrten sind es vor allem S4 und S10 (28 und 16 Abschnitte), S17 (8) und S13 (6): Strecken, die im
    Datensatz der SBB nicht geführt sind. Beispiele: Adliswil → Sood-Oberleimbach, Zürich HB ↔ Zürich Selnau,
    Dietikon ↔ Dietikon Schöneggstrasse, Wädenswil ↔ Burghalden.
  - «mehrdeutig», 2 Abschnitte: Zürich Hardbrücke ↔ Zürich Altstetten liegt auf zwei gemeinsamen Linien; die beiden
    Längen unterscheiden sich um 5 m.
- **Gründe bei der Zugzahl (54 Abschnitte):** 50 «nicht zuordenbar», weil A oder B kein Knoten im Netz ist (46 mit
  beiden Halten, je 2 mit A oder B; 1'059'478 Fahrten); «kein Weg im Netz» kommt nicht vor. 4 «mehrdeutig» mit zwei
  gleich kurzen Wegen: Zürich HB ↔ Zürich Wipkingen und Zürich HB ↔ Winterthur.
- **Wie gut die Zugzahl ist, wo sie eindeutig ist (beschreibend, ohne Erwartung):**
  - 200 der 340 Ketten bestehen aus einer Kante, 71 aus zwei, 23 aus drei, 46 aus vier bis dreizehn (589'900
    Fahrten). Die längsten: Winterthur ↔ Zürich Stadelhofen (13 Kanten), Winterthur ↔ Stettbach (11), Winterthur ↔
    Zürich Flughafen und Zürich HB ↔ Wädenswil (10).
  - Bei 224 der 340 ist die Zugzahl auf der ganzen Kette gleich, bei 256 weicht die grösste höchstens 10 % von der
    kleinsten ab. Bei 70 ist die grösste mehr als das 1.5-Fache der kleinsten, bei 57 mehr als das Doppelte.
    Beispiel Rang 5, Zürich HB → Zürich Wiedikon: 91'220 bis 779'381 Züge auf drei Kanten. Für diese Abschnitte gibt
    es nicht «die» Zugzahl.
  - Alle 275 Abschnitte mit Länge haben auch eine Zugzahl; 63 haben eine Zugzahl ohne Länge.
- **Grenzen:**
  - Der kürzeste Weg im Netz ist nicht geprüft gegen den gefahrenen Weg; bei den langen Ketten kann er ein anderer
    sein.
  - `zugzahlen` gilt für das Kalenderjahr 2025, der Zeitraum der Rangliste ist 1.8.2025 bis 31.7.2026, mit dem
    Fahrplanwechsel vom 14.12.2025. Die Zugzahl zählt alle Personenzüge auf der Kante, beide Richtungen zusammen,
    auch solche, die den Abschnitt in den IstDaten anders befahren (andere Haltefolge); die Rangliste trennt die
    Richtungen.
  - Die Länge aus der Differenz der Kilometer gilt nur auf einer Linie. Ob sie dort der gefahrenen Länge
    entspricht, ist nicht geprüft.
  - Die Datensätze sind der Stand vom 2026-11-14; data.sbb.ch liefert nur den aktuellen Stand. Wer später frisch
    lädt, bekommt einen anderen Stand. Das Notebook vergleicht darum die Prüfsummen der geladenen Dateien mit denen
    dieses Befunds und meldet eine Abweichung deutlich (Review schwagia). Einen festen Schnappschuss als Release wie
    bei der Haltestellenliste (#26) gibt es nicht, weil die Datensätze für die Rangliste nicht verwendet werden.
  - Nur die 394 Abschnitte mit Wert; die 130 mit «zu wenige Fahrten» sind nicht zugeordnet.
- **Entscheidung (Team: schwagia, Hn1016; 2026-11-14 auf Vorschlag des Agenten, bestätigt im Review), Status in
  `docs/assumptions.md`:** A6 ist für die Länge widerlegt und für die Zugzahl nur teilweise gestützt. Es gilt Plan B
  für beide Grössen:
  - Länge: Luftlinie aus den Koordinaten der Service Points, für alle Abschnitte gleich gerechnet. Die Zuordnung
    scheitert bei 30 % der Abschnitte und bei der Hälfte der Top 10, und zwar aus Gründen im Aufbau der Daten
    (Linienwechsel in Knoten, Strecken ausserhalb des Datensatzes); eine Rangliste «pro km» nur für 275 Abschnitte
    liesse gerade die Abschnitte um Zürich HB weg.
  - Zugzahl: Fahrten aus den IstDaten. Sie gibt es für alle 394 Abschnitte, je Richtung und für genau den Zeitraum
    der Rangliste; `zugzahlen` deckt 86 % ab, gilt für ein anderes Jahr und gibt bei 70 Abschnitten keine einzelne
    Zahl.
  - Plan B wird in diesem Paket nicht umgesetzt. Ob die Luftlinie für «pro km» taugt, wird im Paket Kennzahlen
    geprüft, an den 275 Längen aus der Zuordnung, mit der Erwartung vor dem Lauf. Vorschlag von schwagia aus dem
    Review, dort festzulegen: Die Luftlinie beträgt im Median mindestens 85 % der Streckenlänge, und die
    Rangkorrelation der beiden Längen ist mindestens 0.9.

## 2026-11-14 — KI-Einsatz: Issue #42

- **Aufgabe:** die 394 Zürcher Abschnitte mit Wert den Linien, Kilometern und Zugzahlen von data.sbb.ch zuordnen und
  zählen, für wie viele das eindeutig gelingt.
- **Mine:** das Issue mit den Erwartungen (1), (2), (3) (schwagia); der Auftrag, die Hypothese und den Nachtrag vor
  dem Zuordnen zu committen und zu pushen (Hn1016); die Entscheidung zu Plan B (Hn1016, zur Bestätigung durch
  schwagia).
- **Delegated:** Claude Code hat die Einträge im Log, `fetch_sbb_dataset()` in `download.py` mit zwei Tests und das
  Notebook 11 geschrieben. Entscheide des Agenten: die Wahl der beiden Datensätze; die Regeln für «eindeutig»,
  «mehrdeutig» und «nicht zuordenbar» (Hypothese); nach dem Blick auf den Aufbau der Daten die Präzisierung «genau
  ein kürzester Weg im Netz» (Nachtrag, vor dem Zuordnen); Zugzahl einer Kante als Summe beider Richtungen im
  Personenverkehr 2025; die beschreibenden Zahlen im Befund (Länge der Ketten, Spanne der Zugzahl, Anteil der
  Fahrten); der Vorschlag für die Entscheidung.
- **Prüfung:**
  - Die Basis hat 394 Abschnitte und 7'738'519 Fahrten, wie im Befund zu #38; die Top 10 der neu gebauten
    Ranglisten-Datei sind die aus dem Befund zu #23.
  - Der erste eigene Test für `fetch_sbb_dataset()` scheiterte: Die Suche nach `zugzahlen_*.csv` fand auch
    `zugzahlen_pro_monat_…`. Korrigiert wurde die Funktion (Muster mit Jahreszahl), nicht der Test.
  - Jeder der 394 Abschnitte hat je Ziel genau einen Status; die Summen der Tabelle ergeben 394.
  - Nicht geprüft: ob der kürzeste Weg der gefahrene ist, und die Längen gegen eine zweite Quelle.
  - Im Review (2026-11-15): Mit den Dateien des Befunds zeigt das Notebook «Die geladenen Datensätze haben die
    Prüfsummen des Befunds #42» und dieselbe Tabelle (275/2/117 und 340/4/50). Mit veränderten Kopien beider Dateien
    (andere Zeilenenden, sonst gleicher Inhalt) erscheint die Meldung «Anderer Stand als im Befund #42» mit beiden
    Dateinamen. Die Meldung kann also auslösen; ob sie bei einem echten neuen Stand von data.sbb.ch auslöst, ist
    nicht mit einem zweiten Abruf geprüft.
- **Reihenfolge:** Hypothese `d451249` gepusht, dann die beiden Datensätze geladen und ihr Aufbau angeschaut (ohne
  die 394 Abschnitte), dann der Nachtrag `80e83dc` gepusht, erst danach die Zuordnung. Die Erwartungen sind nicht
  geändert.
- **Abweichung beim Bau:** `sections` und `ranking` wurden lokal direkt gebaut (`build.build_sections()`,
  `build.build_ranking()`), nicht mit `uv run build`, weil die Monatsarchive aus Platzgründen lokal gelöscht sind;
  die Tagesdateien in `data/processed/istdaten_rail/` sind unverändert.
- **Im Review (2026-11-15, schwagia):** die Prüfsummen-Meldung im Notebook; die Entscheidung als Team-Entscheid;
  die Prüfung der Luftlinie im Paket Kennzahlen mit den vorgeschlagenen Erwartungen. Claude Code hat die drei Punkte
  umgesetzt und die Meldung mit einer veränderten Kopie eines Datensatzes ausgelöst (Prüfung unten).
- **Übernommen/verworfen:** Übernommen: Plan und Zählweise des Agenten; der Vorschlag «Plan B für beide Grössen»
  (Hn1016, nach der Gegenüberstellung mit der Alternative «Plan B nur für die Länge»). Verworfen: Plan B nur für
  die Länge.

## 2026-11-15 — Entscheidung: Top 10 nur aus Verstärkern (Issue #45)

Anlass: Review zum PR zu Issue #38. Rang 7 der Rangliste, Zürich HB → Zürich Hardbrücke, hat 0.19 min pro Fahrt
(Intervall [0.18, 0.19]) und ist «neutral»; der Rang kommt von 128'172 Fahrten (Befunde #23 und #38). Die
Hauptkennzahl (Mittel × Fahrten) und die Klasse (Mittel der Tagesmittel ab 0.25 min) messen Verschiedenes.

- **Entscheidung (Team: schwagia, Hn1016; Vorschlag Hn1016, Bestätigung im Review):** Die Top 10 der Verstärker sind
  die zehn Abschnitte der Klasse «Verstärker» mit der grössten Hauptkennzahl. Die Top 10 der Absorber sind die zehn
  Abschnitte der Klasse «Absorber» mit dem negativsten Zuwachs (kleinste Hauptkennzahl), also die, die am meisten
  Verspätung abbauen. Das gilt je Zeitfenster mit der Klasse dieses Fensters, also auch für «7 der Top 10 in beiden
  Fahrplänen» (Eintrag «Stabilität»).
- **Alternative:** Top 10 nach der Hauptkennzahl allein, neutrale Abschnitte gekennzeichnet und im Bericht genannt.
  Verworfen: Die Frage der Aufgabenstellung lautet, welche Abschnitte Verspätungen systematisch vergrössern.
  «Systematisch» ist mit der Klasse festgelegt (Eintrag «Systematisch»). Eine Top 10 der Verstärker mit einem
  Abschnitt, den die eigene Regel neutral nennt, widerspricht sich vor Lesern, die keine Data Scientists sind.
- **Keine Option:** `MIN_EFFECT` zu ändern. Die Schwelle von 0.25 min wurde vor dem Ergebnis festgelegt (Eintrag
  «Systematisch», 2026-11-10); sie nach dem Blick auf Rang 7 zu senken, wäre eine Regel nach dem Ergebnis.
- **Was nicht still wegfällt:** Die Rangliste (`ranking`) behält alle Abschnitte mit Wert, Rang nach der
  Hauptkennzahl und Klasse; an ihr ändert sich nichts. Der Bericht nennt jeden neutralen Abschnitt, der nach der
  Hauptkennzahl allein in der Top 10 stünde, mit Wert und Grund (Eintrag «Wert oder Grund»).
- **Folgen:**
  - Im ganzen Zeitraum fällt Zürich HB → Zürich Hardbrücke aus der Top 10, und ein Verstärker rückt nach. Welcher,
    und wie sich der Anteil der Top 10 ändert (bisher 21.8 %, Befund #23), rechnet das Paket Kennzahlen; hier ist
    nichts gerechnet.
  - Das Total des positiven Zuwachses bleibt die Summe über alle Abschnitte mit positivem Mittel (Eintrag
    «Positiver Zuwachs»), nicht nur über die Verstärker.
  - Der Vergleich mit der Baseline «sortiert nach Zugzahl» (Eintrag «Hauptkennzahl») wird damit wichtiger: Die
    Top 10 kann weiterhin vor allem Volumen abbilden, nur nicht mehr mit einem Mittel unter 0.25 min.
  - Für die Stabilitätsprüfung (Review schwagia): Ein Abschnitt mit 0.26 min im Fahrplan 2025 und 0.24 min im
    Fahrplan 2026 fällt aus der Top 10, obwohl sich sein Rang kaum ändert; die Liste sieht dann instabiler aus, als
    sie ist. Das wird hier nicht gelöst. Die Stabilitätsprüfung weist aus, wie viele Wechsel in der Top 10 von einem
    Klassenwechsel an der Grenze von 0.25 min kommen.
- **Grenze:** Die Grenze bei 0.25 min ist hart. Ein Abschnitt mit 0.24 min und sehr vielen Fahrten fehlt in der
  Top 10, einer mit 0.25 min steht darin. Der Bericht nennt darum die neutralen Abschnitte mit hoher Hauptkennzahl.

## 2026-11-15 — Entscheidung: Bezugsgrösse für den Anteil der Top 10 (Issue #45)

Anlass: One-Pager, offener Punkt «Bezugsgrösse für den Anteil der Top 10 am positiven Zuwachs». Befund #23: Mit
Referenzwert ist das Total 1'675'940 min auf 213 Abschnitten (Top 10 davon 21.8 %), roh 528'437 min auf 100
Abschnitten (Top 10 der rohen Rangliste davon 28.8 %).

- **Entscheidung (Team: schwagia, Hn1016; Vorschlag Hn1016, Bestätigung im Review):** Der Anteil der Top 10 wird
  relativ zum Klassenmittel der Soll-Fahrzeit gerechnet: Zähler und Total mit Referenzwert, wie im Eintrag
  «Positiver Zuwachs» vom 2026-11-10.
- **Begleitzahl:** Der Bericht nennt daneben den rohen Anteil: den rohen Zuwachs derselben zehn Abschnitte, geteilt
  durch das rohe Total des positiven Zuwachses. Die 28.8 % aus Befund #23 sind nicht diese Zahl; sie gelten für die
  Top 10 der rohen Rangliste, also für andere Abschnitte.
- **Alternative:** roh als Hauptzahl. Verworfen: Die Rangliste ordnet nach dem Wert mit Referenzwert, weil die rohe
  Streckenverspätung mit der Soll-Fahrzeit sinkt (+0.22 min bei 1 Minute, −0.78 min bei 5 Minuten und mehr, Befund
  #23). Ein roher Anteil für eine Top 10 mit Referenzwert mischt zwei Massstäbe, und das rohe Total hat dieselbe
  Verzerrung, die der Referenzwert entfernt.
- **Was die Zahl heisst:** Mit Referenzwert ist die Summe über alle Fahrten null, und etwa die Hälfte der Abschnitte
  hat per Konstruktion einen positiven Zuwachs. Der Anteil bedeutet «Anteil an der Verspätung über dem Durchschnitt
  der Abschnitte gleicher Soll-Fahrzeit», nicht «Anteil an den gemessenen Minuten». Der Bericht schreibt das im
  selben Satz wie die Zahl; die Begleitzahl ist für Leser, die gemessene Minuten erwarten.
- **Nicht gerechnet:** Beide Zahlen für die neue Top 10 (Eintrag «Top 10 nur aus Verstärkern») kommen aus dem Paket
  Kennzahlen.

## 2026-11-15 — KI-Einsatz: Issue #45

- **Aufgabe:** zwei Regeln festhalten, ohne Code und ohne Berechnung: wie die Top 10 gebildet wird und gegen welche
  Bezugsgrösse ihr Anteil gerechnet wird.
- **Mine:** das Issue mit den Varianten und dem Ausschluss einer Änderung von `MIN_EFFECT` (schwagia); die Wahl der
  beiden Varianten (Hn1016, zur Bestätigung durch schwagia im Review).
- **Delegated:** Claude Code hat die beiden Einträge und die Änderungen im One-Pager geschrieben und beide Varianten
  mit Begründung vorgeschlagen. Vom Agenten stammen auch: die Begleitzahl als roher Anteil derselben zehn Abschnitte
  (statt der 28.8 % der rohen Top 10), dass das Total nicht auf Verstärker eingeschränkt wird, und dass die Regel je
  Zeitfenster gilt.
- **Prüfung:** Die genannten Zahlen (0.19 min, 128'172 Fahrten, 21.8 %, 28.8 %, die beiden Totale, die Klassenmittel)
  sind aus den Befunden #23 und #38 im Log übernommen, nicht neu gerechnet. Kein Code geändert; `uv run pytest` und
  `ruff` laufen durch.
- **Im Review (2026-11-15, schwagia):** die Sortierung der Absorber ausgeschrieben (negativster Zuwachs); die Folge
  der harten Grenze für die Stabilitätsprüfung festgehalten. Claude Code hat beide Punkte eingetragen.
- **Übernommen/verworfen:** Übernommen: beide Vorschläge des Agenten. Verworfen: Top 10 nach der Hauptkennzahl mit
  gekennzeichneten neutralen Abschnitten; roh als Hauptzahl.

## 2026-11-15 — Entscheidung: Haltverspätung und Referenzwert der Halte (Issue #46)

Anlass: A8 «Referenzwert genügt» (`docs/assumptions.md`) und der offene Punkt «Referenzwert je Soll-Haltezeit» im
One-Pager. Die sieben Entscheide stammen von schwagia und standen fest, bevor gerechnet wurde. Wo «vom Agenten
ergänzt» steht, hat Claude Code die Alternative oder die Begründung dazugeschrieben; sie ist im Review zu prüfen.

1. **Haltverspätung (schwagia):** Abfahrtsverspätung minus Ankunftsverspätung am selben Halteereignis, beide `REAL`,
   aus `quality.delays()`.
   - *Alternative (vom Agenten ergänzt):* auch `PROGNOSE`-Zeiten verwenden, damit Halte mit Lücken einen Wert
     bekommen. Verworfen: Nur `REAL` ist eine Messung (Log 2026-10-25); `PROGNOSE` fliesst nicht in Ranglisten ein.
   - *Begründung (vom Agenten ergänzt):* Definition aus der Aufgabenstellung; die Bereinigungsregeln liegen nur in
     `quality.delays()` (Review PR #2, Log 2026-10-28).
2. **Frühe Ankünfte (schwagia):** Die Ankunftsverspätung wird bei 0 gekappt: Haltverspätung = Abfahrtsverspätung −
   max(Ankunftsverspätung, 0).
   - *Begründung:* Eine frühe Ankunft mit pünktlicher Abfahrt baut am Halt keine Verspätung auf; den Gewinn verbucht
     der Abschnitt davor als Absorber.
   - *Alternative:* nicht kappen; dann addieren sich Halt und Abschnitt zur Gesamtverspätung. Verworfen, weil ein
     Halt nach einem Abschnitt mit Reserve als Verstärker erschiene.
   - *Folge:* Mit Kappen addieren sich Abschnitte und Halte einer Fahrt nicht mehr genau zur Verspätung am Ende. Wie
     viel das Kappen ausmacht, prüft Erwartung (c) im Hypothesen-Eintrag.
3. **Durchfahrten (schwagia):** Halteereignisse mit `DURCHFAHRT_TF` sind ausgeschlossen: ohne Halt keine Haltezeit.
   In den Abschnitten bleiben Durchfahrten Punkte (Issue #24). Halte mit Soll-Haltezeit 0 (Soll-Ankunft und
   Soll-Abfahrt in derselben Minute) sind keine Durchfahrten und bleiben drin, als Klasse 0.
   - *Alternative (vom Agenten ergänzt):* Durchfahrten als Klasse 0 mitführen. Verworfen aus dem Grund oben: Der Zug
     hält nicht, die Differenz der beiden Zeiten ist keine Haltezeit.
4. **Klassen der Soll-Haltezeit (schwagia):** 0 (Soll-Ankunft und Soll-Abfahrt in derselben Minute), 1, 2, 3 und mehr
   Minuten.
   - *Alternative (vom Agenten ergänzt):* nur zwei Klassen (0 und ab 1 Minute) oder Klassen bis 5 und mehr wie bei
     den Abschnitten (Issue #23). Nicht gerechnet. Zwei Klassen würden die Spanne von 0.27 bis 0.44 min ab 1 Minute
     (Log 2026-10-06) in einen Wert legen. Ob 3 und mehr Minuten genug Halteereignisse für feinere Klassen hätte,
     zeigt erst der Anteil je Klasse im Befund.
5. **Referenzwert (schwagia):** Mittel der Haltverspätung (nach Entscheid 2) der Klasse über alle Zürcher
   Halteereignisse im Zeitraum aus `period.py`, für alle Halte gleich (wie Issue #23). Von jedem Halteereignis wird
   das Mittel seiner Klasse abgezogen.
   - *Alternative (vom Agenten ergänzt):* ein Referenzwert je Fahrplan oder je Linie. Verworfen wie bei den
     Abschnitten: ein Massstab für alle; Zeitfenster gehören nicht zu diesem Paket (Issue #46, «Nicht Teil davon»).
6. **Einheit (schwagia):** pro Halt (`BPUIC`), beide Richtungen zusammen (wie Issue #14).
   - *Alternative (vom Agenten ergänzt):* je Richtung, wie bei den Abschnitten (Eintrag «Richtung», 2026-11-10).
     Verworfen: Ein Halteereignis hat in den Daten keine Richtung; sie müsste aus dem Nachbarhalt abgeleitet werden.
7. **Mindestzahl (schwagia):** wie bei den Abschnitten mindestens 100 Fahrten und mindestens 30 Betriebstage im
   Zeitraum (Eintrag «Systematisch», 2026-11-10).
   - *Alternative (vom Agenten ergänzt):* 20 Fahrten wie in Issue #14 oder eine eigene Mindestzahl für Halte.
     Verworfen: dieselbe Regel für Abschnitte und Halte. Ob sie für Halte genügt, ist Teil von A10 («offen für
     Halte») und nicht Teil dieses Pakets.

## 2026-11-15 — Hypothese: Referenzwert je Soll-Haltezeit für die Haltverspätung (Issue #46, vor der Analyse notiert)

Anlass: A8 (mittel/tief, offen). Der Nebenbefund vom 2026-10-06 (September 2026, ganze Schweiz, ohne Kappen): Bei
Soll-Haltezeit 0 ist die Haltverspätung im Mittel 0.67 min, ab 1 Minute 0.27 bis 0.44 min. Basis hier: Zürcher Halte
laut Schnappschuss vom 2026-10-05, August 2025 bis Juli 2026 (`period.py`), Halteereignisse aus `quality.delays()`
mit Ankunft und Abfahrt `REAL`, Regeln aus dem Eintrag «Entscheidung: Haltverspätung und Referenzwert der Halte».
Für diesen Zeitraum und diese Basis ist zur Haltverspätung noch nichts gerechnet.

- **Erwartung (schwagia):**
  - (a) Rohe Klassenmittel: Klasse 0 zwischen 0.5 und 0.8 min; Klassen 1 und 2 je zwischen 0.2 und 0.5 min.
  - (b) Top 10 nach dem Mittel pro Fahrt, mit Mindestzahl: Roh haben mindestens 7 Halte überwiegend Soll-Haltezeit 0;
    mit Referenzwert höchstens 5; höchstens 5 Halte stehen in beiden Top 10.
  - (c) Kappen: Das Mittel der Haltverspätung mit gekappter Ankunft ist höchstens 0.2 min kleiner als ohne Kappen.
- **Ohne eigene Erwartung (schwagia):** Die Top 10 nach der Hauptkennzahl (Mittel × Fahrten) steht daneben, roh und
  mit Referenzwert. Lehre aus Issue #23 (Review PR #37): Die Verzerrung betrifft das Mittel pro Fahrt.
- **Präzisierung (schwagia, im Plan bestätigt):**
  1. (a) wird an den ungekappten Klassenmitteln geprüft (Abfahrtsverspätung − Ankunftsverspätung), weil die Spannen
     aus dem ungekappten Befund vom 2026-10-06 stammen und (a) fragt, ob die Verzerrung durch die Soll-Haltezeit im
     ganzen Zeitraum besteht. Die gekappten Klassenmittel stehen daneben, ohne eigene Erwartung; was das Kappen
     ausmacht, prüft (c).
  2. «Überwiegend Soll-Haltezeit 0» in (b): Mehr als 50 % der Halteereignisse des Halts liegen in Klasse 0. Die
     Spalte «Klasse» der Top 10 zeigt die häufigste Klasse des Halts und den Anteil der Klasse 0.
  3. (c) vergleicht das Mittel über alle Zürcher Halteereignisse der Basis: ungekappt minus gekappt, erwartet
     höchstens 0.2 min. Die Differenz je Klasse steht daneben, ohne eigene Erwartung.
  4. «Fahrten» pro Halt sind Halteereignisse mit Ankunft und Abfahrt `REAL`. Start- und Endhalt einer Fahrt fallen
     damit weg, weil ihnen eine der beiden Zeiten fehlt. Mindestzahl: mindestens 100 solche Halteereignisse an
     mindestens 30 Betriebstagen.
  5. Halteereignisse mit Soll-Abfahrt vor Soll-Ankunft fallen weg (wie `quality.dwell_bias`); ihre Anzahl steht im
     Befund.
- **Was «roh» und «mit Referenzwert» in (b) heisst (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):** In
  beiden Top 10 ist die Haltverspätung gekappt (Entscheid 2). Roh: Mittel je Halt. Mit Referenzwert: Mittel je Halt
  nach Abzug des Klassenmittels (Entscheid 5). Rang mit `rank()`, absteigend.
- **Folge bei Widerlegung:** Das Team entscheidet; nichts wird automatisch geändert.
- **Was die Erwartungen prüfen können (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):** (a) kann
  scheitern, wenn die Verzerrung im Kanton Zürich über zwölf Monate anders ist als im September 2026 in der ganzen
  Schweiz. (b) kann scheitern, wenn die rohe Top 10 nicht von Halten mit Soll-Haltezeit 0 bestimmt ist oder der
  Referenzwert sie nicht verändert. (c) kann scheitern, wenn frühe Ankünfte häufig und gross sind; dann hängt die
  Rangliste stark von Entscheid 2 ab.

## 2026-11-15 — Befund: Referenzwert je Soll-Haltezeit für die Haltverspätung (Issue #46)

Berechnet in `notebooks/12_referenzwert_halte.py` nach der Entscheidung und der Hypothese (Commit `2542ce5`, gepusht
vor dem Rechnen). Basis: Halte im Kanton Zürich laut Schnappschuss vom 2026-10-05, 1.8.2025 bis 31.7.2026.

**Basis**

| Schritt | Halteereignisse |
|---|---|
| Zürcher Halteereignisse aus `quality.delays()` mit Soll-Ankunft und Soll-Abfahrt | 7'689'546 |
| davon Durchfahrten (`DURCHFAHRT_TF`), ausgeschlossen | 6'716 |
| davon Ankunft oder Abfahrt nicht `REAL`, ausgeschlossen | 66'668 |
| davon Soll-Abfahrt vor Soll-Ankunft, ausgeschlossen | 23 |
| **Halteereignisse der Auswertung** | **7'616'139** |

Das sind 152 Halte an 365 Betriebstagen. Alle 152 erfüllen die Mindestzahl; der kleinste hat 9'257 Halteereignisse
(Langnau-Gattikon), die wenigsten Betriebstage sind 271. Die Mindestzahl schliesst hier also nichts aus. Fünf weitere
Halte haben Halteereignisse, aber keines mit Ankunft und Abfahrt `REAL` (Neuthal 264, Bäretswil 192,
Ettenhausen-Emmetschloo 160, Sihlwald 19, Zürich Langstrasse 1); sie haben keinen Wert.

**Klassenmittel der Haltverspätung je Soll-Haltezeit (min) und frühe Ankünfte**

| Soll-Haltezeit | Halteereignisse | Anteil | Mittel ungekappt | Mittel gekappt (Referenzwert) | Differenz | Ankunft früh |
|---|---|---|---|---|---|---|
| 0 min | 4'837'547 | 63.5 % | +0.69 | +0.62 | 0.07 | 18.0 % |
| 1 min | 2'038'037 | 26.8 % | +0.12 | +0.06 | 0.07 | 17.1 % |
| 2 min | 465'382 | 6.1 % | +0.19 | +0.06 | 0.13 | 27.4 % |
| 3 min und mehr | 275'173 | 3.6 % | +0.11 | −0.03 | 0.13 | 27.9 % |
| alle | 7'616'139 | 100 % | +0.49 | +0.41 | 0.07 | 18.7 % |

«Ankunft früh»: Ankunftsverspätung unter 0. Eine frühe Ankunft ist im Mittel 0.39 min zu früh; 1.1 % aller
Halteereignisse haben eine Ankunft mehr als 1 Minute zu früh.

**Top 10 nach dem Mittel pro Fahrt (min), roh und mit Referenzwert, beide mit gekappter Ankunft**

«Klasse»: häufigste Klasse der Soll-Haltezeit des Halts, in Klammern der Anteil seiner Halteereignisse in Klasse 0.

| Rang | Halt (roh) | Klasse | Fahrten | Mittel | Halt (mit Referenzwert) | Klasse | Fahrten | Mittel |
|---|---|---|---|---|---|---|---|---|
| 1 | Horgen Oberdorf | 0 (99.9 %) | 27'488 | 1.20 | Horgen Oberdorf | 0 (99.9 %) | 27'488 | 0.59 |
| 2 | Dietikon Stoffelbach | 0 (100 %) | 47'251 | 0.97 | Dietikon Stoffelbach | 0 (100 %) | 47'251 | 0.35 |
| 3 | Zürich Hardbrücke | 0 (99.5 %) | 231'593 | 0.90 | Zürich Flughafen | 2 (2.3 %) | 97'829 | 0.31 |
| 4 | Dielsdorf | 0 (100 %) | 27'861 | 0.85 | Zürich Hardbrücke | 0 (99.5 %) | 231'593 | 0.29 |
| 5 | Opfikon | 0 (100 %) | 25'562 | 0.81 | Dielsdorf | 0 (100 %) | 27'861 | 0.23 |
| 6 | Otelfingen Golfpark | 0 (100 %) | 27'242 | 0.79 | Dietikon | 1 (0.1 %) | 76'237 | 0.22 |
| 7 | Männedorf | 0 (100 %) | 31'810 | 0.79 | Saland | 2 (0.4 %) | 28'573 | 0.19 |
| 8 | Zürich Affoltern | 0 (100 %) | 28'966 | 0.76 | Opfikon | 0 (100 %) | 25'562 | 0.19 |
| 9 | Pfäffikon ZH | 0 (100 %) | 26'013 | 0.76 | Kloten | 1 (31.6 %) | 26'551 | 0.18 |
| 10 | Zürich Wiedikon | 0 (100 %) | 82'607 | 0.76 | Otelfingen Golfpark | 0 (100 %) | 27'242 | 0.17 |

**Top 10 nach der Hauptkennzahl (Mittel × Fahrten, min im Zeitraum), ohne eigene Erwartung**

| Rang | Halt (roh) | Klasse | Fahrten | Mittel | Zuwachs | Halt (mit Referenzwert) | Klasse | Fahrten | Mittel | Zuwachs |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Zürich Hardbrücke | 0 (99.5 %) | 231'593 | 0.90 | 209'142 | Zürich HB | 2 (0.0 %) | 443'394 | 0.15 | 67'501 |
| 2 | Zürich Stadelhofen | 1 (39.7 %) | 255'395 | 0.45 | 114'196 | Zürich Hardbrücke | 0 (99.5 %) | 231'593 | 0.29 | 66'170 |
| 3 | Zürich HB | 2 (0.0 %) | 443'394 | 0.18 | 79'116 | Zürich Stadelhofen | 1 (39.7 %) | 255'395 | 0.17 | 42'560 |
| 4 | Zürich Wiedikon | 0 (100 %) | 82'607 | 0.76 | 62'426 | Zürich Flughafen | 2 (2.3 %) | 97'829 | 0.31 | 30'561 |
| 5 | Dietlikon | 0 (89.9 %) | 73'554 | 0.72 | 53'242 | Dietikon | 1 (0.1 %) | 76'237 | 0.22 | 17'108 |
| 6 | Stettbach | 0 (63.0 %) | 112'760 | 0.43 | 48'102 | Dietikon Stoffelbach | 0 (100 %) | 47'251 | 0.35 | 16'531 |
| 7 | Zürich Altstetten | 1 (33.7 %) | 148'982 | 0.32 | 47'847 | Horgen Oberdorf | 0 (99.9 %) | 27'488 | 0.59 | 16'084 |
| 8 | Dietikon Stoffelbach | 0 (100 %) | 47'251 | 0.97 | 45'838 | Winterthur | 2 (0.0 %) | 144'092 | 0.09 | 12'320 |
| 9 | Schlieren | 0 (100 %) | 57'467 | 0.75 | 43'367 | Dietlikon | 0 (89.9 %) | 73'554 | 0.16 | 11'804 |
| 10 | Zürich Tiefenbrunnen | 0 (99.7 %) | 56'412 | 0.72 | 40'672 | Zürich Wiedikon | 0 (100 %) | 82'607 | 0.14 | 11'192 |

Nach der Hauptkennzahl haben roh 7 und mit Referenzwert 5 Halte überwiegend Soll-Haltezeit 0; 6 stehen in beiden
Top 10.

- **(a) für Klasse 0 gehalten, für die Klassen 1 und 2 nicht gehalten.** Ungekappt: Klasse 0 +0.69 min (Erwartung 0.5
  bis 0.8), Klasse 1 +0.12 min und Klasse 2 +0.19 min (Erwartung je 0.2 bis 0.5). Die Verzerrung durch die
  Soll-Haltezeit besteht im ganzen Zeitraum, und der Abstand zwischen Klasse 0 und den übrigen ist grösser als
  erwartet: 0.50 bis 0.58 min statt 0.23 bis 0.40 min im Befund vom 2026-10-06 (September 2026, ganze Schweiz).
  Woher der Unterschied zum 2026-10-06 kommt (Raum, Zeitraum oder Durchfahrten), ist nicht untersucht.
- **(b) roh gehalten, mit Referenzwert und für die Überschneidung nicht gehalten.** Roh haben 10 der Top 10
  überwiegend Soll-Haltezeit 0 (Erwartung mindestens 7). Mit Referenzwert sind es 6 (Erwartung höchstens 5). 6 Halte
  stehen in beiden Top 10 (Erwartung höchstens 5): Horgen Oberdorf, Dietikon Stoffelbach, Zürich Hardbrücke,
  Dielsdorf, Opfikon, Otelfingen Golfpark. Beide Male um einen Halt verfehlt.
  - Rang 10 bis 12 mit Referenzwert (Otelfingen Golfpark, Zürich Stadelhofen, Männedorf) liegen innerhalb von
    0.01 min. Die Zählung «6» hängt davon ab: Otelfingen Golfpark und Männedorf haben überwiegend Soll-Haltezeit 0,
    Zürich Stadelhofen nicht (39.7 %).
  - **Lehre (schwagia):** Die Erwartung «höchstens 5» lag unter dem Anteil, den zehn zufällige Halte ohne Verzerrung
    hätten (78.3 % überwiegend Klasse 0, also etwa 8). Sie war damit schlecht gewählt; für die Pipeline Halte wird
    eine Erwartung an diesem Grundanteil gemessen. Der Vergleich mit dem Grundanteil ist nachträglich (nächster
    Punkt) und zählt nicht als gehalten; (b) bleibt mit Referenzwert und für die Überschneidung nicht gehalten.
- **(c) gehalten.** Das Mittel über alle Halteereignisse ist gekappt 0.07 min kleiner als ungekappt (+0.41 statt
  +0.49 min; Erwartung höchstens 0.2). 18.7 % der Halteereignisse haben eine frühe Ankunft.
- **Vergleich, nach dem ersten Lauf vom Agenten ergänzt (keine Prüfung, keine Erwartung davor):** 119 der 152 Halte
  (78.3 %) haben überwiegend Soll-Haltezeit 0. Zehn zufällig gewählte Halte hätten im Mittel etwa 8 davon. Roh sind
  es 10, mit Referenzwert 6. Die Erwartung «höchstens 5» lag unter dem, was ohne jede Verzerrung zu erwarten ist.
- **Grenzen:**
  - Der Referenzwert hebt den Unterschied zwischen den Klassen auf (jedes Klassenmittel ist danach null, die Summe
    über alle Halteereignisse ebenfalls). Er hebt nicht auf, was innerhalb der Klasse 0 liegt: Dort ist die
    Haltverspätung die tatsächliche Haltezeit (bei früher Ankunft ab der Soll-Zeit), und der Wert mit Referenzwert
    ist die mittlere Haltezeit des Halts minus 0.62 min. Ob der Fahrplan an einem Halt 0.3 oder 0.9 min Haltezeit
    vorsieht, steht nicht in den Daten. Ein Halt der Klasse 0 mit hohem Wert hält länger als der Durchschnitt; ob er
    länger hält als geplant, lässt sich so nicht sagen.
  - Die Werte mit Referenzwert liegen eng: Rang 5 bis 12 nach dem Mittel pro Fahrt liegen zwischen 0.23 und
    0.17 min, Rang 10, 11 und 12 (Otelfingen Golfpark, Zürich Stadelhofen, Männedorf) gerundet alle bei 0.17 min. Die
    Zählungen in (b) hängen an Unterschieden von unter 0.01 min. Intervalle und Stabilität sind nicht gerechnet.
  - Das Kappen ist im Gesamtmittel klein (0.07 min), in den Klassen ab 1 Minute aber so gross wie das Klassenmittel
    selbst (Klasse 1: +0.12 ungekappt, +0.06 gekappt; Klasse 3 und mehr: +0.11 und −0.03).
  - Mit Referenzwert haben 54 der 152 Halte ein positives Mittel, roh 142. Der Wert heisst «mehr als ein
    durchschnittlicher Halt gleicher Soll-Haltezeit», nicht gemessene Minuten.
  - Nach der Hauptkennzahl steht mit Referenzwert Zürich HB auf Rang 1 mit 0.15 min pro Fahrt; der Rang kommt von
    443'394 Halteereignissen. Verstärker und Absorber sind für Halte nicht bestimmt.
  - Keine Zeitfenster, keine Kennzahlen, keine Ursache (laut Issue nicht Teil davon). Zu A10 («offen für Halte»)
    sagt der Befund nur, dass die Mindestzahl für alle 152 Halte erfüllt ist, nicht, wie breit die Intervalle sind.
- **Entscheidung zu A8 (Team: schwagia, Hn1016; im Review geändert):**
  - A8 bleibt «offen», Evidenz «tief»: Verzerrung im ganzen Zeitraum bestätigt, Referenzwert per Konstruktion
    klassenneutral; ob der Wert in Klasse 0 den Betrieb misst, nicht geprüft (Review Hn1016). Vor dem Review stand
    hier «teilweise», Evidenz «mittel» (schwagia, Vorschlag des Agenten).
  - **Folge:** Die Regeln 1 bis 7 gelten vorläufig. Ob Halte allein eine Rangliste bekommen, entscheidet das Team
    nach dem Paket «Halt und folgender Abschnitt» (Review Hn1016).
  - Die nicht gehaltenen Erwartungen (a) für die Klassen 1 und 2 und (b) ändern an den Regeln 1 bis 7 nichts.
- **Im Review (Hn1016):** An Zürich Hardbrücke und Zürich Wiedikon steht einem positiven Wert am Halt ein grösserer
  negativer Wert auf den Abschnitten danach gegenüber (Hardbrücke +66'170 min am Halt, −144'801 min auf den
  Abschnitten danach; roh +209'142 und −307'549). Vermutung: Bei Soll-Haltezeit 0 wird dieselbe Minute am Halt als
  Verspätung und auf dem Abschnitt danach als Abbau gezählt; der Referenzwert behebt das nicht. Das betrifft auch
  die Absorber-Liste der Abschnitte. Geprüft sind nur diese Halte und die Summen; ein Hinweis, kein Befund. Horgen
  Oberdorf und Dielsdorf zeigen das Muster nicht.

## 2026-11-15 — KI-Einsatz: Issue #46

- **Aufgabe:** prüfen, ob ein Referenzwert je Soll-Haltezeit die Verzerrung der Haltverspätung aufhebt (A8): Regeln
  und Erwartungen festhalten, dann Klassenmittel und Top 10 der Zürcher Halte roh und mit Referenzwert rechnen.
- **Mine (schwagia):** die sieben Entscheide (Definition, Kappen, Durchfahrten, Klassen, Referenzwert, Einheit,
  Mindestzahl); die Erwartungen (a) bis (c) mit ihren Werten und die Folge bei Widerlegung; dass die Top 10 nach der
  Hauptkennzahl ohne Erwartung danebensteht; die Änderung im Plan, (a) an den ungekappten Klassenmitteln zu prüfen
  (der Agent hatte gekappt vorgeschlagen); der Ablauf (Plan, Commit, eigener Push vor dem Rechnen).
- **Mine (Hn1016, im Review):** der Vergleich des Werts am Halt mit den Abschnitten danach an Zürich Hardbrücke,
  Zürich Wiedikon, Horgen Oberdorf und Dielsdorf, mit der Vermutung zur doppelt gezählten Minute; A8 zurück auf
  «offen», Evidenz «tief»; die Regeln 1 bis 7 nur vorläufig und das Paket «Halt und folgender Abschnitt» vor einer
  Rangliste der Halte.
- **Delegated:** Claude Code hat die Einträge im Log, das Notebook 12 und die Zeile A8 in `docs/assumptions.md`
  geschrieben. Vom Agenten stammen: die Präzisierungen 2 bis 5 der Hypothese (im Plan von schwagia bestätigt); die
  Alternativen zu den Entscheiden 1, 3, 4, 5, 6, 7 und die Begründung zu 1; die Absätze «Was roh und mit
  Referenzwert in (b) heisst» und «Was die Erwartungen prüfen können» (vor dem Push bestätigt); im Befund die Tabelle
  «Basis», die Mediane im Notebook, der nachträgliche Vergleich mit dem Anteil aller Halte in Klasse 0, die Grenzen
  und der Vorschlag zur Entscheidung.
- **Prüfung:**
  - Die Schritte der Basis gehen auf: 7'689'546 − 6'716 − 66'668 − 23 = 7'616'139. Die Summe der Halteereignisse
    über die vier Klassen ergibt ebenfalls 7'616'139.
  - Die Summe der Haltverspätung nach Abzug des Referenzwerts über alle Halteereignisse ist 0.
  - Das Klassenmittel der Klasse 0 (ungekappt +0.69 min) liegt beim Wert vom 2026-10-06 (+0.67 min, andere Basis).
  - Nicht geprüft: die Top 10 gegen eine zweite, unabhängige Rechnung; Intervalle; Stabilität über die Fahrpläne.
  - `uv run pytest`, `ruff` und `marimo check` laufen durch. Kein Code in `src` geändert.
- **Reihenfolge:** Entscheidung und Hypothese `2542ce5` committet, von schwagia gepusht, erst danach das Notebook
  geschrieben und gerechnet. Die Erwartungen sind nicht geändert. Nach dem ersten Lauf kam eine Zeile dazu (Anteil
  aller Halte mit überwiegend Soll-Haltezeit 0); sie ist im Notebook und im Befund als nachträglich bezeichnet.
- **Übernommen/verworfen:** Übernommen: die Präzisierungen 2 bis 5 und die ergänzten Alternativen. Verworfen
  (schwagia): (a) an den gekappten Klassenmitteln zu prüfen. Übernommen (schwagia, 2026-11-15, zur Bestätigung
  durch Hn1016 im Review): der Vorschlag zur Entscheidung zu A8; im Review von Hn1016 nicht bestätigt (nächster
  Punkt).
- **Nach dem Befund (schwagia):** die Entscheidung zu A8 mit ihrer Folge für den Pipeline-Schritt Halte; die Lehre
  zu (b), dass die Erwartung «höchstens 5» unter dem Grundanteil lag; der Hinweis, dass die Zählung «6» an Rang 10
  bis 12 hängt. Claude Code hat die drei Punkte eingetragen.
- **Im Review (2026-11-15, Hn1016):** Die Entscheidung zu A8 ist geändert («offen», «tief», Regeln vorläufig), der
  Absatz «Im Review (Hn1016)» im Befund ergänzt und `docs/assumptions.md` nachgeführt. Claude Code hat das
  eingetragen. Die Zahlen zu den Abschnitten nach Zürich Hardbrücke (−144'801 und −307'549 min) stammen aus dem
  Review und sind vom Agenten nicht nachgerechnet; die Werte am Halt (+66'170 und +209'142 min) stehen im Befund.
  Verworfen damit: der Vorschlag des Agenten «teilweise», Evidenz «mittel».

## 2026-11-15 — Hypothese: Stabilität der Rangliste (Issue #48, vor der Analyse notiert)

Anlass: One-Pager «Was», Stabilität der Rangliste über zufällige Zeitfenster und zwischen den beiden Fahrplänen. Die
Schwellen stehen im Eintrag «Stabilität» vom 2026-11-10 (Issue #32) und werden hier nicht geändert. Basis: die 394
Zürcher Abschnitte mit Wert im Fenster «ganzer Zeitraum» (Befund #38), 1.8.2025 bis 31.7.2026.

- **Erwartung (schwagia, im Issue):** Die Rangliste ist stabil nach allen drei Kriterien:
  - (1) Spearman-Rangkorrelation zwischen Fahrplan 2025 und Fahrplan 2026 mindestens 0.7.
  - (2) Mindestens 7 der Top 10 kommen in beiden Fahrplänen vor.
  - (3) Über 20 Paare zufälliger 4-Wochen-Fenster ist der Median der Spearman-Rangkorrelation mindestens 0.7.
- **Urteil:** «stabil», wenn (1), (2) und (3) gehalten sind; sonst «nicht stabil», mit dem Kriterium, das nicht
  gehalten ist. Ein Wert knapp unter einer Schwelle gilt als nicht gehalten.
- **Vermutung des Agenten, ohne Folge für das Urteil:** Der Median aus (3) liegt unter dem Wert aus (1), weil ein
  4-Wochen-Fenster rund fünfmal weniger Betriebstage hat als der kürzere Fahrplan.
- **Was schon bekannt ist:** die Top 10 im ganzen Zeitraum (Befund #23) und je Fenster die Zahl der Abschnitte mit
  Wert und der Klassen (Befund #38: Fahrplan 2025 390 mit Wert, 140 Verstärker; Fahrplan 2026 394, 142). Nicht
  angeschaut: die Ränge und die Top 10 je Fahrplan, jede Korrelation, jede Rangliste eines 4-Wochen-Fensters.
- *Folge bei Widerlegung:* Die Schwellen werden nicht angepasst. Der Bericht nennt die Rangliste dann «nicht stabil»
  und sagt, an welchem Kriterium es liegt; das Team entscheidet nach dem Befund, was das für die Top 10 heisst.

## 2026-11-15 — Entscheidung: Durchführung der Stabilitätsprüfung (Issue #48, vor der Analyse notiert)

- **Entscheidung (Vorschlag im Issue von schwagia; Einzelheiten vom Agenten, im Review zu bestätigen):**
  1. **Spearman.** Über die Hauptkennzahl (`zuwachs`) aller Abschnitte, die in beiden verglichenen Teilen einen Wert
     haben, also Verstärker, Absorber und neutrale zusammen. Gleiche Werte bekommen den mittleren Rang
     (`scipy.stats.spearmanr`). Die Zahl der Abschnitte je Vergleich steht daneben.
  2. **Fahrpläne.** Aus der Ranglisten-Datei des Pipeline-Schritts `ranking`, Fenster «Fahrplan 2025» (1.8. bis
     13.12.2025) und «Fahrplan 2026» (14.12.2025 bis 31.7.2026); nichts wird neu gerechnet.
  3. **Top 10.** Je Teil die zehn Abschnitte der Klasse «Verstärker» dieses Teils mit der grössten Hauptkennzahl
     (Eintrag «Top 10 nur aus Verstärkern»). (2) zählt die Abschnitte, die in beiden Top 10 stehen. Die Top 10 der
     Absorber wird gleich verglichen, ohne Erwartung.
  4. **4-Wochen-Fenster.** 28 aufeinanderfolgende Betriebstage (`BETRIEBSTAG`), ganz im Zeitraum; jedes Fenster
     enthält jeden Wochentag viermal. Mögliche Anfänge: 1.8.2025 bis 4.7.2026 (338 Tage).
  5. **Die 20 Paare.** `numpy.random.default_rng(48)` zieht je Paar zwei Anfänge gleichverteilt aus den 338 Tagen.
     Überlappen sich die beiden Fenster (Anfänge weniger als 28 Tage auseinander), wird das Paar verworfen und neu
     gezogen, bis 20 Paare vorliegen. Der Seed ist die Nummer des Issues und wird nach dem ersten Lauf nicht
     geändert.
  6. **Wert in einem 4-Wochen-Fenster.** Ein Abschnitt der Basis hat einen Wert, wenn er im Fenster mindestens 20
     Betriebstage mit Messung hat (`MIN_DAYS_WINDOW`; `MIN_DAYS = 30` ist in 28 Tagen nicht erreichbar). Keine
     eigene Mindestzahl an Fahrten im Fenster, wie in den 13 Fenstern von `ranking`. Referenzwert: die Klassenmittel
     des ganzen Zeitraums, für alle Fenster gleich. Klasse nach denselben Regeln (95-%-Intervall über die
     Tagesmittel, 0.25 min). Gerechnet wird mit `ranking.ranking()` auf den Abschnittsfahrten des Fensters;
     `ranking.py` wird nicht geändert.
  7. **Zufallsfenster, was gezeigt wird.** Spearman je Paar, Median, kleinster und grösster Wert. Ohne Erwartung
     daneben: je Paar die Zahl der Abschnitte mit Wert in beiden Fenstern, die Überschneidung der Top 10, und ob
     die beiden Fenster im selben Fahrplan liegen, in verschiedenen, oder ob eines den Fahrplanwechsel vom
     14.12.2025 enthält.
  8. **Wechsel in der Top 10.** Jeder Abschnitt, der in der Top 10 des einen Teils steht und in der des anderen
     nicht, bekommt genau einen Grund, in dieser Reihenfolge geprüft:
     - «kein Wert»: im anderen Teil ohne Wert.
     - «Klassenwechsel an der Grenze»: im anderen Teil «neutral», das Intervall liegt dort ganz über 0, und das
       Mittel der Tagesmittel liegt unter 0.25 min. Der Abschnitt ist nur wegen `MIN_EFFECT` kein Verstärker.
     - «Klassenwechsel, anderer»: im anderen Teil «neutral» mit einem Intervall, das die 0 enthält, oder «Absorber».
     - «Rang»: im anderen Teil Verstärker, aber nicht unter den zehn grössten.
     Zum Vergleich steht daneben die Überschneidung der zehn grössten nach der Hauptkennzahl allein, ohne Klasse.
  9. **Autokorrelation.** Für die Top 10 der Verstärker im ganzen Zeitraum: Korrelation des Tagesmittels nach
     Referenzwert mit dem des Vortags (Verzögerung 1 Kalendertag), über alle Paare aufeinanderfolgender
     Betriebstage, an denen der Abschnitt an beiden Tagen eine Messung hat. Beschreibend, ohne Erwartung.
- **Begründung:**
  - Zu 1: Das Kriterium aus #32 spricht von der Rangliste, nicht von der Top 10; darum alle Abschnitte mit Wert.
    Die Top 10 prüft (2) getrennt.
  - Zu 6: derselbe Massstab in beiden Fenstern eines Paars. Mit einem Klassenmittel je Fenster würde ein
    Unterschied im allgemeinen Niveau zweier Monate aus dem Vergleich verschwinden.
  - Zu 8: Die Grenze bei 0.25 min ist hart (Review PR #47); ohne die Trennung sähe die Top 10 instabiler aus, als
    sie ist.
- **Alternativen:** Spearman nur über die Verstärker, verworfen (dann hängt die Menge der verglichenen Abschnitte
  von der Klasse ab). Fenster, die den Fahrplanwechsel enthalten, ausschliessen, verworfen: Sie werden gezogen wie
  alle anderen und ausgewiesen.
- **Grenzen, vor dem Lauf bekannt:**
  - Die 20 Paare stammen aus demselben Jahr und teilen sich Tage; sie sind nicht unabhängig. Der Median ist eine
    Beschreibung, kein Test, und bekommt kein Intervall.
  - In einem 4-Wochen-Fenster ruht das Intervall auf 20 bis 28 Tagesmitteln und ist breiter als im ganzen Zeitraum;
    weniger Abschnitte werden Verstärker. Für die Zufallsfenster gibt es darum kein Kriterium zur Top 10.
  - Die Hauptkennzahl hängt von der Zahl der Fahrten ab. Die beiden Fahrpläne sind verschieden lang (135 und 230
    Tage); Spearman vergleicht Ränge je Teil, die Länge fällt heraus. Eine hohe Korrelation kann aber zum Teil
    daher kommen, dass viel befahrene Abschnitte in beiden Teilen viel befahren sind. Das prüft der Vergleich mit
    der Baseline «sortiert nach Zugzahl» im Paket Kennzahlen, nicht dieses Paket.
  - Positive Autokorrelation der Tagesmittel heisst: Das Intervall aus `ranking` ist zu schmal, und es gibt eher
    zu viele Verstärker und Absorber als zu wenige (Befund #38, Grenze «Betriebstage als unabhängig»).

## 2026-11-15 — Befund: Stabilität der Rangliste (Issue #48)

Berechnet in `notebooks/13_stabilitaet.py` nach der Hypothese und der Entscheidung zur Durchführung (Commit
`e1afe77`, vor dem Lauf gepusht). Basis: die 394 Zürcher Abschnitte mit Wert im ganzen Zeitraum, Ranglisten-Datei
`ranking_2025-08_2026-07_b176f2ef.parquet`.

| Prüfung | Ergebnis | Erwartung | Gehalten |
|---|---|---|---|
| (1) Spearman zwischen Fahrplan 2025 und 2026 | 0.979 (390 Abschnitte) | ≥ 0.7 | ja |
| (2) Top 10 der Verstärker in beiden Fahrplänen | 9 | ≥ 7 | ja |
| (3) Median Spearman über 20 Paare von 4-Wochen-Fenstern | 0.985 (0.964 bis 0.998) | ≥ 0.7 | ja |

- **Urteil nach den Kriterien aus Issue #32: stabil.** Alle drei Erwartungen sind gehalten, die Schwellen sind
  nicht angepasst.
- **Die Vermutung des Agenten ist nicht eingetroffen:** Der Median der Zufallsfenster (0.985) liegt nicht unter dem
  Wert zwischen den Fahrplänen (0.979).
- **Fahrpläne:** 390 der 394 Abschnitte haben in beiden Fahrplänen einen Wert (4 haben im Fahrplan 2025 zu wenige
  Betriebstage). Die ersten acht Verstärker sind dieselben; Rang 7 und 8 tauschen. Bei den Absorbern stehen
  ebenfalls 9 in beiden Top 10; nach der Hauptkennzahl allein, ohne Klasse, auch 9.
- **Wechsel in der Top 10 der Verstärker zwischen den Fahrplänen, 2 Abschnitte:**
  - Winterthur → Zürich Flughafen: Fahrplan 2025 Rang 9 mit 0.61 min, Fahrplan 2026 neutral mit 0.07 min (Intervall
    [0.03, 0.11]). Nach der Regel vor dem Lauf ein «Klassenwechsel an der Grenze».
  - Zürich Oerlikon → Zürich Flughafen: Fahrplan 2026 Rang 9 mit 0.38 min, Fahrplan 2025 Verstärker mit 0.30 min,
    aber nicht unter den zehn grössten. Grund «Rang».
  - Absorber: je ein Abschnitt, beide mit Grund «Rang» (Zürich Schweighof → Zürich Triemli, Winterthur Grüze →
    Winterthur).
- **Die Regel «Klassenwechsel an der Grenze» war zu weit gefasst.** Sie fragt nur, ob das Intervall im anderen Teil
  über 0 liegt und das Mittel unter 0.25 min, nicht, wie nahe an 0.25 min der Wert ist. Winterthur → Zürich
  Flughafen fällt von 0.61 auf 0.07 min: Das ist keine knappe Verschiebung an der Schwelle wie im Beispiel aus dem
  Review zu PR #47 (0.26 und 0.24 min), sondern ein Abschnitt, der im Fahrplan 2026 kaum mehr Verspätung aufbaut.
  Die Regel wird nicht nachträglich geändert; die Tabelle im Notebook zeigt die Mittel beider Teile. Ein knapper
  Wechsel an der Schwelle kommt zwischen den Fahrplänen nicht vor.
- **Zufallsfenster:** 20 Paare aus 40 verschiedenen Fenstern, 5 überlappende Paare verworfen. Je Paar 342 bis 386
  Abschnitte mit Wert in beiden Fenstern. Ohne Erwartung:
  - Top 10 in beiden Fenstern: Median 9, kleinster Wert 7 (elfmal 9, achtmal 8, einmal 7).
  - Von den 60 Wechseln in den Top 10 haben 53 den Grund «Rang», 6 «Klassenwechsel, anderer», 1 «Klassenwechsel an
    der Grenze», 0 «kein Wert». Der eine Fall an der Grenze ist wieder Winterthur → Zürich Flughafen (0.60 und
    0.18 min, Intervall [0.00, 0.35]), also ebenfalls kein knapper Wechsel.
  - Verstärker je Fenster: 123 bis 141 (ganzer Zeitraum 142). Die vor dem Lauf genannte Grenze «weniger Abschnitte
    werden Verstärker» wirkt nur schwach.
  - Paare in verschiedenen Fahrplänen (6 Paare) haben 0.964 bis 0.988 (Median 0.968), Paare im selben Fahrplan
    (7 Paare) 0.981 bis 0.998; die 7 Paare mit einem Fenster über dem Fahrplanwechsel 0.973 bis 0.997.
- **Kommt die Korrelation vom Volumen? (nach dem Befund gerechnet, ohne Erwartung)** Die Hauptkennzahl ist Mittel ×
  Fahrten, und die Zahl der Fahrten ist über die Zeit stabil. Dieselbe Korrelation über das Mittel pro Fahrt nach
  Referenzwert, ohne Volumen: 0.985 zwischen den Fahrplänen, Median der 20 Paare 0.987 (kleinster Wert 0.970). Über
  die Zahl der Fahrten allein: 0.955 und 0.970. Die Stabilität kommt also nicht vom Volumen; auch das Mittel pro
  Fahrt hält seine Reihenfolge. Massstab: Werden die Abschnitte des zweiten Fahrplans zufällig vertauscht, ist der
  Betrag der Korrelation im Median 0.036 und höchstens 0.157 (1000 Vertauschungen). Die Prüfung hätte scheitern
  können.
- **Kommt die Korrelation vom Referenzwert? (im Review zu PR #50 gerechnet, Frage von schwagia, ohne Erwartung)**
  Der Referenzwert ist das Klassenmittel des ganzen Zeitraums und in beiden Teilen derselbe; bei gleicher
  Soll-Fahrzeit wird in beiden Teilen dieselbe Zahl abgezogen. Dieselbe Korrelation über das rohe Mittel pro Fahrt,
  ohne Referenzwert: 0.986 zwischen den Fahrplänen, Median der 20 Paare 0.989 (0.974 bis 0.997). Der Abzug macht
  die Korrelation also nicht höher; mit Referenzwert sind es 0.985 und 0.987. Was das nicht zeigt: Auch das rohe
  Mittel enthält den Unterschied zwischen den Klassen der Soll-Fahrzeit (+0.22 bis −0.78 min, Befund #23), und der
  ändert sich mit dem Fahrplan kaum. «Vom Betrieb getragen» ist damit nicht belegt (erste Grenze unten).
- **Autokorrelation der Tagesmittel, Top 10 der Verstärker im ganzen Zeitraum (beschreibend):** bei allen zehn
  positiv, 0.13 (Zürich Oerlikon → Zürich Hardbrücke) bis 0.55 (Zürich Flughafen → Zürich Oerlikon), Median 0.30;
  je 364 Paare aufeinanderfolgender Tage. Die Betriebstage sind nicht unabhängig, das Intervall aus `ranking` ist
  zu schmal (Grenze aus Befund #38). Für die Top 10 ändert das die Klasse nicht: Ihre Mittel liegen bei 0.39 bis
  1.78 min. Für Abschnitte nahe 0.25 min oder nahe 0 ist es nicht geprüft.
- **Nebenbefund:** Mit der Regel aus Issue #45 besteht die Top 10 der Verstärker im ganzen Zeitraum aus den
  bisherigen Rängen 1 bis 6 und 8 bis 10 und neu Zürich Stadelhofen → Uster (0.77 min, 20'631 min Zuwachs, bisher
  Rang 11). Der Anteil am positiven Zuwachs ist nicht gerechnet (Paket Kennzahlen).
- **Grenzen:**
  - Stabil heisst: Die Reihenfolge der Abschnitte bleibt über die Zeit. Es sagt nichts darüber, warum ein
    Abschnitt Verspätung aufbaut. Eine Fahrzeit, die im Fahrplan dauerhaft zu knapp oder zu grosszügig ist, ergibt
    ebenfalls ein stabiles Muster.
  - Spearman über alle 390 Abschnitte misst die ganze Rangliste, von den Absorbern bis zu den Verstärkern. Ein
    hoher Wert schliesst Wechsel an der Spitze nicht aus; dafür steht Kriterium (2).
  - Ein Jahr, zwei Fahrpläne: Es gibt genau einen Fahrplanwechsel. Ob die Rangliste über weitere Wechsel hält,
    zeigt das nicht.
  - Die 20 Paare teilen sich Tage und sind nicht unabhängig; der Median ist eine Beschreibung, kein Test. Ein
    anderer Seed ist nicht gerechnet.
  - Der Referenzwert ist in allen Fenstern derselbe (Klassenmittel des ganzen Zeitraums). Er enthält die Tage
    beider Fenster eines Paars, aber auch alle anderen.
  - Nur Abschnitte, keine Halte; die Stabilität über Tageszeit, Wochentag und Jahreszeit ist nicht Teil dieses
    Pakets.
- **Entscheidung (Vorschlag des Agenten, von Hn1016 übernommen; zur Bestätigung durch schwagia im Review):** Die
  Rangliste der Abschnitte gilt als stabil nach Issue #32. Der Bericht nennt Winterthur → Zürich Flughafen als den
  Abschnitt, der mit dem Fahrplanwechsel aus der Top 10 fällt, und die Autokorrelation der Tagesmittel als Grenze
  des Intervalls. An `ranking.py` und an den Schwellen ändert sich nichts.

## 2026-11-15 — KI-Einsatz: Issue #48

- **Aufgabe:** die Rangliste der Abschnitte zwischen den beiden Fahrplänen und über 20 Paare zufälliger
  4-Wochen-Fenster vergleichen und nach den Kriterien aus Issue #32 beurteilen.
- **Mine:** das Issue mit der Erwartung, der Basis und dem Vorschlag zur Durchführung (schwagia); die Freigabe von
  Hypothese und Durchführung vor dem Push (Hn1016).
- **Delegated:** Claude Code hat die Einträge im Log und das Notebook 13 geschrieben. Entscheide des Agenten, vor
  dem Lauf festgehalten: Spearman über alle Abschnitte mit Wert; 28 Betriebstage je Fenster; Seed 48 und das
  Verwerfen überlappender Paare; keine Mindestzahl an Fahrten im Fenster; die vier Gründe für einen Wechsel in der
  Top 10; Fenster über dem Fahrplanwechsel nicht ausschliessen. Nach dem Lauf vom Agenten ergänzt: der Abschnitt
  «Kommt die Korrelation vom Volumen?» und der Hinweis, dass die Regel «Klassenwechsel an der Grenze» zu weit
  gefasst war.
- **Prüfung:**
  - Der Wert (1) ist ein zweites Mal gerechnet, als Pearson-Korrelation der mittleren Ränge in Polars statt mit
    `scipy.stats.spearmanr`: 0.9788, gleich.
  - Die Summen gehen auf: 20 Paare mit Überschneidung 9, 8 und 7 (elf-, acht- und einmal) ergeben 60 Wechsel, die
    Gründe zählen 53 + 6 + 1 + 0 = 60.
  - Jedes der 40 Fenster hat höchstens 28 Betriebstage je Abschnitt; die Basis hat 394 Abschnitte wie im Befund #38.
  - Die Vertauschung zeigt, dass die Korrelation nicht von selbst hoch ist (höchstens 0.157).
  - Nicht geprüft: ein zweiter Seed; die Werte der 4-Wochen-Fenster gegen eine zweite Rechnung (sie kommen aus
    `ranking.ranking()`, das durch die Fixture geprüft ist).
- **Reihenfolge:** Hypothese und Durchführung `e1afe77` gepusht, danach das Notebook geschrieben und zum ersten Mal
  gerechnet. Seed, Regeln und Erwartungen sind nach dem ersten Lauf nicht geändert. Nach dem ersten Lauf dazu
  gekommen sind nur die Spalten und der Abschnitt zum Volumen und eine Anmerkung im Notebook.
- **Zeiten (Review PR #50, Frage von schwagia), alle 2026-11-15, MEZ:**
  - 17:20:59 Commit `e1afe77`, 17:21:01 gepusht (`git reflog show origin/feat/issue-48-stability --date=iso`).
  - 17:22:47 Ausgabe des ersten Laufs gespeichert (Erstellzeit der Ausgabedatei des Agenten, lokal, nicht im
    Repository). Das Notebook hat der Agent zwischen Push und erstem Lauf geschrieben; ein Lauf dauert 7 Sekunden
    (40 Fenster auf den Zürcher Abschnittsfahrten im Speicher).
  - 17:27:48 Commit `6da799b` mit Notebook und Befund, 17:27:50 gepusht.
  - Belegt ist damit der Push vor dem ersten Lauf durch das Reflog; die Zeit des ersten Laufs steht nur lokal.
- **Im Review (2026-11-15, schwagia):** die Zeiten oben; die Korrelation über das rohe Mittel pro Fahrt (Zeile im
  Notebook, Absatz im Befund). Claude Code hat beides eingetragen und gerechnet.
- **Übernommen/verworfen:** Übernommen: Durchführung und Befund des Agenten. Verworfen: die Regel «Klassenwechsel an
  der Grenze» nachträglich enger zu fassen (wäre eine Regel nach dem Ergebnis).

## 2026-11-16 — Absichern: Dateien unter Windows überschreibbar (Issue #51)

- **Problem:** `Path.rename` überschreibt unter Windows keine bestehende Datei (`FileExistsError`, WinError 183),
  unter Linux schon. Die CI läuft nur unter Linux und bleibt darum grün. Zweitens schreibt `tests/test_quality.py`
  seine Testdatei ohne Kodierung; unter Windows ist das nicht UTF-8, und DuckDB liest «Zürich HB» nicht.
- **Änderung:** An den vier Stellen `build.py:129` und `:160`, `download.py:118`, `load.py:93` steht `Path.replace`
  statt `Path.rename`; `replace` überschreibt auf allen Systemen. `tests/test_quality.py` schreibt die Testdatei mit
  `encoding="utf-8"`. Neu: `test_fetch_with_overwrite_replaces_an_existing_file` in `tests/test_download.py`, weil
  das Überschreiben in `fetch` bisher keinen Test hatte.
- **Erwartung (vor dem Lauf, aus dem Issue):** vorher 2 failed und 11 errors, der neue Test ohne Fix rot; nachher
  0 failed, 0 errors.
- **Vorher** (`main` `a4c1962`, Windows 11, `uv run pytest` ohne `PYTHONUTF8`):
  `2 failed, 70 passed, 2 xfailed, 11 errors in 614.33s`. Failed: `test_force_rebuilds_processed_but_not_raw`,
  `test_ranking_follows_sections_and_its_own_rules`; die 11 errors alle in `tests/test_quality.py`
  (`_duckdb.InvalidInputException`).
- **Neuer Test ohne Fix** (Commit `f20f7de`, vor dem Fix):
  `FAILED tests/test_download.py::test_fetch_with_overwrite_replaces_an_existing_file`, Ursache
  `FileExistsError: [WinError 183] Eine Datei kann nicht erstellt werden, wenn sie bereits vorhanden ist:
  '....csv.part' -> '....csv'`.
- **Nachher** (Commit `6e553eb`, gleiche Bedingungen): `84 passed, 2 xfailed in 639.11s`. Die Erwartung hält.
- **Nach dem Review (schwagia):** Der Test für `fetch` kann in der CI nicht scheitern, weil `rename` unter Linux
  auch überschreibt. Neu prüft `tests/test_source.py`, dass in `src` kein `.rename(` steht; dieser Test scheitert auf
  jedem System. Erwartung vor dem Lauf: gegen `src` von `a4c1962` rot mit den vier Stellen, gegen den Fix grün.
  Ergebnis: rot mit `build.py:129`, `build.py:160`, `download.py:118`, `load.py:93`; gegen den Fix `1 passed`.
- **Grenzen:** Gemessen auf einem Windows-Rechner. Die CI bleibt auf Linux (Entscheid im Issue), ein neuer
  Windows-Fehler fällt dort also weiterhin nicht auf; nur der Rückfall auf `rename` wird jetzt gefangen. Weitere Dateizugriffe ohne Kodierung (z. B. in
  `tests/test_download.py`) lösen keinen Fehler aus und sind nicht geändert.

## 2026-11-16 — KI-Einsatz: Issue #51

- **Aufgabe:** die vier `rename` durch `replace` ersetzen, die Testdatei in `test_quality.py` als UTF-8 schreiben,
  einen Test für `fetch` mit `overwrite=True` ergänzen.
- **Mine:** das Issue (schwagia); der Entscheid, `encoding` und einen Test für `fetch` ins Paket zu nehmen und die
  CI auf Linux zu lassen (hasan8953, im Kommentar zum Issue vorgeschlagen, von schwagia angenommen).
- **Delegated (Vorarbeit, 2026-11-15):** Claude Code hat auf `main` `c7764df` gemessen (2 statt 1 failed, 11 errors
  ohne `PYTHONUTF8`) und den Text des Kommentars vorbereitet; hasan8953 hat ihn gepostet.
- **Delegated:** Claude Code hat den Test, die Änderungen in `src` und `tests/test_quality.py`, die Messungen und
  diesen Eintrag geschrieben. Entscheide des Agenten: Name und Inhalt des Tests (er prüft auch, dass keine
  `.part`-Datei bleibt); den Test als eigenen Commit vor dem Fix, damit der rote Lauf in der Geschichte steht.
- **Delegated (nach dem Review):** Claude Code hat `tests/test_source.py` geschrieben, gegen den alten Stand geprüft
  und den Namen im Log angepasst. Mine: den Vorschlag von schwagia übernehmen; «hasan8953» auch in den Einträgen zu
  Issue #36 einsetzen.
- **Prüfung:** die Messungen vorher und nachher oben; `uv run ruff check .` und `uv run ruff format --check .`
  laufen durch; `grep -rn ".rename(" src` findet nichts mehr.

## 2026-11-22 — Hypothese: Kennzahlen der Rangliste (Issue #53, vor der Analyse notiert)

Anlass: One-Pager «Was», Kennzahlen aus der Aufgabenstellung (Anteil der Top 10 am positiven Zuwachs, pro Fahrt, pro
km, Baseline «nach Zugzahl»). Regeln aus Issue #32 und #45, Plan B aus Issue #42; Schwellen und `ranking.py` werden
nicht geändert. Basis: die Ranglisten-Datei des Pipeline-Schritts `ranking`, Fenster «ganzer Zeitraum», 1.8.2025 bis
31.7.2026.

- **Erwartungen (Hn1016):**
  - (1) **Luftlinie.** An den 275 Abschnitten mit eindeutiger Länge aus #42 beträgt die Luftlinie im Median
    mindestens 85 % der Streckenlänge, und die Spearman-Rangkorrelation der beiden Längen ist mindestens 0.9
    (Vorschlag schwagia, Review PR #43).
  - (2) **Anteil der Top 10.** Der Anteil der Top 10 der Verstärker am positiven Zuwachs (relativ zum Klassenmittel)
    liegt zwischen 15 und 22 %. Die eigentliche Prüfung ist die Nachrechnung: Aus der Abschnittsdatei ohne die
    Ranglisten-Datei gerechnet, weicht der Anteil um höchstens 0.1 Prozentpunkte ab.
  - (3) **Baseline.** Höchstens 4 der Top 10 nach Zuwachs stehen auch in der Top 10 nach Zahl der Fahrten.
  - (4) **Regression.** Die Steigung der Streckenverspätung (nach Referenzwert) auf die Abfahrtsverspätung an A ist
    negativ.
  - (4b) **Pünktliche Abfahrt.** Mit nur den Fahrten, die A höchstens 1 Minute verspätet verlassen, bleiben
    mindestens 7 der Top 10 Verstärker.
- **Warum diese Prüfungen:**
  - (1) kann scheitern, und dann trägt «pro Luftlinien-km» im Bericht nicht.
  - (2) Der Wertebereich allein kann kaum scheitern, weil 21.8 % aus #23 bekannt sind. Darum ist die Nachrechnung
    die Prüfung: Sie scheitert, wenn die Ranglisten-Datei den Zuwachs falsch summiert.
  - (3) Bei 7 oder mehr gemeinsamen Abschnitten bildete die Rangliste vor allem das Verkehrsvolumen ab.
  - (4) kann kaum scheitern: Die Abfahrtsverspätung an A steht in der Streckenverspätung mit negativem Vorzeichen,
    jeder Messfehler darin zieht die Steigung nach unten, und verspätete Züge nutzen Fahrzeitreserven. Darum (4b).
  - (4b) kann scheitern. Dann lautet der Satz im Bericht: Die Top 10 zeigen zum Teil nur, dass pünktliche Züge
    nichts aufzuholen haben.
- **Was schon bekannt ist:** der Anteil der Top 10 mit Referenzwert aus #23 (21.8 %, damals mit dem neutralen
  Abschnitt Zürich HB → Zürich Hardbrücke); die Top 10 der Verstärker aus #48 (Zürich Stadelhofen → Uster neu dabei);
  die Fahrten einzelner Abschnitte (Zürich HB → Zürich Stadelhofen 127'689, neutral; Zürich HB → Zürich
  Hardbrücke 128'172, neutral; Zürich HB → Zürich Oerlikon 75'748, Rang 1). Nicht angeschaut: die Top 10 nach
  Fahrten, jede Luftlinie, die Regression, jede Rangliste nur mit pünktlichen Abfahrten.
- **Beschreibend, ohne Prüfung:** die Top 10 mit Mittel pro Fahrt und pro km; der rohe Anteil derselben zehn
  Abschnitte am rohen positiven Zuwachs (Begleitzahl nach #45).
- *Folge bei Widerlegung:* Schwellen und Regeln bleiben. (1): Der Bericht nennt «pro km» nur mit der Abweichung oder
  lässt es weg; das Team entscheidet. (2): Fehler in `ranking` suchen, bevor eine Zahl in den Bericht kommt. (3) und
  (4b): Der Bericht sagt, dass die Rangliste zum Teil Volumen beziehungsweise pünktliche Abfahrten abbildet.

## 2026-11-22 — Entscheidung: Durchführung der Kennzahlen (Issue #53, vor der Analyse notiert)

- **Entscheidung (Einzelheiten vom Agenten, im Review zu bestätigen):**
  1. **Top 10.** Die zehn Verstärker mit dem grössten `zuwachs` im Fenster «ganzer Zeitraum» (Eintrag «Top 10 nur
     aus Verstärkern»).
  2. **Luftlinie.** Grosskreisdistanz zwischen A und B aus `wgs84East` und `wgs84North` des Schnappschusses vom
     2026-10-05 (Erdradius 6371 km). Streckenlänge für (1): `km` der 275 eindeutig zugeordneten Abschnitte, wie in
     `notebooks/11_zuordnung_data_sbb.py`. Verhältnis = Luftlinie / Streckenlänge.
  3. **Pro km.** Mittel pro Fahrt nach Referenzwert geteilt durch die Luftlinie, in Minuten pro km.
  4. **Anteil.** Zuwachs der Top 10 geteilt durch die Summe des Zuwachses aller Abschnitte mit Wert und positivem
     Mittel (Eintrag «Positiver Zuwachs»). Nachrechnung: dieselbe Summe direkt aus der Abschnittsdatei, mit den
     Klassenmitteln und Mindestzahlen aus `ranking.py`, ohne die Ranglisten-Datei zu lesen.
  5. **Baseline.** Die zehn Abschnitte mit Wert mit den meisten Fahrten im ganzen Zeitraum, alle Klassen; gezählt
     wird die Überschneidung mit der Top 10 aus Punkt 1.
  6. **Regression.** Kleinste Quadrate über alle Zürcher Abschnittsfahrten der Abschnitte mit Wert:
     Streckenverspätung nach Referenzwert auf die Abfahrtsverspätung an A. Einmal über alle Fahrten gemeinsam,
     einmal innerhalb der Abschnitte (beide Grössen je Abschnitt um das Mittel bereinigt), damit Unterschiede
     zwischen Abschnitten die Steigung nicht tragen. (4) gilt als gehalten, wenn beide Steigungen negativ sind.
  7. **Pünktliche Abfahrt (4b).** Nur Fahrten mit Abfahrtsverspätung an A von höchstens 1 Minute, frühe Abfahrten
     eingeschlossen. Klasse mit `ranking.ranking()`, Referenzwert und Mindestzahlen wie im ganzen Zeitraum. Gezählt
     wird, wie viele der zehn Abschnitte aus Punkt 1 dort Verstärker sind.

## 2026-11-22 — Befund: Kennzahlen der Rangliste (Issue #53)

Notebook `notebooks/15_kennzahlen.py`. Basis: 394 Zürcher Abschnitte mit Wert im Fenster «ganzer Zeitraum»,
1.8.2025 bis 31.7.2026; Top 10 = die zehn Verstärker mit dem grössten Zuwachs.

- **(1) gehalten.** An den 275 Abschnitten mit eindeutiger Länge beträgt die Luftlinie im Median 95.9 % der
  Streckenlänge (erwartet ≥ 85 %); Spearman der beiden Längen 0.988 (erwartet ≥ 0.9). Am weitesten auseinander:
  Kloten ↔ Kloten Balsberg (1.21 km Luftlinie, 2.50 km Strecke, 48.5 %), Marthalen ↔ Andelfingen (65.9 %), Ossingen ↔
  Stammheim (72.1 %). «Pro Luftlinien-km» trägt im Bericht.
- **(2) gehalten.** Die Top 10 erklären 21.58 % des positiven Zuwachses nach Referenzwert (erwartet 15 bis 22 %).
  Aus der Abschnittsdatei nachgerechnet, ohne die Ranglisten-Datei: 21.58 %, Abweichung 0.000 Prozentpunkte
  (erwartet ≤ 0.1). Begleitzahl nach #45: Dieselben zehn Abschnitte haben 11.93 % des rohen positiven Zuwachses.
- **(3) gehalten.** 3 der Top 10 stehen auch in der Top 10 nach Zahl der Fahrten (erwartet ≤ 4): Zürich HB →
  Zürich Oerlikon, Zürich Oerlikon → Zürich Hardbrücke, Zürich Flughafen → Zürich Oerlikon. Die vier Abschnitte mit
  den meisten Fahrten (je rund 128'000) sind neutral oder Absorber: Zürich Hardbrücke → Zürich HB (Absorber, −0.68
  min pro Fahrt), Zürich HB → Zürich Hardbrücke (neutral, 0.19), Zürich Stadelhofen → Zürich HB (neutral, −0.19),
  Zürich HB → Zürich Stadelhofen (neutral, −0.00).
- **(4) gehalten.** Steigung der Streckenverspätung auf die Abfahrtsverspätung an A über alle 7'738'519 Fahrten
  −0.082 (Korrelation −0.19), innerhalb der Abschnitte −0.017 Minuten pro Minute. Wie in der Hypothese notiert, war
  das Vorzeichen fast sicher; innerhalb der Abschnitte ist der Zusammenhang klein.
- **(4b) gehalten.** Mit nur den Fahrten, die A höchstens 1 Minute verspätet verlassen, bleiben alle 10 der Top 10
  Verstärker (erwartet ≥ 7). Das Mittel pro Fahrt bleibt gleich oder steigt leicht (z. B. Zürich Stadelhofen → Uster
  0.76 → 0.92). Die Top 10 zeigen also nicht nur, dass pünktliche Züge nichts aufzuholen haben.
- **Top 10 (beschreibend):**

  | Rang | Abschnitt | Fahrten | Zuwachs (min) | Mittel ref. | Mittel roh | Luftlinie (km) | ref. pro km |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 1 | Zürich HB → Zürich Oerlikon | 75'748 | 70'872 | 0.94 | 0.18 | 3.72 | 0.251 |
  | 2 | Zürich Oerlikon → Zürich Hardbrücke | 73'486 | 65'570 | 0.89 | 0.25 | 3.56 | 0.250 |
  | 3 | Zürich Flughafen → Zürich Oerlikon | 58'589 | 47'814 | 0.82 | 0.09 | 4.53 | 0.180 |
  | 4 | Effretikon → Dietlikon | 36'704 | 30'857 | 0.84 | 0.13 | 5.11 | 0.165 |
  | 5 | Zürich HB → Zürich Wiedikon | 41'688 | 29'644 | 0.71 | 0.45 | 1.46 | 0.486 |
  | 6 | Winterthur → Stettbach | 26'710 | 26'406 | 0.99 | 0.21 | 14.95 | 0.066 |
  | 7 | Thalwil → Zürich Enge | 13'398 | 23'829 | 1.78 | 1.00 | 7.99 | 0.222 |
  | 8 | Uster → Zürich Stadelhofen | 27'321 | 23'694 | 0.87 | 0.09 | 12.95 | 0.067 |
  | 9 | Zürich Stadelhofen → Stettbach | 56'560 | 22'338 | 0.39 | −0.35 | 4.95 | 0.080 |
  | 10 | Zürich Stadelhofen → Uster | 26'986 | 20'631 | 0.76 | −0.01 | 12.95 | 0.059 |

- **Nebenbefund für den Bericht:** Zwei der Top 10 haben ein negatives rohes Mittel (Zürich Stadelhofen → Stettbach
  −0.35, Zürich Stadelhofen → Uster −0.01): Die Züge holen dort in Minuten gemessen Verspätung auf, nur weniger als ein
  durchschnittlicher Zürcher Abschnitt gleicher Soll-Fahrzeit. Das ist die Lesart aus #45 («mehr Verspätung als ein
  durchschnittlicher Abschnitt gleicher Soll-Fahrzeit») und muss im Bericht so stehen, nicht als gemessene Minuten.
  Daher auch der Abstand zwischen 21.58 % (relativ) und 11.93 % (roh). 8 der Top 10 sind auch roh positiv, 2 nur
  relativ zum Klassenmittel (im Review ergänzt, PR #56, schwagia). Bei langen Abschnitten ist das Klassenmittel
  negativ; ob das an Fahrzeitreserven oder an der Rundung liegt, ist offen (A7). Der Bericht beschreibt die zwei
  darum als «baut weniger ab als ein durchschnittlicher Abschnitt gleicher Soll-Fahrzeit»; Reserven sind eine
  mögliche Erklärung, kein Befund.
- **Regression je Abschnitt (im Review ergänzt, PR #56, schwagia; beschreibend, ohne Erwartung):** Die
  Aufgabenstellung verlangt je Abschnitt Achsenabschnitt (konstanter Betrag) und Steigung (proportional). Bei allen
  Top 10 liegt der Achsenabschnitt nahe am Mittel (0.40 bis 1.89 min) und die Steigung nahe 0: von −0.162 (Thalwil →
  Zürich Enge) bis +0.007 (Winterthur → Stettbach), bei 8 der 10 zwischen −0.05 und +0.01. Die Top 10 addieren also
  einen etwa konstanten Betrag und verstärken nicht proportional. Die Steigung ist nach unten verzerrt, weil die
  Abfahrtsverspätung an A mit negativem Vorzeichen in der Streckenverspätung steht (Hypothese, Punkt 4); eine
  proportionale Verstärkung wäre daher schwer zu sehen. Über alle 394 Abschnitte: Median −0.009, 123 mit positiver
  Steigung. Rechenprobe: Das Mittel der Steigungen je Abschnitt, gewichtet mit der Quadratsumme der
  Abfahrtsverspätung um ihr Mittel (`regr_sxx`), ergibt −0.0166 wie die Steigung innerhalb der Abschnitte aus (4);
  mit Fahrten gewichtet wären es −0.028.
- **Nicht Teil davon:** Absorber und Halte (warten auf #55). Zürich HB → Zürich Wiedikon (Rang 5) liegt an einem der
  beiden Halte aus #55; ob dort eine Minute doppelt gezählt wird, klärt #55.
- **Status in `docs/assumptions.md`:** A6 ergänzt: Die Luftlinie trägt als Länge (Plan B).

## 2026-11-22 — KI-Einsatz: Issue #53

- **Aufgabe:** die Kennzahlen der Rangliste rechnen und mit je einer Prüfung absichern.
- **Mine:** das Issue mit den Kennzahlen und der Prüfung der Luftlinie (schwagia); die Erwartungswerte, darunter die
  zusätzliche Prüfung (4b), und die Freigabe von Hypothese und Durchführung vor dem Push (Hn1016).
- **Delegated:** Claude Code hat den Plan der Prüfungen vorgeschlagen, darunter den Hinweis, dass (4) kaum
  scheitern kann, die Einträge im Log, das Notebook 15 und die Nachführung in One-Pager und `docs/assumptions.md`
  geschrieben. Die Nachrechnung in (2) rechnet die Klassenmittel selbst in SQL, nur die Mindestzahlen kommen aus
  `ranking.py`.
- **Prüfung:** (2) ist die Nachrechnung selbst; die Basis hat 394 Abschnitte wie im Befund #38; Zürich
  Stadelhofen → Uster steht in der Top 10 wie in #48. Nicht geprüft: die Luftlinie gegen eine zweite Formel; die
  Regression gegen ein zweites Werkzeug.
- **Reihenfolge und Zeiten (2026-11-22, MEZ):** 14:40:08 Commit `4023693` mit Hypothese und Durchführung, 14:40:10
  gepusht (`git reflog show origin/feat/issue-53-kennzahlen --date=iso`); danach das Notebook geschrieben; 14:41:48
  Start des ersten Laufs (lokal, nicht im Repository). Erwartungen und Durchführung sind nach dem Lauf nicht geändert.
- **Übernommen/verworfen:** Übernommen: Plan und Befund. Verworfen: nur das Vorzeichen in (4) als Prüfung zu nehmen
  (kann kaum scheitern).
- **Im Review (2026-11-22, schwagia):** die Regression je Abschnitt aus der Aufgabenstellung (Option «hier,
  beschreibend» gewählt von Hn1016 statt eines eigenen Pakets) und der Satz zu roh und relativ. Claude Code hat beides
  gerechnet und eingetragen. Vom Agenten ergänzt: Die Rechenprobe gilt nur mit den Gewichten `regr_sxx`, nicht mit
  der Zahl der Fahrten; die Lesart «Reserven» bleibt eine mögliche Erklärung, weil A7 die Ursache offen lässt.

## 2026-11-22 — Entscheidung: Halt und folgender Abschnitt, Durchführung (Issue #55)

Anlass: Review zu PR #49 (Hn1016). An Zürich Hardbrücke und Zürich Wiedikon steht einem positiven Wert am Halt ein
grösserer negativer Wert auf den Abschnitten danach gegenüber (Eintrag «Befund: Referenzwert je Soll-Haltezeit»,
2026-11-15, «Im Review»). Die vier Entscheide stammen von schwagia und standen fest, bevor gerechnet wurde. Wo «vom
Agenten ergänzt» steht, hat Claude Code die Alternative oder die Begründung dazugeschrieben; schwagia hat sie vor dem
Push bestätigt.

1. **Wert am Halt (schwagia):** wie in Issue #46 (`notebooks/12_referenzwert_halte.py`): Haltverspätung mit
   gekappter Ankunft, Referenzwert je Soll-Haltezeit (0, 1, 2, 3+), ohne Durchfahrten, Mindestzahl 100 Fahrten und
   30 Betriebstage; pro Halt Zuwachs = Mittel nach Referenzwert × Fahrten.
   - *Alternative (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* die ungekappte Haltverspätung. Halt an A
     ungekappt plus Abschnitt A→B ergibt Ankunftsverspätung an B minus Ankunftsverspätung an A, also die Variante
     «Halt mit Abschnitt danach» (Ankunft zu Ankunft), nicht die gemeinsame Einheit «Abschnitt mit Halt am Ende»
     (Abfahrt zu Abfahrt, Entscheid 3). Verworfen: Der Wert am Halt soll wie in #46 gerechnet werden.
   - *Begründung (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* Die Regeln 1 bis 7 aus #46 gelten
     vorläufig (Entscheidung zu A8, 2026-11-15); geprüft wird genau dieser Wert.
2. **Wert der Abschnitte danach (schwagia):** Summe des Zuwachses aller Zürcher Abschnitte mit Wert, deren Halt A
   dieser Halt ist, aus der Ranglisten-Datei (Fenster «ganzer Zeitraum»), alle Klassen. Die Zahl der Abschnitte ohne
   Wert ab dem Halt steht daneben.
   - *Alternative (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* nur der Abschnitt mit den meisten
     Fahrten ab dem Halt, oder die Abschnitte je Richtung getrennt. Verworfen: Der Wert am Halt umfasst beide
     Richtungen (Entscheid 6 aus #46); die Summe über alle Abschnitte ab dem Halt ist das Gegenstück dazu.
   - *Begründung (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* Die Ranglisten-Datei ist die Grundlage
     der Rangliste; der Vergleich soll zeigen, was an ihr hängt, und nicht eine eigene Rechnung der Abschnitte.
3. **Gemeinsame Einheit ohne Doppelzählung, «Abschnitt mit Halt am Ende» (schwagia):** Abfahrtsverspätung an B minus
   Abfahrtsverspätung an A (= Streckenverspätung plus ungekappte Haltverspätung an B). Referenzwert je Klasse der
   Soll-Zeit von Abfahrt A bis Abfahrt B (0, 1, 2, 3, 4, 5+ min), über alle Zürcher Einheiten des Zeitraums. Fahrten,
   die in B enden, fallen weg (Anzahl im Befund). Mindestzahl wie bei den Abschnitten.
   - *Alternative (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* «Halt mit Abschnitt danach»
     (Abfahrtsverspätung an B minus Ankunftsverspätung an A) oder die Ankunft an B kappen wie am Halt. Verworfen:
     Die erste Form verliert die Starthalte, die zweite zählt eine frühe Ankunft an B weder auf dem Abschnitt noch am
     Halt, und die Einheiten einer Fahrt addierten sich nicht mehr zur Verspätung am Ende.
   - *Begründung (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* Ab der ersten Abfahrt addieren sich
     die Einheiten einer Fahrt genau zur Abfahrtsverspätung am letzten Halt mit Abfahrt; keine Minute wird doppelt
     oder gar nicht gezählt. Klasse, Intervall über die Tagesmittel und Mindestwirkung 0.25 min wie in `ranking`,
     damit die Top 10 mit der Top 10 der Abschnitte vergleichbar ist.
4. **Rangkorrelation (schwagia):** Spearman über alle Halte mit beiden Werten.
   - *Alternative (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* Pearson auf den Zuwachs. Verworfen:
     Der Zuwachs ist durch wenige Halte mit vielen Fahrten (Zürich HB, Zürich Hardbrücke) bestimmt; Pearson hinge an
     ihnen.
   - *Begründung (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):* Die Frage ist, ob ein hoher Rang am Halt
     mit einem tiefen Rang danach einhergeht; das misst eine Rangkorrelation.

- **Präzisierung (schwagia, im Plan bestätigt):**
  1. **Durchfahrt an B:** Eine Einheit, deren B eine Durchfahrt (`DURCHFAHRT_TF`) ist, bleibt drin. In den Abschnitten
     zählt eine Durchfahrt als Punkt (Issue #24); so bleiben die Einheiten einer Fahrt lückenlos.
  2. **Abfahrt an B nicht `REAL`:** Die Einheit fällt weg. Ihre Anzahl steht im Befund, getrennt von den Fahrten, die
     in B enden.
  3. **Fehlende Werte in (b) und (c):** Ein Halt der Top 10 ohne Abschnitt mit Wert danach zählt in (b) als «nicht
     negativ». Ein Absorber, dessen Halt A keinen Wert am Halt hat, zählt in (c) als «nicht positiv». Beides macht es
     schwerer, die Erwartung zu halten; die Fälle werden im Befund genannt.
  4. **Nur Abschnitte im Kanton:** Die Ranglisten-Datei enthält nur Abschnitte mit beiden Halten im Kanton Zürich.
     Abschnitte ab einem Zürcher Halt mit B ausserhalb fehlen im Wert der Abschnitte danach; das steht als Grenze im
     Befund.
  5. **Top 10 der Halte in (b):** Rang nach dem Zuwachs mit Referenzwert, `rank()` absteigend, wie `rang_referenz`
     in `notebooks/12_referenzwert_halte.py`.
- **Umsetzung:** `notebooks/14_halt_und_abschnitt.py`, Kanton Zürich wie in `notebooks/07` und `12`. Kein Code in
  `src`, keine Änderung an `ranking.py`; die Einheit wird mit `ranking.class_means()` und `ranking.ranking()`
  bewertet, wie sie sind.

## 2026-11-22 — Hypothese: Halt und folgender Abschnitt (Issue #55, vor der Analyse notiert)

Anlass: Vermutung aus dem Review zu PR #49 (Hn1016): Bei Soll-Haltezeit 0 wird die Haltezeit am Halt als Verspätung
und auf dem Abschnitt danach als Abbau gezählt. Basis: Halte und Abschnitte im Kanton Zürich laut Schnappschuss vom
2026-10-05, 1.8.2025 bis 31.7.2026 (`period.py`), Regeln aus dem Eintrag «Entscheidung: Halt und folgender
Abschnitt, Durchführung». Bekannt sind nur die Zahlen an Zürich Hardbrücke aus dem Review (+66'170 min am Halt,
−144'801 min auf den Abschnitten danach; roh +209'142 und −307'549), dass Horgen Oberdorf und Dielsdorf das Muster
nicht zeigen, und die Top 10 der Halte und der Verstärker-Abschnitte aus #46 und #53. Nicht angeschaut: die Werte
der Abschnitte danach für alle anderen Halte, jede Rangkorrelation, die Absorber-Liste nach ihrem Halt A, jede Zahl
zur gemeinsamen Einheit.

- **Erwartungen (schwagia):**
  - (a) Die Spearman-Rangkorrelation zwischen Wert am Halt und Wert der Abschnitte danach ist höchstens −0.4.
  - (b) Mindestens 7 der Top 10 Halte (Zuwachs mit Referenzwert) haben einen negativen Wert auf den Abschnitten
    danach.
  - (c) Mindestens 6 der 10 grössten Absorber der Abschnitte (Ranglisten-Datei, ganzer Zeitraum, Klasse Absorber,
    negativster Zuwachs) beginnen an einem Halt mit positivem Wert am Halt.
- **Beschreibend, ohne Erwartung (schwagia):** die Top 10 der gemeinsamen Einheit (Verstärker nach denselben Regeln wie
  `ranking`: Intervall über die Tagesmittel, 0.25 min) und ihre Überschneidung mit der Top 10 der
  Verstärker-Abschnitte; Zürich Hardbrücke und Zürich Wiedikon mit allen Zahlen.
- **Folge (schwagia):** Halten (a) bis (c), wird dieselbe Minute doppelt gezählt. Das Team entscheidet zwischen (1)
  eigene Rangliste der Halte nach #46, (2) gemeinsame Einheit als Rangliste für Halte und Abschnitte, (3) keine
  eigene Halte-Rangliste. Nichts wird automatisch geändert.
- **Was die Erwartungen prüfen können (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):**
  - (a) kann scheitern, wenn das Muster von Hardbrücke und Wiedikon auf wenige Halte beschränkt ist (wie Horgen
    Oberdorf und Dielsdorf zeigen, gilt es nicht überall). Dann ist die Doppelzählung ein Einzelfall und keine Folge
    der Regeln.
  - (b) kann scheitern, wenn die Top 10 der Halte vor allem Halte mit Soll-Haltezeit ab 1 Minute oder mit Abschnitten
    danach ohne Reserve enthält. Dann trüge eine Halte-Rangliste eigene Information.
  - (c) kann scheitern, wenn die grossen Absorber der Abschnitte an Halten mit tiefem Wert am Halt beginnen. Dann
    wäre die Absorber-Liste nicht durch die Haltezeit davor erklärt und so zu lesen, wie sie steht.
  - Keine der drei ist per Konstruktion sicher: Der Wert am Halt ist gekappt und nach Referenzwert je Soll-Haltezeit,
    der Wert danach nach Referenzwert je Soll-Fahrzeit; beide Referenzwerte sind über alle Zürcher Ereignisse gerechnet,
    nicht je Halt.
  - Wert am Halt und Wert der Abschnitte danach enthalten beide die Abfahrtsverspätung an A, mit entgegengesetztem
    Vorzeichen. Messfehler oder Eigenheiten der Abfahrt an A begünstigen darum eine negative Korrelation; (a) ist
    nicht sicher, aber begünstigt. (b) und (c) prüfen dasselbe an einzelnen Halten und Absorbern und sind darum
    wichtiger.

## 2026-11-22 — Befund: Halt und folgender Abschnitt (Issue #55)

Berechnet in `notebooks/14_halt_und_abschnitt.py` nach Entscheidung und Hypothese (Commit `a7dbbc6`, gepusht vor dem
Rechnen). Basis: Halte und Abschnitte im Kanton Zürich laut Schnappschuss vom 2026-10-05, 1.8.2025 bis 31.7.2026.
152 Halte haben einen Wert am Halt (wie in #46), alle 152 auch mindestens einen Abschnitt mit Wert danach.

**Rechenprobe:** Zürich Hardbrücke hat +66'170 min am Halt und −144'801 min auf den Abschnitten danach, roh +209'142
und −307'549 min, wie im Review zu PR #49. Wert am Halt und Wert der Abschnitte danach sind also so gerechnet wie dort.

**Basis der gemeinsamen Einheit «Abschnitt mit Halt am Ende»**

| Schritt | Fahrten |
|---|---|
| Zürcher Abschnittsfahrten aus der Abschnittsdatei | 7'739'652 |
| davon Fahrt endet in B (keine Soll-Abfahrt an B), weggelassen | 513'169 |
| davon Abfahrt an B nicht `REAL`, weggelassen (Präzisierung 2) | 30'563 |
| davon Soll-Abfahrt an B vor Soll-Abfahrt an A, weggelassen | 4 |
| **Einheiten der Auswertung** | **7'195'916** |
| darin B eine Durchfahrt (Präzisierung 1) | 4'274 |

Referenzwert je Klasse der Soll-Zeit Abfahrt A bis Abfahrt B (min): 1 min +0.68, 2 min +0.48, 3 min +0.16, 4 min
−0.17, 5+ min −0.38. Klasse 0 hat nur 16 Einheiten (Mittel +3.38) und fällt im Zuwachs nicht ins Gewicht. Von 477
Haltepaaren der Einheit haben 374 einen Wert: 126 Verstärker, 124 Absorber, 124 neutral; 103 ohne Wert.

**Erwartungen**

| Prüfung | Ergebnis | Erwartung | gehalten |
|---|---|---|---|
| (a) Spearman Wert am Halt / Wert der Abschnitte danach (152 Halte) | +0.19 | ≤ −0.4 | nein |
| (b) Top 10 Halte mit negativem Wert danach | 4 | ≥ 7 | nein |
| (c) Top 10 Absorber, deren Halt A einen positiven Wert am Halt hat | 5 | ≥ 6 | nein |

Präzisierung 3 griff nicht: Kein Halt der Top 10 ist ohne Abschnitt mit Wert danach, jeder Halt A der Top 10 Absorber
hat einen Wert am Halt.

**Top 10 der Halte (Zuwachs mit Referenzwert) und Wert der Abschnitte danach (min)**

| Rang | Halt | Klasse 0 | Fahrten | Mittel am Halt | Zuwachs am Halt | Zuwachs danach | Abschnitte mit / ohne Wert |
|---|---|---|---|---|---|---|---|
| 1 | Zürich HB | 0.0 % | 443'394 | 0.15 | 67'501 | +160'914 | 12 / 11 |
| 2 | Zürich Hardbrücke | 99.5 % | 231'593 | 0.29 | 66'170 | −144'801 | 3 / 1 |
| 3 | Zürich Stadelhofen | 39.7 % | 255'395 | 0.17 | 42'560 | +12'072 | 7 / 7 |
| 4 | Zürich Flughafen | 2.3 % | 97'829 | 0.31 | 30'561 | +52'932 | 4 / 1 |
| 5 | Dietikon | 0.1 % | 76'237 | 0.22 | 17'108 | +10'545 | 3 / 2 |
| 6 | Dietikon Stoffelbach | 100 % | 47'251 | 0.35 | 16'531 | −24'425 | 2 / 0 |
| 7 | Horgen Oberdorf | 99.9 % | 27'488 | 0.59 | 16'084 | +5'370 | 2 / 1 |
| 8 | Winterthur | 0.0 % | 144'092 | 0.09 | 12'320 | +93'367 | 12 / 11 |
| 9 | Dietlikon | 89.9 % | 73'554 | 0.16 | 11'804 | −14'233 | 3 / 1 |
| 10 | Zürich Wiedikon | 100 % | 82'607 | 0.14 | 11'192 | −90'810 | 2 / 3 |

**Die zehn grössten Absorber der Abschnitte und ihr Halt A**

| Abschnitt | Fahrten | Mittel ref. | Zuwachs | Zuwachs am Halt A (Rang) |
|---|---|---|---|---|
| Zürich Hardbrücke → Zürich HB | 128'975 | −0.68 | −88'031 | +66'170 (2) |
| Zürich Wiedikon → Zürich Enge | 41'829 | −1.34 | −55'990 | +11'192 (10) |
| Zürich Wiedikon → Zürich HB | 40'970 | −0.85 | −34'820 | +11'192 (10) |
| Dietikon Schöneggstrasse → Dietikon | 23'227 | −1.45 | −33'563 | −16'281 (152) |
| Nänikon-Greifensee → Uster | 28'789 | −1.10 | −31'544 | −161 (59) |
| Zürich Hardbrücke → Zürich Altstetten | 43'252 | −0.68 | −29'425 | +66'170 (2) |
| Zürich Hardbrücke → Zürich Oerlikon | 72'296 | −0.38 | −27'345 | +66'170 (2) |
| Glanzenberg → Dietikon | 28'761 | −0.90 | −25'885 | −1'470 (80) |
| Zürich Friesenberg → Zürich Binz | 24'986 | −0.99 | −24'771 | −8'880 (137) |
| Winterthur Grüze → Winterthur | 34'758 | −0.69 | −24'074 | −2'572 (89) |

- **(a) nicht gehalten.** Die Rangkorrelation ist positiv (+0.19), nicht negativ. Über alle Zürcher Halte geht ein
  hoher Wert am Halt nicht mit einem tiefen Wert danach einher.
- **(b) nicht gehalten.** 4 der Top 10 Halte haben einen negativen Wert danach (Zürich Hardbrücke, Dietikon
  Stoffelbach, Dietlikon, Zürich Wiedikon), alle vier überwiegend mit Soll-Haltezeit 0. Die übrigen sechs, darunter
  die grossen Knoten Zürich HB, Winterthur und Zürich Flughafen, haben einen positiven Wert danach.
- **(c) nicht gehalten.** 5 der 10 grössten Absorber beginnen an einem Halt mit positivem Wert am Halt. Diese fünf
  beginnen alle an nur zwei Halten: drei an Zürich Hardbrücke, zwei an Zürich Wiedikon. Die anderen fünf beginnen an
  Halten mit negativem Wert am Halt.
- **Vergleich, nach dem ersten Lauf vom Agenten ergänzt (keine Prüfung, keine Erwartung davor):**
  - Grundanteile: 52.0 % aller 152 Halte haben einen negativen Wert danach (zehn zufällige Halte: etwa 5; die Top 10:
    4). 38.2 % haben einen positiven Wert am Halt (zehn zufällige Absorber: etwa 4; die Top 10: 5, aber an zwei
    Halten).
  - Spearman pro Fahrt (Mittel am Halt gegen Zuwachs danach geteilt durch die Fahrten danach): +0.10. Die positive
    Korrelation in (a) kommt also nicht nur davon, dass beide Zuwächse mit der Zahl der Fahrten wachsen; Spearman
    zwischen Zuwachs am Halt und Fahrten danach ist +0.13.
  - 58 der 152 Halte haben einen positiven Wert am Halt, im Befund #46 stehen 54. Der Unterschied kommt vom Runden:
    #46 hat das auf zwei Stellen gerundete Mittel gezählt; Rümlang, Andelfingen, Meilen und Dachsen haben ein Mittel
    zwischen 0 und 0.005 min. Für (c) spielt das keine Rolle.
- **Beschreibend: Top 10 der gemeinsamen Einheit und Überschneidung mit der Top 10 der Verstärker-Abschnitte.** 7 der
  10 stehen in beiden.

  | Rang | Einheit (Abfahrt A → Abfahrt B) | Fahrten | Mittel ref. | Zuwachs | auch Top 10 Abschnitte |
  |---|---|---|---|---|---|
  | 1 | Zürich Oerlikon → Zürich Hardbrücke | 73'484 | 1.15 | 84'708 | ja (2) |
  | 2 | Zürich HB → Zürich Oerlikon | 74'415 | 0.80 | 59'408 | ja (1) |
  | 3 | Zürich HB → Zürich Hardbrücke | 115'613 | 0.51 | 58'464 | nein (Abschnitt neutral) |
  | 4 | Effretikon → Dietlikon | 36'696 | 1.13 | 41'363 | ja (4) |
  | 5 | Zürich Altstetten → Zürich Hardbrücke | 42'548 | 0.96 | 40'878 | nein |
  | 6 | Uster → Zürich Stadelhofen | 27'321 | 1.49 | 40'818 | ja (8) |
  | 7 | Zürich HB → Zürich Wiedikon | 41'685 | 0.87 | 36'262 | ja (5) |
  | 8 | Zürich Flughafen → Zürich Oerlikon | 58'580 | 0.56 | 32'881 | ja (3) |
  | 9 | Stettbach → Zürich Stadelhofen | 56'089 | 0.51 | 28'811 | nein |
  | 10 | Winterthur → Stettbach | 26'706 | 0.97 | 25'937 | ja (6) |

  Aus der Top 10 der Abschnitte fallen Thalwil → Zürich Enge, Zürich Stadelhofen → Stettbach und Zürich Stadelhofen →
  Uster heraus. Neu dabei sind drei Einheiten, die an Halten mit hohem Wert am Halt enden (zweimal Zürich Hardbrücke,
  einmal Zürich Stadelhofen): Ihre Haltezeit steht in der Einheit am Ende.
- **Zürich Hardbrücke und Zürich Wiedikon mit allen Zahlen (min):**

  | | Zürich Hardbrücke | Zürich Wiedikon |
  |---|---|---|
  | Rang am Halt (mit Referenzwert) | 2 | 10 |
  | Fahrten am Halt, Anteil Klasse 0 | 231'593, 99.5 % | 82'607, 100 % |
  | Mittel am Halt roh / mit Referenzwert | 0.90 / 0.29 | 0.76 / 0.14 |
  | Zuwachs am Halt roh / mit Referenzwert | +209'142 / +66'170 | +62'426 / +11'192 |
  | Zuwachs der Abschnitte danach roh / mit Referenzwert | −307'549 / −144'801 | −146'022 / −90'810 |
  | Abschnitte ab dem Halt mit / ohne Wert | 3 / 1 | 2 / 3 |

  | Halt | Abschnitt ab dem Halt | Fahrten | Klasse | Mittel roh / ref. | Zuwachs | Einheit gleiches Paar: Klasse, Mittel ref., Zuwachs |
  |---|---|---|---|---|---|---|
  | Hardbrücke | → Zürich HB | 128'975 | Absorber | −1.29 / −0.68 | −88'031 | Absorber, −0.65, −80'564 |
  | Hardbrücke | → Zürich Oerlikon | 72'296 | Absorber | −1.15 / −0.38 | −27'345 | Absorber, −0.69, −49'551 |
  | Hardbrücke | → Zürich Altstetten | 43'252 | Absorber | −1.32 / −0.68 | −29'425 | Absorber, −0.47, −20'211 |
  | Wiedikon | → Zürich Enge | 41'829 | Absorber | −1.92 / −1.34 | −55'990 | Absorber, −1.21, −50'783 |
  | Wiedikon | → Zürich HB | 40'970 | Absorber | −1.60 / −0.85 | −34'820 | Absorber, −0.99, −40'151 |

  Ohne Wert (zu wenige Fahrten): Hardbrücke → Zürich Herdern Abstellgruppe (1 Fahrt); Wiedikon → Zürich
  Saalsporthalle (10), → Sihlwald (2), → Thalwil (1).

  Einheiten, die an Hardbrücke oder Wiedikon enden (sie enthalten deren Haltezeit), alle Verstärker: Zürich
  Oerlikon → Hardbrücke +1.15 (Zuwachs 84'708), Zürich HB → Hardbrücke +0.51 (58'464), Zürich Altstetten → Hardbrücke
  +0.96 (40'878), Zürich HB → Wiedikon +0.87 (36'262), Zürich Enge → Wiedikon +0.39 (16'029).

  **Im Review ergänzt (Hn1016): Einheit «Ankunft A → Ankunft B».** Haltverspätung an A ungekappt plus Abschnitt A→B
  = Ankunftsverspätung an B minus Ankunftsverspätung an A; Referenzwert je Klasse der Soll-Zeit Ankunft A bis
  Ankunft B, Klasse mit `ranking.ranking()`. 7'197'713 Einheiten (Fahrten, die in A beginnen oder deren Ankunft an A
  nicht `REAL` ist, fallen weg; eine Durchfahrt an A bleibt drin). Die zehn grössten Absorber, Mittel nach
  Referenzwert (min):

  | Abschnitt | als Abschnitt | als Einheit | Klasse als Einheit |
  |---|---|---|---|
  | Zürich Hardbrücke → Zürich HB | −0.68 | −0.32 | Absorber |
  | Zürich Wiedikon → Zürich Enge | −1.34 | −1.09 | Absorber |
  | Zürich Wiedikon → Zürich HB | −0.85 | −0.66 | Absorber |
  | Dietikon Schöneggstrasse → Dietikon | −1.45 | −1.62 | Absorber |
  | Nänikon-Greifensee → Uster | −1.10 | −1.04 | Absorber |
  | Zürich Hardbrücke → Zürich Altstetten | −0.68 | −0.43 | Absorber |
  | Zürich Hardbrücke → Zürich Oerlikon | −0.38 | −0.01 | neutral |
  | Glanzenberg → Dietikon | −0.90 | −0.75 | Absorber |
  | Zürich Friesenberg → Zürich Binz | −0.99 | −1.09 | Absorber |
  | Winterthur Grüze → Winterthur | −0.69 | −0.93 | Absorber |

  Rechenprobe gegen das Review: die fünf Paare an Hardbrücke und Wiedikon auf zwei Stellen gleich. Über alle
  Abschnitte mit Wert bleiben 93 von 124 Absorbern auch als Einheit Absorber (26 neutral, 1 Verstärker, 4 ohne Wert);
  das Review nannte 94 von 122. Geklärt im Review (Hn1016): 93 von 124 ist richtig. Die 94 von 122 aus dem Review
  kamen von einem Inner Join an die Ranglisten-Datei: Zwei Absorber haben keine Fahrt «Ankunft A → Ankunft B», weil
  die Züge fast immer in A beginnen, Zürich HB → Zürich Enge (alle 439 Fahrten) und Sihlwald → Langnau-Gattikon
  (4'619 von 4'623); sie fielen dort weg. Die 94 statt 93 kamen vom Ausschluss der Durchfahrten an A. Im Notebook
  stehen diese zwei Abschnitte unter «ohne Wert», zusammen mit Langnau-Gattikon → Adliswil und Zürich HB → Wädenswil
  (zu wenige Fahrten).

  **Lesart (Review Hn1016, von schwagia übernommen):** Die Einheit «Abfahrt A → Abfahrt B» beginnt wie der Abschnitt
  bei der Abfahrtsverspätung an A und kann die Vermutung für die Absorber nicht prüfen. Mit der Einheit «Ankunft A →
  Ankunft B» ist an Hardbrücke etwa die Hälfte (Zuwachs der drei Abschnitte −144'801 min, als Einheit −56'627 min), an
  Wiedikon etwa ein Fünftel (−90'810 und −72'718 min) des Absorber-Werts der Abbau der Haltezeit davor, aber nicht der
  ganze. Zürich Hardbrücke → Zürich Oerlikon ist danach kein Absorber mehr. Die übrigen Absorber bleiben zum grössten
  Teil Absorber (93 von 124, siehe oben).

  *Vor dem Review (Lesart des Agenten, von schwagia übernommen, trägt nicht):* «Die Abschnitte nach Hardbrücke und
  Wiedikon bleiben Absorber, wenn die Haltezeit an Hardbrücke und Wiedikon gar nicht in ihnen steht (Einheit von
  Abfahrt zu Abfahrt). Ihr negativer Wert kommt also nicht davon, dass sie die Haltezeit davor zurückzahlen. […] Die
  Vermutung aus dem Review trifft in dieser Form nicht zu.» Grund, warum sie nicht trägt: Auch im Abschnitt steht die
  Haltezeit an A nicht; sie steckt in der Abfahrtsverspätung an A, bei der Abschnitt und Einheit «Abfahrt A →
  Abfahrt B» gleich beginnen. Dass der Absorber in dieser Einheit bleibt, sagt darum nichts darüber, ob er die
  Haltezeit davor abbaut. Das prüft erst eine Einheit, die bei der Ankunft an A beginnt.
- **Grenzen:**
  - Nur Abschnitte mit beiden Halten im Kanton (Präzisierung 4). Für Halte am Kantonsrand fehlt ein Teil der
    Abschnitte danach.
  - Der Wert der Abschnitte danach summiert alle Richtungen ab dem Halt, der Wert am Halt alle Halteereignisse. Bei
    Knoten mit vielen Abschnitten (Zürich HB, Winterthur: je 12 mit Wert) mischt die Summe sehr verschiedene Strecken.
  - (a) bis (c) prüfen den Zusammenhang über Halte. Dass dieselbe Minute bei einzelnen Fahrten doppelt gezählt wird,
    schliesst das nicht aus; es zeigt nur, dass es die Ranglisten nicht bestimmt. Die direkte Prüfung pro Abschnitt
    ist die Einheit «Ankunft A → Ankunft B» (oben, im Review ergänzt), nicht die Einheit «Abfahrt A → Abfahrt B».
  - **Warum die Paarung pro Fahrt nicht die Hauptprüfung war (Antwort auf die Frage von Hn1016 im Review):** Haltwert
    an A und Abschnitt A→B derselben Fahrt sind über die Abfahrtsverspätung an A mechanisch mit entgegengesetztem
    Vorzeichen gekoppelt; eine negative Korrelation wäre fast sicher gewesen, die Prüfung hätte nicht scheitern
    können. Die Summe pro Halt mischt dafür die Richtungen (an Hardbrücke Richtung Zürich HB, Zürich Oerlikon und
    Zürich Altstetten). Die Einheit «Ankunft A → Ankunft B» aus dem Review prüft die Frage pro Abschnitt ohne diese
    Kopplung.
  - Der Wert am Halt in Klasse 0 bleibt «hält länger als ein durchschnittlicher Halt mit Soll-Haltezeit 0» (Grenze
    aus #46); ob das den Betrieb misst, prüft dieses Paket nicht.
  - Kein Intervall, keine Stabilität für die gemeinsame Einheit; die Top 10 der Einheit ist beschreibend.
- **Vorschlag zur Entscheidung (vom Agenten, vor dem Review; der Teil zu Hardbrücke und Wiedikon trägt nicht, siehe
  Lesart oben):** Option (1), eigene Rangliste der Halte nach
  #46, mit den Regeln 1 bis 7 weiter vorläufig. Begründung: Eine systematische Doppelzählung zwischen Halt und
  folgendem Abschnitt ist nicht zu sehen ((a) bis (c) nicht gehalten, auch nicht pro Fahrt), und an Hardbrücke und
  Wiedikon bleibt der Absorber auch ohne die Haltezeit davor. Option (2) würde die Haltezeit in die Einheit davor
  schieben und drei Abschnitte der Top 10 tauschen, ohne dass eine Doppelzählung zu beheben wäre. Für die
  Absorber-Liste der Abschnitte heisst das: Sie wird gelesen, wie sie steht; im Bericht steht bei Hardbrücke und
  Wiedikon, dass Halt und Abschnitt danach nebeneinander auffallen. Für A8 ändert sich nichts.
- **Entscheidung (Team: schwagia, Hn1016; bestätigt im Review):** Option (1), eigene Rangliste der Halte nach #46.
  Die Regeln 1 bis 7 gelten weiter vorläufig, bis zum Pipeline-Schritt Halte.
  - *Begründung:* Die Aufgabenstellung verlangt zwei Differenzen pro Fahrt, getrennt ausgewertet (Streckenverspätung
    und Haltverspätung). Der Befund zeigt keine systematische Doppelzählung ((a) bis (c) nicht gehalten).
  - Die Absorber-Liste der Abschnitte wird gelesen mit dem Hinweis, dass an Zürich Hardbrücke und Zürich Wiedikon ein
    Teil des Werts der Abbau der Haltezeit davor ist: an Hardbrücke etwa die Hälfte (Hardbrücke → Zürich HB −0.68 →
    −0.32, → Zürich Altstetten −0.68 → −0.43, → Zürich Oerlikon −0.38 → −0.01, danach kein Absorber mehr), an
    Wiedikon etwa ein Fünftel (→ Zürich Enge −1.34 → −1.09, → Zürich HB −0.85 → −0.66). *Vor dem Review:* «wird
    gelesen, wie sie steht» (schwagia, 2026-11-22).
  - A8 bleibt «offen», Evidenz «tief», mit Verweis auf diesen Befund.
  - **Nächstes Paket:** Pipeline-Schritt Halte.
- **Status in `docs/assumptions.md`:** A8 bleibt «offen», Evidenz «tief», mit Verweis auf diesen Befund.

## 2026-11-22 — KI-Einsatz: Issue #55

- **Aufgabe:** prüfen, ob dieselbe Minute am Halt und auf dem Abschnitt danach doppelt gezählt wird: Wert am Halt (nach
  #46) neben dem Wert der Abschnitte danach (Ranglisten-Datei) und eine gemeinsame Einheit ohne Doppelzählung.
- **Mine (schwagia):** die vier Entscheide (Wert am Halt, Wert der Abschnitte danach, gemeinsame Einheit «Abschnitt
  mit Halt am Ende», Spearman); die Erwartungen (a) bis (c) mit ihren Werten, der beschreibende Teil ohne Erwartung
  und die Folge mit den Optionen (1) bis (3); die Bestätigung der fünf Präzisierungen aus dem Plan; zwei Korrekturen
  vor dem Push (die Alternative zu Entscheid 1 ergibt «Ankunft zu Ankunft», nicht die gemeinsame Einheit; der Punkt,
  dass beide Werte die Abfahrtsverspätung an A mit entgegengesetztem Vorzeichen enthalten und (a) darum begünstigt
  ist); der Ablauf (Plan, Go, Commit, eigener Push vor dem Rechnen). Das Issue mit der Frage stammt aus dem Review zu
  PR #49 (Hn1016).
- **Delegated:** Claude Code hat den Plan mit den fünf offenen Punkten vorgeschlagen und die Einträge im Log, das
  Notebook 14 und die Zeile A8 geschrieben. Vom Agenten stammen: die Alternativen und Begründungen zu den Entscheiden
  1 bis 4 und der Absatz «Was die Erwartungen prüfen können» (beides vor dem Push von schwagia bestätigt, Entscheid 1
  korrigiert); die Umsetzung der Einheit über `ranking.class_means()` und `ranking.ranking()` mit umbenannten Spalten;
  im Befund die Tabelle «Basis», die nachträglichen Vergleiche (Grundanteile, Spearman pro Fahrt, 58 statt 54), die
  Lesart zu Hardbrücke und Wiedikon, die Grenzen und der Vorschlag zur Entscheidung.
- **Prüfung:**
  - Rechenprobe gegen das Review zu PR #49: Hardbrücke +66'170 / −144'801 min, roh +209'142 / −307'549 min, auf die
    Minute gleich. Sie hätte scheitern können, wenn Notebook 14 den Wert am Halt oder die Summe danach anders rechnet.
  - Die Schritte der Einheit gehen auf: 7'739'652 − 513'169 − 30'563 − 4 = 7'195'916.
  - Der Unterschied 58 zu 54 positive Halte ist auf das Runden in #46 zurückgeführt (vier Halte mit Mittel unter
    0.005 min).
  - Nicht geprüft: die Einheit gegen eine zweite, unabhängige Rechnung; Intervalle und Stabilität der Einheit.
  - `uv run pytest`, `ruff check`, `ruff format --check` und `marimo check` laufen durch. Kein Code in `src` geändert,
    `ranking.py` unverändert.
- **Reihenfolge und Zeiten (2026-11-22, MEZ):** 16:00:58 Commit `a7dbbc6` mit Entscheidung und Hypothese (nach zwei
  Korrekturen von schwagia per Amend, nicht gepusht), 16:20:28 von schwagia gepusht (`git reflog show
  origin/feat/issue-55-halt-und-abschnitt --date=iso`); danach das Notebook geschrieben; 16:22:01 erster Lauf
  (abgebrochen an einem doppelten Spaltennamen), 16:23:09 erster vollständiger Lauf (lokal, nicht im Repository).
  Erwartungen und Entscheide sind nach dem Lauf nicht geändert. Danach kamen die als nachträglich bezeichneten
  Vergleichszeilen dazu.
- **Übernommen/verworfen:** Übernommen: die fünf Präzisierungen und die ergänzten Alternativen (mit der Korrektur zu
  Entscheid 1). Verworfen (schwagia): die erste Fassung der Alternative zu Entscheid 1, die «Halt ungekappt plus
  Abschnitt» fälschlich der gemeinsamen Einheit gleichsetzte. Übernommen (schwagia, 2026-11-22, zur Bestätigung
  durch Hn1016 im Review): der Vorschlag zur Entscheidung, Option (1), und die Lesart zu Hardbrücke und Wiedikon.
- **Nach dem Befund (schwagia):** die Entscheidung für Option (1) mit der Begründung aus der Aufgabenstellung (zwei
  Differenzen pro Fahrt, getrennt ausgewertet), die Folge für die Absorber-Liste und A8 und der Pipeline-Schritt Halte
  als nächstes Paket. Claude Code hat die Entscheidung eingetragen und die Lesart als übernommen markiert.
- **Review-Punkte (Mine: Hn1016, Review zum PR zu Issue #55, Changes requested):**
  1. `cleaned` vor dem Join auf die Zürcher Halte filtern (B ist immer ein Zürcher Halt), Speicher.
  2. Die Einheit «Ankunft A → Ankunft B» mit Referenzwert je Soll-Zeit Ankunft A bis Ankunft B, Werte für die Top 10
     Absorber als Abschnitt und als Einheit, mit Rechenprobe.
  3. Die Lesart zu Hardbrücke und Wiedikon ersetzt: Die Einheit «Abfahrt A → Abfahrt B» beginnt wie der Abschnitt
     bei der Abfahrtsverspätung an A und kann die Vermutung nicht prüfen.
  4. Die Frage, warum die Paarung pro Fahrt nicht die Hauptprüfung war.
  5. Die Bestätigung von Option (1) mit dem Hinweis zur Absorber-Liste; dieselbe Korrektur bei A8.
- **Delegated (Review):** Claude Code hat die Punkte 1 bis 5 eingetragen: im Notebook 14 die Tabelle `cleaned_zh`
  und die Zellen «Im Review ergänzt (Hn1016)» (Umsetzung der Einheit über `ranking.class_means()` und
  `ranking.ranking()`, Durchfahrt an A bleibt drin wie die Durchfahrt an B in Präzisierung 1, die Spalte
  `anteil_haltezeit_davor`); im Log die Tabelle der Top 10 Absorber, die Zuwächse an Hardbrücke und Wiedikon zu
  «etwa die Hälfte» und «etwa ein Fünftel», den Grund, warum die alte Lesart nicht trägt, die Antwort in den Grenzen
  und die Zeile A8.
- **Prüfung (Review):**
  - Punkt 1: Nach dem Filter sind alle Zahlen gleich: Spearman +0.194, (b) 4, (c) 5; Einheiten ab Hardbrücke −0.65
    (→ Zürich HB), −0.47 (→ Zürich Altstetten), −0.69 (→ Zürich Oerlikon); Basis 7'739'652 / 513'169 / 30'563 / 4 /
    7'195'916. Die Prüfung hätte scheitern können, wenn ein Halt B ausserhalb des Kantons in der Einheit gestanden
    hätte.
  - Punkt 2: Die fünf Paare aus dem Review (Hardbrücke → Zürich HB −0.68 → −0.32, → Zürich Altstetten −0.68 → −0.43,
    → Zürich Oerlikon −0.38 → −0.01; Wiedikon → Zürich Enge −1.34 → −1.09, → Zürich HB −0.85 → −0.66) sind auf zwei
    Stellen gleich. Abweichend: 93 von 124 statt 94 von 122 Absorbern bleiben Absorber. Nicht angepasst, an
    schwagia gemeldet; eine Nebenrechnung ohne Durchfahrten an A ergibt 94 von 124, die 122 sind nicht erklärt.
    Geklärt im zweiten Review (Hn1016), siehe unten.
  - `uv run pytest`, `ruff check`, `ruff format --check` und `marimo check` laufen durch.
- **Review-Punkte, zweite Runde (Mine: Hn1016):**
  1. Die Abweichung 93 von 124 gegen 94 von 122 geklärt: 93 von 124 ist richtig; die 122 kamen von einem Inner Join
     an die Ranglisten-Datei (Zürich HB → Zürich Enge und Sihlwald → Langnau-Gattikon haben keine bzw. fast keine
     Fahrt «Ankunft A → Ankunft B», weil die Züge in A beginnen), die 94 vom Ausschluss der Durchfahrten an A.
  2. `cleaned_zh` nur mit den Spalten, die das Notebook braucht (Speicher).
- **Delegated (zweite Runde):** Claude Code hat die Erklärung im Befund eingetragen, «94 von 122» aus der Rechenprobe
  im Notebook 14 gestrichen und `cleaned_zh` auf sieben Spalten reduziert: `BETRIEBSTAG`, `ZEILE`, `ANKUNFTSZEIT`,
  `ABFAHRTSZEIT`, `an_delay`, `ab_delay`, `DURCHFAHRT_TF`. Weitere Spalten braucht das Notebook nicht (`BPUIC` nur
  im Filter auf `cleaned`, nicht in den Joins).
- **Prüfung (zweite Runde):**
  - Nach der Reduktion sind die Zahlen gleich: Spearman +0.194; Absorber-Abschnitte mit Wert 124, davon als Einheit
    «Ankunft A → Ankunft B» 93 Absorber, 26 neutral, 1 Verstärker, 4 ohne Wert. Die vier ohne Wert sind Zürich HB →
    Zürich Enge (439 Fahrten) und Sihlwald → Langnau-Gattikon (4'623), beide ohne Klasse in der Einheit, sowie
    Langnau-Gattikon → Adliswil und Zürich HB → Wädenswil (zu wenige Fahrten), wie in der Erklärung von Hn1016.
    Die Prüfung hätte scheitern können, wenn eine Abfrage eine weggelassene Spalte gebraucht hätte (Fehler) oder
    die Joins andere Zeilen träfen.
  - `uv run pytest`, `ruff check`, `ruff format --check` und `marimo check` laufen durch.

## 2026-11-24 — Hypothese: Halte im Zeitraum, die im Schnappschuss fehlen (Issue #54, vor der Analyse notiert)

Anlass: Issue #28, Frage 2 (ist ein fester Schnappschuss für den Zeitraum vertretbar?) und die offene Prüfung aus dem
Eintrag «Haltestellenliste als fester Schnappschuss» (2026-11-08, Review PR #27). Der Schnappschuss vom 2026-10-05
(`period.py`) stammt von nach dem Zeitraum. Ein Halt, der im Zeitraum bedient und vorher aus der Liste gestrichen
wurde, hat keinen Kanton und fällt ohne Meldung aus den Zürcher Abschnitten (#24, #38). Basis: `quality.delays()` auf
den Tagesdateien 1.8.2025 bis 31.7.2026, Schnappschuss wie in `notebooks/07_rangliste_referenzwert.py`.

- **Regeln (hasan8953):**
  - Halteereignis = jede Zeile aus `quality.delays()` im Zeitraum, gemessen oder nicht. Der Anteil mit `REAL`-Zeit
    wird als Begleitzahl genannt.
  - Ein Halt fehlt, wenn seine `BPUIC` nicht als `number` im Schnappschuss steht, unabhängig von `hasGeolocation`
    (so ordnet auch die Pipeline den Kanton zu).
  - «Raum Zürich» wird nach dem Namen aus den Tagesdateien beurteilt, weil fehlende Halte keinen Kanton haben.
- **Erwartungen (aus dem Issue von schwagia, von hasan8953 übernommen):**
  - (a) Höchstens 0.1 % der Schweizer Halteereignisse im Zeitraum betreffen einen Halt, der im Schnappschuss fehlt.
  - (b) Unter den fehlenden Halten ist keiner im Raum Zürich.
- **Was schon bekannt ist:** Die einmalige Abfrage der Versionsgeschichte vom 2026-11-08 (nicht im Repository) fand
  229 Schweizer Halte, die von Juli 2025 bis Juni 2026 gültig waren und im Schnappschuss fehlen, davon ein Bahnhalt
  (Aigle-Hôpital, VD, gültig bis 13.12.2025) und keiner im Kanton Zürich. Das war der alte Zeitraum und nicht auf den
  Fahrdaten gezählt. Die Erwartungen sind darum begünstigt. Nicht angeschaut: jede Zählung auf den Tagesdateien des
  Zeitraums.
- **Was die Prüfung kann:** (a) und (b) können scheitern, wenn Bahnhalte bedient wurden, die in der Versionsgeschichte
  nicht als gültig geführt sind, oder wenn sich Nummern geändert haben (dann fehlt die alte Nummer). Scheitert (b),
  fehlen Zürcher Abschnitte in der Rangliste; scheitert nur (a), betrifft es andere Kantone und die Karte.
- *Folge bei Widerlegung:* Der Befund nennt die betroffenen Halte und Abschnitte; das Team entscheidet, ob der
  Schnappschuss ergänzt oder ersetzt wird (#28). Pipeline und Schnappschuss werden in diesem Paket nicht geändert.

## 2026-11-24 — Befund: Halte im Zeitraum, die im Schnappschuss fehlen (Issue #54)

Notebook `notebooks/16_schnappschuss_abdeckung.py`, Hypothese gepusht vor der Zählung (`18bf729`, Commit 17:53:10, Push 17:53:14 laut
`git reflog show origin/feat/issue-54-schnappschuss-abdeckung`; Notebook-Commit 18:06:35).

- **Ergebnis:** Alle 1'771 Schweizer Halte aus `quality.delays()` vom 1.8.2025 bis 31.7.2026 stehen im Schnappschuss
  vom 2026-10-05. Fehlende Halte: 0; betroffene Halteereignisse: 0 von 57'282'218 (0 %). Begleitzahl: 96.8 % der
  Ereignisse haben eine `REAL`-Zeit an Ankunft oder Abfahrt.
- **(a) gehalten:** 0 % statt höchstens 0.1 %.
- **(b) gehalten:** Es gibt keinen fehlenden Halt, also auch keinen im Raum Zürich.
- **Aigle-Hôpital** (aus der Abfrage der Versionsgeschichte vom 2026-11-08 der einzige fehlende Bahnhalt) kommt in den
  Tagesdateien des Zeitraums nicht vor; er wurde im Zeitraum nicht bedient.
- **Gegenprobe (nach der Zählung ergänzt, vom Agenten vorgeschlagen):** Ohne die fünf Halte mit den meisten
  Ereignissen im Schnappschuss meldet dieselbe Abfrage genau diese fünf als fehlend. Die Zählung kann also scheitern;
  die 0 ist kein Fehler der Abfrage. Die Bedingung steht im Notebook als `assert`.
- **Namen (nach der Zählung ergänzt, beschreibend):** Bei 4 Halten weicht der häufigste Name in den Tagesdateien vom
  Namen im Schnappschuss ab, alle ohne anderen Ort: Biel/Bienne Bözingenfeld/Champs-de-Boujean (im Schnappschuss
  gekürzt, 28'302 Ereignisse), Basel Grenze (im Schnappschuss «(FR)», 91), Zürich Herdern (im Schnappschuss
  «Abstellgruppe», 1), Le Prese (incrocio) (im Schnappschuss Spinadascio, GR, 1).
  *Im Review ergänzt (schwagia):* Beurteilt über die Fahrtfolge und die Koordinaten im Schnappschuss: Zürich Herdern
  liegt auf der einzigen Fahrt (S21, 18.6.2026) zwischen Hardbrücke und Oerlikon, der Punkt «Abstellgruppe» 1.3 km
  von Hardbrücke; Le Prese (incrocio) liegt zwischen Li Curt und Le Prese, Spinadascio 0.8 km vor Le Prese auf
  dieser Strecke.
- **Einschätzung für #28, Frage 2 (Entscheid beim Team):** Für die Zuordnung des Kantons ist der feste Schnappschuss
  vertretbar: Jeder Halt des Zeitraums hat einen Eintrag. Nicht geprüft ist, ob sich Kanton oder Koordinaten eines Halts
  im Zeitraum geändert haben. Bekannt aus dem Eintrag vom 2026-11-08: 25 Halte in Moutier wechseln BE → JU, keiner in
  Zürich; Koordinaten weichen an 2'566 Halt-Tagen ab. Das betrifft die Karte, nicht die Zürcher Rangliste.
- **Grenze:** Die Prüfung findet nur Halte, deren Nummer ganz fehlt. Ein Halt, dessen Nummer im Schnappschuss für
  einen anderen Ort steht, fiele nur über den Namensvergleich auf; dort zeigt sich kein solcher Fall.

## 2026-11-24 — KI-Einsatz: Issue #54

- **Aufgabe:** zählen, welche Halte des Zeitraums im Schnappschuss fehlen, für #28 (Frage 2).
- **Mine:** das Issue und die Erwartung ≤ 0.1 % (schwagia); die Regeln (hasan8953): jede Zeile aus
  `quality.delays()` zählt als Ereignis, ein Halt fehlt nur, wenn seine Nummer fehlt (unabhängig von Koordinaten),
  Erwartung aus dem Issue übernommen und um (b) «kein fehlender Halt im Raum Zürich» ausformuliert.
- **Delegated:** Claude Code hat den Hintergrund aus dem Log zusammengefasst, die drei Regelfragen gestellt, den Text
  der Hypothese, das Notebook, die Gegenprobe, den Namensvergleich und diesen Befund geschrieben. Entscheide des
  Agenten: Gegenprobe und Namensvergleich nach der Zählung ergänzen, weil eine 0 sonst nicht von einer fehlerhaften
  Abfrage zu unterscheiden ist; der häufigste Name im Zeitraum als Name aus den Tagesdateien.
- **Im Review:** Push-Zeit aus dem Reflog und die Beurteilung von Zürich Herdern und Le Prese (incrocio) über
  Fahrtfolge und Koordinaten hat Claude Code nachgeschlagen und formuliert; hasan8953 hat den Text übernommen.
- **Prüfung:** Gegenprobe oben; `uv run marimo check`, `uv run ruff check .` und `uv run ruff format --check .` laufen
  durch.

## 2026-11-24 — Hypothese: Muster der Rangliste über Tageszeit, Wochentag und Jahreszeit (Issue #59, vor der Analyse notiert)

Anlass: Aufgabenstellung, «wie stabil ist dieses Muster über Wochentage, Tageszeiten, Jahreszeiten». Den
Fahrplanwechsel und die Zufallsfenster hat #48 geprüft; hier nur die Fenster aus der Ranglisten-Datei (#38) nach
Tageszeit (Morgenspitze, Tag, Abendspitze, Abend/Nacht), Wochentag (Mo–Fr, Sa/So) und Jahreszeit (Winter, Frühling,
Sommer, Herbst). Zürcher Abschnitte, 1.8.2025 bis 31.7.2026. An `ranking.py` und an den Fenstern ändert sich nichts.

- **Regeln (hasan8953, vor dem Lauf):**
  - Für die Rangkorrelation wird das Mittel pro Fahrt nach Referenzwert (`mittel_referenz`) verglichen, nicht die
    Hauptkennzahl: Die Hauptkennzahl ist Mittel × Fahrten und hinge zwischen den Fenstern vor allem von der Zugzahl ab
    (in der Morgenspitze fahren mehr Züge als in der Nacht).
  - In den Vergleich zweier Fenster kommen nur Abschnitte, die in beiden einen Wert haben. Wie viele je Paar wegfallen,
    steht im Befund.
  - Die Top 10 eines Fensters sind die zehn Abschnitte der Klasse «Verstärker» in diesem Fenster mit der grössten
    Hauptkennzahl (Regel aus #45). Verglichen wird mit der Top 10 im ganzen Zeitraum.
  - Spearman wird für jedes Paar von Fenstern einer Gruppe gerechnet (Tageszeit 6 Paare, Jahreszeit 6, Wochentag 1);
    je Gruppe zählt der Median der Paare.
- **Urteil je Gruppe (Regel von Hn1016 in #59, Schwellen aus #32):** «stabil», wenn der Median der Spearman-Werte
  mindestens 0.7 beträgt **und** jedes Fenster mindestens 7 der Top 10 im ganzen Zeitraum hat; «teilweise», wenn genau
  eines der beiden Kriterien gehalten ist; «nicht stabil», wenn keines. Ein Wert knapp unter einer Schwelle gilt als
  nicht gehalten. Das schwächste Paar und das schwächste Fenster stehen mit Zahl im Befund, auch bei «stabil».
- **Erwartung (Hn1016, in #59; die Vergleiche zwischen den Fenstern hat er nicht angeschaut):**
  - Wochentag: Spearman mindestens 0.9, in jedem Fenster mindestens 7 der Top 10.
  - Jahreszeit: Spearman mindestens 0.85, in jedem Fenster mindestens 7 der Top 10.
  - Tageszeit: Spearman mindestens 0.7, in jedem Fenster mindestens 6 der Top 10, also eher «teilweise».
  - Begründung: Die Jahreszeiten gleichen den Datumsfenstern aus #48 (Fahrpläne 0.979, 9 von 10; Zufallsfenster
    Median 0.985), nur länger. Am Wochenende und je Tageszeit ändern sich Fahrplan und Verkehr stärker, am meisten
    zwischen Spitze und Abend/Nacht.
- **Was schon bekannt ist:** je Fenster die Zahl der Abschnitte mit Wert und der Klassen (Befund #38: 363 bis 392 mit
  Wert, 121 bis 141 Verstärker) und die Top 10 im ganzen Zeitraum (Befunde #23, #53). Nicht angeschaut: die Ränge und
  die Top 10 je Fenster, jede Korrelation zwischen den Fenstern.
- **Was die Prüfung kann:** Jedes der drei Urteile kann «teilweise» oder «nicht stabil» werden: Die Fenster teilen
  keine Fahrten innerhalb einer Gruppe, und die Top 10 je Fenster wird mit der Klasse dieses Fensters neu bestimmt.
- **Grenze, schon vor dem Lauf bekannt:** Der Zeitraum beginnt am 1.8.2025. Herbst ist nur Sep–Nov 2025 (Fahrplan
  2025), Frühling nur Mär–Mai 2026 (Fahrplan 2026), Sommer mischt August 2025 und Juni/Juli 2026. Ein Unterschied
  zwischen Jahreszeiten kann darum auch vom Fahrplan kommen; #48 zeigt, dass dieser Effekt klein ist.
- *Folge bei Widerlegung:* Die Schwellen werden nicht angepasst. Der Bericht nennt die Gruppe «teilweise» oder «nicht
  stabil» und sagt, an welchem Kriterium es liegt; die Abschnitte mit den grössten Unterschieden stehen im Befund.

## 2026-11-25 — Befund: Muster der Rangliste über Tageszeit, Wochentag und Jahreszeit (Issue #59)

Notebook `notebooks/17_zeitfenster.py`. Hypothese vor dem Notebook gepusht (`0c34262`, Commit 23:42:22, Push 23:42:26
am 2026-11-24 laut `git reflog show origin/feat/issue-59-zeitfenster --date=iso`).

| Gruppe | Spearman, Median der Paare | schwächstes Paar | Top 10 wie ganzer Zeitraum, schwächstes Fenster | Urteil |
|---|---|---|---|---|
| Tageszeit (6 Paare) | 0.993 | Morgenspitze / Abend/Nacht 0.974 | Tag 8 (Abendspitze, Abend/Nacht ebenfalls 8; Morgenspitze 9) | stabil |
| Wochentag (1 Paar) | 0.985 | Mo–Fr / Sa/So 0.985 | Mo–Fr 8 (Sa/So 9) | stabil |
| Jahreszeit (6 Paare) | 0.987 | Frühling / Herbst 0.979 | Frühling 9 (Sommer, Herbst 9; Winter 10) | stabil |

- **Urteil:** Alle drei Gruppen «stabil». Beide Kriterien sind in jeder Gruppe gehalten, mit Abstand: kein Paar unter
  0.974, kein Fenster unter 8 der Top 10.
- **Gegen die Erwartung (Hn1016):** Wochentag (≥ 0.9, ≥ 7) und Jahreszeit (≥ 0.85, ≥ 7) gehalten. Tageszeit widerlegt,
  aber stabiler als erwartet: erwartet «eher teilweise» mit mindestens 6 der Top 10, gefunden in jedem Fenster
  mindestens 8. Das schwächste Paar ist wie vermutet Spitze gegen Abend/Nacht.
- **Abschnitte je Paar:** 362 bis 392 mit Wert in beiden Fenstern; weggefallen 14 bis 21 bei der Tageszeit, 28 beim
  Wochentag, 0 bis 2 bei der Jahreszeit.
- **Rechenprobe:** Die Fenster jeder Gruppe teilen den Zeitraum ohne Lücke und Überschneidung: Für jeden der 524
  Abschnitte ist die Summe der Fahrten über die Fenster gleich den Fahrten im ganzen Zeitraum (zusammen 7'739'652, im
  Notebook als `assert`).
- **Nach dem Lauf ergänzt, beschreibend (vom Agenten):**
  - Zürich Stadelhofen → Uster ist im ganzen Zeitraum der 10. Verstärker mit Hauptkennzahl 20'631; der 11.
    (Zürich Oerlikon → Zürich Flughafen) hat 20'624.5, 0.03 % weniger. In 7 der 10 Fenster steht der Abschnitt auf
    Rang 11 bis 14 und fehlt darum in deren Top 10. Ein Teil der Abweichungen in der Top 10 ist also ein Gleichstand auf
    Platz 10, kein anderes Muster.
  - Der grösste Unterschied: Zürich Enge → Zürich HB ist nur am Wochenende Verstärker (+1.11 min pro Fahrt, 195 Fahrten
    an 99 Tagen), Mo–Fr neutral (979 Fahrten). Mit so wenigen Fahrten hat der Abschnitt auf die Top 10 keinen Einfluss.
  - Je Gruppe sind 1 bis 9 Abschnitte in genau einem Fenster Verstärker (Mo–Fr 9, Sa/So 3, sonst 1 bis 3 je Fenster);
    keiner davon steht in der Top 10 eines Fensters seiner Gruppe.
  - Spearman über die Hauptkennzahl (Grösse aus #48, nicht Teil des Urteils) liegt je Paar zwischen 0.971 und 0.993.
- **Grenze:** Die Spearman-Werte liegen hier wie in #48 alle über 0.97. Über rund 370 Abschnitte bestimmen die festen
  Unterschiede zwischen den Abschnitten die Reihenfolge; die Schwelle 0.7 ist darum leicht zu halten. Das schärfere
  Kriterium ist die Überschneidung der Top 10. Wie in der Hypothese genannt, kann ein Unterschied zwischen Herbst
  (nur Fahrplan 2025) und Frühling (nur Fahrplan 2026) auch vom Fahrplan kommen; gerade dieses Paar ist mit 0.979 das
  schwächste der Jahreszeiten, liegt aber über der Schwelle.
- **Im Review ergänzt, beschreibend (Hn1016, nicht Teil des Urteils):**
  - *Zufallsfenster als Massstab:* Zufällige 4-Wochen-Fenster ergaben in #48 einen Spearman-Median von 0.985 (0.964
    bis 0.998). Tageszeit (0.974 bis 0.996), Wochentag (0.985) und Jahreszeit (0.979 bis 0.991) liegen im selben
    Bereich: Die Fenster unterscheiden sich nicht stärker als zufällige Zeitabschnitte.
  - *Top 10 zwischen den Fenstern:* Jedes Fenster ist Teil des ganzen Zeitraums, darum ist der Vergleich mit dessen
    Top 10 der leichtere. Paarweise teilen die Fenster weniger: Tageszeit 6 bis 9 (Abendspitze / Abend/Nacht 6,
    Tag / Abendspitze 7, Morgenspitze / Abend/Nacht 7), Mo–Fr / Sa/So 7, Jahreszeit jedes Paar 9.
  - *Nur in einem Fenster der Gruppe in der Top 10:* 14 Abschnitte, 12 davon auf Platz 8 bis 10. Nur am Abend:
    Effretikon → Illnau in der Abendspitze (Platz 9, 1.22 min pro Fahrt, 3'401 Fahrten), Zürich Altstetten → Zürich
    Hardbrücke (Platz 9) und Zürich Stadelhofen → Uster (Platz 10) am Abend/Nacht. Weiter oben stehen nur Uster →
    Zürich Stadelhofen Mo–Fr (Platz 7) und Zürich Stadelhofen → Stettbach Sa/So (Platz 5). Die Unterschiede liegen
    also fast nur am Rand der Top 10.
- **Folge:** Für den Bericht gilt die Rangliste der Abschnitte über Tageszeit, Wochentag und Jahreszeit als stabil,
  zusammen mit #48 auch über den Fahrplanwechsel. Nicht geprüft: Halte und die Absorber-Top-10.

## 2026-11-25 — KI-Einsatz: Issue #59

- **Aufgabe:** die Rangliste der Abschnitte zwischen den Fenstern nach Tageszeit, Wochentag und Jahreszeit
  vergleichen und je Gruppe nach den Schwellen aus #32 beurteilen.
- **Mine:** das Issue (schwagia); die Erwartungen je Gruppe und die Regel für «teilweise» (Hn1016, in #59); die
  Rückfrage in #59, die «teilweise» vor dem Lauf festlegen liess, die zwei Entscheide für die Durchführung (Mittel pro
  Fahrt statt Hauptkennzahl, nur Abschnitte mit Wert in beiden Fenstern) und die Freigabe der Hypothese vor dem Push
  (hasan8953).
- **Delegated:** Claude Code hat die Optionen zu den zwei Entscheiden mit Begründung ausformuliert (von hasan8953
  schon vorher erwogen), den Text der Rückfrage formuliert und den Eintrag zur Hypothese, das Notebook 17 und diesen
  Befund geschrieben. Die Grenze zu Herbst und Frühling in der Hypothese hat hasan8953 ebenfalls schon erwogen; der
  Text stammt vom Agenten. Vom Agenten stammen: die Rechenprobe über die Fahrten, nach dem Lauf die Ergänzungen
  (Gleichstand auf Platz 10, Zürich Enge → Zürich HB, Spearman über die Hauptkennzahl) und die Grenze zum
  Spearman-Kriterium.
- **Prüfung:**
  - Rechenprobe über die Fahrten (oben); die Zahl der Paare je Gruppe (6, 6, 1) und die Top 10 im ganzen Zeitraum mit
    zehn Abschnitten sind im Notebook als `assert` geprüft.
  - Die Top 10 im ganzen Zeitraum enthält Zürich Stadelhofen → Uster wie in #48 und #53.
  - Nicht geprüft: Spearman gegen eine zweite Rechnung (`scipy.stats.spearmanr` wie in #48).
- **Reihenfolge und Zeiten (MEZ):** 2026-11-24 23:42:22 Commit `0c34262` mit der Hypothese, 23:42:26 gepusht; danach
  das Notebook geschrieben und zum ersten Mal gerechnet; 2026-11-25 00:01:09 Commit `f638e2e` mit dem Notebook, 00:01:13
  gepusht. Erwartungen und Regeln sind nach dem Lauf nicht geändert.
- **Übernommen/verworfen:** Übernommen: Hypothese, Notebook und Befund. Verworfen: die Hauptkennzahl für Spearman
  (hinge von der Zugzahl je Fenster ab).
- **Im Review:** Hn1016 schlug den Vergleich mit den Zufallsfenstern aus #48 und die Top-10-Überschneidung zwischen
  den Fenstern vor; hasan8953 hat beides übernommen. Claude Code hat Hn1016s Überschneidungen unabhängig
  nachgerechnet (gleiche Werte), die Tabelle im Notebook und den Text oben geschrieben. Im Notebook zeigt `platz`
  den Platz in der Top 10 des Fensters statt `rang`, weil `rang` auch Nicht-Verstärker zählt.

## 2026-11-26 — Entscheidung: Pipeline-Schritt Rangliste der Halte, Durchführung (Issue #61)

Anlass: Issue #61 (schwagia), Übernahme der Halte-Rangliste aus `notebooks/12_referenzwert_halte.py` (Issue #46) als
Schritt in `uv run build`, nach Option (1) aus #55. Die Regeln 1 bis 7 aus #46 und die Regeln der Rangliste aus
`ranking.py` (Issue #38) gelten unverändert. Offen waren drei Punkte der Durchführung. Vorschlag hasan8953 im Kommentar
zu #61 (mit Claude Code entworfen), Zustimmung schwagia am 2026-11-26.

1. **Tageszeit der Halte (hasan8953, bestätigt schwagia):** nach der Soll-Abfahrt am Halt (`ABFAHRTSZEIT`), Beginn
   eingeschlossen, Ende ausgeschlossen, wie bei den Abschnitten die Soll-Abfahrt an A. Wochentag, Jahreszeit und
   Fahrplan nach `BETRIEBSTAG` wie in `ranking.py`.
   - *Alternative (vom Agenten ergänzt):* Soll-Ankunft am Halt. Verworfen: Die Haltverspätung entsteht bis zur
     Abfahrt, und die Abschnitte verwenden ebenfalls die Abfahrt.
2. **Übernahme aus `ranking.py` (hasan8953, bestätigt schwagia):** `ranking.py` bleibt unverändert. Die Schwellen
   (`MIN_TRIPS`, `MIN_DAYS`, `MIN_DAYS_WINDOW`, `MIN_EFFECT`, `CONFIDENCE`) und die Zeitfenster werden aus `ranking.py`
   importiert. Die Berechnung (Referenzwert, Tagesmittel, Intervall, Klasse, Gründe, Rang) wird in `stop_ranking.py`
   für Halte nachgeschrieben, weil die Funktion in `ranking.py` an `a_id`/`b_id` und die Soll-Fahrzeit gebunden ist.
   - *Begründung:* eine Quelle für die Schwellen und Fenster. Eine Änderung an einer Schwelle gilt für Abschnitte und
     Halte zugleich.
   - *Alternative (vom Agenten ergänzt):* `ranking.ranking()` verallgemeinern. Verworfen: Das Issue schliesst
     Änderungen an `ranking.py` aus («Nicht Teil davon»).
   - *Folge:* Die Prüfsumme im Dateinamen deckt `quality.py`, `ranking.py` und `stop_ranking.py` ab, nicht
     `sections.py`, weil die Halteereignisse direkt aus `quality.delays()` kommen. Der Schritt wird auch neu gebaut,
     wenn `load` etwas gebaut hat.
3. **Abgleich mit Notebook 12 (hasan8953, bestätigt schwagia):** Notebook 12 kennt keine Klasse und keine Fenster.
   Verglichen wird darum nur der ganze Zeitraum. Die Top 10 der Halte sind nach #45 die zehn Verstärker mit der
   grössten Hauptkennzahl. Halte aus der Top 10 nach Zuwachs in Notebook 12, die nicht Verstärker sind, stehen im
   Befund mit Wert und Klasse.

## 2026-11-26 — Hypothese: Pipeline-Schritt Rangliste der Halte (Issue #61, vor der Analyse notiert)

Basis wie Befund #46: Zürcher Halte laut Schnappschuss, 1.8.2025 bis 31.7.2026, Regeln 1 bis 7 aus #46.

- **Erwartung (hasan8953):**
  - **(a) Übernahme:** Im ganzen Zeitraum hat der Schritt dieselben 152 Halte mit Wert wie Notebook 12, mit gleichen
    Fahrten und Betriebstagen und gleichem Mittel roh, Mittel mit Referenzwert und Zuwachs (auf zwei Stellen gerundet
    wie in Notebook 12). Die fünf Halte ohne Ankunft und Abfahrt `REAL` (Befund #46) haben keine Zeile oder einen
    Grund statt eines Werts.
  - **(b) Klasse:** Von der Top 10 nach Zuwachs mit Referenzwert aus Notebook 12 sind genau die vier Halte mit einem
    Mittel ab 0.25 min Verstärker: Zürich Hardbrücke, Zürich Flughafen, Dietikon Stoffelbach, Horgen Oberdorf. Die
    übrigen sechs (Zürich HB, Zürich Stadelhofen, Dietikon, Winterthur, Dietlikon, Zürich Wiedikon) sind neutral.
- **Was schon bekannt ist:** die Mittel und der Zuwachs der Top 10 aus Notebook 12 (Befund #46). Die Klasse hängt am
  Tagesmittel und am Intervall, nicht am Mittel pro Fahrt; beide sind nicht angeschaut. Nicht angeschaut: jede Zahl
  je Zeitfenster.
- **Was die Prüfung kann:** (a) scheitert bei jedem Unterschied in Basis, Kappen, Klassen oder Referenzwert. (b)
  scheitert, wenn Tagesmittel und Mittel pro Fahrt an einem Halt auseinanderliegen oder ein Intervall 0 einschliesst.
- **Ohne Erwartung, beschreibend:** die Klassenzahlen je Fenster und der Anteil der Top 10 am positiven Zuwachs
  (Bezugsgrösse nach #45).
- *Folge bei Widerlegung:* (a) Der PR wird nicht gemergt, bevor der Unterschied erklärt ist; die Regeln werden nicht
  an das Ergebnis angepasst. (b) Keine Änderung an den Regeln; der Befund nennt jeden Halt, dessen Klasse von der
  Erwartung abweicht, mit Tagesmittel und Intervall.

## 2026-11-26 — Befund: Pipeline-Schritt Rangliste der Halte (Issue #61)

Gebaut mit `uv run build` (Schritt `stop_ranking`, `src/sbb_delays/stop_ranking.py`), geprüft in
`notebooks/18_halte_rangliste_pruefung.py` nach der Entscheidung und der Hypothese oben (Commit `70e40b1`, gepusht
um 19:44:44 MEZ, vor Test, Code und Bau; die ganze Reihenfolge steht im Eintrag «KI-Einsatz» unten). Basis wie
Befund #46: Halte im Kanton Zürich laut Schnappschuss, 1.8.2025 bis 31.7.2026, Regeln 1 bis 7 aus #46. Datei
`stop_ranking_2025-08_2026-07_b8f2387e.parquet` (Prüfsumme über die Dateien mit LF-Zeilenenden, wie im Repo; zur
lokalen Abweichung siehe den Nachtrag unten): 1'976 Zeilen = 152 Halte × 13 Fenster, jede mit Wert oder Grund;
im ganzen Zeitraum 7'616'139 Halteereignisse, wie im Befund #46. Die Werte von Notebook 12 kommen aus Notebook 12
selbst (`app.run()`, Tabelle `ranking`), nicht aus `stop_ranking.py`.

**Je Fenster: Halte mit Wert, Klassen, Gründe und halbe Breite des 95-%-Intervalls**

| Fenster | mit Wert | Verstärker | Absorber | neutral | davon nur wegen `MIN_EFFECT` | Gründe | halbe Breite < 0.25 min | Median | Maximum |
|---|---|---|---|---|---|---|---|---|---|
| ganzer Zeitraum | 152 | 4 | 15 | 133 | 122 | 0 | 100 % | 0.007 | 0.032 |
| Morgenspitze | 152 | 7 | 11 | 134 | 119 | 0 | 100 % | 0.013 | 0.034 |
| Tag | 152 | 4 | 15 | 133 | 123 | 0 | 100 % | 0.008 | 0.032 |
| Abendspitze | 152 | 9 | 10 | 133 | 122 | 0 | 100 % | 0.013 | 0.077 |
| Abend/Nacht | 152 | 2 | 20 | 130 | 122 | 0 | 100 % | 0.009 | 0.036 |
| Mo–Fr | 152 | 5 | 11 | 136 | 122 | 0 | 100 % | 0.008 | 0.043 |
| Sa/So | 152 | 2 | 22 | 128 | 118 | 0 | 100 % | 0.011 | 0.092 |
| Winter | 152 | 3 | 13 | 136 | 122 | 0 | 100 % | 0.011 | 0.041 |
| Frühling | 152 | 5 | 15 | 132 | 123 | 0 | 100 % | 0.011 | 0.103 |
| Sommer | 152 | 3 | 20 | 129 | 119 | 0 | 100 % | 0.013 | 0.074 |
| Herbst | 152 | 6 | 11 | 135 | 117 | 0 | 100 % | 0.015 | 0.121 |
| Fahrplan 2025 | 152 | 6 | 12 | 134 | 119 | 0 | 100 % | 0.012 | 0.082 |
| Fahrplan 2026 | 152 | 4 | 16 | 132 | 124 | 0 | 100 % | 0.008 | 0.041 |

«Gründe»: Keine Zeile hat «zu wenige Fahrten», «zu wenige Betriebstage» oder «keine Fahrt im Fenster». «nur wegen
`MIN_EFFECT`»: neutral, obwohl das Intervall die 0 nicht enthält. Halbe Breite in Minuten.

- **(a) gehalten.** Im ganzen Zeitraum haben 152 Halte einen Wert (Erwartung 152). Für alle 152 sind Fahrten,
  Betriebstage, Mittel roh, Mittel mit Referenzwert (beide auf zwei Stellen) und Zuwachs (auf ganze Minuten) gleich
  wie in Notebook 12: 0 Abweichungen. Die fünf Halte ohne Ankunft und Abfahrt `REAL` (Neuthal, Bäretswil,
  Ettenhausen-Emmetschloo, Sihlwald, Zürich Langstrasse) haben keine Zeile. Die Verbindung läuft über den Namen des
  Halts; die volle Verbindung ergibt genau 152 Zeilen, die Namen sind also eindeutig.
- **(b) gehalten.** Von der Top 10 nach Zuwachs mit Referenzwert aus Notebook 12 sind genau die vier erwarteten Halte
  Verstärker, die übrigen sechs neutral (10 von 10 wie erwartet). Kein Halt weicht von der Erwartung ab:

  | Rang NB 12 | Halt | Fahrten | Tage | Mittel ref. | Tagesmittel | Intervall | Klasse | Zuwachs |
  |---|---|---|---|---|---|---|---|---|
  | 1 | Zürich HB | 443'394 | 365 | 0.15 | 0.154 | [0.144, 0.164] | neutral | 67'501 |
  | 2 | Zürich Hardbrücke | 231'593 | 365 | 0.29 | 0.285 | [0.278, 0.293] | Verstärker | 66'170 |
  | 3 | Zürich Stadelhofen | 255'395 | 365 | 0.17 | 0.167 | [0.159, 0.176] | neutral | 42'560 |
  | 4 | Zürich Flughafen | 97'829 | 365 | 0.31 | 0.306 | [0.295, 0.317] | Verstärker | 30'561 |
  | 5 | Dietikon | 76'237 | 365 | 0.22 | 0.225 | [0.216, 0.233] | neutral | 17'108 |
  | 6 | Dietikon Stoffelbach | 47'251 | 344 | 0.35 | 0.339 | [0.321, 0.357] | Verstärker | 16'531 |
  | 7 | Horgen Oberdorf | 27'488 | 359 | 0.59 | 0.585 | [0.569, 0.600] | Verstärker | 16'084 |
  | 8 | Winterthur | 144'092 | 365 | 0.09 | 0.087 | [0.079, 0.095] | neutral | 12'320 |
  | 9 | Dietlikon | 73'554 | 365 | 0.16 | 0.159 | [0.153, 0.165] | neutral | 11'804 |
  | 10 | Zürich Wiedikon | 82'607 | 365 | 0.14 | 0.136 | [0.132, 0.140] | neutral | 11'192 |

  Die sechs neutralen Halte sind neutral wegen `MIN_EFFECT`, nicht wegen des Intervalls: Bei allen sechs liegt das
  Intervall über 0. Tagesmittel und Mittel pro Fahrt liegen höchstens 0.011 min auseinander (Dietikon Stoffelbach).
- **Top 10 der Verstärker im ganzen Zeitraum (Entscheidung #45): nur vier Halte.** Im ganzen Zeitraum gibt es unter
  den 152 Halten 4 Verstärker: Zürich Hardbrücke (Rang 2, Zuwachs 66'170 min), Zürich Flughafen (Rang 4, 30'561),
  Dietikon Stoffelbach (Rang 6, 16'531), Horgen Oberdorf (Rang 7, 16'084). Die Top 10 der Verstärker hat damit vier
  Einträge. In keinem Fenster gibt es zehn Verstärker (2 bis 9), und in jedem Fenster sind es weniger als Absorber
  (10 bis 22).
- **Anteil der Top 10 am positiven Zuwachs (Bezugsgrösse #45):** 129'345 von 450'164 min = 28.7 %; das Total ist die
  Summe des Zuwachses der 58 Halte mit positivem Mittel. Mit Referenzwert heisst die Zahl «Anteil an der Verspätung
  über dem Durchschnitt der Halte gleicher Soll-Haltezeit», nicht «Anteil an den gemessenen Minuten». Begleitzahl
  roh: Dieselben vier Halte haben 325'601 min rohen Zuwachs (Mittel roh × Fahrten), von 3'174'996 min auf den 142
  Halten mit positivem rohem Mittel = 10.3 %. Beide Zahlen gelten für vier Halte, nicht für zehn.
- **Absorber (beschreibend, ohne Erwartung):** Im ganzen Zeitraum sind es 15. Die fünf mit dem negativsten Zuwachs
  sind Dietikon Schöneggstrasse (−16'281 min), Bergfrieden (−15'845), Sihlau (−12'698), Grüenfeld (−11'992) und
  Uitikon Waldegg (−11'936), alle mit einem Tagesmittel zwischen −0.27 und −0.42 min.
- **Grenzen:**
  - (a) ist eine Rechenprobe gegen Notebook 12. Sie zeigt, dass `stop_ranking.py` gleich filtert, kappt, Klassen
    bildet und den Referenzwert abzieht, nicht, dass die Regeln selbst richtig sind. Tagesmittel, Intervall, Klasse,
    Gründe und Rang haben auf den echten Daten keine zweite Rechnung; sie sind nur durch die Fixture geprüft (Fälle
    und Handrechnung von Claude Code; drei Fälle davon hat hasan8953 nach dem Review nachgerechnet, siehe
    «KI-Einsatz»).
  - Wer Verstärker ist, entscheidet fast immer `MIN_EFFECT`: 122 der 133 neutralen Halte haben ein Intervall ohne 0.
    Die Grenze bei 0.25 min ist hart; Dietikon (Tagesmittel 0.225 min) fehlt im ganzen Zeitraum knapp. Das ist
    dieselbe Lage wie bei den Abschnitten (Befund #38), aber mit weit weniger Verstärkern (4 von 152 statt 142 von
    394).
  - Der Wert ist relativ zum Klassenmittel der Soll-Haltezeit über den ganzen Zeitraum, für alle Fenster gleich. In
    Klasse 0 ist er die mittlere Haltezeit des Halts minus 0.62 min; ob ein Halt länger hält als geplant, lässt sich
    so nicht sagen (Befund #46, A8).
  - Das Intervall behandelt die Betriebstage als unabhängig (wie Befund #38); das ist nicht geprüft.
  - An Zürich Hardbrücke steht dem Wert am Halt ein Abbau auf den Abschnitten danach gegenüber (Befund #55). Halte
    und Abschnitte sind zwei Ranglisten; ihre Werte addieren sich nicht.
  - Keine Änderung an `ranking.py` und an den Abschnitten, keine Karte, kein Vergleich der Zeitfenster für die Halte
    (laut Issue nicht Teil davon).
- **Offen:** A10 für Halte. Beschreibend, ohne Erwartung und ohne Änderung des Status von A10: In jedem Fenster haben
  alle 152 Halte einen Wert und eine halbe Intervallbreite unter 0.25 min. Der Median der halben Breite liegt je
  Fenster zwischen 0.007 und 0.015 min, das Maximum ist 0.121 min (Steg im Herbst, 5'454 Fahrten an 91 Tagen). Die
  kleinste Zahl Betriebstage einer Zeile mit Wert ist 31 (Sommer).
- **A8:** bleibt «offen», Evidenz «tief». Der Befund zeigt, dass der Schritt die Werte von #46 genau übernimmt; über
  «misst den Betrieb» sagt er nichts Neues. Die Regeln 1 bis 7 aus #46 gelten jetzt im Pipeline-Schritt und sind
  nicht mehr «vorläufig».

## 2026-11-26 — KI-Einsatz: Issue #61

- **Aufgabe:** die Rangliste der Zürcher Halte aus Notebook 12 (Issue #46) als Schritt `stop_ranking` in
  `uv run build`, mit Fixture, Test, Rechenprobe gegen Notebook 12 und Befund.
- **Mine:**
  - das Issue (schwagia).
  - die drei Entscheide zur Durchführung und die Hypothese mit (a) und (b) (hasan8953; Entwurf von Claude Code,
    von hasan8953 übernommen und gepusht; Zustimmung schwagia im Kommentar zu #61).
  - der Ablauf in drei Schritten mit Halt nach jedem Schritt: erst Log, dann Test und Code, dann Lauf und Befund
    (hasan8953).
  - die Liste der Fälle, die die Fixture abdecken muss: frühe Ankunft mit einem Fall, in dem gekappt und ungekappt
    verschieden sind; Durchfahrt weg, Soll-Haltezeit 0 bleibt; Ankunft oder Abfahrt nicht `REAL` und Soll-Abfahrt
    vor Soll-Ankunft weg; Klassen 0 bis 3+ mit einem Halt von 4 oder 5 Minuten; Referenzwert; Verstärker,
    Absorber, neutral unter `MIN_EFFECT` und neutral wegen Intervall; jeder Grund einmal; Fensterkante bei 08:59 /
    09:00; Rang innerhalb eines Fensters (hasan8953).
  - die Regeln für den Test: Erwartungswerte von Hand, ohne den neuen Code auszuführen; Rechnung als Kommentar in
    der Fixture; Test zuerst rot; bei einem Unterschied zuerst die Handrechnung prüfen, nie den Erwartungswert
    anpassen, und jede Korrektur melden (hasan8953).
  - die Grenzen der Umsetzung: `ranking.py`, `sections.py` und die bestehenden Tests unverändert; kein Lauf auf
    echten Daten vor dem Test (hasan8953). Als der Agent meldete, dass der neue Schritt fünf bestehende Tests in
    `tests/test_build.py` bricht, der Entscheid, dort nur die neue Zeile zu ergänzen (hasan8953, Vorschlag des
    Agenten).
  - die Erwartung an den Build vor dem Lauf (vier Schritte «übersprungen», `stop_ranking` «gebaut», zweiter Lauf
    «übersprungen») (hasan8953).
  - die Unabhängigkeit der Rechenprobe: Die Werte von Notebook 12 kommen aus Notebook 12 selbst (`app.run()`),
    nicht aus `stop_ranking.py`, und zusätzlich aus dem Befund #46 im Log (hasan8953).
  - der Inhalt von Notebook 18 und des Befunds: Form, (a), (b), Top 10 der Verstärker, Anteil mit roher
    Begleitzahl nach #45, Tabelle je Fenster mit halber Intervallbreite (hasan8953).
  - die Regeln für den Befund: Hypothese unverändert, je Erwartung «gehalten» oder «nicht gehalten» mit Zahlen;
    scheitert (a) am Code, nichts reparieren und anhalten; A8 bleibt «offen», wenn der Befund zu «misst den
    Betrieb» nichts Neues zeigt; A10 nicht ändern (hasan8953).
  - Nachtrag 2026-11-29 (Review Hn1016): drei Fälle der Fixture von Hand nachgerechnet, ohne Code und ohne die
    Kommentare der Fixture anzusehen (hasan8953). Alle drei stimmen mit den Erwartungswerten überein:
    - 8500005, gekappte frühe Ankunft: an −2.0, ab +0.5; Halt 0.5 − max(−2.0, 0) = 0.5 (ungekappt 2.5);
      Zuwachs 4 × 0.5 = 2.0 (ungekappt 10.0).
    - 8500006, Referenzwert Klasse 2: Halt roh 1.0, minus Klassenmittel 0.5 = 0.5; Zuwachs 2.0; Verstärker, weil
      0.5 > 0.25 und das Intervall [0.5, 0.5] die 0 nicht enthält.
    - 8500004, Intervall: Tageswerte +2, −1, +2, −1; Mittel 0.5; s = √(4 × 1.5² / 3) = √3 = 1.732; halbe Breite
      3.1824 × 1.732 / 2 = 2.756; Intervall [−2.256, 3.256]; Zuwachs 2.0; neutral, weil das Intervall die 0
      enthält. Der t-Wert 3.1824 war vorgegeben.
- **Delegated:** Claude Code hat die Werte der Fixture gewählt und von Hand gerechnet
  (`tests/fixtures/stop_ranking_cases.csv`, 14 Halte, Rechnungen im Kopf der Datei). Das Issue verlangt die
  Handrechnung von hasan8953; sie stammt von Claude Code. Nach dem Review hat hasan8953 drei Fälle nachgerechnet
  (siehe «Mine»), die übrigen elf nicht; Claude Code hat dafür die Rechenschritte vorgegeben. Claude Code hat
  ausserdem `tests/test_stop_ranking.py`, die neuen Tests in `tests/test_build.py`, `src/sbb_delays/stop_ranking.py`,
  den Schritt in `build.py`, `notebooks/18_halte_rangliste_pruefung.py` und diesen Befund geschrieben. Entscheide des
  Agenten:
  - Die Fensterbedingungen werden als `_WINDOWS` aus `ranking.py` importiert (sie stehen nur dort und nennen die
    Abfahrt `abfahrt_a`); die Soll-Abfahrt am Halt heisst dafür in der Berechnung `abfahrt_a`.
  - `build.py` holt die Grenzen des Zeitraums aus `sections.period_days`; `sections.py` steht trotzdem nicht in der
    Prüfsumme (Entscheid 2), der Zeitraum steht im Dateinamen.
  - die Anpassung der fünf bestehenden Tests in `tests/test_build.py` als Vorschlag (erwartete Ausgabe um die Zeile
    «stop_ranking: …» ergänzt, `[-2:]` zu `[-3:]`), entschieden von hasan8953.
  - Die Klasse der Soll-Haltezeit heisst `halt_klasse`, damit sie nicht mit `klasse` (Verstärker/Absorber/neutral)
    verwechselt wird; die Datei hat `BPUIC` und keine Namen, wie `ranking`.
  - Die Fensterkante wird mit Halten geprüft, deren Ankunft und Abfahrt in verschiedenen Fenstern liegen (08:59 →
    09:00), sodass eine Zuordnung nach der Ankunft andere Fahrtenzahlen ergäbe.
  - Zusätzliche Tests ohne Auftrag: Halt ausserhalb Zürich, Tag ausserhalb des Zeitraums, Klassenmittel über alle
    Halteereignisse der Fixture, Schwellen und Fenster identisch mit `ranking.py`, Abbruch bei fehlendem
    Klassenmittel, Neubau bei geänderten Regeln mit Löschen der alten Datei.
  - Im Notebook: Verbindung mit Notebook 12 über den Namen des Halts, weil Notebook 12 keine `BPUIC` ausgibt; Rundung
    in DuckDB wie in Notebook 12. Im Befund ohne Auftrag: die Absorber und der knapp neutrale Halt Dietikon.
- **Prüfung:**
  - Der Test war zuerst rot (`72e5628`): «ImportError: cannot import name 'stop_ranking' from 'sbb_delays'». Rot
    heisst hier nur, dass das Modul fehlte; kein Testfall lief.
  - Im ersten Lauf mit `stop_ranking.py` waren alle 32 Tests in `tests/test_stop_ranking.py` grün. Keine
    Handrechnung und kein Erwartungswert wurde korrigiert.
  - Nach dem Code und nach dem Notebook: `uv run pytest` 119 passed, 2 xfailed; `ruff check`, `ruff format --check`
    und `marimo check` grün.
  - Der erste Lauf von Notebook 18 brach ab: DuckDB fand eine Tabelle nicht, weil marimo Namen mit `_` umbenennt.
    Korrigiert im Notebook, `src/` unverändert.
  - Nach dem Bau: (a) und (b) im Befund oben; 1'976 Zeilen = 152 × 13; ein zweiter Lauf von `uv run build` meldet
    für alle fünf Schritte «übersprungen» (4 s).
- **Reihenfolge:** Entscheide und Hypothese waren gepusht, bevor Fixture, Test und Code entstanden und bevor gebaut
  wurde. Die Erwartungen sind nicht geändert. Uhrzeiten vom 2026-11-26 in MEZ (Push aus dem Reflog von
  `origin/feat/issue-61-stop-ranking`, Schreibzeit der Datei in `data/processed/`):
  - Hypothese `70e40b1` gepusht 19:44:44.
  - Test und Fixture `72e5628` gepusht 20:07:06 (rot).
  - Code und Build-Schritt `e43c62e` gepusht 20:17:20.
  - Build gestartet 21:37:10, `stop_ranking_2025-08_2026-07_157bd6b0.parquet` geschrieben 21:43:02 (5 min 52 s).
    Lokaler Name unter Windows, siehe Nachtrag 2026-11-29.
  - Danach Notebook 18 und dieser Befund.
- **Nachtrag 2026-11-29 (Review Hn1016):** Bei Hn1016 heisst die Datei `…_b8f2387e.parquet`, bei mir
  `…_157bd6b0.parquet`, bei gleichen Zahlen. Ursache ist kein anderer Code, sondern die Zeilenenden: `rules_hash` in
  `build.py` hasht die Rohbytes. Mit `core.autocrlf=true` lagen bei mir `quality.py` und `ranking.py` mit CRLF vor,
  `stop_ranking.py` (neu angelegt) mit LF. Nachgerechnet über die drei Dateien: alle LF `b8f2387e`, alle CRLF
  `9786fb1c`, meine Mischung `157bd6b0`. Der Name im Befund ist darum auf `b8f2387e` korrigiert. Dass der Dateiname
  vom Betriebssystem abhängt, betrifft auch die anderen Schritte; das ist nicht Teil dieses PRs. Delegated: Ursache
  gesucht und Prüfsummen nachgerechnet hat Claude Code.
- **Grösse:** Das Issue schätzt 150–250 Zeilen in `src`. Es sind 250 (`stop_ranking.py` 206, `build.py` 44). Dazu
  kommen der Test (260), die Fixture (120, etwa die Hälfte Kommentare mit den Rechnungen), die Tests in
  `test_build.py` (+64, davon 16 in bestehenden Tests), Notebook 18 und das Log.

## 2026-12-01 — Entscheidung: Interaktive Netzkarte, Werkzeug und Darstellung (Issue #63)

Anlass: Issue #63 (schwagia), Output der Aufgabenstellung «Interaktive Netzkarte mit Verstärker- und
Absorber-Abschnitten»; v3, Präsentation: «Zahlen und Karten sind selbsterklärend (Bezugsgrösse, Legende)». Grundlage
sind die Ranglisten-Dateien der Abschnitte (#38) und Halte (#61) im Fenster «ganzer Zeitraum», die Regel der Top 10
(#45) und die Koordinaten aus dem Schnappschuss (#54). Alle Entscheide von schwagia; Alternativen, die der Agent
ergänzt hat, sind so markiert.

1. **Werkzeug folium (Leaflet):** Das Notebook erzeugt die Karte mit folium und speichert sie mit `map.save()` als eine
   HTML-Datei `docs/karte.html`, mit Tooltips und Ebenen, ohne Server.
   - *Alternative:* plotly (`scattermap`). Verworfen: schwerere Datei, eher für Diagramme gedacht.
   - *Alternative (vom Agenten ergänzt):* statische Karte mit matplotlib/geopandas. Verworfen: keine Tooltips, nicht
     interaktiv, wie es die Aufgabenstellung verlangt.
   - *Abhängigkeit:* folium steht seit dem Projektgerüst (`fad54cc`) in `pyproject.toml` (`folium>=0.20.0`) und in
     `uv.lock`, wurde aber bisher nicht verwendet. `uv add folium` am 2026-12-01 ändert keine der beiden Dateien.
   - *Folge:* Leaflet, folium-Skripte und Kartenkacheln lädt die Seite beim Öffnen aus dem Internet (CDN). Das Issue
     verlangt «ohne weitere Dateien (ausser Kartenkacheln)»; die Skripte vom CDN sind eine Abweichung, im PR unter
     «Was vom Issue abweicht».
2. **Richtungen:** A→B und B→A sind getrennte Abschnitte mit eigener Klasse. Sie werden als zwei Linien seitlich
   versetzt gezeichnet (`folium.plugins.PolyLineOffset`, wenige Pixel, in Fahrtrichtung rechts).
   - *Alternative (vom Agenten ergänzt):* eine Linie je Paar mit Pfeil oder beiden Werten im Tooltip. Verworfen: Eine
     Linie kann nur eine Farbe haben, die beiden Richtungen haben oft verschiedene Klassen.
   - *Alternative (vom Agenten ergänzt):* gebogene Linien je Richtung. Verworfen: Der Versatz hält die Linie auf der
     Luftlinie und bleibt beim Zoomen gleich breit.
3. **Farben:** Verstärker rot, Absorber blau, neutral hellgrau, ohne Wert grau gestrichelt.
   - *Begründung:* Rot und Blau sind die beiden Richtungen der Abweichung (mehr bzw. weniger Verspätung als der
     Vergleich); neutral tritt in den Hintergrund. «Ohne Wert» ist kein Messwert und darum gestrichelt, damit es
     nicht als neutral gelesen wird.
   - *Alternative (vom Agenten ergänzt):* Farbverlauf nach dem Mittel pro Fahrt. Verworfen: Die Klasse (Intervall und
     `MIN_EFFECT`, #38) ist die Aussage der Rangliste; ein Verlauf zeigt auch Abschnitte rot, die die Regel neutral
     nennt (vgl. #45).
4. **Strichstärke und Punktgrösse:** nach der Wurzel des Betrags des Zuwachses (Hauptkennzahl, Minuten im
   Zeitraum), skaliert auf 1 bis 8 px; Abschnitte ohne Wert 1 px.
   - *Begründung:* Der Zuwachs reicht über mehrere Grössenordnungen; linear wären fast alle Linien 1 px.
   - *Alternative (vom Agenten ergänzt):* linear oder logarithmisch. Verworfen: linear wie eben; logarithmisch
     macht kleine Werte fast so breit wie grosse und ist bei 0 nicht definiert.
5. **Hervorhebung:** Die Top 10 der Verstärker-Abschnitte (Regel #45: die zehn Verstärker mit der grössten
   Hauptkennzahl) bekommen einen dunklen Rand und ihre Nummer 1 bis 10 als Beschriftung. Die 4 Verstärker-Halte (#61)
   sind grosse Punkte mit Namen.
   - *Alternative (vom Agenten ergänzt):* Top 10 nach der Hauptkennzahl allein. Verworfen mit #45.
6. **Ebenen:** Abschnitte, Halte und «ohne Wert» lassen sich einzeln ein- und ausblenden (`LayerControl`).
   - *Begründung:* Die 130 Abschnitte ohne Wert und die Halte verdecken sonst die Abschnitte im Zentrum von Zürich.
7. **Hintergrund:** CartoDB Positron.
   - *Begründung:* hell und ohne kräftige Farben, damit Rot, Blau und Grau der Klassen lesbar bleiben.
   - *Alternative (vom Agenten ergänzt):* OpenStreetMap-Standard. Verworfen: bunte Hintergrundkarte, Bahnlinien und
     Strassen in ähnlichen Farben wie die Klassen.
   - *Nachtrag 2026-12-01 (schwagia, nach dem Push der Hypothese `9d994ca`):* CartoDB Positron liefert ohne
     API-Schlüssel nur Platzhalter-Kacheln mit «API KEY REQUIRED» (getestet: Abruf einer Kachel und Screenshot der
     Karte, siehe Befund). Darum Esri World Light Gray Canvas (`Esri.WorldGrayCanvas`), hellgrau wie Positron, ohne
     Schlüssel. Die Änderung betrifft nur die Darstellung, nicht die Prüfung: Die Zählung der Linien und Punkte hängt
     nicht vom Hintergrund ab.
     - *Verworfen:* swisstopo Landeskarte grau (zu dicht), OpenStreetMap-Standard (zu bunt), Positron mit Schlüssel
       (der Schlüssel stünde öffentlich in `docs/karte.html`).
     - *Quellenangabe:* Die Karte nennt Esri unten rechts («Tiles © Esri — Esri, DeLorme, NAVTEQ»).
8. **Namen:** aus dem Schnappschuss (`designationOfficial`), wie in Notebook 07, zusammen mit den Koordinaten
   (`wgs84East`, `wgs84North`).
   - *Alternative (vom Agenten ergänzt):* Namen aus den Istdaten (`HALTESTELLEN_NAME`). Verworfen: Die
     Ranglisten-Dateien haben nur `BPUIC`; der Schnappschuss liefert Name und Koordinaten aus einer Quelle.

- **Legende:** die Klassen mit ihren Farben, «Strichstärke = Zuwachs», die Bezugsgrösse «mehr bzw. weniger Verspätung
  als ein vergleichbarer Abschnitt gleicher Soll-Fahrzeit (bzw. Halt gleicher Soll-Haltezeit)» und der Hinweis
  «gerade Linien von Halt zu Halt, keine Gleisgeometrie».
- **Tooltip:** Name, Klasse, Zuwachs, Mittel pro Fahrt, Fahrten, Rang oder Grund. Bei den Top 10 der
  Verstärker-Abschnitte zusätzlich «Top 10 Verstärker Nr. k», bei den 4 Verstärker-Halten «Verstärker-Halt Nr. k»
  (k nach der Hauptkennzahl). Der «Rang» ist der Rang nach der Hauptkennzahl über alle Abschnitte bzw. Halte mit Wert
  aus der Ranglisten-Datei.
- **Fenster:** nur «ganzer Zeitraum». Keine Auswahl der Zeitfenster (Issue, «Nicht Teil davon»).
- **Ausgabe:** `docs/karte.html` ist die folium-Karte selbst, nicht der HTML-Export des Notebooks. Das Notebook
  schreibt die Datei beim Ausführen, auch als Skript (`uv run python notebooks/19_karte.py`).
- **Halte-Rangliste:** Sie ist lokal nicht gebaut und wird mit `build.build_stop_ranking()` aus den Tagesdateien in
  `data/processed/istdaten_rail/` gebaut, weil die Monatsarchive lokal gelöscht sind (wie bei #42). Erwarteter
  Dateiname `stop_ranking_2025-08_2026-07_b8f2387e.parquet` (Befund #61); ein anderer Name wird gemeldet.
- **Nachtrag 2026-12-01: Darstellung nach der Stichprobe von Hand (schwagia):** vier Änderungen nach der Stichprobe,
  nur an der Darstellung. Die Zählungen (142/124/128/130 und 4/15/133) bleiben die Prüfung und müssen gleich bleiben.
  1. **Top 10 der Absorber-Abschnitte** hervorgehoben (Regel #45: die zehn Absorber mit dem negativsten Zuwachs),
     blau mit dunklem Rand und Beschriftung «A1» bis «A10», Tooltip «Top 10 Absorber Nr. k». Die Verstärker heissen
     entsprechend «V1» bis «V10». Bei den Absorbern ab Zürich Hardbrücke und Zürich Wiedikon steht im Tooltip der
     Hinweis aus #55: «Ein Teil des Werts ist der Abbau der Haltezeit davor (etwa die Hälfte an Hardbrücke, ein
     Fünftel an Wiedikon).» Ergänzt Entscheid 5.
  2. **Halte nur mit Namen beschriftet**, ohne «1.», «2.»; im Tooltip bleibt «Verstärker-Halt Nr. k». So verwechselt
     man sie nicht mit den Abschnitten.
  3. **Ebene «Abschnitte ohne Wert» beim Öffnen ausgeblendet**, über die Ebenen-Auswahl einblendbar. Ergänzt
     Entscheid 6.
  4. **Namen der Halte überdecken die Nummern nicht:** Vorgabe «Versatz oder nur ab einer Zoomstufe sichtbar». Wahl
     des Agenten: Namen erst ab Zoomstufe 12, rechts neben dem Punkt. Ein fester Versatz allein reicht nicht, weil
     Zürich Hardbrücke beim Öffnen (Zoom etwa 10) mitten zwischen V1, V2, A1 bis A3 liegt.
  5. **Orientierung:** dezente graue Namen für die grossen Knoten Zürich HB, Zürich Oerlikon, Zürich Stadelhofen,
     Zürich Altstetten, Winterthur und Uster, unabhängig von der Klasse und kleiner als die Namen der
     Verstärker-Halte, weil der Hintergrund keine Ortsnamen hat. In der Legende «Graue Namen: Orientierung». Wahl
     des Agenten: immer sichtbar, 10 px grau, ohne Mausereignisse, damit sie keinen Tooltip verdecken.
     - *Nachtrag (schwagia):* Die vier Zürcher Namen nicht ausblenden, sondern lesbar machen: weisser Schein um die
       Namen (CSS `text-shadow`) und Namen etwas über statt auf den Knoten. Umsetzung des Agenten: zentriert 7 px
       über dem Knoten, Schein aus acht 1-px-Schatten und zwei weichen 3-px-Schatten, über Linien und Beschriftungen
       V/A (z-index). Vorher lagen die Namen unter den Beschriftungen V/A und waren beim Öffnen kaum lesbar.
  6. **Box «Top 10»** (schwagia): einklappbar, oben rechts unter der Ebenen-Auswahl, beim Öffnen offen; V1–V10 und
     A1–A10 je mit Abschnitt (A → B) und Zuwachs in Minuten, damit jede Nummer zuordenbar ist, auch wenn sie im
     Zentrum verdeckt ist.
  7. **Alle 20 Nummern beim Öffnen sichtbar** (schwagia: überdeckte Nummern entlang der Linie verschieben; beim
     Öffnen waren V5, V10, A4 und A7 nicht lesbar, A7 lag unter A8). Umsetzung des Agenten, weil «entlang der Linie»
     allein nicht reicht: Bei Zoom 10 sind A4 (5 px), A9 (8 px), A2 (10 px) und V5/A3 (14 px) kürzer als eine
     Beschriftung (27 px), und V2/A7, V5/A3 und V8/V10 sind dieselbe Strecke in beiden Richtungen.
     - Die Lage wird je Zoomstufe 10, 11 und 12 in Pixeln gerechnet (Web-Mercator); die Karte zeigt die Lage ihrer
       Zoomstufe (unter 10 die von 10, über 12 die von 12). Zoom 10 ist die Stufe, die `fit_bounds` im Fenster
       1400×1000 wählt.
     - Erster Durchgang: jede Beschriftung auf ihrer Linie, an der ersten freien Stelle (Anteil 0.5, 0.4, 0.6 … von
       A nach B). Zweiter Durchgang für den Rest, längere Linien zuerst: daneben, mit einer feinen Hinweislinie zur
       Mitte der Linie, in festem Pixelabstand; gewählt wird die kürzeste Hinweislinie, mit einem Abzug von 30 px für
       eine Stelle, die näher als 8 px an einer anderen Top-10-Linie liegt (falsche Zuordnung).
     - Hindernisse: schon gesetzte Beschriftungen, die grossen Punkte der Verstärker-Halte, die grauen Namen und ab
       Zoom 12 die Namen der Verstärker-Halte. Hinweislinien liegen unter den grauen Namen, diese unter den
       Beschriftungen.
     - Ergebnis: beim Öffnen 15 der 20 Beschriftungen mit Hinweislinie, bei Zoom 11 6, bei Zoom 12 2.
  8. **«Zürich HB» und «Zürich Altstetten» links vom Knoten** (schwagia, damit V9 und V2 sie nicht verdecken), mit
     weissem Schein. Folge, vom Agenten gelöst: «Zürich Stadelhofen» lief dann in «Zürich HB» und steht darum unter
     dem Knoten; rechts davon lag der Name auf der Linie nach Uster und nahm V8 und V10 den Platz.
  - Die Legende nennt V1–V10 und A1–A10, die Zoomstufe der Namen, die grauen Namen und dass die Abschnitte ohne Wert
    ausgeblendet sind.
- **Nachtrag 2026-12-01: Review Hn1016 zum PR** (drei Punkte, nur an der Darstellung; die Zählungen bleiben die
  Prüfung):
  1. **Hinweis aus #55 je Abschnitt statt je Halt.** Ersetzt den Hinweis aus Punkt 1 des Nachtrags oben. Im Tooltip
     der fünf Absorber ab Zürich Hardbrücke und Zürich Wiedikon: «Als Einheit Ankunft A → Ankunft B: x (Klasse y);
     ein Teil des Werts ist der Abbau der Haltezeit davor.» Die Werte stammen aus der Tabelle «Im Review ergänzt
     (Hn1016): Einheit «Ankunft A → Ankunft B»» im Befund #55 (Notebook 14) und sind nicht neu geschätzt (Wert als
     Abschnitt → als Einheit):
     - A1 Hardbrücke → Zürich HB −0.68 → −0.32, Absorber (etwa die Hälfte);
     - A6 Hardbrücke → Zürich Altstetten −0.68 → −0.43, Absorber (etwa ein Drittel);
     - A7 Hardbrücke → Zürich Oerlikon −0.38 → −0.01, neutral (fast der ganze; als Einheit kein Absorber);
     - A2 Wiedikon → Zürich Enge −1.34 → −1.09, Absorber (etwa ein Fünftel);
     - A3 Wiedikon → Zürich HB −0.85 → −0.66, Absorber (etwa ein Fünftel).
  2. **Legende:** «neutral: im Mittel weniger als 0.25 min pro Fahrt über bzw. unter dem Vergleichswert, oder nicht
     sicher von 0 verschieden» (Regeln #32/#38; die Formulierung ist von schwagia präzisiert). «ohne Wert» heisst
     «ohne Wert (zu wenige Fahrten oder Betriebstage)».
  3. **Box «Top 10»** mit drittem Block «Verstärker-Halte»: Name und Zuwachs der vier Halte aus #61. **«Zürich
     Altstetten» oberhalb statt links vom Knoten**, damit der Name den Punkt von Dietikon Stoffelbach nicht
     verdeckt. Die Punkte der Verstärker-Halte sind Hindernisse für die grauen Namen.
     - *Folge, vom Agenten gelöst (von schwagia bestätigt):* Das Notebook prüft jetzt für Zoom 10 bis 12, dass
       kein grauer Name einen Punkt eines Verstärker-Halts berührt. Gerechnet wird mit dem gezeichneten Kreis
       (Radius 12 px plus halber Rand, 13 px) gegen das Rechteck des Namens. Dabei fiel «Zürich HB» links vom Knoten
       durch: Der Name liegt bei Zoom 10 und 11 über dem Punkt von Zürich Hardbrücke. Oberhalb geht es auch nicht.
       Unterhalb läuft der Name in Punkt und Namen von Zürich Stadelhofen. «Zürich HB» steht darum rechts vom Knoten.
       Die Nummern V/A weichen den grauen Namen ohnehin aus, so verdeckt V9 den Namen nicht mehr (Grund für «links»
       in Punkt 8 oben).

## 2026-12-01 — Hypothese: Interaktive Netzkarte (Issue #63, vor der Analyse notiert)

Basis: Ranglisten-Dateien der Abschnitte (`build.ranking_parquet()`) und Halte (`build.stop_ranking_parquet()`),
Fenster «ganzer Zeitraum», Darstellung nach dem Eintrag «Entscheidung» oben.

- **Erwartung (schwagia):** Die Karte zeigt je Klasse so viele Linien wie die Ranglisten-Datei der Abschnitte
  (142 Verstärker, 124 Absorber, 128 neutral, 130 ohne Wert) und so viele Punkte wie die der Halte (4 Verstärker,
  15 Absorber, 133 neutral). Geprüft im Notebook mit `assert`, gezählt an den Objekten, die auf die Karte gelegt
  werden, nicht an der Tabelle.
- **Was schon bekannt ist:** die Klassenzahlen beider Dateien (Befunde #38 und #61). Die Erwartung prüft
  also nicht die Rangliste, sondern dass beim Zeichnen nichts verloren geht oder doppelt erscheint.
- **Was die Prüfung kann:** Sie scheitert, wenn ein Halt keine Koordinaten im Schnappschuss hat und die Linie oder der
  Punkt darum wegfällt, wenn der Filter auf das Fenster falsch ist, wenn ein Join Zeilen verdoppelt oder verliert,
  oder wenn A→B und B→A zu einer Linie zusammenfallen.
- **Stichprobe von Hand (schwagia, nach dem Lauf):** Top 3 der Verstärker-Abschnitte und Zürich Hardbrücke, Tooltip
  gegen die Befunde #53 und #61.
- *Folge bei Widerlegung:* Der Unterschied wird im Befund erklärt (welche Abschnitte oder Halte, warum); die Erwartung
  und die Ranglisten werden nicht angepasst.

## 2026-12-01 — Befund: Interaktive Netzkarte (Issue #63)

Notebook `notebooks/19_karte.py`, Ausgabe `docs/karte.html` (die folium-Karte selbst, mit `map.save()`), erzeugt mit
`uv run python notebooks/19_karte.py`. Basis: `ranking_2025-08_2026-07_b176f2ef.parquet` und
`stop_ranking_2025-08_2026-07_b8f2387e.parquet`, Fenster «ganzer Zeitraum».

- **Halte-Rangliste gebaut:** mit `build.build_stop_ranking()` aus den Tagesdateien (Monatsarchive lokal gelöscht),
  12 s. Der Dateiname ist `…_b8f2387e`, wie im Befund #61 erwartet; im ganzen Zeitraum 152 Halte mit Wert.
- **Erwartung gehalten.** Gezählt in der geschriebenen Datei `docs/karte.html` an der CSS-Klasse jeder Linie und
  jedes Punkts (`class_name`), nicht an der Tabelle:

  | Objekt | Klasse | auf der Karte | erwartet | Ranglisten-Datei |
  |---|---|---|---|---|
  | Linien (Abschnitte) | Verstärker | 142 | 142 | 142 |
  | | Absorber | 124 | 124 | 124 |
  | | neutral | 128 | 128 | 128 |
  | | ohne Wert | 130 | 130 | 130 |
  | Punkte (Halte) | Verstärker | 4 | 4 | 4 |
  | | Absorber | 15 | 15 | 15 |
  | | neutral | 133 | 133 | 133 |

  Alle 394 + 130 Abschnitte und 152 Halte haben Koordinaten im Schnappschuss; keine Linie und kein Punkt fällt weg.
  Daneben liegen 10 dunkle Ränder der Top 10 (Klasse `rand`) und 14 Beschriftungen (10 Nummern, 4 Namen), die nicht
  mitzählen.
- **Die Prüfung kann scheitern:** Mit der Erwartung 141 statt 142 Verstärker-Abschnitte in einer Kopie des Notebooks
  bricht `uv run python` mit `AssertionError` und Exit-Code 1 ab. Ein Fehler bleibt beim Lauf als Skript also nicht
  still.
- **Top 10 der Verstärker-Abschnitte (Regel #45), wie auf der Karte nummeriert:** 1 Zürich HB → Zürich Oerlikon
  (70'872 min), 2 Zürich Oerlikon → Zürich Hardbrücke (65'570), 3 Zürich Flughafen → Zürich Oerlikon (47'814),
  4 Effretikon → Dietlikon, 5 Zürich HB → Zürich Wiedikon, 6 Winterthur → Stettbach, 7 Thalwil → Zürich Enge,
  8 Uster → Zürich Stadelhofen, 9 Zürich Stadelhofen → Stettbach, 10 Zürich Stadelhofen → Uster. Die Nummer folgt
  dem Rang nach der Hauptkennzahl (Ränge 1–6 und 8–11; Rang 7 ist das neutrale Zürich HB → Zürich Hardbrücke, #45).
  Verstärker-Halte: 1 Zürich Hardbrücke, 2 Zürich Flughafen, 3 Dietikon Stoffelbach, 4 Horgen Oberdorf.
- **Stichprobe von Hand (schwagia), gemacht 2026-12-01:** Top 3 der Verstärker-Abschnitte und Zürich Hardbrücke
  stimmen im Tooltip mit den Befunden #53 und #61 überein. Die Richtung ist an Zürich HB ↔ Zürich Oerlikon geprüft.
- **Abweichung von Entscheid 7, Hintergrund:** CartoDB Positron liefert ohne API-Schlüssel nur Platzhalter-Kacheln mit
  «API KEY REQUIRED» (HTTP 200, darum kein Fehler; folium warnt beim Lauf «CartoDB tiles now require an API key»).
  Gesehen auf einem Screenshot der ersten Fassung. Entscheid schwagia am 2026-12-01: Esri World Light Gray Canvas
  (`Esri.WorldGrayCanvas`), hellgrau wie Positron, ohne Schlüssel.
  Als Nachtrag beim Entscheid 7 eingetragen.
  - *Alternativen:* swisstopo Landeskarte grau (frei, mit Ortsnamen, aber dichter und dunkler; die hellgrauen
    neutralen Linien heben sich weniger ab), OpenStreetMap-Standard (bunt, schon im Entscheid verworfen), Positron
    mit Schlüssel (der Schlüssel stünde in `docs/karte.html`).
  - *Folge:* Der Hintergrund hat bei den Zoomstufen der Karte kaum Ortsnamen; die Namen der Halte und Abschnitte
    stehen in den Tooltips.
- **Dateigrösse:** `docs/karte.html` 663'198 Bytes (648 KB).
- **Grenzen:**
  - Gerade Linien von Halt zu Halt, keine Gleisgeometrie (steht in der Legende). Abschnitte ohne Zwischenhalt,
    etwa von Schnellzügen, erscheinen als lange Sehnen quer über das Netz.
  - Die Datei braucht Internet: Kacheln (Esri), Leaflet, folium-Skripte, Bootstrap und das Plugin
    `leaflet-polylineoffset` kommen vom CDN (jsdelivr, cdnjs). Ohne Netz bleibt die Seite leer. Das Issue erlaubt nur
    die Kacheln von aussen; die Skripte sind eine Abweichung.
  - Der Versatz der beiden Richtungen ist in Pixeln (3 px) und darum auch bei kleinem Zoom zu sehen; im Zentrum von
    Zürich überlagern sich die Linien und die Nummern der Top 10 trotzdem, bis man hineinzoomt.
  - «Rechts der Fahrtrichtung» ist aus dem Quelltext von `leaflet-polylineoffset` 1.1.1 abgeleitet (positiver
    Versatz: Winkel des Segments B→A minus 90°, in Bildschirmkoordinaten rechts) und von schwagia an Zürich HB ↔
    Zürich Oerlikon auf der Karte geprüft.
  - Strichstärke und Punktgrösse sind je für Abschnitte und Halte auf den grössten Betrag skaliert (8 px =
    88'031 min bzw. 67'501 min); Linien und Punkte sind darum in der Grösse nicht direkt vergleichbar. Die Legende
    nennt beide Werte.
  - Nur das Fenster «ganzer Zeitraum».
- **Nachtrag 2026-12-01: Darstellung nach der Stichprobe von Hand** (Entscheidung, Nachtrag):
  - **Zählungen gleich:** nach den Änderungen wieder in `docs/karte.html` gezählt: 142/124/128/130 Linien und
    4/15/133 Punkte, beide `assert` halten (Exit-Code 0). Daneben jetzt 20 dunkle Ränder (Klasse `rand`), 20
    Beschriftungen V1–V10 und A1–A10 (`nr-abschnitt`) und 4 Namen (`name-halt`), die nicht mitzählen.
  - **Top 10 der Absorber (Regel #45):** A1 Zürich Hardbrücke → Zürich HB (−88'031 min), A2 Zürich Wiedikon → Zürich
    Enge (−55'990), A3 Zürich Wiedikon → Zürich HB (−34'820), A4 Dietikon Schöneggstrasse → Dietikon, A5
    Nänikon-Greifensee → Uster, A6 Zürich Hardbrücke → Zürich Altstetten, A7 Zürich Hardbrücke → Zürich Oerlikon,
    A8 Glanzenberg → Dietikon, A9 Zürich Friesenberg → Zürich Binz, A10 Winterthur Grüze → Winterthur (Ränge 394 bis
    385). Fünf davon beginnen an Zürich Hardbrücke oder Zürich Wiedikon, wie im Befund #55; diese fünf und keine
    anderen Absorber tragen den Hinweis aus #55 im Tooltip.
  - **Screenshot** (Chrome headless): Beim Öffnen sind die Namen der Halte und die Abschnitte ohne Wert
    ausgeblendet; bei Zoom 12 stehen die vier Namen neben den Punkten, ohne eine Beschriftung V/A zu verdecken. Der
    erste Versuch blendete die Namen beim Öffnen nicht aus: Die CSS-Regel war schwächer als die von Leaflet und wurde
    überschrieben; erst auf dem Screenshot bemerkt und korrigiert.
  - **Grenze:** Beim Öffnen überlagern sich im Zentrum von Zürich die Beschriftungen V1, V2 und A1 bis A3
    gegenseitig, bis man hineinzoomt.
  - **Orientierung (Punkt 5):** 6 graue Namen (Klasse `ort`), alle sechs Knoten in der Halte-Rangliste gefunden
    (im Notebook mit `assert` geprüft). Zählungen danach unverändert. In der ersten Fassung lagen die vier Zürcher
    Namen beim Öffnen unter den Beschriftungen V/A und waren kaum lesbar. Mit weissem Schein und über dem Knoten
    (Nachtrag schwagia) zeigt der Screenshot beim Öffnen und bei Zoom 12 alle sechs Namen lesbar, auch über den
    Linien. Zählungen nach dieser Änderung wieder unverändert.
  - **Grenze:** Beim Öffnen liegen die Namen jetzt über Teilen der Beschriftungen V1, V2, A1 bis A3 (Zürich HB,
    Stadelhofen, Altstetten) und über dem oberen Rand von A10 (Winterthur); diese Beschriftungen überlagerten sich
    dort schon vorher gegenseitig. Bei Zoom 12 überdeckt kein Name eine Beschriftung.
  - **Punkte 6 bis 8 (Box «Top 10», Lage der Nummern, Namen links):** Zählungen danach unverändert, beide `assert`
    halten (Exit-Code 0); `docs/karte.html` hat je 20 Beschriftungen für Zoom 10, 11 und 12 und 15, 6 bzw. 2
    Hinweislinien (Klassen `nr-abschnitt` und `leader`, zählen nicht mit). Screenshots (Chrome headless, 1400×1000):
    beim Öffnen alle 20 Nummern sichtbar und lesbar, keine liegt unter einer anderen; die Box «Top 10» zeigt alle 20
    mit Abschnitt und Zuwachs und deckt keine Linie ab; die sechs grauen Namen lesbar. Bei Zoom 11 und 12 keine
    Überdeckung zwischen Nummern und Namen.
    - Unterwegs gesehen und korrigiert: In der ersten Fassung führten Hinweislinien quer durch andere Nummern (eigene
      Schicht darunter), kurze Linien belegten die Plätze langer Linien (zwei Durchgänge), V1 landete südlich von
      Stadelhofen (Abzug statt harter Regel, längere Linien zuerst) und bei Zoom 12 überlappten V1 und V2 (eigene
      Lage je Zoomstufe).
  - **Grenzen der Lage:**
    - Gerechnet für die Zoomstufen 10 bis 12. In einem kleineren Fenster öffnet die Karte mit Zoom 9 und zeigt die
      Lage von Zoom 10; dort können sich Nummern wieder überdecken. Geprüft ist nur das Fenster 1400×1000.
    - Beim Öffnen haben 15 Nummern eine Hinweislinie, die längste rund 70 px. A2 (Wiedikon → Enge, südlich von
      Zürich HB) und V2 (Oerlikon → Hardbrücke) stehen auf der anderen Seite von Zürich HB als ihre Linie; die
      Zuordnung geht über die Hinweislinie und die Box.
    - Die Breite der grauen Namen ist geschätzt (5.6 px je Zeichen), nicht gemessen.
  - **Dateigrösse:** `docs/karte.html` jetzt 776'628 Bytes (758 KB).
- **Nachtrag 2026-12-01: Review Hn1016** (Entscheidung, Nachtrag Review Hn1016):
  - **Zählungen gleich:** 142/124/128/130 Linien und 4/15/133 Punkte in `docs/karte.html`, beide `assert` halten
    (Exit-Code 0).
  - **Hinweis aus #55:** In der Datei steht er genau fünfmal, je einmal bei A1 (−0.32, Absorber), A2 (−1.09,
    Absorber), A3 (−0.66, Absorber), A6 (−0.43, Absorber) und A7 (−0.01, neutral), beim richtigen Abschnitt. Ein
    neues `assert` prüft, dass alle fünf Abschnitte der Tabelle auf der Karte gefunden werden und Absorber sind.
    Fehlt einer oder ist er kein Absorber mehr, etwa nach einem neuen Bau der Rangliste, bricht das Notebook ab.
  - **Graue Namen und Punkte der Verstärker-Halte:** Die neue Prüfung kann scheitern. Mit «Zürich HB» links
    scheiterte sie bei Zoom 10 (Abstand 1 px statt 13 px zum Punkt von Zürich Hardbrücke). Probiert für «Zürich
    HB»: links und oben scheitern, rechts und unten halten; gewählt rechts (siehe Entscheidung). «Zürich Altstetten»
    oberhalb hält, bei Zoom 10 mit 0.8 px Luft zum Punkt von Zürich Hardbrücke. Zum Punkt von Dietikon Stoffelbach
    hat der Name jetzt keinen Konflikt mehr; links hatte er ihn bei Zoom 10 überdeckt.
  - **Screenshots** (Chrome headless, 1400×1000): beim Öffnen alle 20 Nummern lesbar, keine unter einer anderen; die
    sechs grauen Namen lesbar, keiner über einem Punkt eines Verstärker-Halts. Die Box «Top 10» zeigt die drei
    Blöcke, die Legende die neuen Zeilen; beide decken keine Linie ab. Bei Zoom 11 und 12 keine Überdeckung.
  - **Grenze:** Die Prüfung der grauen Namen läuft nur für Zoom 10 bis 12. Bei Zoom 9 (kleineres Fenster) läge
    «Zürich Altstetten» oberhalb nach derselben Rechnung über den Punkten von Zürich Hardbrücke, Zürich Flughafen und
    Dietikon Stoffelbach; nicht am Screenshot geprüft. Die Breite der Namen bleibt geschätzt; die 0.8 px Luft bei Zoom 10
    hängen an dieser Schätzung.
  - **Dateigrösse:** `docs/karte.html` jetzt 778'853 Bytes (761 KB).

## 2026-12-01 — KI-Einsatz: Issue #63

- **Aufgabe:** interaktive Netzkarte der Zürcher Verstärker und Absorber aus den Ranglisten-Dateien der Abschnitte
  und Halte, als `docs/karte.html`, mit Prüfung der Zählungen und Befund.
- **Mine:**
  - das Issue (schwagia).
  - die acht Entscheide zu Werkzeug und Darstellung (folium, Versatz der Richtungen, Farben, Wurzel-Skala 1–8 px,
    Top 10 und Verstärker-Halte hervorgehoben, Ebenen, Hintergrund, Namen aus dem Schnappschuss), Legende, Tooltip und
    Fenster (schwagia). Die als «vom Agenten ergänzt» markierten Alternativen stammen von Claude Code.
  - dass `docs/karte.html` die Karte selbst ist und nicht der HTML-Export des Notebooks, und dass der Befehl im
    README das Notebook als Skript laufen lässt (schwagia, nach dem Plan).
  - die Zusätze im Tooltip «Top 10 Verstärker Nr. k» (Vorschlag Claude Code) und «Verstärker-Halt Nr. k»
    (schwagia).
  - die Erwartung an die Zählungen (142/124/128/130 und 4/15/133) und dass sie im Notebook als `assert` geprüft wird
    (schwagia).
  - der Ersatz für CartoDB Positron: Esri Light Gray (schwagia, aus vier Optionen, die Claude Code vorgelegt hat).
  - die Stichprobe von Hand: Top 3 und Zürich Hardbrücke, Tooltip gegen #53 und #61, und die Richtung an Zürich HB ↔
    Zürich Oerlikon (schwagia, nach dem Lauf; alles stimmt).
  - die vier Änderungen an der Darstellung nach der Stichprobe: Top 10 der Absorber mit A1–A10 und V1–V10 und dem
    Hinweis aus #55, Halte nur mit Namen, Ebene ohne Wert beim Öffnen ausgeblendet, Namen ohne Überdeckung der
    Nummern (schwagia). Wahl des Agenten innerhalb der Vorgabe: Namen ab Zoomstufe 12.
  - die grauen Namen zur Orientierung für Zürich HB, Oerlikon, Stadelhofen, Altstetten, Winterthur und Uster und
    der Text in der Legende (schwagia). Wahl des Agenten: Grösse, Farbe, immer sichtbar. Danach die Vorgabe, die
    Zürcher Namen mit weissem Schein und über dem Knoten lesbar zu machen statt auszublenden (schwagia); Abstand und
    Schein gewählt vom Agenten.
  - die Box «Top 10», dass alle 20 Nummern beim Öffnen sichtbar sein müssen (am Screenshot geprüft), und «Zürich HB»
    und «Zürich Altstetten» links oder oberhalb des Knotens (schwagia).
  - das Review zum PR (Hn1016, schwagia): Hinweis aus #55 je Abschnitt mit den Werten aus dem Befund #55, Zeilen
    «neutral» und «ohne Wert» in der Legende, dritter Block «Verstärker-Halte» in der Box, «Zürich Altstetten»
    oberhalb, Punkte der Verstärker-Halte als Hindernisse für die grauen Namen (Hn1016). Die Präzisierung der
    Formulierung zu «neutral» ist von schwagia.
  - der Ablauf: Plan, Go, Entscheid und Hypothese committen und anhalten, Push durch schwagia, erst dann rechnen
    (schwagia).
- **Delegated:** Claude Code hat die Log-Einträge (Entscheidung, Hypothese, Befund, dieser Eintrag),
  `notebooks/19_karte.py` und die README-Zeile geschrieben und die Halte-Rangliste gebaut. Entscheide des Agenten:
  - Lage der Nummern V/A (Punkt 7 im Nachtrag zur Entscheidung): Rechnung je Zoomstufe 10 bis 12 mit zwei
    Durchgängen, Hinweislinien statt nur Verschieben entlang der Linie, Abzug für Stellen auf anderen Top-10-Linien,
    Umschalten der Lage per CSS-Klasse nach der Zoomstufe; «Zürich Stadelhofen» unter dem Knoten. Die Hinweislinien
    weichen von der Vorgabe «entlang der Linie verschieben» ab, weil fünf Linien bei Zoom 10 kürzer sind als eine
    Nummer.
  - Nach dem Review Hn1016: Die grauen Namen werden für Zoom 10 bis 12 mit `assert` gegen die gezeichneten Kreise
    der Verstärker-Halte geprüft. «Zürich HB» steht rechts vom Knoten, weil links und oben die Prüfung scheitern (von
    schwagia bestätigt). Die fünf Abschnitte des Hinweises aus #55 werden mit `assert` gesucht. Die Werte sind
    als Tabelle im Notebook abgeschrieben, nicht aus Notebook 14 eingelesen.
  - Gezählt wird in der geschriebenen HTML-Datei über die CSS-Klasse (`class_name`) jeder Linie und jedes Punkts,
    nicht an der Tabelle oder an Python-Objekten. Zusätzlich prüft ein zweites `assert`, dass die Ranglisten-Dateien
    selbst die erwarteten Zahlen haben.
  - Fehlen einem Halt Koordinaten, wird die Linie oder der Punkt ausgelassen statt geraten; die Zählung schlägt dann
    fehl.
  - Strichstärke und Punktgrösse je eigene Skala (Abschnitte, Halte), weil der Zuwachs an Halten und Abschnitten
    nicht dieselbe Grösse misst; Abschnitte ohne Wert 1 px. Die Verstärker-Halte haben einen festen Radius von 12 px
    statt der Skala, damit sie «gross» sind.
  - Die Top 10 werden über die Schlüssel (`a_id`, `b_id` bzw. `BPUIC`) verbunden, nicht über den Rang.
  - Versatz 3 px; Farben `#c62828` (rot), `#1f5fa8` (blau), `#c8c8c8` (hellgrau), `#8a8a8a` gestrichelt; Nummern der
    Top 10 als dunkle Kreise in der Mitte der Linie; die Karte öffnet auf den Ausschnitt aller Halte (`fit_bounds`).
  - In der Legende zusätzlich der Zeitraum (aus `period.py`), die Werte für 8 px und «Je Richtung eine Linie, rechts
    der Fahrtrichtung».
  - Pfad `paths.ROOT / "docs" / "karte.html"`; `paths.py` hat kein `DOCS`, und das Issue schliesst Code in `src`
    aus.
- **Prüfung:**
  - Vorzeichen des Versatzes im JavaScript-Quelltext von `leaflet-polylineoffset` 1.1.1 nachgelesen (siehe
    Grenzen im Befund).
  - `uv run python notebooks/19_karte.py` erzeugt `docs/karte.html` (Datei vorher gelöscht, danach vorhanden, Exit-Code
    0). Negativprobe: mit falscher Erwartung Exit-Code 1.
  - Screenshot der Karte mit Chrome headless: Dabei fielen die Platzhalter-Kacheln von CartoDB auf. Nach dem Wechsel
    zu Esri zeigt der Screenshot Hintergrund, Linien, Punkte, Legende und Ebenen-Steuerung.
  - Abruf je einer Kachel von CartoDB, Esri und swisstopo ohne Schlüssel; alle HTTP 200, nur CartoDB mit Platzhalter.
  - `marimo check`, `uv run pytest`, `ruff check` und `ruff format --check` grün.
  - Die Tooltips von Hand gegen die Befunde hat schwagia geprüft, nicht der Agent.
  - Nach den Änderungen an der Darstellung: Zählungen wieder gleich; Screenshots beim Öffnen und bei Zoom 12 (Kopie
    der Datei im Scratchpad, die auf Zoom 12 springt). Dabei fiel auf, dass die Namen beim Öffnen sichtbar blieben
    (CSS von Leaflet überschrieb die Regel); korrigiert.
- **Übernommen und verworfen:**
  - Verworfen: CartoDB Positron, weil die Kacheln ohne Schlüssel Platzhalter sind (siehe Befund).
  - Verworfen (vom Agenten, vor der ersten Fassung): den HTML-Export des Notebooks als Karte zu nehmen; nach der
    Präzisierung von schwagia ist die Karte die Datei von `map.save()`.
  - Abweichung vom Issue übernommen: `uv add folium` ändert nichts, weil folium seit `fad54cc` in `pyproject.toml` und
    `uv.lock` steht; Leaflet und die Skripte kommen vom CDN.
- **Reihenfolge:** Entscheid und Hypothese `9d994ca` gepusht 2026-12-01 09:39:57 (Reflog von
  `origin/feat/issue-63-karte`); Halte-Rangliste geschrieben 09:40:35; danach Notebook und Karte. Die Erwartung ist
  nicht geändert.
- **Grösse:** Das Issue schätzt 150–250 Zeilen Notebook. Es waren 361, davon rund 90 für Legende, Tooltip und die
  Beschriftungen der Top 10 und der Halte; nach den Änderungen an der Darstellung 440, mit der
  Lage der Nummern je Zoomstufe und der Box «Top 10» 664; nach dem Review Hn1016 707.

## 2026-12-01 — Entscheidung: README und Zeilenenden (Issue #66)

Anlass: Issue #66 (schwagia), Nachtrag zu #61 (Log 2026-11-29): Unter Windows mit `core.autocrlf` ergibt
`build.rules_hash` eine andere Prüfsumme im Dateinamen (157bd6b0 statt b8f2387e), bei gleichen Zahlen. Dazu ist das
README veraltet (vier statt fünf Build-Schritte, falscher Ordnername, alte Zahlen). Entscheide von schwagia am
2026-12-01, nach dem Plan von Claude Code; die als «vom Agenten ergänzt» markierten Alternativen stammen von Claude
Code.

1. **Beides: `.gitattributes` und normalisierte Prüfsumme (schwagia):** `.gitattributes` mit `* text=auto eol=lf`,
   und `rules_hash` ersetzt vor dem Hashen `\r\n` durch `\n`.
   - *Begründung:* `.gitattributes` wirkt erst nach einem neuen Checkout. Die Normalisierung macht den Namen auch in
     bestehenden Windows-Clones gleich, ohne dass jemand neu klont.
   - *Alternative:* nur `.gitattributes`. Verworfen: Bestehende Clones mit CRLF behalten den abweichenden Namen.
   - *Alternative:* nur die Normalisierung. Verworfen: Andere Werkzeuge (Diffs, ruff, Notebooks) sähen weiter
     verschiedene Zeilenenden je System.
   - *Alternative (vom Agenten ergänzt):* die Prüfsumme über den Python-Quelltext nach `ast` statt über die Bytes.
     Verworfen: mehr Code, und Kommentare oder Formatierung zählten nicht mehr als Regeländerung.
2. **Ausnahme für das Manifest (schwagia):** zusätzlich `data/raw/manifest.csv -text` in `.gitattributes`.
   - *Begründung:* `data/raw` wird nur gelesen. Das Manifest hat heute gemischte Zeilenenden (16 Zeilen CRLF von
     `csv.writer` in `download.append_manifest`, 3 Zeilen LF). Mit `-text` bleibt es Byte für Byte so, wie `download`
     es schreibt. Es geht in keine Prüfsumme ein.
   - *Alternative (vom Agenten ergänzt):* das Manifest von `--renormalize` auf LF umschreiben lassen. Verworfen:
     ändert eine Datei in `data/raw`, und jeder weitere Download hängt wieder CRLF-Zeilen an.
3. **Bestehende Dateinamen bleiben gleich (schwagia):** Die Regel-Dateien im Repository haben LF, die Normalisierung
   ändert ihre Prüfsumme also nicht: `sections_…_a62f7773`, `ranking_…_b176f2ef`, `stop_ranking_…_b8f2387e`. Niemand
   muss neu bauen.
   - *Alternative (vom Agenten ergänzt):* die Prüfsumme über eine neue Fassung (z. B. mit Versionspräfix) bilden.
     Verworfen: Alle müssten neu bauen, ohne dass sich eine Zahl ändert.
   - *Nachtrag (Review Hn1016, 2026-12-01):* gilt für Mac und Linux. Wer unter Windows mit `core.autocrlf` vor #66
     gebaut hat, baut einmal neu (z. B. hasan8953, `stop_ranking_…_157bd6b0`, Nachtrag #61). Von schwagia
     übersehen.
4. **Test der Prüfsumme dauerhaft, nicht mit festen Hashes (schwagia):** Der Test in `tests/test_build.py` prüft mit
   temporären Dateien, dass für eine Datei mit LF `rules_hash == sha256(rohe Bytes)[:8]` gilt und dieselbe Datei mit
   CRLF denselben Wert ergibt. Die heutigen Namen werden einmal nach der Änderung geprüft, das Ergebnis steht im
   Befund.
   - *Begründung:* Ein Test mit festen Hashes schlägt bei jeder künftigen Regeländerung fehl und muss mitgezogen
     werden. Die Gleichung mit den rohen Bytes gilt dauerhaft und zeigt dasselbe: Für LF-Dateien ändert sich nichts.
   - *Alternative (vom Agenten vorgeschlagen):* feste Hashes mit Kommentar «bei Regeländerung mitziehen». Verworfen
     aus diesem Grund.
5. **Einmal `git add --renormalize .` (schwagia):** nach dem Anlegen von `.gitattributes`. Erwartet wird mit Entscheid
   2, dass sich keine Datei ändert (Hn1016 hat unter Windows committet; `git ls-files --eol` zeigt vor der Änderung
   ausser dem Manifest nur `i/lf`). Das Ergebnis steht im Befund.
6. **Lizenzen im README nicht raten (schwagia):** je Datensatz mit Quelle (URL und Abrufdatum). Was der Agent nicht
   prüfen kann, steht als «offen» im README und wird schwagia gemeldet.
   - *Alternative:* den Platzhalter stehen lassen. Verworfen: Das Issue verlangt, ihn zu ersetzen.
7. **Frischer Clone und Build (schwagia):** Frischer Clone auf dem Mac in einen leeren Ordner, dann
   `uv sync --locked` und `uv run pytest` ohne Daten (Datentests übersprungen); kein voller Build dort, weil die
   Rohdaten gross sind: `data/raw` hatte am 2026-11-12 16 GB (`du -sh`, schwagia), die 12 Monats-ZIPs laut
   Build-Ausgabe je zwischen 1.17 und 1.44 GB. Der Build mit allen fünf Schritten läuft im bestehenden Ordner, Erwartung
   «übersprungen».
   - *Alternative:* voller Build im frischen Clone. Verworfen: nochmals 16 GB Download und etwa 20 Minuten Bau (Build am
     2026-11-12: Download gut 4 min, Laden etwa 14 min), ohne neue Erkenntnis, weil die Pipeline mit #61 bereits
     gelaufen ist.
8. **README mit `uv sync --locked` (schwagia):** statt `uv sync`, wie in Entscheid 7 und in CI. Bricht ab, wenn
   `uv.lock` nicht zu `pyproject.toml` passt, statt die Sperrdatei still zu ändern.

## 2026-12-01 — Hypothese: README und Zeilenenden (Issue #66, vor der Analyse notiert)

- **Erwartung (schwagia):**
  - **(a) Zeilenenden:** `rules_hash` ergibt für eine Datei mit CRLF und dieselbe Datei mit LF denselben Wert, und für
    die LF-Datei gilt `rules_hash == sha256(rohe Bytes)[:8]`. Geprüft in `tests/test_build.py` mit zwei temporären
    Dateien; der Test wird vor der Änderung an `rules_hash` geschrieben und ist dann rot (der Teil mit den rohen
    Bytes ist schon vorher grün).
  - **(b) Dateinamen:** Nach der Änderung heissen die Dateien unverändert `sections_2025-08_2026-07_a62f7773`,
    `ranking_2025-08_2026-07_b176f2ef` und `stop_ranking_2025-08_2026-07_b8f2387e`. Einmal geprüft, Ergebnis im
    Befund.
  - **(c) Build:** `uv run build` im bestehenden Ordner meldet für alle fünf Schritte «übersprungen».
- **Was schon bekannt ist:** die heutigen Hashes (vor der Änderung mit `build.rules_hash` berechnet) und dass die
  Regel-Dateien im Index LF haben (`git ls-files --eol`). (b) und (c) folgen also aus (a), wenn die Normalisierung
  nichts anderes als `\r\n` berührt.
- **Was die Prüfung kann:** (a) scheitert, wenn die Normalisierung fehlt oder auch einzelne `\r` oder `\n` verändert.
  (b) und (c) scheitern, wenn eine Regel-Datei im Arbeitsverzeichnis doch `\r\n` enthält, wenn `rules_hash` andere
  Bytes hasht als bisher oder wenn `.gitattributes` beim Checkout eine Datei umschreibt.
- *Folge bei Widerlegung:* (a) `rules_hash` wird korrigiert, nicht der Test. (b) oder (c) Der Befund nennt die Datei
  und den Grund; vor dem Merge wird entschieden, ob neu gebaut wird oder ob die Normalisierung falsch ist.

## 2026-12-01 — Befund: README und Zeilenenden (Issue #66)

Basis: Entscheidung und Hypothese oben (Commit `f0d3212`, gepusht vor dem Test).

- **(a) Zeilenenden: hält.** Der neue Test `test_rules_hash_ignores_line_endings` in `tests/test_build.py` (Commit
  `7c60327`) war vor der Änderung rot, wie erwartet nur an der Zeile CRLF gegen LF (`assert '37ea4843' ==
  'c13072c1'`); die Zeile mit den rohen Bytes war schon grün. Nach der Änderung an `rules_hash` (Commit `b3bc286`,
  `read_bytes().replace(b"\r\n", b"\n")`) grün.
- **(b) Dateinamen: hält.** Nach der Änderung, einmal geprüft mit `build.sections_parquet()`, `ranking_parquet()` und
  `stop_ranking_parquet()`: `sections_2025-08_2026-07_a62f7773`, `ranking_2025-08_2026-07_b176f2ef`,
  `stop_ranking_2025-08_2026-07_b8f2387e`, gleich wie die Dateien in `data/processed/`. Dieselben drei Namen im
  frischen Clone.
- **(c) Build: hält.** `uv run build` im bestehenden Ordner nach allen Änderungen: fünfmal `übersprungen`
  (`download`, `load`, `sections`, `ranking`, `stop_ranking`), 0.5 s.
- **`git add --renormalize .`** (nach `.gitattributes`, Commit `36acfb8`): ändert keine Datei; gestaged war danach
  nur `.gitattributes`. `git ls-files --eol` zeigt danach alle Textdateien mit `i/lf` ausser `data/raw/manifest.csv`
  (`i/mixed`, `attr/-text`, wie entschieden) und drei leeren `.gitkeep`. Die Commits von Hn1016 unter Windows haben
  also LF im Repository; CRLF entstand nur im Arbeitsverzeichnis durch `core.autocrlf`.
- **Frischer Clone** (Mac, leerer Ordner im Scratchpad, 2026-12-01):
  - `git clone https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse.git` und `cd DSP_SBB_Verspaetungsanalyse` wie
    im README. Weil nur Commit `f0d3212` gepusht war, holte der Agent den Branch mit `git fetch` aus dem lokalen
    Repository und prüfte `c10acc8` aus (README-Commit).
  - `uv sync --locked`: ohne Fehler. Der Cache von uv auf dem Rechner war gefüllt, darum dauerte es 0.4 s. Ein
    Rechner ohne Cache lädt die Pakete; das ist nicht geprüft.
  - `uv run pytest`: `92 passed, 30 skipped`, alle 30 übersprungenen aus `tests/test_data.py` («derived data not
    built»). Im bestehenden Ordner mit Daten: `120 passed, 2 xfailed`.
  - `git ls-files --eol` im Clone wie oben, `git status` leer.
  - Was hakte: nichts am README. Einzige Meldung war `VIRTUAL_ENV=… does not match the project environment path`,
    weil die Shell des Agenten die Umgebung des bestehenden Ordners aktiviert hatte; uv ignoriert sie und nimmt die
    `.venv` im Clone. In einer neuen Shell erscheint die Meldung nicht.
- **README** (Commit `c10acc8`): fünf Build-Schritte mit `stop_ranking` und seinen Prüfsummen-Dateien, Clone-Ordner
  `DSP_SBB_Verspaetungsanalyse`, `uv sync --locked`, Beispiel-Dateiname des Zeitraums statt `2026-09`. «September
  2026: 61 MB» ersetzt durch den Zeitraum (365 Dateien, 0.85 GB, gemessen 2026-12-01), dazu die Grösse der Archive
  (1.17 bis 1.44 GB je Monat, 16 GB `data/raw`, Messung schwagia 2026-11-12) statt «ca. 1.4 GB als ZIP und ca. 19 GB
  entpackt». Tabelle «Befehle je Ergebnis» mit den Notebooks 07, 10, 15, 13, 17, 12, 18, 14 und 19
  (`docs/karte.html`); Abschnitt Windows.
- **Lizenzen** (abgerufen 2026-12-01):
  - IstDaten und Haltestellen: Die Datensatz-Seiten
    [ist-daten-v2](https://data.opentransportdata.swiss/dataset/ist-daten-v2) und
    [service-point-v2](https://data.opentransportdata.swiss/dataset/service-point-v2) nennen keine Lizenz, sondern
    die «Nutzungsbedingungen opentransportdata.swiss»
    ([terms-of-use](https://opentransportdata.swiss/de/terms-of-use/)). Die Seite zeigt keine Version und kein Datum.
    Im README mit §1, §5.1, §5.2 und §5.3.
  - data.sbb.ch (`linie-mit-betriebspunkten`, `zugzahlen`, nur Notebooks 11 und 15): Die Metadaten beider Datensätze
    (API `…/catalog/datasets/<id>`) verweisen im Feld `license` auf `https://data.sbb.ch/page/licence`. Der Text dieser
    Seite lädt nur mit JavaScript und war weder per Abruf noch über die API lesbar. Im README als **offen**
    markiert; an schwagia gemeldet.
  - Nachtrag (schwagia, selbst im Browser gelesen; mit Claude in Chrome gegengeprüft, 2026-12-01): Die Seite
    `https://data.sbb.ch/page/licence/` heisst «Nutzungsbedingungen für die Überlassung von als Open Data
    definierten Daten der SBB AG», keine Standardlizenz. Ziff. 1 erlaubt aufbereiten, analysieren und publizieren;
    Ziff. 4.1: «In Publikationen und Analysen ist die URL data.sbb.ch als Bezugsort der Rohdaten anzugeben.»;
    Ziff. 4.3: Publikation unter dem Namen der Datennutzerin/des Datennutzers. Im README eingetragen, «offen»
    entfernt.
  - Nachtrag (schwagia, selbst im Browser gelesen; mit Claude in Chrome gegengeprüft): §5.3 der Nutzungsbedingungen
    Open Data lautet «Die Publikation der aufbereiteten Daten und der Analysen hat unter dem Namen der
    Datennutzerin/des Datennutzers zu erfolgen.» Das README gab den Sinn richtig, aber nicht wörtlich wieder; jetzt
    als Zitat.
- **Nach dem Review Hn1016 (PR #67, 2026-12-01):**
  - Windows: Ein Clone, der vor #66 mit `core.autocrlf` gebaut hat, hat Dateien mit der alten Prüfsumme und baut
    einmal neu (Nachtrag zu Entscheid 3). README im Abschnitt Windows nachgeführt. Geprüft in `build.py`: Jeder der
    drei Schritte `sections`, `ranking`, `stop_ranking` baut, wenn die Datei mit der aktuellen Prüfsumme fehlt, und
    löscht danach alle anderen Dateien mit demselben Präfix (`<Schritt>_<Start>_<Ende>*.parquet`). Weil unter
    Windows alle Regel-Dateien CRLF hatten, sind alle drei Prüfsummen betroffen.
  - data.sbb.ch: README ergänzt, dass `fetch_sbb_dataset` den neuesten lokalen Schnappschuss nimmt und sonst den
    aktuellen Stand lädt, und dass die Notebooks 11 und 15 nur mit dem Stand vom 2026-11-14 die Zahlen des Befunds
    #42 ergeben. Datum und Prüfsummen geprüft: `497f0e22…` und `5da2d8bf…` stehen gleich in
    `data/raw/manifest.csv` (Abruf 2026-11-14) und in Notebook 11 (`FINDING_SHA256`); Notebook 15 prüft nur
    `linie-mit-betriebspunkten`, weil es nur diesen Datensatz liest. Im Log steht bei #42 nur «Prüfsummen in
    `data/raw/manifest.csv`», nicht die Werte. Beide Notebooks zeigen bei anderer Prüfsumme den Hinweis «Anderer
    Stand als im Befund #42». Tabelle «Befehle je Ergebnis» um die Notebooks 11 (#42) und 16 (#54) ergänzt.
  - Auszug im Release für data.sbb.ch als eigenes Issue (Entscheid schwagia nach Review Hn1016).
- **Grenzen:** Ein Windows-Clone ist nicht geprüft; (a) zeigt es nur an temporären Dateien. Auch der einmalige
  Neubau unter Windows nach #66 ist nicht geprüft. Der frische Clone lief ohne Daten und ohne Build (Entscheid 7).

## 2026-12-01 — KI-Einsatz: Issue #66

- **Aufgabe:** README nachführen und die Prüfsumme im Dateinamen unabhängig von Zeilenenden machen, mit
  `.gitattributes`, Test, frischem Clone und Befund.
- **Mine:**
  - das Issue (schwagia).
  - die Entscheide 1 bis 8 (schwagia): `.gitattributes` und Normalisierung beide; Ausnahme `-text` für das Manifest
    (Vorschlag Claude Code, übernommen); Dateinamen bleiben; Test dauerhaft über die rohen Bytes statt fester Hashes
    (schwagia, statt des Vorschlags von Claude Code); einmal `--renormalize`; Lizenzen nur mit Quelle; frischer Clone
    ohne Build, Build im bestehenden Ordner; `uv sync --locked` (Vorschlag Claude Code, übernommen).
  - die Erwartungen (a) bis (c) (schwagia).
  - die gemessenen Werte in Entscheid 7 statt der Schätzung des Agenten: 16 GB `data/raw`, Archive 1.17 bis 1.44 GB,
    Build gut 4 min Download und etwa 14 min Laden (schwagia, Build am 2026-11-12).
  - die Bestätigung der drei README-Entscheide des Agenten (schwagia, 2026-12-01, nach dem Lesen): Zeilen
    «Stichprobe ansehen» und «Notebook bearbeiten» gestrichen, Spalte «Nutzungsbedingungen» statt «Lizenz»,
    «ca. 19 GB entpackt» gestrichen.
  - die Prüfung der Nutzungsbedingungen von data.sbb.ch und von §5.3 bei opentransportdata.swiss im Browser
    (schwagia, selbst im Browser gelesen; mit Claude in Chrome gegengeprüft, 2026-12-01; Wortlaut im Befund), und
    der Satz im README zum Schnappschuss als fester Stand mit Verweis auf §5.2 und die offene Frage #28 (schwagia).
  - das Review zum PR #67 (Hn1016): Neubau unter Windows nach #66, Stand der Daten von data.sbb.ch, Notebooks 11
    und 16 in der Tabelle. Die Annahme der beiden Review-Punkte von Hn1016 und der Entscheid, den Release-Auszug in
    ein eigenes Issue zu verschieben (schwagia).
  - der Ablauf: Plan, Go, Entscheid und Hypothese committen und anhalten, Push durch schwagia, erst dann Test und Code
    (schwagia).
- **Delegated:** Claude Code hat den Plan, die Log-Einträge (Entscheidung, Hypothese, Befund, dieser Eintrag), den
  Test, die Änderung an `rules_hash`, `.gitattributes` und das README geschrieben und den frischen Clone durchgeführt.
  Claude (Chat) hat beide Seiten über Claude in Chrome als Gegenprüfung gelesen, gleicher Inhalt.
  Nach dem Review hat Claude Code das Löschen in `build.py` und Datum und Prüfsummen in Manifest und Notebooks geprüft
  und die README-Sätze geschrieben; dabei präzisiert: `fetch_sbb_dataset` lädt den aktuellen Stand nur, wenn lokal
  kein Schnappschuss liegt, und Notebook 15 prüft nur `linie-mit-betriebspunkten`.
  Entscheide des Agenten:
  - Normalisiert wird nur `\r\n`, nicht einzelnes `\r`, damit eine Datei mit LF genau die bisherige Prüfsumme behält.
  - Testdatei mit Leerzeile, Kommentar und Einrückung, damit mehrere Zeilenenden ersetzt werden.
  - Im README die Zeilen «Stichprobe ansehen» (Notebook 01) und «Notebook bearbeiten» gestrichen, weil die Tabelle
    nach dem Issue die Ergebnis-Notebooks nennt; «Datenqualität» (02) bleibt. Spalte «Lizenz» umbenannt in
    «Nutzungsbedingungen», weil keine Quelle eine Standardlizenz nennt. Die Grösse «ca. 19 GB entpackt» gestrichen,
    weil nicht nachgemessen.
  - Lizenz von data.sbb.ch: nach dem Abruf der Seite (nur Navigation) zwei Pfade der API von Huwise/Opendatasoft
    versucht, beide «nicht gefunden»; danach als offen markiert statt weiter gesucht.
- **Prüfung:**
  - Test vor der Änderung rot, danach grün (Befund (a)); die Namen nach der Änderung im bestehenden Ordner und im Clone
    (Befund (b)); `uv run build` (Befund (c)).
  - Die Nutzungsbedingungen und die Datensatz-Seiten von opentransportdata.swiss hat ein Unteragent von Claude Code
    (Abruf von Webseiten) gelesen und mit Zitaten berichtet; die Zitate für §1, §5.1 und §5.2 stimmen mit dem Eintrag
    vom 2026-11-08 überein. Die Metadaten von data.sbb.ch hat der Agent selbst über die API abgerufen.
  - `uv run pytest` (`120 passed, 2 xfailed`), `ruff check` und `ruff format --check` grün.
  - Nicht geprüft vom Agenten: der Text der Lizenzseite von data.sbb.ch, ein Clone unter Windows, das README von
    Hand gelesen durch das Team.
- **Übernommen und verworfen:**
  - Verworfen (schwagia): Test (b) mit festen Hashes, weil er bei jeder Regeländerung mitgezogen werden müsste.
  - Verworfen (schwagia): die Schätzung «rund 17 GB» und «Stunden Download und Rechenzeit» in Entscheid 7; ersetzt
    durch Messwerte.
- **Reihenfolge:** Entscheid und Hypothese `f0d3212` gepusht 2026-12-01 16:55:14 (Reflog von
  `origin/chore/issue-66-readme-zeilenenden`); roter Test `7c60327` 16:55:38, Änderung an `rules_hash` `b3bc286`
  16:56:08. Die Erwartung ist nicht geändert.
- **Grösse:** Das Issue schätzt 40–100 Zeilen README und wenige Zeilen Code und Test. Es waren im README 68 Zeilen
  neu und 27 gestrichen (mit den Nutzungsbedingungen von data.sbb.ch), im Code 6 neu und 2 gestrichen, im Test
  12 Zeilen, `.gitattributes` 4 Zeilen. Nach dem Review Hn1016 im README 80 Zeilen neu und 28 gestrichen.

## 2026-12-01 — Hypothese: Zentrale Zahlen mit einem zweiten Rechenweg (Issue #64, vor der Analyse notiert)

Basis wie in den Originalen: Zürcher Abschnitte mit Wert, 1.8.2025 bis 31.7.2026. Jede Zahl wird mit einem anderen
Werkzeug oder einer anderen Formel gerechnet als im Original, ohne dessen Funktion aufzurufen.

- **Erwartung (hasan8953):**
  - **(1) Spearman zwischen den Fahrplänen**, Original 0.979 über 390 Abschnitte mit `scipy.stats.spearmanr`
    (`notebooks/13_stabilitaet.py`). Zweiter Weg: Ränge mit polars (`rank("average")`), dann Pearson der Ränge mit
    numpy. Erwartung: 0.979 und 390 Abschnitte, gleich auf 3 Nachkommastellen.
  - **(2) Luftlinie der Top 3 Verstärker-Abschnitte**, Original Grosskreis auf einer Kugel mit 6371 km
    (`notebooks/15_kennzahlen.py`): 3.72, 3.56 und 4.53 km. Zweiter Weg: `pyproj.Geod` auf dem Ellipsoid WGS84.
    Erwartung: Abweichung je Abschnitt höchstens 10 m. Die Formeln rechnen mit verschiedenen Erdformen; bei 47° N
    liegt der Unterschied je nach Richtung bei etwa 0.1 bis 0.3 %, also 3 bis 13 m. Eher nord-südlich verlaufende
    Abschnitte (wie die Top 3) liegen am unteren Rand.
  - **(3) Steigung innerhalb der Abschnitte**, Original −0.017 Minuten pro Minute über 7'738'519 Fahrten mit DuckDB
    `regr_slope` nach Zentrieren je Abschnitt. Zweiter Weg: Zentrieren mit polars, Steigung mit `statsmodels` OLS.
    Erwartung: −0.017 und 7'738'519 Fahrten, gleich auf 3 Nachkommastellen.
- **Nicht nachgerechnet:** der Anteil der Top 10 am positiven Zuwachs (21.58 %). Er wurde im Original mit polars
  gerechnet und im Befund #53 schon in SQL aus der Abschnittsdatei gegengerechnet (Abweichung 0.000 Prozentpunkte).
  Ein Weg mit polars wäre der Originalweg (Kommentar hasan8953 in #64).
- **Was die Prüfung kann:** (1) und (3) scheitern bei einem Fehler in Basis, Filter oder Formel des Originals oder
  des zweiten Wegs, z. B. andere Behandlung gleicher Ränge oder ein anderer Satz Abschnitte. (2) scheitert, wenn die
  Koordinaten oder die Formel im Original falsch sind, oder wenn der Unterschied der Erdformen grösser ist als
  geschätzt.
- *Folge bei Widerlegung:* Nichts reparieren. Der Befund nennt die abweichende Zahl mit beiden Werten und einer
  möglichen Erklärung; das Team entscheidet.

## 2026-12-01 — Befund: Zentrale Zahlen mit einem zweiten Rechenweg (Issue #64)

Notebook `notebooks/20_zweite_rechnung.py`. Erwartung im Eintrag davor (Commit `d9ff683`, vor dem Rechnen gepusht).
Alle drei Zahlen stimmen mit dem zweiten Rechenweg überein.

- **(1) Spearman zwischen den Fahrplänen: gehalten.** Ohne scipy (Ränge mit polars, Pearson der Ränge mit numpy):
  390 Abschnitte und 0.979 (ungerundet 0.97880), wie im Original. In beiden Fahrplänen hat jeder der 390 Abschnitte
  einen anderen Zuwachs, es gibt also keine gleichen Ränge. Die Prüfung konnte deshalb einen Fehler bei gleichen
  Rängen nicht finden, wohl aber einen anderen Satz Abschnitte oder eine andere Spalte.
- **(2) Luftlinie der Top 3: gehalten.** pyproj (Ellipsoid WGS84) minus Kugel mit 6371 km: Zürich HB → Zürich
  Oerlikon −0.5 m, Zürich Oerlikon → Zürich Hardbrücke +3.1 m, Zürich Flughafen → Zürich Oerlikon +0.6 m (erwartet
  höchstens 10 m). Die Kugel-Formel in Python nachgebaut ergibt gerundet 3.72 / 3.56 / 4.53 km wie das Original
  in SQL. Die Schätzung von 3 bis 13 m war zu hoch; die Richtung stimmt: am kleinsten bei den eher nord-südlichen
  Abschnitten, am grössten bei Oerlikon → Hardbrücke (nach Südwesten). Die Namen im Schnappschuss sind eindeutig
  (33'031 Zeilen, 33'031 Namen), die Zuordnung über den Namen trifft also dieselben Halte wie das Original über die
  Nummer.
- **(3) Steigung innerhalb der Abschnitte: gehalten.** Mit polars zentriert und mit statsmodels OLS gerechnet:
  7'738'519 Fahrten auf 394 Abschnitten, −0.017 Minuten pro Minute (ungerundet −0.01663), wie im Original. x und y
  haben keine leeren Werte; DuckDB (überspringt sie) und statsmodels (gibt sonst `nan`) rechnen also auf denselben
  Fahrten. Die Klasse der Soll-Fahrzeit ist hier mit `clip(upper_bound=5)` gebildet statt mit `case when`, mit
  denselben sechs Klassen.
- **(4) Anteil der Top 10, 21.58 %: nicht nachgerechnet** (Entscheid hasan8953 in #64). Die Gegenrechnung in SQL aus
  der Abschnittsdatei steht im Befund #53 (Abweichung 0.000 Prozentpunkte).
- **Folge für den Bericht:** Die drei Zahlen können so stehen bleiben. Für (1) und (3) gilt die Übereinstimmung auf
  3 Nachkommastellen, für (2) auf 10 m.

## 2026-12-01 — KI-Einsatz: Issue #64

- **Aufgabe:** drei zentrale Zahlen (Spearman zwischen den Fahrplänen, Luftlinie der Top 3, Steigung innerhalb der
  Abschnitte) mit einem zweiten Rechenweg nachrechnen, Notebook 20 und Befund.
- **Mine:**
  - das Issue (Hn1016).
  - der Kommentar in #64, dass zwei Vorschläge des Issues der Originalweg wären (Spearman schon mit scipy, Anteil
    schon mit polars), und der Entscheid, (4) wegzulassen und auf die Gegenrechnung aus #53 zu verweisen
    (hasan8953; die Feststellung kam von Claude Code beim Lesen der Notebooks 13 und 15).
  - die Wahl von pyproj für die Luftlinie statt Vincenty von Hand (hasan8953, aus zwei Möglichkeiten von Claude
    Code).
  - die Hypothese übernommen und den Push freigegeben (hasan8953; Text und die Methode für Spearman von Claude
    Code, die Erwartungen je Zahl aus dem Issue).
  - der Code für alle drei Rechnungen, selbst geschrieben und interaktiv in Python ausgeführt (hasan8953):
    Koordinaten aus dem Schnappschuss mit einem Wörterbuch über den Namen, die Kugel-Formel in Python, pyproj;
    Spearman mit polars-Rängen und `numpy.corrcoef`; Filter auf Zürich, Referenzwert je Klasse mit
    `clip(upper_bound=5)`, Zentrieren mit `over` und OLS mit statsmodels.
  - die Prüfungen nebenher: Namen im Schnappschuss eindeutig (Hinweis von Claude Code), keine gleichen Ränge in
    beiden Fahrplänen (eigene Idee), keine leeren Werte in x und y (Hinweis von Claude Code).
  - für die Luftlinie Variante A (pyproj gegen die eigene Kugel, dazu die Kugel gerundet gegen das Original) aus
    drei Möglichkeiten von Claude Code.
  - Ablesen und Beurteilen der Ergebnisse je Zahl, einschliesslich der Feststellung, dass die Schätzung von 3 bis
    13 m zu hoch war und die Richtung trotzdem stimmt (hasan8953).
- **Delegated:** Claude Code hat die Originalwege in den Notebooks 13 und 15 nachgelesen und je Zahl beschrieben,
  was das Original rechnet (Basis, Filter, Spalten, Zielzahlen), mit Bausteinen für den Code, aber ohne fertige
  Lösung. Claude Code hat den Code von hasan8953 in `notebooks/20_zweite_rechnung.py` übertragen (Zellen,
  Erklärtexte, `_` vor zellinternen Namen, `KEY` und Rangliste nur einmal), je Teil eine Ergebnistabelle mit der
  Spalte «gehalten» und das `assert` auf eindeutige Namen ergänzt, `marimo check` und `ruff` laufen lassen, die
  Commits gemacht und den Befund formuliert (von hasan8953 gelesen und freigegeben). `uv add pyproj` hat Claude
  Code ausgeführt.

## 2026-12-01 — Nachtrag zur Hypothese: zweiter Rechenweg (Issue #64, Review PR #68, vor der Analyse notiert)

Anlass: Review Hn1016 in PR #68. (1) las dieselbe Ranglisten-Datei mit demselben Filter wie das Original; ohne gleiche
Ränge ist Pearson der Ränge dieselbe Rechnung wie Spearman, die Prüfung konnte also nur einen Abschreibfehler finden.
Und «gehalten» verglich gerundete Werte. Die Hypothese vom Vormittag bleibt, wie sie gepusht ist.

- **Erwartung (hasan8953):**
  - **(1b) Spearman aus der Abschnittsdatei.** Zuwachs je Zürcher Abschnitt und Fahrplan selbst gerechnet, ohne die
    Ranglisten-Datei: Summe über die Fahrten von Streckenverspätung minus Referenzwert der Klasse (Soll-Fahrzeit 0
    bis 4, 5 und mehr; Mittel über alle Zürcher Fahrten). Fahrplan 2025 bis 13.12.2025, Fahrplan 2026 ab 14.12.2025.
    Wert nur mit mindestens 100 Fahrten und 30 Betriebstagen im ganzen Zeitraum und 20 Betriebstagen im Fahrplan.
    Erwartung: 390 Abschnitte; der Zuwachs je Abschnitt und Fahrplan weicht höchstens 1e-6 Minuten von der
    Ranglisten-Datei ab; Spearman höchstens 1e-6 vom ungerundeten Original.
  - **Zusatzspalte (1) bis (3):** Vergleich mit dem ungerundeten Original aus Notebook 13 und 15, Toleranz 1e-6
    (Spearman, Steigung in Minuten pro Minute; Kugel in km, also 1 mm).
- **Was die Prüfung kann:** (1b) scheitert, wenn der Build der Fahrplan-Fenster, die Mindestwerte, die Klassen oder der
  Referenzwert im Original anders sind als in den Regeln beschrieben, oder wenn mein Nachbau davon abweicht. Die
  Abweichung je Abschnitt zeigt dann, wo.
- *Folge bei Widerlegung:* Nichts reparieren; Befund mit beiden Werten und möglicher Erklärung, das Team entscheidet.

## 2026-12-01 — Nachtrag zum Befund: zweiter Rechenweg (Issue #64, Review PR #68)

Erwartung im Nachtrag zur Hypothese (Commit `bc0e409`, vor dem Rechnen gepusht). Beide Teile gehalten.

- **(1b) Spearman aus der Abschnittsdatei: gehalten.** Zuwachs je Abschnitt und Fahrplan selbst aus der
  Abschnittsdatei gerechnet, ohne die Ranglisten-Datei: dieselben 390 Abschnitte (full join, keiner nur auf einer
  Seite), grösste Abweichung beim Zuwachs je Abschnitt 3e-11 bis 1e-10 Minuten (schwankt zwischen Läufen, polars
  summiert parallel; Zuwächse bis rund ±55'000 Minuten), Spearman 0.97880, gleich wie das Original. Damit sind
  neben der Formel auch Fahrplangrenze, Mindestwerte, Klassen und Referenzwert der Rangliste nachgerechnet.
- **Zusatzspalte «wie_original» (1) bis (3): gehalten.** Gegen die ungerundeten Originale aus Notebook 13 und 15
  (als Konstanten abgelesen am 01.12.): Spearman Abweichung 0, Luftlinie unter 0.001 mm, Steigung 6e-16. Die
  Steigung des Originals ändert sich zwischen zwei Läufen in der 16. Stelle (DuckDB summiert parallel); darum der
  Vergleich mit Toleranz statt mit `==`. «gehalten» bleibt die Prüfung der Hypothese vom Vormittag; «wie_original»
  steht als eigene Spalte daneben und geht nicht in «gehalten» ein.
- **Was die Prüfung nicht absichert:** Original und zweiter Weg rechnen aus derselben Abschnittsdatei
  (`sections.sections()` mit den Regeln aus `quality.delays()`). Ein Fehler dort stünde in beiden Wegen. Die
  Konstanten gelten für den Build vom 01.12.; nach einem neuen Build müssen sie neu abgelesen werden.
- **Folge für den Bericht:** Wie im Befund vom Vormittag; für (1) gilt jetzt «unabhängig aus der Abschnittsdatei
  nachgerechnet», nicht nur «Formel nachgerechnet».

## 2026-12-01 — KI-Einsatz: Nachtrag Issue #64 (Review PR #68)

- **Mine (hasan8953):** die Entscheide: (b) statt nur eines Satzes im Befund, Vergleich auch je Abschnitt, Originale
  als feste Konstanten, Toleranz 1e-6, «wie_original» als eigene Spalte ausserhalb von «gehalten». Den Nachtrag zur
  Hypothese übernommen und selbst gepusht. Die Originalwerte für die Luftlinie zusätzlich selbst über
  `runpy` und `app.run()` nachgeprüft. Der Code aller neuen Zeilen selbst geschrieben: Konstanten und
  «wie_original»/«abweichung» bei (1) bis (3), in (1b) Referenzwert anhängen, Fahrplan, Zählen, Mindestwerte,
  Verbinden, Vergleich mit der Rangliste und Spearman. Dabei selbst `r25` und `r26` zuerst verbunden, damit die
  Ranglisten-Seite wie im Original nur Abschnitte mit Wert in beiden Fahrplänen hat (Claude Codes Gerüst hatte
  zwei full joins). Begründet, warum der eigene Referenzwert statt `ranking.class_means()` und warum `how="full"`.
- **Delegated:** Claude Code hat den Text des Nachtrags zur Hypothese entworfen, ein Hilfsskript zum Ablesen der
  ungerundeten Originale geschrieben (Notebook 15 als Kopie mit einer zusätzlichen `print`-Zeile), Gerüste mit
  Lücken für den Code vorgegeben, den Code von hasan8953 ins Notebook übertragen, eine Erklärzelle zu (1b)
  ergänzt, `ruff`, `marimo check` und das Notebook laufen lassen, die Commits gemacht und diesen Befund aus den
  Stichworten von hasan8953 formuliert (von hasan8953 gelesen und freigegeben).

## 2026-12-03 — Hypothese: Rangliste ohne Abschnitte unter 80 % `REAL` und Ausfälle (Issue #69, vor der Analyse notiert)

Basis: Zürcher Abschnitte mit Wert (394), Fenster «ganzer Zeitraum», 1.8.2025 bis 31.7.2026. Der Anteil `REAL` und
die Ausfallquote werden aus den Tagesdateien in `data/processed/istdaten_rail/` gezählt, nicht aus der
Abschnittsdatei: `sections` bildet nur Abschnitte zwischen Halten, die nicht ausgefallen sind, und kennt darum den
Nenner nicht. Vorab geprüft, welche Erwartung scheitern kann und welche den Satz im Bericht ändert (Hinweis
schwagia im Issue).

- **Erwartung (Hn1016):**
  - **(a) `REAL`:** Keiner der Top 10 Verstärker- und keiner der Top 10 Absorber-Abschnitte liegt unter 80 %
    `REAL` (Durchfahrten mit `REAL` an A und an B, geteilt durch alle nicht ausgefallenen Durchfahrten).
  - **(b) Ausfälle bei den Absorbern:** Kein Top-10-Absorber hat eine Ausfallquote über 2.5 % (Anteil der geplanten
    Durchfahrten, bei denen A oder B ausfällt). Herleitung: Fällt ein Anteil c der Fahrten aus, die im Mittel D
    Minuten später gewesen wären, sieht das Mittel um etwa c × D besser aus. Mit der Annahme D = 10 min kann ein
    Abschnitt ab c = 2.5 % die ganze Schwelle von 0.25 min den Ausfällen verdanken.
  - **(c) Ausfälle über alle Abschnitte:** Spearman zwischen Ausfallquote und `mittel_referenz` über die 394
    Abschnitte liegt über −0.2. Einseitig, weil nur ein negativer Zusammenhang (viele Ausfälle, besseres Mittel) die
    Rangliste in Frage stellt; ein positiver heisst nur, dass gestörte Abschnitte auch verspätet sind.
- **Was schon bekannt ist:** Zürich hat über 99 % `REAL` (Befund #30), aber fehlende `REAL`-Zeiten häufen sich an
  wenigen Halten (52 Schweizer Halte nie gemessen, 108 teilweise; Log 2026-10-25). 2.15 % der Zeilen sind
  ausgefallen, 4.98 % der Fahrten betroffen (H3). Die Ausfallquoten je Abschnitt sind vor diesem Eintrag nicht
  angeschaut worden.
- **Was die Prüfung kann:** (a) scheitert, wenn ein Top-10-Abschnitt an einem der schlecht gemessenen Halte beginnt
  oder endet. (b) scheitert, wenn ein Absorber auf einer Linie mit vielen Ausfällen liegt; die Schwelle liegt nahe
  der Landesquote von 2.15 %. 5 der 10 Absorber beginnen in Zürich Hardbrücke oder Zürich Wiedikon, sie sind also
  eher 5 als 10 unabhängige Fälle. (c) scheitert bei einem echten negativen Zusammenhang; der Standardfehler bei 394
  Abschnitten liegt bei etwa 0.05.
- **Nur beschrieben, nicht geprüft:**
  - Die Zahl der Abschnitte unter 80 % `REAL`. Bei über 99 % `REAL` ist sie fast sicher klein, und ein Abschnitt
    mit wenig `REAL` ist auf seinen `REAL`-Fahrten trotzdem richtig gemessen (A2, H6b: das Fehlen hängt kaum von der
    Verspätung ab). Sie ändert keinen Satz.
  - Die Rangliste ohne diese Abschnitte (Referenz je Klasse neu berechnet), der Anteil der Top 10 am positiven
    Zuwachs und die Top 10 im Vergleich. Der Anteil (21.58 %) verschiebt sich erst um 1 Prozentpunkt, wenn
    74'225 min positiver Zuwachs wegfallen, mehr als der grösste Abschnitt (V1, 70'872 min); das ist nur möglich,
    wenn (a) scheitert. Platz 10 und 11 liegen 6 min auseinander (20'631 und 20'625 min), ein Tausch dort sagt
    darum nichts über A9.
- *Folge bei Widerlegung:*
  - (a) Der betroffene Abschnitt bekommt im Bericht und auf der Karte einen Hinweis auf die dünne Messung; die
    Rangliste wird nicht geändert.
  - (b) Der Satz zu den Absorbern wird eingeschränkt («könnte zum Teil an Ausfällen liegen»), mit Abschnitt und
    Quote. Eine Rangliste ohne Störungstage kommt als neues Issue.
  - (c) A9 gilt als widerlegt für die ganze Rangliste; neues Issue für eine Rangliste ohne Störungstage.
  - Gehalten: A9 in `docs/assumptions.md` wird auf «gestützt» gesetzt, mit Verweis auf den Befund.

## 2026-12-03 — Befund: Anteil `REAL` und Ausfälle je Abschnitt (Issue #69)

Notebook `notebooks/21_real_und_ausfaelle.py`. Erwartung im Eintrag davor (Commit `0f7fab7`, vor dem Rechnen
gepusht). (a) und (c) gehalten, (b) knapp widerlegt; die Herleitung der Schwelle in (b) war falsch (Punkt unten).

- **(a) `REAL` der Top 10: gehalten.** Tiefster Anteil unter den 20 Top-Abschnitten 95.88 % (A4 Dietikon
  Schöneggstrasse → Dietikon), alle anderen über 99.9 %.
- **(b) Ausfallquote der Top-10-Absorber: widerlegt.** A10 Winterthur Grüze → Winterthur hat 2.59 % (erwartet
  höchstens 2.5 %), die anderen neun 0.35 % bis 2.26 %. Median aller 394 Abschnitte 1.45 % (10 % und 90 % Quantil:
  0.52 % und 6.19 %); Median der Absorber 1.34 %, der Verstärker 1.49 %, der neutralen 1.63 %. Absorber sind also
  nicht die Abschnitte mit den meisten Ausfällen.
- **(c) Ausfallquote und Mittel über alle Abschnitte: gehalten.** Spearman +0.037 (p = 0.46) über 394 Abschnitte,
  kein negativer Zusammenhang.
- **Die Schwelle in (b) war falsch hergeleitet** (nach dem Lauf bemerkt, nicht Teil der Hypothese). Sie vergleicht
  c × 10 min mit der Schwelle 0.25 min. Ob ein Absorber an den Ausfällen hängt, entscheidet aber, ob sein
  Tagesmittel plus c × 10 min noch unter −0.25 min liegt. So gerechnet (Notebook, Zelle «Nach dem Lauf ergänzt»):
  A10 bleibt Absorber (−0.69 + 0.26 = −0.44 min); A7 Zürich Hardbrücke → Zürich Oerlikon, das (b) besteht (2.26 %),
  würde neutral (−0.38 + 0.23 = −0.15 min). Die übrigen acht bleiben bei −0.51 min oder tiefer. Die Prüfung hat
  also am falschen Abschnitt angeschlagen; gefährdet ist A7, nicht A10. D = 10 min bleibt eine Annahme.
- **Nur beschrieben:** Unter 80 % `REAL` liegt nur Opfikon → Zürich Flughafen (22.1 %, 245 Fahrten, Verstärker auf
  Rang 210). Ohne diesen Abschnitt (Referenz je Klasse neu berechnet): Top 10 Verstärker und Top 10 Absorber gleich
  und in derselben Reihenfolge, Zuwachs je Abschnitt um weniger als 1 min verschoben, Anteil der Top 10 am
  positiven Zuwachs 21.58 % wie vorher.
- **Folge:**
  - Nach der Hypothese (Widerlegung von (b)): A10 wird im Bericht mit seiner Ausfallquote genannt. Nach dem Punkt
    oben trägt der Hinweis «könnte zum Teil an Ausfällen liegen» aber A7, nicht A10; A10 bekommt nur die Zahl.
  - Neues Issue für eine Rangliste ohne Störungstage, wie in der Hypothese vorgesehen. Es misst D, statt 10 min
    anzunehmen, und klärt A7.
  - A9 in `docs/assumptions.md`: «teilweise», Evidenz «mittel».
  - Die Schwelle von 80 % `REAL` trifft im Kanton Zürich einen einzigen Abschnitt und ändert die Rangliste nicht;
    sie wird nicht in die Regeln aufgenommen.

## 2026-12-03 — KI-Einsatz: Issue #69

- **Aufgabe:** Anteil `REAL` und Ausfallquote je Zürcher Abschnitt, Rangliste ohne Abschnitte unter 80 % `REAL`,
  Notebook 21 und Befund.
- **Mine:**
  - das Issue und die vier Erwartungen darin (schwagia), der Kommentar, dass die Erwartungen vor dem Commit der
    Hypothese scheitern können müssen (schwagia).
  - der Entscheid, die Hypothese auf drei Erwartungen zu kürzen (Anzahl unter 80 % und Anteil der Top 10 nur
    beschrieben) und (b) aus dem Mechanismus c × D herzuleiten, die Annahme D = 10 min, die Freigabe des Pushs
    (Hn1016; Vorschlag und Rechnung zur Empfindlichkeit des Anteils von Claude Code).
  - Lesen der Ergebnisse und der Entscheid, (b) als widerlegt stehen zu lassen und die falsche Herleitung im
    Befund offen zu nennen statt die Erwartung nachträglich anzupassen (Hn1016).
- **Delegated:** Claude Code hat die Texte der Hypothese, des Befunds und dieses Eintrags entworfen (von Hn1016
  gelesen und freigegeben), `notebooks/21_real_und_ausfaelle.py` geschrieben (geplante Durchfahrten aus den
  Tagesdateien, Rangliste ohne Abschnitte unter 80 % mit `ranking.ranking()`), headless ausgeführt, die
  falsche Herleitung in (b) bemerkt, die Zelle «Nach dem Lauf ergänzt» geschrieben und A9 in
  `docs/assumptions.md` nachgeführt.

## 2026-12-04 — Nachtrag zum Befund: Ausfälle und A7 (Issue #69, Review PR #70)

Zwei Fragen von schwagia im Review zum Punkt «Die Schwelle in (b) war falsch hergeleitet». Zahlen im Notebook,
Zelle «Nach dem Lauf ergänzt», nicht Teil der Hypothese.

- **D meint den Zuwachs auf dem Abschnitt, nicht die Verspätung.** Die Rangliste misst, wie viel eine Fahrt auf dem
  Abschnitt dazugewinnt. Eine Fahrt, die wegen Verspätung gewendet wird, ist an A schon spät, gewinnt auf dem
  Abschnitt aber nicht zwingend mehr. Bei Mitteln im Bereich von ±1 min ist D = 10 min eine obere Annahme, keine
  Schätzung.
- **Nur Teilausfälle zählen.** Fällt eine Fahrt ganz aus, ist das meist geplant (Bau, Ersatzbus) und hängt nicht an
  der Verspätung. Aufgeteilt: A7 Zürich Hardbrücke → Zürich Oerlikon 0.32 % ganze Fahrt und 1.93 % Teilausfall,
  A10 Winterthur Grüze → Winterthur 0.96 % und 1.62 %. Median aller 394 Abschnitte: 0.78 % Teilausfall von 1.45 %.
- **Ab welchem D ein Absorber neutral würde** ((−0.25 − Tagesmittel) / Teilausfallquote): A7 6.6 min, alle anderen
  Top-10-Absorber 27 min oder mehr (A10 27.4 min). Mit Teilausfällen und D = 10 min läge A7 bei −0.18 min, also
  neutral; dafür müssten die gewendeten Fahrten auf 3.5 km Luftlinie aber im Mittel 6.6 min mehr dazugewinnen als die
  anderen.
- **Folge, ersetzt die zwei ersten Punkte unter «Folge» im Befund:**
  - A7 steht im Bericht unter «Offenes» (Ausfallquote, Teilausfälle, D ab 6.6 min), ohne Einschränkung im Satz zu
    den Absorbern. Eine Einschränkung auf eine Annahme, die wir für zu hoch halten, schreiben wir nicht.
  - A10 wird mit seiner Ausfallquote genannt (Hypothese), mit dem Hinweis, dass er auch bei D = 10 min Absorber
    bleibt.
  - Das Folge-Issue misst D direkt: bei teilweise ausgefallenen Fahrten den Zuwachs auf den gemessenen Abschnitten
    kurz vor dem Ausfall mit normalen Fahrten auf denselben Abschnitten vergleichen. Eine Rangliste ohne
    Störungstage zeigte nur, ob sich die Rangliste an schlechten Tagen anders verhält, und misst D nicht.

## 2026-12-04 — KI-Einsatz: Nachtrag Issue #69 (Review PR #70)

- **Mine:** die zwei Fragen im Review (schwagia: D als Zuwachs, nur Teilausfälle, A7 unter «Offenes», D direkt
  messen); der Entscheid, beide zu übernehmen (Hn1016).
- **Delegated:** Claude Code hat die Aufteilung in ganze Fahrt und Teilausfall und das kritische D ins Notebook
  geschrieben, es ausgeführt, diesen Nachtrag und die Antworten im Review entworfen (von Hn1016 gelesen und
  freigegeben) und A9 in `docs/assumptions.md` nachgeführt.

## 2026-12-04 — Entscheidung: Schwelle 80 % `REAL`, A7 und Folge-Issue (Issue #69)

Nach dem Befund und dem Nachtrag vom 04.12. (Review PR #70).

1. **Schwelle 80 % `REAL` nicht in die Regeln (Hn1016, im Review von schwagia nicht beanstandet).** Sie trifft im
   Kanton Zürich einen einzigen Abschnitt (Opfikon → Zürich Flughafen, Rang 210), ohne ihn bleiben beide Top 10 und
   der Anteil von 21.58 % gleich. Damit ist erbracht, was die Entscheidung vom 2026-11-10 verlangt hat: Der
   Vergleich belegt, dass die Schwelle nichts verändert.
   - *Alternative:* die Schwelle in `ranking.py` aufnehmen, damit die Rangliste auch bei einem anderen Zeitraum
     oder Raum geschützt ist. Verworfen, weil das eine Regel ohne Wirkung in die Pipeline brächte und jede Datei
     neu gebaut werden müsste; für einen anderen Raum wäre der Vergleich zu wiederholen.
2. **A7 unter «Offenes», nicht als Einschränkung im Satz zu den Absorbern (Team: schwagia, Hn1016).** A7 Zürich
   Hardbrücke → Zürich Oerlikon würde erst neutral, wenn die Fahrten mit Teilausfall dort im Mittel 6.6 min mehr
   dazugewonnen hätten; das beruht auf einer Annahme, die wir für zu hoch halten. A10 wird mit seiner Ausfallquote
   genannt und bleibt auch bei D = 10 min Absorber.
   - *Alternative:* der Hinweis «könnte zum Teil an Ausfällen liegen» bei A7, wie im Befund vom 03.12. zuerst
     vorgesehen. Verworfen im Review PR #70 (schwagia), weil der Bericht sonst eine Einschränkung enthielte, die auf
     einer zu hohen Annahme beruht.
3. **Folge-Issue misst D direkt (Team: schwagia, Hn1016).** Zuwachs auf dem letzten gemessenen Abschnitt vor einem
   Teilausfall gegen Fahrten ohne Ausfall auf demselben Abschnitt; schwagia übernimmt es.
   - *Alternative:* eine Rangliste ohne Störungstage, wie in der Hypothese vom 03.12. vorgesehen. Verworfen im Review
     PR #70 (schwagia), weil sie nur zeigt, ob sich die Rangliste an schlechten Tagen anders verhält, und D nicht
     misst.

## 2026-12-04 — Entscheidung: Zuwachs vor Teilausfällen, Durchführung (Issue #71, vor der Analyse notiert)

Anlass: Entscheidung vom 04.12. (Punkt 3) und Nachtrag zum Befund #69. A7 Zürich Hardbrücke → Zürich Oerlikon würde
neutral, wenn die Fahrten mit Teilausfall dort im Mittel 6.6 min mehr dazugewonnen hätten als die anderen. Dieses
Issue misst diesen Mehrzuwachs D, statt ihn anzunehmen. Vorgaben und Entscheide von schwagia, im Plan festgelegt,
bevor gerechnet wurde; keine Zahl zu D und keine Zahl der Fälle angeschaut.

1. **Teilausfall (schwagia):** eine Fahrt (`BETRIEBSTAG`, `FAHRT_BEZEICHNER`), bei der mindestens eine Zeile ausfällt
   (`FAELLT_AUS_TF`) und mindestens eine nicht. Ganze Ausfälle werden nur gezählt. «Fahrten ohne Ausfall» sind
   Fahrten ohne eine einzige ausgefallene Zeile.
2. **Muster eines Teilausfalls (vom Agenten vorgeschlagen, von schwagia bestätigt):** Zeilen der Fahrt nach `ZEILE`,
   über alle Zeilen der Tagesdateien wie in `sections.sections()`; gezählt werden die zusammenhängenden Blöcke
   ausgefallener Zeilen.
   - *Ende:* ein Block, der bis zur letzten Zeile reicht; der Zug endet oder wendet früher.
   - *Anfang:* ein Block, der bei der ersten Zeile beginnt; der Zug beginnt später.
   - *Lücke:* ein Block mit einer nicht ausgefallenen Zeile davor und danach; der Zug fährt weiter. Länge = Zahl der
     Zeilen im Block.
   - *Gemischt:* mehr als ein Block.
3. **Schätzer (i) (schwagia):** der letzte gemessene Abschnitt der Fahrt (Abschnittsdatei, `sections()`) mit `zeile_b`
   vor dem ersten ausgefallenen Halt. Zuwachs nach Referenzwert = Streckenverspätung minus Mittel der Klasse der
   Soll-Fahrzeit (`ranking.class_means()` über alle Zürcher Abschnittsfahrten, wie in der Rangliste). D je Fahrt =
   dieser Zuwachs minus das Mittel nach Referenzwert der Fahrten ohne Ausfall auf demselben Abschnitt.
   - Das Vergleichsmittel gilt für den ganzen Zeitraum, nicht für denselben Tag (schwagia, Entscheid 4). Am selben
     Tag gerechnet, mässe D nur, was die einzelne Fahrt mehr dazugewinnt als die anderen Fahrten des Tages; das ist
     eine andere Grösse.
   - Liegt der Abschnitt nicht direkt vor dem ersten ausgefallenen Halt (`zeile_b` ist nicht die Zeile unmittelbar
     davor, weil dort `REAL` fehlt), wird er trotzdem genommen; die Fälle werden gezählt (schwagia, Entscheid 3).
4. **D über alle Zürcher Abschnitte (schwagia, Vorgabe 3; Abgrenzung vom Agenten vorgeschlagen):** Grundlage sind die
   Teilausfälle aller Muster, deren erster ausgefallener Halt im Kanton Zürich liegt (Schnappschuss der Haltestellen
   wie in `ranking.zurich_sections()`). In D gehen die Fahrten, deren Abschnitt vor dem Ausfall einer der 394
   Abschnitte mit Wert ist (Ranglisten-Datei, ganzer Zeitraum). Gezählt und ausgewiesen, nicht still weggelassen
   (Vorgabe 5): Abschnitt vor dem Ausfall nicht unter den 394; erster Halt der Fahrt fällt aus; Halte davor, aber
   kein gemessener Abschnitt.
5. **A7, Fall (i) (schwagia):** eine geplante Durchfahrt Zürich Hardbrücke → Zürich Oerlikon (8503020 → 8503006,
   direkt nacheinander nach `ZEILE`) einer Fahrt mit Muster *Ende*, bei der Hardbrücke oder Oerlikon ausfällt. Dazu
   gehören Züge, die schon in Zürich HB oder früher enden. Schätzer wie in Punkt 3.
6. **A7, Fall (ii) (schwagia; Vergleich vom Agenten vorgeschlagen, von schwagia bestätigt):** Muster *Lücke* der Länge
   1, der ausgefallene Halt B ist Hardbrücke oder Oerlikon. Gemessen wird die ausgelassene Strecke P → N:
   Ankunftsverspätung am Halt N danach minus Abfahrtsverspätung am Halt P davor, beide `REAL` aus `quality.delays()`,
   Soll-Abfahrt an P nicht nach Soll-Ankunft an N.
   - *Vergleich ohne Referenzwert:* Für Strecken mit einem Halt dazwischen gibt es keinen Referenzwert; die Klassen
     gelten für einzelne Abschnitte. Verglichen wird mit Fahrten ohne Ausfall auf derselben Folge P, B, N (direkt
     nacheinander nach `ZEILE`) und mit derselben Soll-Zeit von Abfahrt P bis Ankunft N in Minuten. In dieser Schicht
     wäre der Referenzwert für alle Fahrten gleich und fiele weg. D je Fahrt = Verspätung P → N minus das Mittel der
     Vergleichsfahrten der Schicht.
   - Fahrten ohne `REAL` an P oder N und Fahrten ohne Vergleichsschicht werden gezählt.
7. **Andere Fälle bei A7 (schwagia, Entscheid 2):** Muster *Anfang*, *Gemischt* und Lücken mit mehr als einem Halt
   werden nur gezählt, auch wenn Hardbrücke und Oerlikon zusammen ausfallen und der Zug weiterfährt.
   - *Alternative (vom Agenten genannt):* Fall (ii) auf jede Lücke verallgemeinern, die A7 enthält. Verworfen: Die
     Vorgabe gilt für den Ausfall genau eines Halts; je länger die Lücke, desto weniger hat die Strecke mit A7 zu tun.
8. **Intervalle (schwagia, Vorgabe 4):** D je Fahrt, dann das Mittel je Betriebstag, dann das Mittel der Tagesmittel;
   95-%-Intervall mit der t-Verteilung über die Tage (df = Tage − 1), wie in `ranking.py`. Zu jeder Zahl die Anzahl
   Fahrten und die Anzahl Tage.
9. **(b) nur auf Fall (i) (schwagia, Entscheid 1):** Fall (ii) wird mit Tagesmittel und Intervall beschrieben, aber
   nicht geprüft.
   - *Alternative (vom Agenten im Plan empfohlen):* D je Fahrt aus (i) und (ii) zusammen, ein Tagesmittel und ein
     Intervall; Begründung damals: Die Grenze von 6.6 min stammt aus allen Teilausfällen von A7 (1.93 %), und (ii)
     allein könnte wegen weniger Fahrten scheitern. Verworfen (schwagia): Fall (ii) enthält den gesparten Halt und
     fällt eher negativ aus (Grenze unten); zusammengenommen liesse er (b) zu leicht halten. Fall (i) ist der
     Mechanismus aus #69 (der Zug wendet wegen Verspätung).
   - **Mindestzahl (schwagia):** Hat Fall (i) weniger als 20 Betriebstage, ist (b) «nicht entscheidbar», und A7
     bleibt unter «Offenes». Gleiche Grenze wie `MIN_DAYS_WINDOW` in `ranking.py`.
10. **(a) nur beschrieben, nicht geprüft (schwagia, Entscheid 5; Begründung vom Agenten nach Richtlinien v3):** D über
    alle Zürcher Abschnitte, Vorschlag im Issue «höchstens 2 min».
    - *Kann sie scheitern?* Ja, aus demselben Grund wie (b): Teilausfälle treffen gestörte Fahrten, und der Abschnitt
      davor kann selbst einige Minuten Zuwachs zeigen.
    - *Ändert sich ein Satz?* Nein. Kein Satz im Bericht hängt an D über alle Abschnitte. Nach A7 liegt die nächste
      kritische Grenze bei 27 min (A10), 2 min hängt an keiner Entscheidung; auch D = 3 min änderte weder eine
      Klasse noch einen Satz.
    - Darum nur eine beschreibende Zahl mit Intervall, als Einordnung für (b). Im Bericht eine Zeile, warum nicht
      geprüft.
- **Umsetzung:** `notebooks/22_zuwachs_vor_ausfall.py`, aus den bestehenden Dateien und Funktionen (`sections`,
  `ranking`, `quality`). Keine Änderung in `src/`, keine Rangliste ohne Störungstage, keine Halte, kein Berichtstext.
- **Herkunft:**
  - **Mine (schwagia):** die Vorgaben 1–7 für Plan und Hypothese (Teilausfall, die zwei Fälle bei A7 mit ihren
    Schätzern, D über alle Abschnitte wie (i), Intervalle über die Tage, Fahrten ohne Abschnitt davor ausweisen, was
    unter «Was schon bekannt ist» und «Grenzen» steht, die Erwartung (b)); die Entscheide 1–6 zum Plan ((b) nur auf
    Fall (i) mit Mindestzahl 20 Tage, längere Lücken nur zählen, auch einen weiter vorne liegenden Abschnitt nehmen,
    Vergleich über den ganzen Zeitraum, (a) nur beschreiben, die Grenze zu Fall (ii) unter «Grenzen»); die Übernahme
    der drei Ergänzungen von Claude Code beim Entwurf (Punkte unter «Delegated», zweiter Teil).
  - **Delegated:** Claude Code hat den Plan geschrieben und darin vorgeschlagen: die Definitionen der Muster (Punkt
    2), den Vergleich ohne Referenzwert in Fall (ii) (Punkt 6), den Hinweis, dass Fall (ii) den gesparten Halt
    enthält und eher negativ ausfällt, und die Begründung zu (a). Beim Entwurf über die Vorgaben hinaus ergänzt: die
    Grenze «Fall (i) misst D auf einem anderen Abschnitt als A7» in der Hypothese; die Zahlen von A7 aus der
    Ranglisten-Datei (Tagesmittel −0.378 min, 72'296 Fahrten an 365 Tagen) und die ganzen Ausfälle von 0.32 % unter
    «Was schon bekannt ist»; die verworfene Alternative bei Entscheid 2 (Punkt 7) mit ihrem Grund. Claude Code hat
    diesen Eintrag und die Hypothese entworfen; schwagia hat sie vor dem Push gelesen.

## 2026-12-04 — Hypothese: Zuwachs vor Teilausfällen, D für A7 (Issue #71, vor der Analyse notiert)

Basis: Abschnittsdatei und Tagesdateien in `data/processed/istdaten_rail/`, 1.8.2025 bis 31.7.2026 (`period.py`),
Regeln im Eintrag davor. Nicht angeschaut: jede Zahl zu D, die Zahl der Fahrten in Fall (i) und (ii), die Verteilung
der Muster.

- **Erwartung (schwagia):**
  - **(b) A7, Fall (i):** D (Mittel der Tagesmittel) liegt unter 6.6 min, und die obere Grenze des
    95-%-Intervalls über die Tage liegt ebenfalls unter 6.6 min. Bei weniger als 20 Betriebstagen ist (b) «nicht
    entscheidbar».
- **Was die Prüfung kann (vom Agenten ergänzt, von schwagia vor dem Push bestätigt):**
  - (b) scheitert, wenn die Fahrten, die vor Oerlikon enden oder wenden, schon vor der Wende in einer Störung stecken
    und der letzte gemessene Abschnitt darum im Mittel mehr als 6.6 min mehr dazugewinnt als normale Fahrten auf
    demselben Abschnitt. Das ist viel für einen einzelnen Abschnitt, aber bei einem stehenden oder zurückgehaltenen
    Zug möglich; die Prüfung ist nicht per Konstruktion sicher.
  - Sie ändert den Satz zu A7: Hält (b), verlässt A7 «Offenes» und steht ohne Vorbehalt als Absorber. Scheitert (b),
    kommt der Befund mit beiden Werten (D und Tagesmittel von A7), und das Team entscheidet über einen Vorbehalt im
    Satz zu den Absorbern; die Erwartung wird nicht repariert. «Nicht entscheidbar»: A7 bleibt unter «Offenes».
- **Was schon bekannt ist:**
  - Die Steigungen der Regression je Abschnitt liegen nahe 0 (Befund #53, «Regression je Abschnitt»): bei den Top 10
    Verstärkern von −0.162 bis +0.007, über alle 394 Abschnitte Median −0.009, innerhalb der Abschnitte −0.017 min
    pro Minute. Eine spätere Abfahrt an A geht also kaum mit mehr Zuwachs auf dem Abschnitt einher; dass ein
    gewendeter Zug verspätet ist, heisst darum nicht, dass er auf dem Abschnitt viel dazugewinnt.
  - A7: Teilausfallquote 1.93 %, ganze Ausfälle 0.32 %, Tagesmittel −0.378 min, 72'296 Fahrten an 365 Tagen. A7
    würde ab D = 6.6 min neutral (Nachtrag #69); alle anderen Top-10-Absorber erst ab 27 min.
  - D = 10 min war in #69 eine obere Annahme, keine Messung.
- **Nur beschrieben, nicht geprüft:**
  - (a) D über alle Zürcher Abschnitte, mit Tagesmittel und Intervall (Begründung im Eintrag davor, Punkt 10).
  - A7, Fall (ii), mit Tagesmittel und Intervall.
  - Die Zahlen der Fälle: ganze Ausfälle, Teilausfälle nach Muster, Fahrten ohne gemessenen Abschnitt vor dem
    Ausfall (erster Halt fällt aus, nichts davor gemessen), Abschnitte nicht direkt vor dem Ausfall, Abschnitte
    nicht unter den 394, bei A7 die Fälle unter «andere» und Fall (ii) ohne Vergleich.
- **Grenzen:**
  - Der Abschnitt vor einem Ausfall kann selbst gestört sein; D ist dann eher zu hoch geschätzt.
  - Fall (ii) misst nicht nur A7: Die ausgelassene Strecke enthält den gesparten Halt und einen zweiten Abschnitt
    (z. B. Zürich HB → Zürich Hardbrücke). D fällt dort darum eher negativ aus. Aus diesem Grund wird (b) nur auf
    Fall (i) geprüft (Entscheid 1).
  - Fall (i) misst D auf einem anderen Abschnitt als A7. Dass der Mehrzuwachs davor auf A7 übertragbar ist, ist die
    Annahme des Issues, nicht geprüft.
  - Fahrten ohne gemessenen Abschnitt vor dem Ausfall haben kein D; sie werden gezählt, und D gilt für sie nur, wenn
    sie sich wie die anderen verhalten.
  - Das Vergleichsmittel gilt für den ganzen Zeitraum; die Lage des Tages steckt in D.
- *Folge:*
  - Gehalten: A7 kommt aus «Offenes» und steht ohne Vorbehalt als Absorber; A9 in `docs/assumptions.md` wird
    nachgeführt.
  - Widerlegt: Befund mit beiden Werten; das Team entscheidet über den Satz im Bericht.
  - Nicht entscheidbar: A7 bleibt unter «Offenes», mit der Zahl der Fahrten und Tage.

## 2026-12-04 — Befund: Zuwachs vor Teilausfällen, D für A7 (Issue #71)

Notebook `notebooks/22_zuwachs_vor_ausfall.py`. Erwartung und Regeln in den zwei Einträgen davor (Commit `f450712`,
vor dem Rechnen gepusht, 10:21:38 laut Reflog). (b) gehalten; Fall (ii) kommt bei A7 nicht vor.

- **(b) A7, Fall (i): gehalten.** D = **0.29 min**, 95-%-Intervall über die Tage **0.20 bis 0.39 min**, aus **1'403
  Fahrten an 142 Betriebstagen** (Grenze 6.6 min, Mindestzahl 20 Tage). Mittel über die Fahrten 0.42 min, Median
  0.39 min; 5 % und 95 % Quantil −0.21 und 1.02 min, grösster Wert 13.9 min.
  - Alle 1'403 Fahrten haben einen gemessenen Abschnitt vor dem Ausfall und einen Vergleich; einer liegt nicht direkt
    vor dem ersten ausgefallenen Halt. 15 Fahrten liegen auf einem Abschnitt, der nicht unter den 394 ist, davon 10 auf
    Meilen → Zürich Tiefenbrunnen mit nur 11 Vergleichsfahrten; für (b) ist das ohne Gewicht.
  - Den Schätzer tragen vor allem Zürich Stadelhofen → Zürich HB (1'050 Fahrten, D 0.41 min) und Zürich HB → Zürich
    Hardbrücke (168, D 0.28 min), dann Zollikon → Zürich Tiefenbrunnen (92, D 0.69 min). Bei 1'235 der 1'403 Fahrten
    fällt Hardbrücke mit aus: Der Zug endet in Zürich HB oder früher. Bei 168 endet er in Hardbrücke.
- **Rechenprobe A7:** 73'967 geplante Durchfahrten Hardbrücke → Oerlikon, 1'431 mit Teilausfall (1.93 %, wie im
  Nachtrag zu #69). Davon Fall (i) 1'403, Fall (ii) 0, andere 28 (Anfang 11, Gemischt 16, Lücke mit mehr als einem
  Halt 1; nur gezählt).
- **Fall (ii) kommt nicht vor.** Auf A7 fällt nie nur Hardbrücke oder nur Oerlikon aus, während der Zug davor und
  danach fährt. Gegenprobe direkt in den Zeilen, ohne die Einteilung in Muster: ebenfalls 0 an beiden Halten. Der
  Vergleich ohne Referenzwert (Entscheidung, Punkt 6) bleibt darum ungenutzt, und die Grenze zum gesparten Halt
  betrifft diesen Befund nicht.
- **Nur beschrieben: (a) D über alle Zürcher Abschnitte.** D = 0.32 min (0.21 bis 0.44 min), 16'578 Fahrten an 362
  Tagen. Nach Muster: *Ende* 0.41 min (0.29 bis 0.54; 13'192 Fahrten), *Lücke* −0.02 min (−0.12 bis 0.08; 2'882),
  *Gemischt* −0.15 min (−0.30 bis −0.01; 504). Mittel über die Fahrten 0.24 min, Median 0.08 min. Der Vorschlag im
  Issue (höchstens 2 min) wäre gehalten; geprüft war er nicht (Entscheidung, Punkt 10).
- **Nur beschrieben: die Fälle (Vorgabe 5).** Teilausfälle mit erstem ausgefallenem Halt im Kanton Zürich: 32'613.
  In D 16'578 (davon 817 mit einem Abschnitt, der nicht direkt vor dem Ausfall liegt); erster Halt der Fahrt fällt aus
  8'836; Abschnitt vor dem Ausfall nicht unter den 394: 4'925; Halte davor, aber nichts gemessen 2'052; ohne
  Vergleich 222. Fahrten mit mindestens einem Halt im Kanton Zürich: 1'047'463 ohne Ausfall, 9'719 ganz ausgefallen
  (nur gezählt), Teilausfälle *Ende* 28'937, *Anfang* 23'394, *Lücke* 9'273, *Gemischt* 1'958. Vorher über die ganze
  Schweiz gezählt; geändert wegen Speicher (Review PR #72, Hn1016), keine Erwartung betroffen.
- **Was das für A7 heisst (nach dem Lauf gerechnet, nicht Teil der Hypothese; Hauptwert im Review PR #72 ergänzt):**
  - **Hauptwert:** Mittel über die 365 Tage von (Teilausfallquote des Tages × D des Tages) = **0.0079 min**. Er rechnet
    so, wie die Klasse entsteht (Mittel der Tagesmittel). Teilausfallquote des Tages: Anteil der geplanten
    Durchfahrten über A7 mit Fall (i), denn nur diese Fahrten haben ein D; Tage ohne Fall (i) tragen 0 bei. Bekommen
    auch die 28 Fahrten unter «andere» das D ihres Tages, sind es 0.0083 min. Tagesmittel von A7 damit −0.370 statt
    −0.378 min, weit von der Klassengrenze bei −0.25 min; (b) bleibt unverändert.
  - Die Teilausfälle häufen sich an wenigen Tagen, zum Beispiel am 2./3. Mai 2026 (je 73 von 200 Durchfahrten) und am
    9./10. Mai 2026 (je 73 von 201); diese vier Tage tragen 21 % zum Hauptwert bei.
  - **Näherungen** mit der Quote über den ganzen Zeitraum (Rechnung aus dem Nachtrag zu #69): 1.93 % × 0.29 min =
    0.006 min (D als Tagesmittel) und 1.93 % × 0.42 min ≈ 0.008 min (D über die Fahrten; dieses Mittel gewichtet
    Tage mit vielen Teilausfällen stärker, das Tagesmittel zählt jeden Tag gleich).
  - D = 10 min aus #69 war um mehr als das Zwanzigfache zu hoch.
- **Grenzen, wie in der Hypothese:** D ist auf dem Abschnitt vor dem Ausfall gemessen, nicht auf A7; die Übertragung
  bleibt eine Annahme. Ist der Abschnitt davor selbst gestört, ist D eher zu hoch geschätzt; auch so liegt es weit
  unter der Grenze. Das Vergleichsmittel gilt für den ganzen Zeitraum, die Lage des Tages steckt in D.
- **Folge (nach der Hypothese):**
  - A7 kommt aus «Offenes» und steht im Bericht ohne Vorbehalt als Absorber. Den Text schreibt das Team (nicht Teil
    des Issues); dazu eine Zeile, warum (a) nicht geprüft wurde.
  - A9 in `docs/assumptions.md`: «gestützt», Evidenz «mittel» (D gemessen, aber auf dem Abschnitt davor; ganze
    Ausfälle nicht erfasst).
- **Nachtrag: Absorber, die mit D über alle Abschnitte neutral würden (Review PR #72, Hn1016; nach dem Lauf
  gerechnet, nicht Teil der Hypothese).** Mit der oberen Grenze von (a) (D = 0.435 min) und der Teilausfallquote je
  Abschnitt wie in Notebook 21 würde von 124 Absorbern genau einer neutral: Uerikon → Feldbach (Rang 268, 8.3 %
  Teilausfälle, Tagesmittel −0.257 min, verschoben −0.221 min). Er liegt schon ohne Ausfälle nur 0.007 min von der
  Grenze. Kein Top-10-Abschnitt und kein Satz im Bericht sind betroffen. A9 bleibt «gestützt»: Der Status beruht auf
  den geprüften Zahlen, (c) aus #69 und (b) aus #71; D über alle Abschnitte ist nur Einordnung.

## 2026-12-04 — KI-Einsatz: Issue #71

- **Aufgabe:** Zuwachs vor Teilausfällen messen (D), für A7 Zürich Hardbrücke → Zürich Oerlikon und über alle
  Zürcher Abschnitte; Notebook 22, Befund, A9.
- **Mine:**
  - das Issue (Hn1016, Folge aus Review PR #70), die Vorgaben 1–7 und die Entscheide 1–6 zum Plan (schwagia; im
    Einzelnen im Eintrag «Entscheidung: Zuwachs vor Teilausfällen, Durchführung», «Herkunft»);
  - der Push der Hypothese vor dem Rechnen (schwagia, 10:21:38 laut Reflog);
  - A9 auf «gestützt» mit Evidenz «mittel» (Entscheid schwagia nach dem Befund, auf Vorschlag von Claude Code);
  - im Review des Befunds: die Verschiebung von A7 auch mit D über die Fahrten nennen (schwagia);
  - die Annahme der drei Punkte aus dem Review PR #72 (schwagia) und die Entscheide zum Speicher: Zählung nach Muster
    nur noch für Fahrten mit Zürcher Halt, zuerst Semi-Join, sonst `memory_limit` und `temp_directory` (schwagia);
  - Übernahme der Temp-Tabelle für Fall (ii) nach Prüfung (schwagia);
  - Übernahme der zwei Abweichungen beim Nachtrag zu A9: Teilausfallquote je Abschnitt aus `rows` statt aus
    Notebook 21, D ungerundet 0.435 min statt 0.44 min (schwagia).
- **Review PR #72 (Hn1016):** Notebook 22 bricht auf 8 GB ab; Verschiebung von A7 als Mittel über die Tage (0.0079
  min, Häufung im Mai); Uerikon → Feldbach als einziger Absorber, der mit D über alle Abschnitte neutral würde.
- **Delegated:**
  - Claude Code hat `notebooks/22_zuwachs_vor_ausfall.py` geschrieben (Muster je Fahrt aus den Tagesdateien,
    Schätzer (i) auf der Abschnittsdatei mit `ranking.class_means()`, Fall (ii) mit `quality.delays()`, Intervall
    über die Tage wie in `ranking.py`) und headless ausgeführt.
  - **Fehler beim ersten Lauf, vor dem Befund behoben:** Die Kategorie «Abschnitt nicht unter den 394» blieb leer,
    weil `in_394` in derselben Polars-Anweisung gefüllt und gelesen wurde (alle Ausdrücke darin lesen den alten
    Stand). So zählten in (a) auch Abschnitte ausserhalb der 394 (D 0.58 min statt 0.32 min). (b) war nicht
    betroffen. Claude Code hat den Fehler beim Lesen der Tabellen bemerkt und korrigiert; die Zahlen oben stammen aus
    dem korrigierten Lauf.
  - die Gegenprobe zu Fall (ii) direkt in den Zeilen; die Entwürfe dieses Befunds und dieses Eintrags (von schwagia zu
    lesen und freizugeben) und der Vorschlag für A9 («gestützt», Evidenz «mittel»), umgesetzt nach dem Entscheid
    von schwagia.
  - **Nach dem Review PR #72:** Claude Code hat die drei Punkte umgesetzt und dabei gemessen: alte Fassung 29.8 s und
    Abbruch mit `memory_limit = 6GB`. Weder die Einschränkung von `rows` noch der Semi-Join auf `quality.delays()`
    noch `memory_limit` mit `temp_directory` reichten; der Abbruch lag in der Zelle zu Fall (ii), wo die View der
    bereinigten Halte zweimal über die ganze Schweiz lief. Vorschlag von Claude Code, über die freigegebenen Schritte
    hinaus: die bereinigten Halte einmal als schmale Temp-Tabelle anlegen (sechs Spalten, nur Fahrten in `rows`);
    umgesetzt und von schwagia nach Prüfung übernommen. Danach etwa 12 s mit `memory_limit = 6GB`, alle Zahlen zu (a), (b), Fall (ii) und der Rechenprobe
    unverändert (Unterschiede nur in der 15. Stelle). Die Variante 0.0083 min (mit «andere») und die Prüfung, dass
    sich die Teilausfallquote von A7 aus `rows` wie in Notebook 21 ergibt (73'967 und 1'431), stammen von Claude Code.
  - Beim Nachtrag zu A9 als Vorschlag von Claude Code, abweichend von der Vorgabe im Review: die Teilausfallquote je
    Abschnitt aus `rows` statt aus Notebook 21 (Notebook 21 braucht alle Zeilen der Schweiz) und D als ungerundete
    obere Grenze von (a), 0.435 min statt 0.44 min.

## 2026-12-04 — Entscheidung: Hauptleserin (Issue #73)

- **Entscheidung (Hn1016, Vorschlag schwagia im Issue):** Die Hauptleserin ist die Fahrplanung eines Bahnbetreibers,
  exemplarisch SBB Personenverkehr. Betriebssteuerung und Infrastrukturplanung lesen mit.
- **Grund:** Die Top 10 addieren einen etwa konstanten Betrag pro Fahrt und verstärken nicht proportional (Befund #53,
  Regression je Abschnitt). Ein konstanter Betrag zielt auf Fahrzeit oder Reserve im Abschnitt, und die legt die
  Fahrplanung fest. Die Rangliste sagt ihr, wo sie zuerst prüft.
- **Alternativen:**
  - *Betriebssteuerung:* verworfen, weil sie im Tagesbetrieb auf einzelne Störungen reagiert; die Rangliste zeigt
    ein Muster über ein Jahr, das über Fahrpläne und Zeitfenster stabil ist (Befunde #48, #59).
  - *Infrastrukturplanung:* verworfen als Hauptleserin, weil die Daten nur Halte enthalten und keine Ursache zeigen;
    ob ein Abschnitt Infrastruktur braucht, kann die Rangliste nicht sagen (Nicht-Ziel «Ursachenanalyse»).
- **Folge:** One-Pager, Abschnitt «Warum». Der Bericht formuliert die Massnahmen je Top-10-Eintrag für die
  Fahrplanung (Bericht Teil 2, offen).

## 2026-12-04 — Entscheidung: One-Pager gekürzt (Issue #73)

- **Entscheidung (Hn1016):** `docs/one-pager.md` steht auf dem Stand nach Befund #71, beginnt mit der Antwort und
  passt als PDF auf eine A4-Seite: 708 Wörter (`wc -w`, vorher 1'391). Gerendert aus Markdown mit Chrome, Schrift 9 pt,
  Rand 1.5 cm (Befehl im PR).
- **Neu:** Abschnitt «Antwort» direkt nach dem Titel (Anteil der Top 10, konstanter Betrag, Stabilität, Ursache als
  eigener Satz, Halte, gescheiterte Hypothese A7); bei jeder Zahl der Befund und ob sie «gemessen» oder «über
  Referenz» ist, beide Begriffe oben erklärt; «Fertig» mit Stand je Punkt; «Bekannte Grenzen» mit ihrer Grösse.
- **Ins Log verschoben, im One-Pager nur noch als Verweis:** die Regeln der Rangliste (Richtung, positiver Zuwachs,
  Hauptkennzahl, Systematisch, Zeitfenster, Stabil; Log 2026-11-10, #32), die Regeln der Top 10 und die Bezugsgrösse
  des Anteils (Log 2026-11-15, #45), die Eingrenzung (Raum, Zeitraum, Durchfahrten; Log 2026-11-10), die Quellen von
  data.sbb.ch (#42) und die sieben Schritte (README, «Befehle je Ergebnis»).
- **Gestrichen:** die Stand-Zeile mit sechs Daten (ersetzt durch ein Datum); «Offen» zu A8/#46 (erledigt, #61), zur
  Schwelle 80 % `REAL` (erledigt, #69) und zur Hauptleserin (Eintrag davor); der Anteil `REAL` als Spalte je Abschnitt
  und Halt (nicht gebaut, Vergleich in Notebook 21, #69); die zehn Halte (es gibt 4 Verstärker, nicht aufgefüllt,
  #61); das Beispiel Zürich HB → Zürich Hardbrücke als neutraler Abschnitt vor der Top 10 (steht in #45); «keine
  Betriebspunkte zwischen Halten» als Nicht-Ziel (folgt aus der Einheit).
- **Offen bleibt:** Massnahmen je Top-10-Eintrag (Bericht Teil 2), Kennzahlen der Absorber-Top-10, Release-Kopie des
  Schnappschusses von data.sbb.ch (#66).
- **Alternative:** die Struktur behalten und nur nachführen. Verworfen, weil die Regeln allein über eine halbe Seite
  brauchten und die Antwort sonst nicht auf die erste Seite des Berichts passt.
- **Nachtrag (Review PR #74, schwagia):**
  - «Annahme 7» statt «A7», weil A7 auf der Karte und in #69/#71 der Absorber Zürich Hardbrücke → Zürich Oerlikon
    ist. Regel: In Texten für Leserinnen (One-Pager, Bericht) heisst eine Annahme «Annahme N»; Log und
    `docs/assumptions.md` bleiben, wie sie sind, weil dort die Spalte «#» und der Zusammenhang die Annahme eindeutig
    machen.
  - Absorber in der Antwort (124, vorne Zürich Hardbrücke → Zürich HB, −0.68 min, #38, #53), weil die Frage nach
    beiden fragt.
  - Unter «Bekannte Grenzen» ersetzt die Grenze aus #55 (ein Teil des Abbaus ist Haltezeit, Hardbrücke → Oerlikon
    wird als «Ankunft A → Ankunft B» neutral) den Satz zu den Ausfällen (#71), weil sie eine Top-10-Zeile kippt und
    die Ausfälle nur 0.008 min verschieben; die Luftlinie (#53) und der Halbsatz zum frischen Clone sind gestrichen,
    damit die Seite voll bleibt. 734 Wörter, eine Seite.

## 2026-12-04 — KI-Einsatz: Issue #73

- **Aufgabe:** One-Pager auf Endstand und auf eine Seite, mit der Antwort zuerst.
- **Mine:**
  - das Issue mit dem Inhalt der Antwort, den Fertig-Kriterien und dem Vorschlag zur Hauptleserin (schwagia);
  - die Entscheidung zur Hauptleserin und der Auftrag, alle Fertig-Kriterien zu erfüllen (Hn1016);
  - Lesen und Freigabe des One-Pagers und dieser Einträge vor dem Commit (Hn1016).
- **Delegated:** Claude Code hat die Zahlen aus den Befunden #18 bis #71 zusammengetragen, den One-Pager neu
  geschrieben und gekürzt, als gescheiterte Hypothese A7 (#18) gewählt, weil sie die Methode am stärksten geändert hat
  (Referenz je Soll-Fahrzeit seit #23), den Text zu den verworfenen Hauptleserinnen und diese Einträge entworfen und
  den One-Pager mit einem Skript im Scratchpad als PDF gerendert (zwei Durchgänge mit Kürzung, bis er auf eine Seite
  passte). Nicht geprüft: die Darstellung mit pandoc; nur mit Chrome gerendert.

## 2026-12-05 — Nachtrag: Werkzeugwahl (Issue #75)

Nachtrag zum Eintrag «2026-09-27 — Entscheidung: Umgebung und Werkzeuge» (Zeilen 14–18), der den Stand vom
Projektstart zeigt. Der Eintrag selbst bleibt unverändert.

- **Karte: folium entschieden, nicht mehr «vorläufig».** Entschieden in «2026-12-01 — Entscheidung: Interaktive
  Netzkarte, Werkzeug und Darstellung (Issue #63)», Punkt 1: folium speichert die Karte als eine HTML-Datei
  `docs/karte.html` mit Tooltips und Ebenen, ohne Server. Verworfen: plotly (schwerere Datei) und eine statische
  Karte mit matplotlib/geopandas (nicht interaktiv). pydeck und kepler.gl aus dem Eintrag vom 2026-09-27 hat #63 nicht
  als Alternative geprüft.
- **DVC, dbt und GCP: nicht eingesetzt.** Die Pipeline ist `uv run build`; abgeleitete Daten liegen als Parquet in
  `data/processed/`, die Rohdateien mit URL, Datum und SHA-256 in `data/raw/manifest.csv` (`sbb_delays.download`).
  Alles läuft auf dem Laptop mit DuckDB.
- **Grosse Extrakte als Release-Auszug.** Die Haltestellenliste liegt als fester Schnappschuss im Release
  `service-points-2026-10-05` dieses Repositorys, als Auszug statt als Rohdatei (Nutzungsbedingungen). Entschieden in
  «2026-11-08 — Entscheidung: Haltestellenliste als fester Schnappschuss, Manifest ohne doppelte Zeilen (Issue #26)»,
  öffentliches Release nach Review PR #27 beibehalten.

## 2026-12-05 — KI-Einsatz: Issue #75

- **Aufgabe:** README («Befehle je Ergebnis»), `AGENTS.md` («Workflow»), Kopf von `docs/assumptions.md` und
  Werkzeugwahl im Log auf den Stand des Repos nach #74 bringen.
- Keine Hypothese: Das Paket ändert keine Zahl und keinen Code.
- **Mine:**
  - das Issue (Hn1016, nach Review vom 04.12., Befunde S1, S2, S6, K2) und die Vorgaben zum Plan (schwagia);
  - die Entscheide nach dem Plan (schwagia): (1) Wortlaut der vier Regeln nach der Tutorial-`CLAUDE.md`, von «I/my»
    auf «the team» angepasst, mit Begründung in Klammern; (2) «Plan before …» und «One package …» nach dem Punkt zu
    Issue und PR, «Fixtures …» und «Where the team …» am Ende von «Workflow»; (3) die Notebooks 04 (#18) und
    08 (#39) auch in die Tabelle, weil der One-Pager auf sie verweist, 20 statt 18 Zeilen; (4) der Hinweis zu
    Notebook 22 mit «getestet mit DuckDB `memory_limit = 6GB`», nicht «läuft mit 8 GB»; (5) Typ «Nachtrag:
    Werkzeugwahl»;
  - Lesen und Freigabe der Änderungen vor dem PR (schwagia);
  - die Annahme der beiden Punkte aus dem Review PR #76 (schwagia).
- **Review PR #76 (Hn1016):** Der Hinweis zu Notebook 22 nennt die geprüften Läufe statt «etwa 12 s»; in `AGENTS.md`
  wartet «Plan before …» auf das Go der Person, die am Paket arbeitet, nicht des Teams («Fixtures …» und «Where the
  team …» bleiben beim Team). Notebook 22 ist damit auf einem Rechner mit 8 GB geprüft (Hn1016, MacBook, 92 s,
  höchstens 2.7 GB). Damit ist der offene Punkt aus PR #72 (Prüfung: Lauf auf 8 GB stand aus) erledigt. Der Befund
  zu #71 bleibt unverändert.
- **Delegated:** Claude Code hat den Plan mit den offenen Punkten (Wortlaut, Stelle in `AGENTS.md`, Verweise des
  One-Pagers auf #18 und #39, Hinweis zu Notebook 22) geschrieben, die Zeilen in README und `AGENTS.md`, die
  Kopfzeile von `docs/assumptions.md` und diese Einträge entworfen und die Prüfungen ausgeführt: `ls` über alle Pfade
  der Tabelle, `uv run marimo check` über die Notebooks 20, 21 und 22, `uv run pytest`, `ruff check`,
  `ruff format --check`, `git diff --stat main`.

## 2026-12-06 — Entscheidung: Massnahmenarten und Zuordnung (Issue #77, vor der Analyse notiert)

Anlass: Issue #77 (schwagia, bearbeitet von Hn1016). Aufgabenstellung, Output: «kurzer Bericht mit den zehn
wichtigsten Abschnitten und einer Einschätzung, welche Art Massnahme dort infrage kommt». Leserin ist die Fahrplanung
(Entscheidung «Hauptleserin», Log 2026-12-04). Basis: die zehn Verstärker-Abschnitte aus Befund #53, Fenster «ganzer
Zeitraum», 1.8.2025 bis 31.7.2026. Alle Entscheide von Hn1016; Vorschläge des Agenten sind so markiert.

1. **Vier Arten Massnahme**, je Abschnitt genau eine, in dieser Reihenfolge geprüft (die erste, die zutrifft, gilt):
   1. **Nur relativ:** rohes Mittel ≤ 0 (`mittel_roh`, #53). Die Züge holen dort in Minuten gemessen auf, nur weniger
      als ein durchschnittlicher Abschnitt gleicher Soll-Fahrzeit. Massnahme: prüfen, ob hier weniger Fahrzeitreserve
      liegt als auf Abschnitten gleicher Soll-Fahrzeit; keine zusätzliche Zeit.
   2. **Fahrzeit und Haltezeit gemeinsam prüfen:** Halt A oder Halt B ist ein Halt-Verstärker im Fenster «ganzer
      Zeitraum» (Halte-Rangliste, #61). Die Haltezeit steht nicht in der Streckenverspätung (sie steckt in der
      Abfahrtsverspätung an A bzw. liegt nach der Ankunft an B); Halt und Abschnitt bauen aber beide Verspätung auf,
      und die Fahrplanung kann die Reserve in die Fahrzeit oder in die Haltezeit legen (Vorschlag des Agenten).
   3. **Fahrzeit oder Reserve nur in bestimmten Zeitfenstern prüfen:** Der Abschnitt ist in weniger als allen vier
      Tageszeitfenstern Verstärker (Morgenspitze, Tag, Abendspitze, Abend/Nacht; Fenster wie in #59). Die Massnahme
      nennt die Fenster, in denen er Verstärker ist.
   4. **Fahrzeit oder Reserve ganztags prüfen:** alle übrigen, also Verstärker in allen vier Tageszeitfenstern.
2. **Verstärker in einem Fenster** heisst `klasse = 'Verstärker'` in der Ranglistendatei für dieses Fenster. Ohne Wert
   im Fenster (zu wenige Fahrten oder Tage, #39) zählt als nicht Verstärker.
3. **Steigung als Voraussetzung, nicht als Regel:** Alle vier Arten setzen einen etwa konstanten Betrag pro Fahrt
   voraus. Bedingung: |Steigung| < 0.2 min pro Minute (Regression der Streckenverspätung auf die Abfahrtsverspätung
   an A, wie #53). Nach #53 erfüllen alle zehn das (−0.162 bis +0.007), die Steigung trennt die Abschnitte also nicht.
   Erfüllt einer sie im Notebook nicht, steht das im Befund, und die Zuordnung dieses Abschnitts geht ans Team zurück
   (Vorschlag des Agenten).
4. **Ohne die Einheit «Ankunft A → Ankunft B» (#55):** Sie steht in keiner Datei, nur in Notebook 14 und dort nur für
   die Absorber ausgegeben. Neu rechnen würde das Notebook etwa verdoppeln, und für Verstärker entscheidet sie keine
   der vier Arten. Abweichung vom Issue, im PR unter «Was vom Issue abweicht» (Vorschlag des Agenten).
5. **Belege je Zeile:** Mittel über Referenz und roh, Fahrten, Zuwachs, Steigung, Median der Soll-Fahrzeit
   (`scheduled_min` der Abschnittsdatei), Zahl der Tageszeitfenster als Verstärker und welche, Halt-Verstärker an A
   oder B, Befunde.
6. **Keine Minutenangabe und keine Wirkung:** Die Tabelle sagt, welche Art Massnahme die Fahrplanung prüft, nicht
   wie viel Zeit und nicht, was sie bringt (Nicht-Ziele Prognose und Ursachenanalyse, #48).

- **Alternativen:**
  - *Keine Art «Haltezeit», die zwei Abschnitte an Halt-Verstärkern nach Regel 3 oder 4:* verworfen, weil die
    Fahrplanung an Zürich Hardbrücke und Zürich Flughafen Halt und Abschnitt zusammen ansehen muss; sonst sagt der
    Bericht dort «Fahrzeit», obwohl der Halt daneben selbst Verstärker ist.
  - *Zeitfenster vor Haltezeit prüfen:* verworfen, weil die Haltezeit nur an zwei Abschnitten greift und schon aus
    #61 feststeht; die Fenster sollen über die übrigen entscheiden.

## 2026-12-06 — Hypothese: Massnahme je Top-10-Abschnitt (Issue #77, vor der Analyse notiert)

Basis: Ranglistendatei (`ranking_*.parquet`), Fenster «ganzer Zeitraum» und die vier Tageszeitfenster, Halte-Rangliste
und Abschnittsdatei, 1.8.2025 bis 31.7.2026; Regeln im Eintrag davor. Nicht angeschaut: die Klasse der Top 10 in den
einzelnen Tageszeitfenstern.

- **Erwartung (Hn1016, aus dem Issue):**
  - **(a) Ganztags:** Mindestens 7 der Top 10 sind in allen vier Tageszeitfenstern Verstärker (Regel 2 im Eintrag
    davor). Gezählt über alle zehn, unabhängig davon, welche Art Massnahme sie bekommen.
- **Rechenprobe (`assert` im Notebook):** Die zehn Abschnitte, ihre Fahrten und ihr Zuwachs (auf die Minute) sind
  dieselben wie in der Tabelle des Befunds #53.
- **Was schon bekannt ist:**
  - Befund #59: In jedem Tageszeitfenster stehen mindestens 8 der Top 10 auch in dessen Top 10; Zürich Stadelhofen →
    Uster steht in 7 der 10 Fenster auf Rang 11 bis 14. Die Top 10 eines Fensters zu verlassen heisst nicht, kein
    Verstärker mehr zu sein.
  - Aus #53 und #61 stehen vier Zuordnungen schon fest: Nur relativ für Zürich Stadelhofen → Stettbach (−0.35) und
    Zürich Stadelhofen → Uster (−0.01); Fahrzeit und Haltezeit für Zürich Oerlikon → Zürich Hardbrücke (B
    Halt-Verstärker) und Zürich Flughafen → Zürich Oerlikon (A Halt-Verstärker). Die Fenster entscheiden über die
    übrigen sechs.
- **Was die Prüfung kann:** (a) scheitert, wenn 4 oder mehr der Top 10 in mindestens einem Tageszeitfenster kein
  Verstärker sind. Das ist möglich: #59 zählt nur die Überschneidung der Top 10, und die fehlenden Abschnitte können
  je Fenster andere sein; in den Randzeiten (Abend/Nacht) haben die Abschnitte weniger Fahrten, und die Schwelle von
  0.25 min und das Intervall über 0 sind dort schwerer zu erreichen.
- **Nur beschrieben, nicht geprüft:** wie viele der sechs übrigen Abschnitte Art 3 und Art 4 bekommen; die
  Soll-Fahrzeit je Abschnitt; welche Fenster bei Art 3 fehlen.
- *Folge:*
  - Gehalten: Der Satz im Bericht (Teil 2) lautet «Die meisten Top-10-Abschnitte bauen in allen Tageszeiten
    Verspätung auf; die Massnahme gilt dort ganztags», mit der Tabelle. Höchstens 6 bekommen Art 4, weil vier schon
    Art 1 oder 2 haben; der Satz zählt darum die Fenster, nicht die Art.
  - Widerlegt: Der Satz nennt die Zeitfenster; die Mehrheit braucht eine Massnahme je Fenster. Die Erwartung wird
    nicht repariert.

## 2026-12-06 — Befund: Massnahme je Top-10-Abschnitt (Issue #77)

Notebook `notebooks/23_massnahmen.py`. Entscheidung und Hypothese vor dem Notebook gepusht (`1d45a8c`, Commit
12:09:22 am 2026-12-06). Basis: Ranglistendatei, Fenster «ganzer Zeitraum» und die vier Tageszeitfenster,
Halte-Rangliste und Abschnittsdatei, 1.8.2025 bis 31.7.2026.

| Prüfung | Ergebnis | Erwartung | gehalten |
|---|---|---|---|
| (a) Top 10, in allen vier Tageszeitfenstern Verstärker | 10 | ≥ 7 | ja |
| Voraussetzung: \|Steigung\| < 0.2 | 10 von 10 | 10 | ja |

- **Rechenprobe:** Die zehn Abschnitte, Fahrten und Zuwachs sind dieselben wie in der Tabelle des Befunds #53
  (`assert` im Notebook). Die Steigungen stimmen mit #53 überein (−0.162 bis +0.007).
- **(a) gehalten, mit Abstand:** Jeder der zehn ist in Morgenspitze, Tag, Abendspitze und Abend/Nacht Verstärker,
  auch Zürich Stadelhofen → Uster, der in #59 in 7 von 10 Fenstern nicht in der Top 10 stand. Rang in einem Fenster
  und Klasse sind also verschieden: Er fällt aus der Top 10, bleibt aber Verstärker. Art 3 («nur in Zeitfenstern»)
  bekommt darum kein Abschnitt.
- **Tabelle (Mittel pro Fahrt in min; Soll-Fahrzeit als Median in min):**

  | Rang | Abschnitt | Mittel ref. | Mittel roh | Steigung | Soll-Fahrzeit | Fenster | Halt-Verstärker | Art Massnahme | Belege |
  |---|---|---|---|---|---|---|---|---|---|
  | 1 | Zürich HB → Zürich Oerlikon | 0.94 | 0.18 | +0.002 | 5 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 2 | Zürich Oerlikon → Zürich Hardbrücke | 0.89 | 0.25 | −0.046 | 4 | 4 von 4 | B Zürich Hardbrücke | Fahrzeit und Haltezeit gemeinsam | #53, #61 |
  | 3 | Zürich Flughafen → Zürich Oerlikon | 0.82 | 0.09 | −0.040 | 4 | 4 von 4 | A Zürich Flughafen | Fahrzeit und Haltezeit gemeinsam | #53, #61 |
  | 4 | Effretikon → Dietlikon | 0.84 | 0.13 | −0.001 | 4 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 5 | Zürich HB → Zürich Wiedikon | 0.71 | 0.45 | +0.002 | 2 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 6 | Winterthur → Stettbach | 0.99 | 0.21 | +0.007 | 11 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 7 | Thalwil → Zürich Enge | 1.78 | 1.00 | −0.162 | 6 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 8 | Uster → Zürich Stadelhofen | 0.87 | 0.09 | −0.047 | 11 | 4 von 4 | – | Fahrzeit oder Reserve ganztags | #53, #59 |
  | 9 | Zürich Stadelhofen → Stettbach | 0.39 | −0.35 | −0.009 | 4 | 4 von 4 | – | Nur relativ | #53 |
  | 10 | Zürich Stadelhofen → Uster | 0.76 | −0.01 | −0.094 | 11 | 4 von 4 | – | Nur relativ | #53 |

- **Verteilung:** 6 × Fahrzeit oder Reserve ganztags, 2 × Fahrzeit und Haltezeit gemeinsam, 2 × Nur relativ,
  0 × nur in Zeitfenstern. Die vier Zuordnungen aus #53 und #61 (Hypothese, «Was schon bekannt ist») sind eingetreten;
  die Fenster haben die übrigen sechs alle zu «ganztags» gemacht.
- **Satz für den Bericht (Folge aus der Hypothese):** «Die zehn grössten Verstärker bauen in allen Tageszeiten
  Verspätung auf; die Massnahme gilt dort ganztags.» Bei sechs prüft die Fahrplanung Fahrzeit oder Reserve im
  Abschnitt, an Zürich Hardbrücke und Zürich Flughafen Fahrzeit und Haltezeit gemeinsam, bei Zürich Stadelhofen →
  Stettbach und → Uster, ob dort weniger Reserve liegt als auf Abschnitten gleicher Soll-Fahrzeit.
- **Grenzen:**
  - (a) war mit 10 von 10 weit über der Schwelle. Die Prüfung hätte scheitern können (Begründung in der Hypothese),
    sie trennt die Abschnitte hier aber nicht; die Art Massnahme entscheiden die Regeln 1 und 2.
  - Die Tageszeitfenster stehen in derselben Ranglistendatei wie die Rangliste, mit denselben Regeln; die Tagesmittel
    hängen zusammen (#48), das Intervall je Fenster ist darum eher zu schmal.
  - Die Art Massnahme ist eine Einordnung für die Prüfung durch die Fahrplanung, keine Empfehlung mit Minuten und
    keine Ursache (Entscheidung, Punkt 6).
- **One-Pager nachgeführt (Entscheid Hn1016, Abweichung vom Issue):** «Massnahme je Top-10-Eintrag» unter «Fertig»
  steht auf «erfüllt, ganztags (#77)», «Massnahmen» ist aus «Offen» gestrichen.
- **Nachtrag (Review PR #78, schwagia; Entscheid Hn1016):** Entscheidung und Hypothese bleiben, wie sie vor dem
  Notebook gepusht wurden; die Arten sind nach den Regeln zugeordnet und ändern sich nicht. Ergänzt sind der Text zu
  Art 1, ein Hinweis bei zwei Abschnitten und eine Korrektur.
  - **Korrektur zu Entscheidung, Punkt 4:** «dort nur für die Absorber ausgegeben» stimmt nicht ganz. Die Einheit
    «Ankunft A → Ankunft B» steht in #55 nur für die Absorber; die Einheiten, die an Zürich Hardbrücke und Zürich
    Wiedikon enden (Abfahrt A → Abfahrt B, mit deren Haltezeit), stehen dort auch, alle Verstärker (Log 2026-11-22,
    Befund #55, Absatz «Einheiten, die an Hardbrücke oder Wiedikon enden»).
  - **Hinweis bei V2 und V5 (Spalte `hinweis`, Zahlen aus #55):** Zürich Oerlikon → Zürich Hardbrücke ist als Einheit
    bis zur Abfahrt in Hardbrücke +1.15 min über Referenz, Zürich HB → Zürich Wiedikon bis zur Abfahrt in Wiedikon
    +0.87. Direkt danach sind die Abschnitte mit Wert Absorber (ab Hardbrücke → Zürich HB, → Zürich Altstetten,
    → Zürich Oerlikon; ab Wiedikon → Zürich Enge, → Zürich HB). Als «Ankunft A → Ankunft B» ist an Hardbrücke etwa
    die Hälfte dieses Abbaus Haltezeit, die wieder hereingeholt wird (−144'801 → −56'627 min), an Wiedikon etwa ein
    Fünftel (−90'810 → −72'718 min). Für die Fahrplanung heisst das: Die Reserve liegt dort eher hinter dem Halt als
    davor. Massnahme bei V2: Reserve vom Abschnitt nach Hardbrücke in den Abschnitt davor oder in die Haltezeit
    verschieben prüfen; bei V5: Reserve vom Abschnitt nach Wiedikon in den Abschnitt davor verschieben prüfen. Die Art
    bleibt (V2 «Fahrzeit und Haltezeit gemeinsam», V5 «ganztags»); der Hinweis sagt, woher die Zeit kommen kann.
  - **Text zu Art 1 (V9, V10):** statt «prüfen, ob hier weniger Fahrzeitreserve liegt als auf Abschnitten gleicher
    Soll-Fahrzeit» (das heisst «über Referenz» bei allen zehn) jetzt «Keine zusätzliche Zeit nötig, Priorität tief:
    Die Züge verlieren dort gemessen keine Zeit (roh −0.35 und −0.01 min), nur die Reserve ist kleiner als üblich».
  - **Grenze:** Das Muster «Verstärker vor dem Halt, Absorber danach» ist nur an Zürich Hardbrücke und Zürich
    Wiedikon angeschaut, weil #55 nur diese zwei Halte aufteilt. Ob es bei anderen Top-10-Abschnitten auch vorkommt,
    ist nicht geprüft (offen, neue Rechnung).
  - **KI-Einsatz:** Claude Code hat die Aussagen des Reviews gegen #55 geprüft (an Wiedikon ein Fünftel, nicht die
    Hälfte), den Weg ohne Änderung der Regeln vorgeschlagen, den Nachtrag und die Spalte `hinweis` geschrieben und das
    Notebook erneut ausgeführt; Entscheid Hn1016.

## 2026-12-06 — KI-Einsatz: Issue #77

- **Aufgabe:** je Top-10-Abschnitt eine Art Massnahme für die Fahrplanung, nach Regeln vor dem Notebook.
- **Mine:**
  - das Issue mit den vier Arten als Vorschlag und der Erwartung (a) (geschrieben von schwagia, bearbeitet von Hn1016);
  - die vier Entscheide nach dem Plan (Hn1016): Reihenfolge der Regeln (relativ, Haltezeit, Zeitfenster,
    ganztags); «Haltezeit» als «Fahrzeit und Haltezeit gemeinsam prüfen»; ohne die Einheit «Ankunft A → Ankunft B»;
    Steigung als Voraussetzung mit |Steigung| < 0.2;
  - Lesen und Freigabe der Entscheidung und Hypothese vor dem Push und der Änderungen vor dem PR (Hn1016).
- **Delegated:** Claude Code hat den Plan mit den offenen Punkten geschrieben (darunter, dass die Haltezeit nicht in
  der Streckenverspätung steht, und dass die Einheit aus #55 in keiner Datei liegt), Entscheidung, Hypothese,
  Befund und diesen Eintrag entworfen, `notebooks/23_massnahmen.py` geschrieben und ausgeführt (headless, etwa 5 s)
  und die README-Zeile ergänzt. Beim Entwurf der Hypothese korrigiert: Weil vier Abschnitte schon Art 1 oder 2 haben,
  können höchstens sechs «ganztags» als Art bekommen; der Satz für den Bericht zählt darum die Fenster, nicht die
  Art. Die Klasse der Top 10 je Tageszeitfenster wurde vor dem Push der Hypothese nicht angeschaut.

## 2026-12-10 — Entscheidung: Release-Kopie von data.sbb.ch und Nachbau aus einem frischen Clone (Issue #79, vor dem Nachbau notiert)

Anlass: Issue #79 (Hn1016, bearbeitet von schwagia). Richtlinien v3, Abschnitt 6 (nach `git clone` genügen
`uv sync` und die README-Befehle) und Abschnitt 9 (nicht erneut abrufbare Daten versioniert und gesichert). Im
One-Pager steht «Nachbau aus `git clone`: teilweise; … Bau aus Rohdaten ungeprüft». Entscheid 1 von Hn1016 (aus dem
Issue), Entscheide 2 bis 7 von schwagia am 2026-12-10 nach dem Plan von Claude Code; Vorschläge des Agenten sind so
markiert.

1. **Release, ganze Dateien, unverändert (Hn1016):** `linie-mit-betriebspunkten_2026-11-14.csv` und
   `zugzahlen_2026-11-14.csv` (Stand Befund #42, SHA-256 `497f0e22…` und `5da2d8bf…` in `data/raw/manifest.csv`)
   liegen seit 2026-12-08 im Release
   [`data-sbb-2026-11-14`](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/releases/tag/data-sbb-2026-11-14),
   wie die Haltestellen im Release `service-points-2026-10-05` (#26). Die Dateien lagen nur lokal bei Hn1016
   (`data/raw/` ist nicht in git); Hn1016 hat sie hochgeladen und die Prüfsummen nach dem Download geprüft.
   - *Begründung:* Ganze Dateien behalten die Prüfsumme des Befunds #42; die Notebooks 11 und 15 erkennen sie ohne
     Änderung. data.sbb.ch bietet nur den aktuellen Stand an. Ziff. 1 der Nutzungsbedingungen der SBB erlaubt die
     Publikation; Ziff. 4.1 (Bezugsort data.sbb.ch) steht in den Release-Notizen.
   - *Alternative:* ein Auszug wie bei den Haltestellen. Verworfen: andere Prüfsumme als im Befund #42, und die
     Notebooks müssten geändert werden.
2. **Prüfsumme in `period.py` (schwagia):** `SBB_DATA_DATE = "2026-11-14"` und `SBB_DATA_SHA256` (je Datensatz) in
   `src/sbb_delays/period.py`; ein Test prüft sie gegen `data/raw/manifest.csv`, wie bei den Haltestellen.
   - *Alternative (vom Agenten ergänzt):* die Prüfsumme zur Laufzeit aus dem Manifest lesen. Verworfen: Die Analyse
     hinge von einer Protokolldatei ab.
3. **`fetch_sbb_dataset` nimmt nur den festen Stand (schwagia):** Es gibt `<Datensatz>_2026-11-14.csv` in
   `data/raw/data_sbb/` zurück; fehlt die Datei, lädt es sie aus dem Release und prüft die Prüfsumme. Neuere lokale
   Stände werden nicht mehr bevorzugt, der aktuelle Stand von data.sbb.ch wird nicht mehr geladen. Vor dem Code
   geprüft (`grep` nach `SBB_DATA_URL`, `SBB_DATA_RAW`, `data_sbb` und den Dateinamen): Ausser
   `fetch_sbb_dataset` und seinen zwei Tests liest nichts die Dateien direkt; die Notebooks 11 und 15 rufen nur
   `fetch_sbb_dataset` auf.
4. **Abbruch bei anderer Prüfsumme (schwagia):** Weicht eine lokale Datei oder der Download ab, bricht
   `fetch_sbb_dataset` mit einer Meldung ab, wie `fetch_service_points`. Der Hinweis «Anderer Stand als im Befund
   #42» in den Notebooks 11 und 15 bleibt als zweite Sicherung.
5. **Zwei Tests ersetzt (schwagia):** `test_fetch_sbb_dataset_returns_the_newest_snapshot_without_download` und
   `test_fetch_sbb_dataset_downloads_a_dated_snapshot` legen das alte Verhalten fest (neuester lokaler Stand, sonst
   aktueller Stand von data.sbb.ch). Sie werden durch Tests ohne Netz zum Release ersetzt, im Stil der Tests zu den
   Haltestellen. Abweichung vom Issue, im PR unter «Was vom Issue abweicht».
6. **Clone des Branches (schwagia):** Der Nachbau klont `chore/issue-79-nachbau` mit `git clone --branch …` in einen
   leeren Ordner ausserhalb des bestehenden Checkouts (`~/nachbau-79`), weil `fetch_sbb_dataset` mit dem Release
   erst auf diesem Branch steht. Das ist eine Abweichung vom README-Befehl, kein Eingriff. Danach nur
   `uv sync --locked`, `uv run build` und die Notebooks 10, 11, 15, 18 und 20 headless (`marimo export html`).
   Gemessen: Laufzeit je Schritt und belegter Platz (`du -sh` von `data/raw`, `data/processed`, `.venv`). Vorher
   `df -h ~`, mindestens 25 GB frei, sonst kein Start.
7. **Vergleich mit Toleranz, vor dem Lauf festgelegt (schwagia):** siehe Erwartung (b) im nächsten Eintrag.
   - *Begründung:* Befund #64 zeigt Schwankungen in der 11. bis 16. Stelle bei parallelen Summen (polars, DuckDB).
     Ein exakter Vergleich der Gleitkommaspalten könnte darum ohne inhaltlichen Unterschied scheitern.

## 2026-12-10 — Hypothese: Nachbau aus einem frischen Clone (Issue #79, vor dem Nachbau notiert)

Basis: frischer Clone von `chore/issue-79-nachbau` in `~/nachbau-79` auf dem Mac von schwagia, Zeitraum 1.8.2025 bis
31.7.2026 (`period.py`). Vergleich gegen das Pre-Release
[`referenz-ranglisten-2025-08-2026-07`](https://github.com/Hn1016/DSP_SBB_Verspaetungsanalyse/releases/tag/referenz-ranglisten-2025-08-2026-07)
(Build von Hn1016, auf dem die Befunde gerechnet sind).

- **Erwartung (aus dem Issue, Entscheid schwagia):**
  - **(a) Ohne Eingriff:** Der frische Clone kommt mit den README-Befehlen (`uv sync --locked`, `uv run build`) bis
    zu den Ranglisten, ohne manuellen Zwischenschritt. Jeder nötige Eingriff steht mit Befehl und Grund im Befund.
  - **(b) Dieselben Ergebnisse:**
    - Dateinamen gleich: `ranking_2025-08_2026-07_b176f2ef.parquet` und
      `stop_ranking_2025-08_2026-07_b8f2387e.parquet` (gleiche Prüfsumme der Regeln). Die SHA-256 der Dateien
      (`3c3d72b2…`, `24c1fff2…`) werden berichtet; gleiche Bytes sind nicht verlangt.
    - Nach Sortierung über die Schlüsselspalten, beim Abschnitt `a_id`, `b_id`, `fenster_typ`, `fenster`, beim Halt
      `BPUIC`, `fenster_typ`, `fenster`: gleiche Zeilenzahl und gleiche Schlüssel; Text- und Ganzzahlspalten
      (Ids, Fenster, `fahrten`, `tage`, `klasse`, `rang`, `grund`) exakt gleich, leere Werte an denselben Stellen;
      Gleitkommaspalten (`mittel_roh`, `mittel_referenz`, `tagesmittel`, `ki_unten`, `ki_oben`, `zuwachs`) mit
      absoluter Abweichung höchstens 1e-9. Zusätzlich wird berichtet, ob `polars.DataFrame.equals` exakt hält.
    - 394 Abschnitte mit Wert, Anteil der Top 10 21.58 % (#53), 4 Halt-Verstärker (#61).
  - **(c) data.sbb.ch:** Die Notebooks 11 und 15 zeigen im frischen Clone «hat die Prüfsumme(n) des Befunds #42»,
    nicht «Anderer Stand als im Befund #42».
  - **Notebook 20** (zweiter Rechenweg) läuft im frischen Clone und zeigt die Zahlen des Befunds #64 (390 Abschnitte,
    Spearman 0.979; Luftlinie Top 3 3.72 / 3.56 / 4.53 km; Steigung −0.017 auf 7'738'519 Fahrten).
- **Was schon bekannt ist:** Im bestehenden Checkout von schwagia heissen die Dateien gleich wie im Pre-Release
  (`…_b176f2ef`, `…_b8f2387e`); die Regel-Dateien haben sich seither also nicht geändert. Gebaut wurde im
  bestehenden Checkout zuletzt mit Rohdaten, die am 2026-11-08 und 2026-11-10 geladen wurden (Manifest).
- **Was die Prüfung kann:**
  - (a) scheitert, wenn ein Archiv nicht abrufbar ist (die Archive von August 2025 könnten bei opentransportdata.swiss
    nicht mehr abrufbar sein), wenn ein Archiv eine andere Prüfsumme hat als im Manifest, wenn ein Release fehlt oder
    wenn der Build eine Datei braucht, die nur im bestehenden Checkout liegt.
  - (b) scheitert, wenn eine Regel-Datei anders ist (Dateiname), wenn der Anbieter ein Archiv nachträglich geändert
    hat, oder wenn eine Gleitkommaabweichung an einer Schwelle Klasse oder Rang kippt (Klasse und Rang sind exakt
    verlangt).
  - (c) scheitert, wenn `fetch_sbb_dataset` im frischen Clone nicht den Stand aus dem Release holt.
- **Was die Prüfung nicht kann:** Der Nachbau läuft auf demselben Mac wie die Entwicklung, mit demselben uv-Cache;
  `uv sync` ist darum schneller als auf einem fremden Rechner, und ein Fehler, der nur unter Windows oder Linux
  auftritt, bleibt unentdeckt. Daten aus einem bestehenden Checkout werden nicht verwendet.
- *Folge:*
  - Gehalten: Im One-Pager lautet die Zeile «Nachbau aus `git clone`: erfüllt auf macOS (#79); Windows nicht
    nachgebaut», mit Laufzeit und Platz im README.
  - Widerlegt: Der Befund nennt den Unterschied bzw. den Eingriff; das Team entscheidet. Die Erwartung wird nicht
    repariert, Regeln, Zeitraum und Ranglisten bleiben unverändert. Ein Eingriff, der Code am Build ändert, wird ein
    eigenes Issue.

## 2026-12-10 — KI-Einsatz: Issue #79 (Plan, Entscheidung und Hypothese)

- **Aufgabe:** Release-Kopie von data.sbb.ch in `fetch_sbb_dataset` einbinden und Nachbau aus einem frischen Clone.
- **Mine:**
  - das Issue mit Entscheid 1 und den Erwartungen (a) bis (c) (Hn1016), und der Ablauf in sechs Schritten mit Halt
    nach jedem Commit (schwagia);
  - die Entscheide 2 bis 7 nach dem Plan (schwagia): Prüfsumme in `period.py` mit Test gegen das Manifest; die zwei
    alten Tests zu `fetch_sbb_dataset` ersetzen; Abbruch bei anderer Prüfsumme, der Hinweis in den Notebooks bleibt
    als zweite Sicherung; nur der feste Stand, geprüft per `grep`; `--branch` als Abweichung, nicht als Eingriff;
    Vergleich (b) über die Schlüsselspalten mit Toleranz 1e-9 für Gleitkommaspalten und Bericht zu
    `DataFrame.equals`;
  - die Übernahme von zwei Vorschlägen des Agenten (schwagia): die SHA-256 der Ranglisten-Dateien nur berichten,
    gleiche Bytes nicht verlangen; `grund` zu den exakt gleichen Textspalten und leere Werte an denselben Stellen;
  - die Formulierung der Folge «gehalten» für den One-Pager: «erfüllt auf macOS (#79); Windows nicht nachgebaut»
    (schwagia, statt «ja» im Vorschlag des Agenten);
  - Lesen und Freigabe von Entscheidung und Hypothese vor dem Push (schwagia).
- **Delegated:** Claude Code hat Issue, Kommentar und Releases (über die GitHub-API, weil `gh` fehlt), README,
  `download.py` und die Tests gelesen und den Plan mit sieben offenen Punkten geschrieben: wo die Prüfsumme steht, die
  zwei widersprechenden Tests, Abbruch oder Hinweis bei anderer Prüfsumme, neuere lokale Stände, das Risiko
  paralleler Summen für `DataFrame.equals` (aus Befund #64), `--branch` und der PR-Entwurf als Text. Dazu hat Claude
  Code den `grep` aus Entscheid 3 ausgeführt, die Spalten der zwei Ranglisten-Dateien für die Schlüssel in (b)
  nachgeschaut und Entscheidung, Hypothese und diesen Eintrag entworfen. Drei Lücken hat Claude Code im Entwurf
  selbst gefüllt und zur Prüfung vorgelegt: gleiche Bytes der Ranglisten-Dateien nicht verlangt (eine Abweichung in
  der 16. Stelle ändert die Prüfsumme und widerspräche der Toleranz); `grund` exakt gleich und leere Werte an
  denselben Stellen; im One-Pager «ja» als Folge «gehalten» (von schwagia ersetzt, siehe «Mine»).

## 2026-12-10 — Nachtrag zur Hypothese: Toleranz für `zuwachs` (Issue #79, vor dem Vergleich des Nachbaus notiert)

Entscheid schwagia am 2026-12-10, nach einem Hinweis von Claude Code. Die Hypothese davor (Commit `be74906`) bleibt
stehen; dieser Nachtrag ändert nur die Toleranz für `zuwachs` in (b). Geschrieben, während `uv run build` im
Nachbau lief, bevor eine Datei des Nachbaus angeschaut oder verglichen wurde.

- **Anlass:** Probelauf des Vergleichsskripts am **bestehenden Checkout** von schwagia gegen die Referenz im
  Pre-Release, nicht am Nachbau. Die Dateinamen sind gleich (`…_b176f2ef`, Build 2026-11-14; `…_b8f2387e`, Build
  2026-12-01). Ergebnis:
  - Schlüssel, Ids, Fenster, `fahrten`, `tage`, `klasse`, `rang`, `grund` exakt gleich, leere Werte an denselben
    Stellen.
  - `mittel_roh`, `mittel_referenz`, `tagesmittel`, `ki_unten`, `ki_oben`: grösste Abweichung 1.2e-14 (Abschnitte)
    bzw. 3.0e-14 (Halte).
  - `zuwachs`: grösste Abweichung 1.5e-9 (Abschnitte, 4 Zeilen über 1e-9) bzw. 6.8e-9 (Halte, 125 Zeilen über 1e-9),
    bei Beträgen bis 88'031 bzw. 67'501 Minuten.
  - `DataFrame.equals` exakt: in beiden Dateien nein. SHA-256 in beiden Dateien verschieden (`cc2cac1b…` statt
    `3c3d72b2…`, `8ff61ef6…` statt `24c1fff2…`).
  - 394 Abschnitte mit Wert, Anteil der Top 10 21.58 %, 4 Halt-Verstärker.
- **Grund:** `zuwachs` ist eine Summe über alle Fahrten eines Abschnitts bzw. Halts. Die Abweichung liegt etwa in der
  13. gültigen Stelle, dieselbe Schwankung durch parallele Summen wie im Befund #64. Die absolute Toleranz 1e-9 ist
  für Summen bis 88'000 Minuten zu eng; schon zwei Builds desselben Codes auf demselben Rechner verfehlen sie
  (Fehler von schwagia beim Festlegen, laut schwagia).
- **Neu für `zuwachs`:** |a − b| ≤ 1e-9 + 1e-12 · |b| (wie `numpy.isclose`, atol 1e-9, rtol 1e-12; b ist die
  Referenz). Für alle anderen Gleitkommaspalten bleibt 1e-9 absolut. Text- und Ganzzahlspalten, `klasse` und `rang`
  bleiben exakt.
- **Weiterhin berichtet:** das ursprüngliche Kriterium (1e-9 absolut für alle Gleitkommaspalten) mit grösster
  Abweichung und Zahl der Zeilen darüber, `DataFrame.equals` und die SHA-256 beider Dateien.
- **Was die Prüfung kann:** Bei 88'031 Minuten erlaubt die neue Toleranz rund 9e-8 Minuten. Ein Unterschied von
  einer einzigen Fahrt oder einer Sekunde Verspätung ist um Grössenordnungen grösser und fällt weiter auf, ebenso
  jede andere Klasse oder jeder andere Rang.
- *Folge:* wie in der Hypothese davor.

## 2026-12-10 — KI-Einsatz: Nachtrag zur Hypothese (Issue #79)

- **Mine:** Entscheid, einen Nachtrag vor dem Vergleich zu schreiben statt (b) am Nachbau scheitern zu lassen, und
  die neue Toleranz für `zuwachs` (atol 1e-9, rtol 1e-12) sowie die Auflage, das ursprüngliche Kriterium,
  `DataFrame.equals` und die SHA-256 weiter zu berichten (schwagia).
- **Delegated:** Claude Code hat das Vergleichsskript geschrieben und vor dem Ende des Builds am bestehenden
  Checkout ausprobiert, die zu enge Toleranz gefunden, angehalten und die zwei Optionen vorgelegt, und diesen
  Nachtrag entworfen. Fehler von Claude Code dabei: In der Meldung an schwagia stand die SHA-256 der
  Abschnitts-Rangliste als «gleich», obwohl die Zeile in der gekürzten Ausgabe nicht zu sehen war; nachgeprüft vor
  dem Commit, beide Prüfsummen sind verschieden. Im Nachtrag steht der nachgeprüfte Wert.

## 2026-12-10 — Befund: Nachbau aus einem frischen Clone (Issue #79)

Erwartung in der Hypothese (Commit `be74906`, gepusht 12:14:35) und im Nachtrag zur Toleranz für `zuwachs` (Commit
`f53fcf3`, gepusht 12:23:12). Der Build lief ab 12:19:10, also schon vor dem Push des Nachtrags; verglichen wurde erst
nach dem Push (Build fertig 12:40:48). (a) und (c) gehalten, (b) nicht gehalten, Notebook 20 gehalten.

- **Umgebung:** Mac von schwagia (macOS, Apple Silicon), uv 0.13.6, 660 GiB frei (`df -h ~`). Leerer Ordner
  `~/nachbau-79`, `git clone --branch chore/issue-79-nachbau` (Abweichung vom README-Befehl, Entscheidung 6), Stand
  `3b8fc9e`. Keine Datei aus dem bestehenden Checkout verwendet.
- **Laufzeit und Platz:**

  | Schritt | Dauer |
  |---|---|
  | `git clone` | 1 s |
  | `uv sync --locked` (uv-Cache des Rechners gefüllt) | 0.3 s |
  | `uv run build` gesamt | 21 min 38 s |
  | – `download` (12 Archive, Haltestellen aus dem Release) | 7 min 18 s |
  | – `load` (365 Tagesdateien) | 13 min 39 s |
  | – `sections` / `ranking` / `stop_ranking` | 26 s / 2 s / 13 s |
  | Notebooks 10, 11, 15, 18, 20 (`marimo export html`) | 2 bis 6 s je Notebook |

  Belegt: `data/raw` 15 GB, `data/processed` 1.5 GB, `.venv` 0.9 GB, zusammen rund 17.4 GB. Höchster Arbeitsspeicher
  eines Prozesses (maximum resident set size, `/usr/bin/time -l`) 13.0 GB.
- **(a) Ohne Eingriff: gehalten.** Kein Eingriff, kein Befehl ausser den README-Befehlen. Alle 12 Archive waren
  abrufbar, auch die von August 2025; der Build meldet keinen fehlenden Kalendertag. `data/raw/manifest.csv` bleibt
  unverändert (`git status` im Clone leer). Zwei Warnungen, beide ohne Folge: uv meldet, dass
  `build_system.requires` (`uv-build>=0.10.10,<0.11.0`) uv 0.13.6 nicht enthält; und `VIRTUAL_ENV` aus der Shell des
  Agenten zeigte auf die `.venv` des bestehenden Checkouts, was uv ignoriert hat (für die Notebooks zurückgesetzt).
- **(b) Dieselben Ergebnisse: nicht gehalten**, an `zuwachs`.
  - Dateinamen gleich: `ranking_2025-08_2026-07_b176f2ef.parquet`, `stop_ranking_2025-08_2026-07_b8f2387e.parquet`
    (auch `sections_…_a62f7773`).
  - Schlüssel, Ids, Fenster, `fahrten`, `tage`, `klasse`, `rang`, `grund` exakt gleich (6812 bzw. 1976 Zeilen, leere
    Werte an denselben Stellen). `mittel_roh`, `mittel_referenz`, `tagesmittel`, `ki_unten`, `ki_oben` höchstens
    1.3e-14 (Abschnitte) bzw. 3.1e-14 (Halte) verschieden.
  - `zuwachs`, ursprüngliches Kriterium (1e-9 absolut): 9 Zeilen darüber, höchstens 1.6e-9 (Abschnitte); 136 Zeilen,
    höchstens 7.2e-9 (Halte).
  - `zuwachs`, Kriterium aus dem Nachtrag (1e-9 + 1e-12 · |b|): 1 Zeile darüber, 1.26-mal das Erlaubte
    (Abschnitte, Zürich HB → 8503003, ganzer Zeitraum, 127'689 Fahrten, `zuwachs` −264.72); 4 Zeilen, bis 1.52-mal
    das Erlaubte (Halte). Alle fünf sind neutral.
  - `DataFrame.equals` exakt: in beiden Dateien nein. SHA-256 verschieden: `3ccc3f0d…` statt `3c3d72b2…`
    (Abschnitte), `3df891c1…` statt `24c1fff2…` (Halte).
  - 394 Abschnitte mit Wert, Anteil der Top 10 21.58 %, dieselben 4 Halt-Verstärker (BPUIC 8502186, 8502208,
    8503016, 8503020).
  - *Beobachtung:* `zuwachs` ist eine Summe über alle Fahrten (`ranking.py`, `sum(sum_ref)`). Der Rundungsfehler
    wächst mit der Zahl der Fahrten, nicht mit dem Betrag von `zuwachs`, der klein sein kann, wenn sich positive und
    negative Werte aufheben. Abweichung geteilt durch die Fahrten: 1.2e-14 bis 3.1e-14 in allen fünf Zeilen, gleich
    gross wie die Abweichung von `mittel_referenz`. Eine Toleranz relativ zu |b| trifft diese Zeilen nicht.
  - *Lehre (schwagia):* Die Toleranz für `zuwachs` hätte an die Zahl der Fahrten gebunden sein müssen; die zweite
    Fehleinschätzung von schwagia bei dieser Toleranz. Kein zweiter Nachtrag zur Hypothese.
- **(c) data.sbb.ch: gehalten.** `fetch_sbb_dataset` hat beide Dateien aus dem Release geladen, SHA-256 `497f0e22…`
  und `5da2d8bf…`. Notebook 11: «Die geladenen Datensätze haben die Prüfsummen des Befunds #42»; Notebook 15:
  «`linie-mit-betriebspunkten` hat die Prüfsumme des Befunds #42». Die Tabelle aus #42 kommt gleich heraus (Länge
  275/2/117, Zugzahl 340/4/50).
- **Notebook 20: gehalten.** 390 Abschnitte, Spearman 0.979 (ungerundet 0.97880), auch aus der Abschnittsdatei;
  Luftlinie 3.72 / 3.56 / 4.53 km, pyproj −0.5 / +3.1 / +0.6 m; Steigung −0.017 auf 7'738'519 Fahrten. Spalte
  «wie_original» überall wahr.
- **Übrige Notebooks:** 10 hält (a), (b), (c) wie im Befund #38; 15 hält (1) bis (4b) mit 0.959, 0.988, 21.58 %,
  3, −0.0824, −0.0166, 10; 18 hält (a) und (b) wie im Befund #61 (152 Halte, 0 Abweichungen, 5, 10). Keine Zelle mit
  Fehler.
- **Was die Prüfung nicht absichert:** Der Nachbau lief auf dem Rechner, auf dem entwickelt wird, mit gefülltem
  uv-Cache; die Zeit für `uv sync` auf einem fremden Rechner ist nicht gemessen, Windows und Linux nicht geprüft.
  Arbeitsspeicher: höchstens 13 GB (maximum resident set size) auf einem Mac mit 24 GB, DuckDB nimmt, was frei ist;
  die Referenz-Ranglisten sind auf einem Rechner mit 8 GB in Schritten gebaut (Hn1016: `load` monatsweise, dann
  `build_sections`, `build_ranking`); ein ganzer `uv run build` mit 8 GB ist nicht geprüft (Review PR #80).
- **Für das Review (Hn1016):** Die zwei Ranglisten aus dem Nachbau liegen bei schwagia bereit (SHA-256
  `3ccc3f0d39bf5a47f8ac0d6a41714a6bb8978512eef9915adb0ceeaa61fa453e` und
  `3df891c1e30c6143dda046b08222b0377009d3a9277c5f76fd22c23c51909ba3`); schwagia legt das Pre-Release an.
- *Folge:* siehe nächster Eintrag.

## 2026-12-10 — Entscheidung: Nachbau (Issue #79)

Entscheid schwagia am 2026-12-10, zur Bestätigung durch Hn1016 im Review.

- **Der Nachbau gilt als erfüllt auf macOS**, weil Klasse und Rang in beiden Ranglisten exakt gleich sind und die
  Abweichungen in `zuwachs` je Fahrt bei 1e-14 liegen. Die Erwartung (b) bleibt als nicht gehalten stehen; sie wird
  nicht nachträglich angepasst.
- **One-Pager:** «Nachbau aus `git clone`: erfüllt auf macOS (#79); Windows nicht nachgebaut», wie in der Folge
  «gehalten» der Hypothese vorgesehen. «Release-Kopie von data.sbb.ch» unter «Offen» gestrichen (erledigt mit dem
  Release `data-sbb-2026-11-14`; Vorschlag des Agenten).
- *Alternative:* «teilweise» stehen lassen, weil (b) nicht gehalten ist. Verworfen: Kein Satz im Bericht hängt an
  der 11. Stelle von `zuwachs`; Klassen, Ränge und alle Kennzahlen kommen gleich heraus.

## 2026-12-10 — KI-Einsatz: Issue #79 (Nachbau und Befund)

- **Aufgabe:** Code und Test für `fetch_sbb_dataset`, Nachbau, Vergleich, Befund und Dokumentation.
- **Mine:**
  - Freigabe von Code und Test vor dem Push und die Pushes nach jedem Schritt (schwagia);
  - nach dem Vergleich: (b) als «nicht gehalten» berichten, kein zweiter Nachtrag, die Lehre zur Toleranz, und die
    Entscheidung «Nachbau erfüllt auf macOS» mit der One-Pager-Zeile (schwagia);
  - das Pre-Release mit den Ranglisten aus dem Nachbau legt schwagia selbst an.
- **Delegated:** Claude Code hat `fetch_sbb_dataset`, die Konstanten in `period.py` und die Tests geschrieben, den
  Clone, `uv sync --locked` und `uv run build` mit Zeitmessung ausgeführt, die Referenz aus dem Pre-Release geladen
  und ihre Prüfsummen geprüft, das Vergleichsskript geschrieben und ausgeführt, die Notebooks headless laufen lassen
  und ihre Ausgaben ausgelesen, bei der Abweichung in (b) angehalten und die fünf Zeilen samt Erklärung (Fehler
  wächst mit der Zahl der Fahrten) vorgelegt, und Befund, Entscheidung, README, One-Pager und diesen Eintrag
  entworfen. Das Vergleichsskript liegt nicht im Repository. Mit Vorschlag des Agenten, nicht ausdrücklich verlangt:
  «Release-Kopie von data.sbb.ch» unter «Offen» im One-Pager gestrichen.

## 2026-12-10 — KI-Einsatz: Review PR #80 (Issue #79)

- **Aufgabe:** zwei Punkte aus dem Review von Hn1016 zu PR #80 übernehmen.
- **Mine:**
  - Annahme beider Review-Punkte (schwagia): Satz zum Arbeitsspeicher in README und Befund; Zusatz zu (b) in der
    One-Pager-Zeile «Nachbau aus `git clone`»;
  - der Zusatz im One-Pager steht in einem eigenen Commit (nur `docs/one-pager.md`), damit er sich mit einem Revert
    zurücknehmen lässt (schwagia);
  - Übernahme der kürzeren Fassung von Hn1016 in einem neuen Commit statt eines Reverts (schwagia);
  - das Render-Skript für die Prüfung auf eine Seite kommt mit dem Bericht-Issue ins Repository (Absprache schwagia
    mit Hn1016).
- **Fund «Review PR #80 (Hn1016)»:**
  - (b) unabhängig nachgerechnet, mit eigenem Vergleichsskript gegen seinen Build, nach den Schlüsseln der
    Hypothese sortiert: Schema, Schlüssel, `fahrten`, `tage`, `klasse`, `rang`, `grund` exakt gleich (6812 bzw. 1976
    Zeilen), leere Werte an denselben Stellen; `zuwachs` über 1e-9: 9 Zeilen, höchstens 1.6e-9 (Abschnitte), 136
    Zeilen, höchstens 7.2e-9 (Halte); je Fahrt höchstens 1.3e-14 bzw. 3.1e-14; übrige Gleitkommaspalten höchstens
    1.3e-14 bzw. 3.1e-14. Die Prüfsummen aus `SHA256SUMS.txt` des Pre-Release `nachbau-79-ranglisten` stimmen.
  - (c) im frischen Clone des Branches (Processed-Dateien und Haltestellen von seinem Build verlinkt,
    `data/raw/data_sbb/` leer): `fetch_sbb_dataset` lädt beide Dateien aus dem Release (`497f0e22…`, `5da2d8bf…`),
    `manifest.csv` bleibt unverändert; Notebook 11 und 15 melden die Prüfsumme des Befunds #42. `uv run pytest` im
    Clone 95 passed, 30 skipped (ohne Daten), ruff grün.
  - Entscheidung «Nachbau» bestätigt: erfüllt auf macOS, (b) bleibt als nicht gehalten stehen.
  - Arbeitsspeicher: Seine Referenz-Ranglisten sind auf einem MacBook mit 8 GB in Schritten gebaut (`load`
    monatsweise, dann `build_sections()`, `build_ranking()`); 13 GB auf dem Mac von schwagia heisst eher «DuckDB nimmt,
    was frei ist». RAM des Macs von schwagia mit `sysctl hw.memsize` nachgesehen: 24 GB.
- **Fund von Claude Code:** Die Prüfung «eine Seite» aus PR #74 ist ohne dessen Skript nicht nachbaubar. Der PR nennt
  nur das Vorgehen (python-markdown nach HTML, Chrome headless nach PDF, A4, Rand 1.5 cm, 9 pt Helvetica, Seitenzahl
  mit pypdf). Ein Rendering nach dieser Beschreibung ergibt schon für den One-Pager aus dem Merge von PR #74
  (`4462999`) zwei Seiten, ebenso für `main` und diesen Branch mit und ohne Zusatz. Das Skript liegt nicht im
  Repository.
- **Prüfung auf eine Seite (Hn1016, mit seinem Befehl aus PR #74):** `b9f2aeb` (Zusatz mit «Summen je Fahrt um
  1e-14 verschieden») ergibt zwei Seiten, die Zeile «Offen» steht auf Seite 2; `8801dc1` eine Seite. Seine kürzere
  Fassung «**erfüllt auf macOS** (#79), Klassen und Ränge gleich; Windows nicht nachgebaut» passt auf eine Seite
  (von ihm geprüft). Die Summen je Fahrt stehen nur im Befund.
- **Delegated:** Claude Code hat die Kommentare zu PR #80 über die GitHub-API gelesen, die Sätze eingefügt, den
  One-Pager nach der Beschreibung aus PR #74 gerendert (Skript im Scratchpad, nicht im Repository) und diesen
  Eintrag entworfen.

## 2026-12-16 — Entscheidung: Abschlussbericht, Auswahl und Darstellung (Issue #81, vor dem Schreiben der Teile notiert)

Entscheide schwagia am 2026-12-16 nach dem Plan des Agenten; zur Bestätigung durch Hn1016 im Review. Quelle der Teile
2 bis 5: `docs/bericht/02_antwort.md` bis `05_offenes.md`; Seite 1 ist `docs/one-pager.md`, unverändert.

1. **Die eine Prüfung in Teil 2 ist #48** (Stabilität über den Fahrplanwechsel, Erwartung und Ergebnis aus dem
   Befund #48). Teil 2 beantwortet die Entscheidungsfrage (welche Abschnitte, wie stabil), und #48 hätte «diese zehn»
   kippen können. Der Satz verbindet Antwort und Massnahme: «Die zehn grössten Verstärker erklären 21.58 % des
   positiven Zuwachses über Referenz (gemessen 11.93 %, #53); ihre Reihenfolge hält über den Fahrplanwechsel (#48);
   sie bauen in allen Tageszeiten auf, die Massnahme gilt dort ganztags (#77).» #77 (a) bekommt eine eigene kurze
   Zeile unter der Tabelle. Die übrigen Prüfungen aus Kapitel 9 (Baseline, Permutation, Placebo, Rechenprobe,
   Stabilität) je eine Zeile, beim Placebo, warum keine gemacht wurde.
   - *Alternative (Vorschlag des Agenten):* #77 (a) als die eine Prüfung, weil die Hypothese #77 den Satz für Teil 2
     festlegt («Die zehn grössten Verstärker bauen in allen Tageszeiten Verspätung auf; die Massnahme gilt dort
     ganztags»). Verworfen: Dieser Satz beantwortet nur die Massnahme, nicht die Frage, und (a) trennte die
     Abschnitte mit 10 von 10 nicht (Befund #77, «Grenzen»).
2. **Regel für Teil 3 (Hypothesen):** Tabelle mit Hypothese, Erwartung, Befund, gehalten, Entscheidung, in
   Stichworten, zusammengestellt aus den 30 Hypothesen-Einträgen im Log (mit Nachträgen), je Issue eine Zeile. Eine
   eigene Zeile bekommt jede Hypothese mit mindestens einem nicht gehaltenen Teil (mindestens Annahme 7/#18, #46 (b),
   #55 (b), #69 (b), #79 (b)) und jede Prüfung einer zentralen Zahl (#48, #53, #61, #64, #71, #77). Die übrigen
   (#33, #36, #38, #54, #63, #66) stehen gesammelt in einer Zeile mit Verweis. Reicht eine Seite nicht, kommen die
   vollständig gehaltenen Prüfungen #53, #61, #64 und #71 in die Sammelzeile; die Zeilen mit nicht gehaltenen Teilen
   bleiben alle. Ziel ist eine Seite; harte Grenze sind die vier Seiten der Teile 2 bis 5.
3. **Teil 5 (Offenes):** die Punkte aus dem Issue und #28 («Frage an den Betreuer unbeantwortet, Issue geschlossen»,
   zusammen mit «Auslegung nicht rechtlich geprüft», README). Wo das Log nicht sagt, welche Daten ein Punkt bräuchte,
   schlägt der Agent sie in einem eigenen Eintrag vor, markiert «Vorschlag des Agenten, zu bestätigen»; schwagia
   bestätigt jeden Punkt einzeln, erst dann steht er im Bericht.
4. **Namen:** Absorber und Verstärker im Bericht nur mit Namen, nie «A7» oder «V2» (A7 ist in #69/#71 ein Absorber);
   Annahmen als «Annahme N» (Regel aus Review PR #74).
5. **Schrift und Satz:** One-Pager 9 pt wie in PR #74, Teile 2 bis 5 10 pt; Helvetica, Zeilenabstand 1.3, A4, Rand
   1.5 cm. Die Teile 2 bis 5 laufen fortlaufend; ein Seitenumbruch nur nach dem One-Pager.
   - *Begründung Zeilenabstand:* PR #74 nannte keinen. Probe des Agenten mit dem One-Pager auf `main` (`10528fd`):
     1.25 und 1.3 ergeben eine Seite, 1.35 und 1.4 zwei. Das erklärt, warum ein Rendering nach der Beschreibung aus
     PR #74 zwei Seiten ergab (KI-Einsatz Review PR #80). Mit 1.3 fest im Skript ist die Prüfung nachbaubar.
   - *Alternative:* jeder Teil auf einer neuen Seite. Verworfen, weil die halbseitigen Teile 2 und 5 dann je eine
     ganze Seite brauchen und bis zur Grenze kein Spielraum bleibt.
6. **Render-Werkzeug:** `uv run bericht` (`src/sbb_delays/bericht.py`, Eintrag in `[project.scripts]` wie
   `uv run build`): python-markdown nach HTML, Chrome headless nach PDF, pypdf fügt One-Pager und Teile zusammen und
   zählt die Seiten. Gibt die Seiten des One-Pagers, den Seitenbereich je Teil und die Gesamtzahl aus und bricht ab,
   wenn der One-Pager mehr als eine oder der Bericht mehr als fünf Seiten hat. Chrome aus `CHROME_PATH`, sonst der
   macOS-Standardpfad, sonst `google-chrome`, `chromium` oder `chrome` im `PATH`. `markdown` und `pypdf` in der
   Gruppe dev (`uv add --group dev`).
   - *Alternative:* pandoc. Verworfen wie in PR #74: lokal nicht installiert, und die Prüfung auf eine Seite war mit
     Chrome gemacht.
   - *Grenze:* Der Seitenbereich je Teil reicht bis zur Seite, auf der der nächste Teil beginnt. Unter Windows nicht
     geprüft.
- **Umfang:** Ein PR über 200 Zeilen, wie im Issue vorgesehen; Begründung im PR.

## 2026-12-16 — Vorschlag: Datenbedarf je offenem Punkt (Issue #81, Bericht Teil 5)

Vorschlag des Agenten, zu bestätigen (Entscheidung «Abschlussbericht», Punkt 3). Für die meisten Punkte nennt das Log
nicht, welche Daten sie bräuchten. Erst nach der Bestätigung durch schwagia, Punkt für Punkt, steht der Text im
Bericht. «Keine neuen Daten» heisst: Die Rechnung geht mit den Dateien aus `uv run build`.

**Bestätigt (schwagia, 2026-12-16): Punkte 1 bis 9, wie vorgeschlagen; im Bericht in Stichworten.**

1. **Annahme 5, gleicher Weg** (hoch, offen; Log 2026-10-06, H2; Befund #30: Häufung im Mai und Juni 2026 bei
   Zürich Flughafen). Bräuchte den gefahrenen Laufweg je Fahrt über die Betriebspunkte zwischen den Halten oder die
   Umleitungen je Tag; die IstDaten nennen nur Halte. Vorschlag des Agenten, zu bestätigen.
2. **Annahme 1, echte Messung** (hoch, offen; Log 2026-10-06, H5: nur Plausibilität). Bräuchte je Zeit die Art der
   Erfassung (gemessen oder ergänzt) vom Anbieter, oder eine unabhängige Messung an einigen Halten als Vergleich.
   Vorschlag des Agenten, zu bestätigen.
3. **Annahme 8, Haltezeit-Klasse 0** (offen; Befund #46, #61). Bräuchte die geplante Haltezeit genauer als auf die
   Minute, etwa aus dem Betriebsfahrplan; die IstDaten haben Soll-Zeiten nur in Minuten. Vorschlag des Agenten, zu
   bestätigen.
4. **Stabilität der Halte** (One-Pager, «Fertig»: nicht geprüft). Keine neuen Daten: dieselbe Prüfung wie #48 und
   #59 auf der Ranglistendatei der Halte, die die Fenster schon enthält (#61). Vorschlag des Agenten, zu bestätigen.
5. **Kennzahlen der Absorber-Top-10** (One-Pager, «Offen»). Keine neuen Daten: dieselben Kennzahlen wie #53 für die
   Absorber. Vorschlag des Agenten, zu bestätigen.
6. **«Reserve hinter dem Halt» nur an Zürich Hardbrücke und Zürich Wiedikon** (#77, Nachtrag). Keine neuen Daten:
   die Einheit aus #55 für die Halte an allen Top-10-Abschnitten. Vorschlag des Agenten, zu bestätigen.
7. **Uerikon → Feldbach als Grenzfall** (#71, Nachtrag Review PR #72). Keine neuen Daten: D auf diesem Abschnitt
   selbst messen wie für Zürich Hardbrücke → Zürich Oerlikon in #71; ganze Ausfälle erfasst D nicht. Vorschlag des
   Agenten, zu bestätigen.
8. **Nachbau unter Windows, ganzer `uv run build` mit 8 GB** (#79, README). Keine Daten: ein Lauf auf einem Rechner
   mit Windows bzw. mit 8 GB. Vorschlag des Agenten, zu bestätigen.
9. **Nutzungsbedingungen und Release der Haltestellen** (README: Auslegung nicht rechtlich geprüft; #28: Frage an den
   Betreuer unbeantwortet, Issue geschlossen). Keine Daten: eine Antwort des Betreuers oder des Anbieters, oder eine
   rechtliche Prüfung. Vorschlag des Agenten, zu bestätigen.

## 2026-12-16 — Entscheidung: Placebo im Bericht (Issue #81)

- **Entscheidung (schwagia):** Teil 2 nennt die Placebo-Prüfung als nicht gemacht: «Im Netz gibt es keinen
  Abschnitt, auf dem sicher kein Effekt sein kann; ob das Muster zufällig entsteht, deckt die Vertauschung in #48
  ab.» Das Log enthielt bis dahin keine Begründung (Fund des Agenten beim Schreiben von Teil 2).

## 2026-12-18 — Beiträge je Person auf GitHub (Issue #81)

Stand 2026-12-18. Quelle: GitHub-Suche im Repository, von schwagia im Browser geprüft. Verwendet in Teil 4 des
Berichts (Tabelle «Beiträge je Person»).

| Abfrage | schwagia | Hn1016 | hasan8953 |
|---|---|---|---|
| eigene PRs gemergt (`is:pr author:X is:merged`) | 15 | 20 | 6 |
| PRs anderer mit Review (`is:pr reviewed-by:X -author:X`) | 22 | 19 | 1 |
| Issues geschrieben (`is:issue author:X`) | 22 | 17 | 0 |

- Die Review von hasan8953 ist ein Kommentar nach dem Merge auf PR #49.
- Inhalt der Issues #63 und #66 laut KI-Einsatz von schwagia, eröffnet von Hn1016.
- Die Zahlen zeigen nur, was auf GitHub sichtbar ist; der Code stammt grösstenteils vom Agenten, Besprechungen sind
  nicht gezählt.

## 2026-12-18 — KI-Einsatz: Issue #81

- **Aufgabe:** Abschlussbericht `docs/bericht.pdf` aus `docs/one-pager.md` und `docs/bericht/02_antwort.md` bis
  `05_offenes.md` zusammenstellen, mit einem Render-Befehl, der die Seiten zählt.
- **Mine (schwagia):**
  - die Vorgaben zum Plan (Dateien, Render-Weg, 9 und 10 pt, Inhalt je Teil, «Annahme N», keine neue Zahl) und die
    Entscheide nach dem Plan (Log 2026-12-16, «Entscheidung: Abschlussbericht»): die eine Prüfung in Teil 2 ist #48,
    mit dem Satz aus Antwort und Massnahme; die Regel für Teil 3; Teile 2 bis 5 fortlaufend; Namen statt «A7»/«V2»;
    #28 als «Frage an den Betreuer unbeantwortet»; ein PR;
  - Schriftgrösse und Zeilenabstand 1.3 (Probe des Agenten);
  - die Begründung zum Placebo (Log 2026-12-16, «Entscheidung: Placebo im Bericht»);
  - die Bestätigung des Datenbedarfs 1 bis 9 (Log 2026-12-16, «Vorschlag: Datenbedarf je offenem Punkt»);
  - die Tabelle «Beiträge je Person» mit Prüfung der Zahlen im Browser (Log 2026-12-18);
  - der eigene Absatz in Teil 4;
  - die Kürzungen für 5 Seiten: Teil 2 ohne Zeile «Permutation» und Spalte «Quelle», kürzere Legende; Teil 4 ohne
    den Punkt «Erwartungen vor dem Lauf»; Teil 5 kürzere Zeilen «Nachbau» und «Nutzungsbedingungen»; zwei Sätze im
    eigenen Absatz zusammengezogen.
- **Delegated:**
  - Claude Code hat den Plan mit den offenen Punkten geschrieben, das Render-Skript `uv run bericht`
    (`src/sbb_delays/bericht.py`) mit Test und README-Zeile, die Teile 2, 3 und 5 und die Abschnitte von Teil 4 ohne
    die Absätze aus den Einträgen im Log zusammengestellt, die Einträge zum Bericht entworfen und nach jedem Teil die
    Seiten gezählt, auch mit drei Probe-Absätzen.
  - Die Absätze von Hn1016 und hasan8953: Inhalt von der jeweiligen Person, von schwagia mit Hilfe von Claude (Chat)
    gekürzt und sprachlich überarbeitet, Endfassungen am 2026-12-18 bestätigt (WhatsApp). Der Fehler «merkte ich»
    im Absatz von hasan8953 kam aus der Überarbeitung; Claude Code hat ihn beim Abgleich mit dem Log gefunden
    (Nachtrag zur Hypothese #64: Anlass war das Review von Hn1016 in PR #68).
  - Satz zu Annahme 7 im Absatz Hn1016 nach dem Review geändert, Wortlaut von Hn1016 (Review PR #82).
- **Funde von Claude Code beim Abgleich mit dem Log:** Die Beschreibung aus PR #74 legt keinen Zeilenabstand fest
  (1.35 ergibt zwei Seiten); für das Placebo stand keine Begründung im Log; im Log von #23 kam die Mindestzahl des
  zweiten Laufs aus #32, nicht aus #23; die Erwartungen je Person stimmten nicht überall mit «Mine» überein; die
  Zahlen im ersten Absatz von schwagia hatten keine Quelle (daraus der Eintrag «Beiträge je Person»).
- **Prüfung:** `uv run bericht` meldet One-Pager 1 Seite, gesamt 5 Seiten; `uv run pytest`, `ruff check` und
  `ruff format --check` grün. Nicht geprüft: das Skript unter Windows. Jede Zahl in Teil 2 und jede Zeile in Teil 3
  prüft Hn1016 im Review gegen die Quelle (Issue #81).
- **Übernommen/verworfen:** Verworfen (schwagia): #77 (a) als die eine Prüfung in Teil 2 (Vorschlag des Agenten);
  übernommen: Zeilenabstand 1.3, Teile 2 bis 5 fortlaufend, Datenbedarf als Vorschlag im Log.
