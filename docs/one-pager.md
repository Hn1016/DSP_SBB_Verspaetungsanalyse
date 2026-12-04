# One-Pager: Wo entstehen und wo verschwinden Verspätungen im Schweizer Bahnnetz?

Stand 2026-12-04, nach Befund #71. «#N» = Befund zu Issue N in `docs/log.md`. «über Referenz» = Minuten über dem
Mittel der Zürcher Abschnitte gleicher Soll-Fahrzeit bzw. Halte gleicher Soll-Haltezeit; «gemessen» = Minuten aus den
IstDaten.

## Antwort

- **Wo:** Im Kanton Zürich (1.8.2025 bis 31.7.2026, 394 Abschnitte mit Wert) erklären die zehn grössten
  Verstärker-Abschnitte 21.58 % des positiven Verspätungszuwachses über Referenz, gemessen 11.93 % (#53). Vorne:
  Zürich HB → Zürich Oerlikon, Zürich Oerlikon → Zürich Hardbrücke, Zürich Flughafen → Zürich Oerlikon, mit 0.82 bis
  0.94 min pro Fahrt über Referenz (#53).
- **Wie:** Sie addieren einen etwa konstanten Betrag pro Fahrt, keine proportionale Verstärkung: Steigung auf die
  eingehende Verspätung −0.16 bis +0.01 min pro Minute (#53).
- **Stabilität:** Die Reihenfolge hält über den Fahrplanwechsel (Spearman 0.979, 9 der Top 10 in beiden Fahrplänen,
  #48) und über Tageszeit, Wochentag und Jahreszeit (mindestens 0.974 und 8 der Top 10, #59).
- **Ursache:** Warum diese Abschnitte Verspätung aufbauen, zeigen die Daten nicht (#48).
- **Absorber:** 124, vorne Zürich Hardbrücke → Zürich HB, −0.68 min pro Fahrt über Referenz (#38, #53), teils
  Haltezeit (#55).
- **Halte:** 4 von 152 Halten sind Verstärker (Zürich Hardbrücke, Zürich Flughafen, Dietikon Stoffelbach, Horgen
  Oberdorf; 0.29 bis 0.59 min über Referenz). Erkennbar war jede Abweichung ab 0.25 min über Referenz, die halbe
  Breite des 95-%-Intervalls ist höchstens 0.032 min (#61).
- **Gescheiterte Hypothese:** Annahme 7, «die Soll-Fahrzeit verzerrt die Streckenverspätung nicht», hielt nicht: In
  einer Septemberwoche lagen Abschnitte mit 1 min Soll-Fahrzeit gemessen 1.03 min über solchen mit 5 min und mehr, die
  rohe Rangliste bevorzugte kurze Abschnitte (#18). Seither rechnet jede Rangliste über Referenz (#23).

## Warum (Why)

**Frage:** «Welche Abschnitte und Halte vergrössern Verspätungen systematisch (Verstärker), welche bauen sie ab
(Absorber), und wie stabil ist dieses Muster über Wochentage, Tageszeiten, Jahreszeiten und den Fahrplanwechsel?»

**Hauptleserin: die Fahrplanung** eines Bahnbetreibers, exemplarisch SBB Personenverkehr (Log 2026-12-04,
«Hauptleserin»). Ein konstanter Betrag pro Fahrt zielt auf Fahrzeit oder Reserve im Abschnitt; die Rangliste sagt
ihr, wo sie zuerst prüft. Betriebssteuerung und Infrastrukturplanung lesen mit, keine Data Scientists.

## Was (What)

- Abschnitte: Top 10 Verstärker und Absorber, Zuwachs absolut, pro Fahrt und pro km Luftlinie (#38, #53). Halte: 4
  Verstärker, 15 Absorber, nicht auf zehn aufgefüllt (#61). Karte `docs/karte.html` (#63). Bericht von vier Seiten.
- **Einheit:** eine Zeile pro Abschnitt bzw. Halt und Zeitfenster. Streckenverspätung = Ankunftsverspätung an B minus
  Abfahrtsverspätung an A; Haltverspätung = Abfahrts- minus Ankunftsverspätung am Halt.
- **Regeln:** Verstärker, wenn das 95-%-Intervall über die Tagesmittel über 0 liegt und das Mittel mindestens 0.25 min
  über Referenz, Absorber spiegelbildlich (Log 2026-11-10, #32, #23, #46); mindestens 100 Fahrten, 30 Tage, 20 je
  Fenster (#39); Zuwachs = Mittel über Referenz × Fahrten (#45).

## Wie (How) und Nicht-Ziele (Non-goals)

IstDaten v2 und Haltestellenliste von opentransportdata.swiss; nur Züge, Halte im Kanton Zürich, nur `REAL` als
Messung, Ausfälle ausgewiesen (Log 2026-10-06, 2026-11-10). `uv run build` bildet die Abschnitte nach `ZEILE` (Regeln
in `quality.delays()`) und baut beide Ranglisten; die Notebooks prüfen die zentralen Zahlen (README).

**Nicht-Ziele:** Prognose, Ursachenanalyse, Halte im Ausland (10.7 % `REAL`), `PROGNOSE` als Messung.

## Fertig (Done)

- Ranglisten mit Kennzahlen: **erfüllt**, Halte mit 4 statt 10 Verstärkern (#38, #53, #61).
- Stabilität: **erfüllt** für Abschnitte (#48, #59), Halte nicht geprüft.
- Jede zentrale Zahl mit einer Prüfung, die scheitern kann: **erfüllt** (#48, #53, #59, #61), zweiter Rechenweg (#64).
- Karte: **erfüllt** (#63). Massnahme je Top-10-Eintrag: **nicht erfüllt**.
- Nachbau aus `git clone`: **teilweise**; `uv sync --locked` und Tests laufen (#66), der Bau aus den Rohdaten nicht.
- Wert oder Grund: **erfüllt**; 394 von 524 Abschnitten mit Wert, 130 «zu wenige Fahrten» (#38); 5 Halte ohne
  `REAL` genannt (#61).

**Bekannte Grenzen:** Gemessen erklären die Top 10 nur 11.93 %, 2 von ihnen holen gemessen Zeit auf (#53). Die
Tagesmittel hängen zusammen (Autokorrelation 0.13 bis 0.55), das Intervall ist zu schmal; die Klasse der Top 10
(0.39 bis 1.78 min) ändert das nicht (#48). Ein Fahrplanwechsel (#48); Platz 10 und 11 liegen 0.03 % auseinander
(#59). Bei Halten entscheidet die Schwelle: 122 der 133 neutralen haben ein Intervall ohne 0 (#61). Ein Teil des
Abbaus der Absorber ist Haltezeit, die der Abschnitt danach hereinholt: Als «Ankunft A → Ankunft B» wird Hardbrücke →
Oerlikon neutral (−0.38 → −0.01 min), bei Hardbrücke → HB bleibt etwa die Hälfte (−0.68 → −0.32 min, #55).

**Offen:** Massnahmen (Bericht Teil 2), Kennzahlen der Absorber-Top-10, Release-Kopie von data.sbb.ch (#66).
