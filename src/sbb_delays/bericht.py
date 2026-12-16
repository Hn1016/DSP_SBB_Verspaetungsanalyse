"""Render the final report docs/bericht.pdf from Markdown (issue #81).

Page 1 is docs/one-pager.md in 9 pt; parts 2 to 5 (docs/bericht/02_*.md to 05_*.md) follow as one
continuous document in 10 pt. Each is converted with python-markdown to HTML and printed to PDF by
headless Chrome (A4, margin 1.5 cm, Helvetica, line height 1.3); pypdf joins the two PDFs and
counts the pages. A missing part is reported and skipped. Fails if the one-pager has more than
1 page or the report more than 5.

Chrome: $CHROME_PATH, else the macOS default, else google-chrome, chromium or chrome on PATH.

Usage:
    uv run bericht
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from sbb_delays import paths

PARTS = ["02_antwort.md", "03_hypothesen.md", "04_agent.md", "05_offenes.md"]
MAX_ONE_PAGER = 1
MAX_TOTAL = 5
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """@page {{ size: A4; margin: 1.5cm; }}
body {{ font-family: Helvetica, Arial, sans-serif; font-size: {pt}pt; line-height: 1.3;
  margin: 0; }}
h1 {{ font-size: 1.4em; margin: 0 0 .4em; }} h2 {{ font-size: 1.15em; margin: .8em 0 .3em; }}
p, ul, ol {{ margin: .3em 0; }} ul, ol {{ padding-left: 1.2em; }} li {{ margin: .1em 0; }}
code {{ font-size: .95em; }}
table {{ border-collapse: collapse; margin: .3em 0; width: 100%; }}
th, td {{ border-bottom: .5pt solid #999; padding: .15em .35em; text-align: left;
  vertical-align: top; }}"""


def check_pages(one_pager: int, total: int) -> list[str]:
    """Return one message per broken page limit (empty if both hold)."""
    errors = []
    if one_pager > MAX_ONE_PAGER:
        errors.append(f"One-Pager hat {one_pager} Seiten, erlaubt {MAX_ONE_PAGER}")
    if total > MAX_TOTAL:
        errors.append(f"Bericht hat {total} Seiten, erlaubt {MAX_TOTAL}")
    return errors


def find_chrome() -> str:
    candidates = [os.environ.get("CHROME_PATH"), MAC_CHROME]
    candidates += [shutil.which(n) for n in ("google-chrome", "chromium", "chrome")]
    for c in candidates:
        if c and Path(c).exists():
            return c
    sys.exit("Chrome nicht gefunden: CHROME_PATH setzen")


def render(markdown_text: str, pt: int, pdf: Path, chrome: str) -> None:
    import markdown

    body = markdown.markdown(markdown_text, extensions=["tables"])
    html = pdf.with_suffix(".html")
    html.write_text(
        f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
        f"<style>{CSS.format(pt=pt)}</style></head><body>{body}</body></html>",
        encoding="utf-8",
    )
    cmd = [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer"]
    subprocess.run([*cmd, f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)


def heading(text: str) -> str:
    """First level-1 heading of a Markdown text."""
    return next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), "")


def squash(text: str) -> str:
    return "".join(text.split())


def main() -> None:
    from pypdf import PdfReader, PdfWriter

    chrome = find_chrome()
    parts = [(name, paths.REPORT_PARTS / name) for name in PARTS]
    present = [(n, p.read_text(encoding="utf-8")) for n, p in parts if p.exists()]
    for n, p in parts:
        if not p.exists():
            print(f"Teil {int(n[:2])}: fehlt ({p.relative_to(paths.ROOT)})")

    with tempfile.TemporaryDirectory() as tmp:
        one_pdf = Path(tmp) / "one_pager.pdf"
        render(paths.ONE_PAGER.read_text(encoding="utf-8"), 9, one_pdf, chrome)
        writer = PdfWriter()
        writer.append(one_pdf)
        n_one = len(PdfReader(one_pdf).pages)
        print(f"One-Pager: {n_one} Seite(n)")

        if present:
            rest_pdf = Path(tmp) / "teile.pdf"
            render("\n\n".join(t for _, t in present), 10, rest_pdf, chrome)
            pages = [squash(p.extract_text()) for p in PdfReader(rest_pdf).pages]
            # A part runs from the page of its heading to the page where the next part starts.
            starts, first = [], 0
            for _, t in present:
                h = squash(heading(t))
                s = next((i for i in range(first, len(pages)) if h in pages[i]), None)
                starts.append(s)
                first = s if s is not None else first
            ends = starts[1:] + [len(pages) - 1]
            for (n, _), s, e in zip(present, starts, ends, strict=True):
                where = (
                    "Überschrift nicht gefunden"
                    if s is None or e is None
                    else f"Seite {n_one + s + 1}–{n_one + e + 1}"
                )
                print(f"Teil {int(n[:2])}: {where}")
            writer.append(rest_pdf)

        total = len(writer.pages)
        with paths.REPORT_PDF.open("wb") as f:
            writer.write(f)
    print(f"Gesamt: {total} Seite(n) -> {paths.REPORT_PDF.relative_to(paths.ROOT)}")

    errors = check_pages(n_one, total)
    if errors:
        sys.exit("Fehler: " + "; ".join(errors))


if __name__ == "__main__":
    main()
