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

- **Erwartungen vor dem Lauf** (laut «Mine»): schwagia (z. B. #18, #46, #48, #69), Hn1016 (z. B. #53, #59; in #64
  aus seinem Issue), hasan8953 (#61; in #59 die Regeln der Durchführung).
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

**schwagia:** PLATZHALTER Absatz von schwagia.

**Hn1016:** PLATZHALTER Absatz von Hn1016.

**hasan8953:** PLATZHALTER Absatz von hasan8953.
