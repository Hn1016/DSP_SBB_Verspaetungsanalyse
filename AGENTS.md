# Agent instructions

Project: SBB delay propagation analysis (amplifier / absorber sections and stops).
Full requirements: `docs/requirements.md` (German). Read it before non-trivial work.

## Conventions

- Environment: uv, Python 3.13. Add dependencies with `uv add`, never pip. Run everything via `uv run`.
- Code in English, docs (README, log, report) in German.
- Reusable logic goes in `src/sbb_delays/`; notebooks (marimo, plain `.py`) only explore and present.
- Paths via `sbb_delays.paths`, never hard-coded.
- Raw data in `data/raw/` is read-only. Downloads only through `sbb_delays.download`
  (records URL, date, SHA-256 in `data/raw/manifest.csv`).
- Derived data as Parquet or DuckDB in `data/processed/`.
- Analysis reads the rail-only daily Parquet files in `data/processed/istdaten_rail/`
  (built by `uv run build`; the period is set only in `src/sbb_delays/period.py`), not the raw CSVs.
- Before finishing: `uv run pytest` and `uv run ruff check . && uv run ruff format --check .` must pass.

## Domain rules (from requirements)

- Only `REAL` in `AN_PROGNOSE_STATUS` / `AB_PROGNOSE_STATUS` counts as measured; treat
  `PROGNOSE` / `GESCHAETZT` separately. `UNBEKANNT` is not a measurement (all cancelled rows have it).
- Missing `REAL` times cluster on certain stops (52 Swiss stops never measured, see `docs/log.md`,
  2026-10-25). Keep `PROGNOSE` delays in separate columns for checks; never mix them into rankings.
- A trip = (`BETRIEBSTAG`, `FAHRT_BEZEICHNER`). A section = two consecutive stops of the same trip,
  ordered by `ZEILE` (row number in the daily CSV), never by scheduled time (minute resolution, ties).
- Analyse Swiss stops only (`BPUIC` 85xxxxx): foreign stops are ~11 % `REAL` and have no coordinates.
- Drop exact duplicate rows, sections whose scheduled time runs backwards, and delays beyond ±12 h.
  These rules live in `quality.delays()`; every analysis, and the ranking, builds on it and does
  not filter on its own (review PR #2, 2026-10-28).
- Stop delay is biased: 73 % of stops have scheduled dwell 0, where it equals the actual dwell time.
  Never rank raw stop delays without a reference per scheduled dwell (see `docs/log.md`, 2026-10-06).
- Cancellations (`FAELLT_AUS_TF`) stay in the data; handle explicitly.
- Timetable change in December: a year contains two timetables.
- Section delay = arrival delay at B − departure delay at A.
  Stop delay = departure delay − arrival delay at the same stop.
- No forecasting model, no causal analysis.

## Workflow

- `main` is protected; work on feature branches, merge via PR reviewed by the other team member.
- A package starts as an issue that a person writes with the Package form before the branch exists,
  and its pull request closes that issue. The pull request text starts with `Closes #N` and has a
  section «Was vom Issue abweicht».
- Plan before changing files, and wait for the go of the person working on the package. (That person decides
  what changes.)
- One package per pull request: one purpose, under about 200 changed lines. Above that, propose a split,
  and when a split does not help, the pull request gives the reason. (Small PRs stay reviewable.)
- Small, focused commits.
- Log decisions, assumptions, hypotheses and AI use in `docs/log.md` in the same PR as the code
  (dated entries, no prompt transcripts). Hypotheses are logged *before* the analysis.
- Every key number in the report has one check behind it: the one whose failure would change the
  sentence, with the expectation written before the run. Not all five (baseline, permutation, placebo,
  arithmetic check, stability). For each check ask: can it fail here, and would my sentence change
  if it did? Do the first with two yeses; the others get one line in the report saying why not.
  A check that cannot fail is no check (guidelines v3, section 3).
- Fixtures and expected values belong to the team: do not change them, and tell the team when code and
  fixture disagree. (They are the specification.)
- Where the team has not decided something, ask or mark it as open; do not fill the gap. (Gaps stay visible.)
