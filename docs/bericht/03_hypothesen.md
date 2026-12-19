# Teil 3: Hypothesen

Aus den 30 Hypothesen-Einträgen in `docs/log.md` (mit Nachträgen), je Issue eine Zeile; Erwartung vor dem Lauf,
Befund aus dem Eintrag danach. Eine eigene Zeile hat jede Hypothese mit einem nicht gehaltenen Teil, dazu die
Prüfungen aus Teil 2 (#48, #77). Die übrigen vollständig gehaltenen Prüfungen stehen in der letzten Zeile, weil die
Seite sonst nicht reicht (Regel: Log 2026-12-16, «Entscheidung: Abschlussbericht», Punkt 2).

| Hypothese | Erwartung | Befund | gehalten | Entscheidung |
|---|---|---|---|---|
| H1–H6 Datenqualität (Log 2026-10-06, 2026-10-25) | ≥ 85 % `REAL`; Halte über Soll-Zeit ordnen; fehlende `REAL` verteilt | Schweiz 96.2 %, Ausland 10.7 %; Soll-Zeit in Minuten, 0.66 % Gleichstand; 52 Halte nie gemessen | teilweise: H1 Ausland, H2 Ordnung nein; H6c formal ja, inhaltlich nein | nur Schweizer Halte, nur `REAL`; Abschnitte nach `ZEILE` |
| Erste Rangliste, eine Woche (#14) | Rang 1: Zürich Hardbrücke → Zürich HB, Halt Zürich HB | Rang 326 von 373, Rang 13 von 69 | nein | nicht deuten, zuerst Annahme 7 prüfen |
| Annahme 7, Rundung neutral (#18) | 1-min-Abschnitte ≥ 0.3 min über 5+ min; ≥ 5 der Top 10 ≤ 2 min | 1.03 min; 5 von 10 | Erwartung ja, Annahme 7 widerlegt | Referenzwert je Soll-Fahrzeit (#23) |
| Rangliste mit Referenzwert (#23) | roh ≥ 4 kurze, mit Referenz ≤ 2; ≤ 5 in beiden Top 10 | 1. Lauf: 3, 0, 7; 2. Lauf (Zeitraum aus #33, Mindestzahl aus #32, Rang nach Zuwachs): 7, 2, 4 | 1. Lauf nein, 2. ja | Referenzwert gilt; Erwartung nicht angepasst |
| Annahme 3 und 4, zwölf Monate (#30) | > 95 % `REAL` je Monat; `ZEILE` gegen Soll-Zeit < 0.1 % | tiefster Monat 99.22 %; Mai 0.156 %, Juni 0.186 % | Annahme 3 ja, Annahme 4 nein | Abschnitte nach `ZEILE` bleiben; rückwärts verworfen |
| Annahme 10, Betriebstage (#39) | (1) ≥ 80 %; (2) Abend/Nacht, Sa/So ≥ 60 % und darunter; (3) ≥ 90 % | 91.9 %; 94.7 % und 93.9 %, nicht darunter; 99.0 % | (1), (3) ja, (2) nein | Mindestzahlen bleiben |
| Annahme 6, data.sbb.ch (#42) | ≥ 80 % mit Länge; ≥ 9 der Top 10; ≥ 80 % mit Zugzahl | 69.8 %; 5; 86.3 % | (1), (2) nein, (3) ja | Plan B: Luftlinie, Fahrten aus den IstDaten |
| Referenzwert Halte (#46) | (a) Klasse 0 0.5–0.8, Klassen 1, 2 je 0.2–0.5 min; (b) mit Referenz ≤ 5 mit Klasse 0, ≤ 5 in beiden; (c) Kappen ≤ 0.2 | 0.69; 0.12, 0.19; 6, 6; 0.07 | (a) Klassen 1, 2 nein, (b) nein, (c) ja | Regeln bleiben; «≤ 5» lag unter dem Grundanteil 78.3 % |
| Stabilität (#48) | Spearman ≥ 0.7; ≥ 7 der Top 10; Median 20 Paare ≥ 0.7 | 0.979; 9; 0.985 | ja | stabil; Winterthur → Zürich Flughafen fällt heraus |
| Halt und folgender Abschnitt (#55) | (a) Spearman ≤ −0.4; (b) ≥ 7 Top-10-Halte negativ danach; (c) ≥ 6 Absorber nach positivem Halt | +0.19; 4; 5 | nein, nein, nein | keine Doppelzählung; eigene Halte-Rangliste |
| Tageszeit, Wochentag, Jahreszeit (#59) | Wochentag ≥ 0.9, Jahreszeit ≥ 0.85 (je ≥ 7); Tageszeit eher teilweise | 0.985 und 8; 0.987 und 9; Tageszeit 0.993 und 8 | Tageszeit nein (stabiler), sonst ja | alle drei stabil |
| `REAL` und Ausfälle (#69) | (a) Top 10 ≥ 80 % `REAL`; (b) kein Top-10-Absorber > 2.5 % Ausfälle; (c) Spearman > −0.2 | 95.88 %; Winterthur Grüze → Winterthur 2.59 %; +0.037 | (a), (c) ja, (b) nein | Schwelle falsch hergeleitet; Winterthur Grüze → Winterthur bleibt Absorber; D messen (#71) |
| Massnahme (#77) | ≥ 7 der Top 10 in allen vier Tageszeiten Verstärker | 10 | ja | Massnahme ganztags |
| Nachbau aus `git clone` (#79) | (a) ohne Eingriff; (b) gleiche Ergebnisse, `zuwachs` ≤ 1e-9; (c) Prüfsummen data.sbb.ch | kein Eingriff; `zuwachs` bis 7.2e-9, Klassen und Ränge gleich; gleich | (a), (c) ja, (b) nein | erfüllt auf macOS; Toleranz hätte an die Fahrten gebunden sein müssen |
| Gesammelt, alles gehalten | #53 Kennzahlen; #61 Pipeline Halte; #64 zweiter Rechenweg; #71 D für Zürich Hardbrücke → Zürich Oerlikon < 6.6 min; #33, #36, #38, #54, #63, #66 | #53: Anteil nachgerechnet 0.000 Pp., Baseline 3; #61: 0 Abweichungen; #64: 0.979, −0.017; #71: 0.29 min | ja | #71: bleibt Absorber, Annahme 9 gestützt |
