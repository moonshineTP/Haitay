"""Render a markdown file to a PDF beside it, in the prior-art report's print style.

Usage (any folder): python -I scripts/build_md_pdf.py ledger/milestone-W48.md
Pipeline: markdown -> HTML -> headless browser. The HTML goes to <source folder>/build/,
the PDF lands beside the source. Edge is the happy path and Chrome the alternative; both
take the same flags, so a failed browser hands over to the next one.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).parent))
from build_report_pdf import CSS, EDGE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BROWSERS = (EDGE, CHROME)
# Milestone tables hold file paths in narrow cells, so code spans may wrap anywhere.
# The first column carries short IDs such as I15, which must stay on one line.
WIDE_TABLE_CSS = ("td code, th code { overflow-wrap: anywhere; } "
                  "td:first-child code { overflow-wrap: normal; white-space: nowrap; }")


def to_html(src):
    text = src.read_text(encoding="utf-8")
    title = re.search(r"^# (.+)$", text, re.M)
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            f"<title>{title.group(1) if title else src.stem}</title>"
            f"<style>{CSS}{WIDE_TABLE_CSS}</style></head><body>{body}</body></html>")


def stamp(pdf):
    return pdf.stat().st_mtime_ns if pdf.exists() else None


def print_pdf(html, pdf):
    """Print html to pdf with the first browser that writes a fresh file; return its name."""
    scratch = ROOT / "tmp"
    scratch.mkdir(exist_ok=True)
    before = stamp(pdf)
    for browser in BROWSERS:
        if not Path(browser).exists():
            continue
        with tempfile.TemporaryDirectory(dir=scratch, ignore_cleanup_errors=True) as profile:
            done = subprocess.run(
                [browser, "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
                 "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html.as_uri()],
                timeout=120)
        if done.returncode == 0 and stamp(pdf) not in (None, before):
            return Path(browser).name
        print(f"{Path(browser).name} wrote no PDF (exit {done.returncode}); trying the next browser",
              file=sys.stderr)
    raise SystemExit("No browser produced the PDF; tried: " + ", ".join(BROWSERS))


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1]).resolve()
    html = src.parent / "build" / f"{src.stem}.html"
    html.parent.mkdir(exist_ok=True)
    html.write_text(to_html(src), encoding="utf-8")
    pdf = src.with_suffix(".pdf")
    browser = print_pdf(html, pdf)
    print(pdf.name, pdf.stat().st_size, "via", browser)


if __name__ == "__main__":
    main()
