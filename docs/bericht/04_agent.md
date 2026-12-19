# Teil 4: Arbeit mit dem Agenten

Agent: Claude Code. Quelle: die KI-Einsatz-Einträge in `docs/log.md` («Mine», «Delegated», «Übernommen/verworfen»).

## Was delegiert war

- **Schreiben und Ausführen:** Pläne mit offenen Punkten, Entwürfe von Hypothese, Befund und KI-Einsatz, Notebooks,
  Pipeline-Schritte und Tests, headless ausgeführt; Nachführen von README, One-Pager und `docs/assumptions.md`
  (KI-Einsatz #22, #24, #38, #48, #53, #77).
- **Zweite Rechnung im selben Paket:** Spearman als Pearson der Ränge (#48), Anteil der Top 10 in SQL aus der
  Abschnittsdatei (#53), Überschneidungen aus dem Review unabhängig nachgerechnet (#59).
- **Vom Agenten entschieden, vom Team vertreten:** Spearman über alle Abschnitte mit Wert, Seed 48 und die vier Gründe
  für einen Wechsel in der Top 10 (#48); beide Läufe im Befund nennen (#23); Plan B für
  Länge und Zugzahl (#42); Annahme 7 als gescheiterte Hypothese im One-Pager (#73).

## Was vom Team kam

- **Entscheide nach dem Befund:** Referenzwert je Soll-Fahrzeit (#18), Mindestzahlen (#39), eigene Rangliste der
  Halte (#55), Hauptleserin Fahrplanung (#73), Nachbau «erfüllt auf macOS» (#79).
- **Reviews, die Befunde geändert haben:** `PROGNOSE` getrennt führen, damit Annahme 2 prüfbar wird (Review PR #2,
  H6); die Vermutung zur Doppelzählung an Zürich Hardbrücke, aus der #55 wurde (Hn1016, #46); D messen statt eine
  Rangliste ohne Störungstage (schwagia, PR #70, daraus #71); der Spearman aus #64 prüfte nur einen Abschreibfehler
  und wurde aus der Abschnittsdatei nachgerechnet (Hn1016, PR #68).

## Was verworfen wurde und warum

- **Prüfungen, die nicht scheitern konnten:** eine «Rechenprobe», die dieselbe Summe zweimal rechnete (#14); nur das
  Vorzeichen der Steigung als Prüfung (#53, ersetzt durch (4b)).
- **Regeln nach dem Ergebnis:** die Mindestzahl in #23 nach dem ersten Lauf selbst ändern (sie kam aus #32, vom Team); die Regel «Klassenwechsel an der
  Grenze» nachträglich enger fassen (#48); nach dem Vergleich einen zweiten Nachtrag zur Toleranz schreiben (#79).
- **Vorschläge des Agenten, vom Team verworfen:** Annahme 8 auf «teilweise» setzen (Hn1016, #46: ob Klasse 0 den
  Betrieb misst, ist nicht geprüft); die Alternative in #55, die «Halt ungekappt plus Abschnitt» der gemeinsamen Einheit gleichsetzte (schwagia); der Hinweis «könnte
  zum Teil an Ausfällen liegen» bei Zürich Hardbrücke → Zürich Oerlikon (schwagia, PR #70: beruhte auf einer zu
  hohen Annahme).

## Unser eigener Teil

| | eigene PRs | PRs anderer mit Review | Issues |
|---|---|---|---|
| schwagia | 15 | 22 | 22 |
| Hn1016 | 20 | 19 | 17 |
| hasan8953 | 6 | 1 | 0 |

Quelle: Log 2026-12-18, «Beiträge je Person auf GitHub»; Stand 18.12.

**schwagia:** Ich habe im Team die meisten Reviews und Issues gemacht (Tabelle). Am meisten Gewicht in meinem Teil hatten die Ranglisten-Pipeline (#38), die Analyse der Teilausfälle (#71) und der Nachbau aus einem frischen Clone (#79). Code und Entwürfe hat Claude Code geschrieben, die methodischen Entscheide in meinen Paketen habe ich selbst getroffen. Ich habe die Erwartungen vor dem Lauf festgelegt, Fixtures und Kartenstichproben von Hand nachgerechnet und Vorschläge des Agenten auch abgelehnt, etwa feste Prüfsummen im Test (#66). Fehler habe ich auch gemacht. In #46 lag meine Erwartung unter der Grundrate, in #32 hatte ich das Intervall über Fahrten gedacht, bis Haonan es auf Betriebstage korrigierte, und in #79 war meine Toleranz zu eng, die ich danach bewusst nicht angepasst habe.

**Hn1016:** Ich habe das Projekt aufgesetzt, mit Download und Manifest, Datenqualität, One-Pager, Annahmenliste und einer ersten Rangliste. Am meisten beschäftigt hat mich Annahme 7 (#18). Ich ging davon aus, dass die Minutenrundung keine Rolle spielt, doch die Streckenverspätung hängt von der Soll-Fahrzeit ab; ob wegen Rundung oder Reserve, ist offen. Kurze Abschnitte mit 1 Minute Soll-Fahrzeit bauen im Mittel +0.24 min auf, lange ab 5 Minuten bauen −0.79 min ab. Seither vergleicht die Rangliste jeden Abschnitt mit Abschnitten gleicher Soll-Fahrzeit. Danach habe ich Betriebstage, Stabilität, Kennzahlen, Ausfälle und Massnahmen geprüft und in Reviews Fehler in anderen Paketen gefunden (#55, #67). Den Code hat meist der Agent geschrieben. Die Schwellen in meinen Paketen kamen von mir, ebenso der Grundsatz, nach einer widerlegten Erwartung nichts nachzukorrigieren.

**hasan8953:** Mein Teil war vor allem, zu prüfen, ob unsere Ergebnisse halten. Zuerst ging es um die Datengrundlage und um einen Fehler, wegen dem sich Dateien unter Windows nicht überschreiben liessen. Danach habe ich die Rangliste der Halte fest in die Pipeline eingebaut (#61). Am wichtigsten war mir die zweite Rechnung der zentralen Zahlen (#64). Im Review (Hn1016) zeigte sich, dass meine erste Prüfung nur einen Abschreibfehler finden konnte, also habe ich direkt aus der Abschnittsdatei nachgerechnet, mit demselben Ergebnis. Viel Code und Text kam vom Agenten, auch die Handrechnungen der Fixtures in #61, von denen ich 3 von 14 selbst nachgerechnet habe. Wie gezählt, verglichen und geprüft wird, habe ich entschieden.
