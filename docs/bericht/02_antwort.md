# Teil 2: Antwort und Belastbarkeit

«#N» = Befund zu Issue N in `docs/log.md`. «über Referenz» = Minuten über dem Mittel der Zürcher Abschnitte gleicher
Soll-Fahrzeit; «gemessen» = Minuten aus den IstDaten. Kanton Zürich, 1.8.2025 bis 31.7.2026.

**Die zehn grössten Verstärker erklären 21.58 % des positiven Zuwachses über Referenz (gemessen 11.93 %, #53); ihre
Reihenfolge hält über den Fahrplanwechsel (#48); sie bauen in allen Tageszeiten auf, die Massnahme gilt dort
ganztags (#77).**

| Rang | Abschnitt | Fahrten | über Ref. | gemessen | Massnahme | Hinweis | Quelle |
|---|---|---|---|---|---|---|---|
| 1 | Zürich HB → Zürich Oerlikon | 75'748 | 0.94 | 0.18 | ganztags | – | #53, #77 |
| 2 | Zürich Oerlikon → Zürich Hardbrücke | 73'486 | 0.89 | 0.25 | mit Haltezeit | Reserve eher hinter Hardbrücke | #53, #61, #77 |
| 3 | Zürich Flughafen → Zürich Oerlikon | 58'589 | 0.82 | 0.09 | mit Haltezeit | Halt Flughafen Verstärker | #53, #61, #77 |
| 4 | Effretikon → Dietlikon | 36'704 | 0.84 | 0.13 | ganztags | – | #53, #77 |
| 5 | Zürich HB → Zürich Wiedikon | 41'688 | 0.71 | 0.45 | ganztags | Reserve eher hinter Wiedikon | #53, #77 |
| 6 | Winterthur → Stettbach | 26'710 | 0.99 | 0.21 | ganztags | – | #53, #77 |
| 7 | Thalwil → Zürich Enge | 13'398 | 1.78 | 1.00 | ganztags | – | #53, #77 |
| 8 | Uster → Zürich Stadelhofen | 27'321 | 0.87 | 0.09 | ganztags | – | #53, #77 |
| 9 | Zürich Stadelhofen → Stettbach | 56'560 | 0.39 | −0.35 | nur relativ | Priorität tief | #53, #77 |
| 10 | Zürich Stadelhofen → Uster | 26'986 | 0.76 | −0.01 | nur relativ | Priorität tief | #53, #77 |

Minuten pro Fahrt. Massnahme (#77): «ganztags» = Fahrzeit oder Reserve im Abschnitt ganztags prüfen; «mit
Haltezeit» = Fahrzeit und Haltezeit gemeinsam prüfen, weil ein Halt daneben Verstärker ist (#61); «nur relativ» =
keine zusätzliche Zeit, die Züge holen dort gemessen Zeit auf, nur weniger als auf Abschnitten gleicher
Soll-Fahrzeit (#53). «Reserve eher hinter …»: Die Abschnitte nach dem Halt sind Absorber; Reserve von dort in den
Abschnitt davor oder in die Haltezeit verschieben prüfen (#55, #77). In allen vier Tageszeitfenstern Verstärker:
10 von 10 (erwartet mindestens 7, #77).

**Die eine Prüfung: Stabilität über den Fahrplanwechsel (#48).** Erwartung vor dem Lauf (schwagia, Issue #48):
Spearman zwischen Fahrplan 2025 und 2026 mindestens 0.7, mindestens 7 der Top 10 in beiden Fahrplänen, Median über
20 Paare zufälliger 4-Wochen-Fenster mindestens 0.7. Ergebnis: 0.979 (390 Abschnitte), 9 von 10, 0.985 (0.964 bis
0.998); gehalten. Sie hätte scheitern können: Zufällig vertauscht liegt die Korrelation bei höchstens 0.157 (#48).
Gescheitert hiesse der Satz «nicht stabil». Mit dem Wechsel fällt Winterthur → Zürich Flughafen aus der Top 10
(0.61 → 0.07 min über Referenz, #48).

**Die übrigen Prüfungen, je eine Zeile:**

- Baseline: 3 der Top 10 stehen auch in der Top 10 nach Zahl der Fahrten (erwartet höchstens 4, #53).
- Permutation: zweiter Fahrplan zufällig vertauscht, Betrag der Korrelation im Median 0.036, höchstens 0.157 (1000
  Vertauschungen, #48).
- Placebo: nicht gemacht: Im Netz gibt es keinen Abschnitt, auf dem sicher kein Effekt sein kann; ob das Muster
  zufällig entsteht, deckt die Vertauschung in #48 ab (Log 2026-12-16, «Entscheidung: Placebo im Bericht»).
- Rechenprobe: Anteil der Top 10 aus der Abschnittsdatei nachgerechnet, 21.58 %, Abweichung 0.000 Prozentpunkte
  (#53); Spearman, Luftlinie und Steigung mit einem zweiten Rechenweg gleich (#64).
- Stabilität über Tageszeit, Wochentag und Jahreszeit: mindestens 0.974 und 8 der Top 10 je Fenster (#59).

**Grenzen der Deutung.**

- Die Daten unterscheiden, ob ein Abschnitt Verspätung aufbaut oder abbaut und ob ein Zug zu früh ankommt: 18.7 %
  der Halteereignisse haben eine frühe Ankunft (Log 2026-11-15, #46).
- Sie unterscheiden nicht, ob der Unterschied zwischen kurzen und langen Abschnitten von Reserve im Fahrplan oder von
  der Minutenrundung kommt (#18, Annahme 7). «Über Referenz» heisst darum «mehr als ein durchschnittlicher Abschnitt
  gleicher Soll-Fahrzeit», nicht gemessene Minuten (#23).
- Stabil heisst nicht verursacht: Eine Fahrzeit, die im Fahrplan dauerhaft zu knapp ist, ergibt dasselbe stabile
  Muster (#48, «Grenzen»).
