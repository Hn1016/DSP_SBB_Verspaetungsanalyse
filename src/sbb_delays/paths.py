"""Central project paths. All code resolves data locations through this module."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
MANIFEST = RAW / "manifest.csv"
ISTDATEN_RAW = RAW / "istdaten"
ISTDATEN_RAIL = PROCESSED / "istdaten_rail"
SERVICE_POINTS_RAW = RAW / "service_points"
SBB_DATA_RAW = RAW / "data_sbb"
DOCS = ROOT / "docs"
ONE_PAGER = DOCS / "one-pager.md"
REPORT_PARTS = DOCS / "bericht"
REPORT_PDF = DOCS / "bericht.pdf"
