"""Pack a Markdown cheatsheet into an N-page A4 PDF with zero information loss.

Usage (run with a Python that has markdown-it-py + pymupdf):
    python build_cheatsheet_pdf.py INPUT.md [-o OUT.pdf] [--pages 2] [--cols 5]
           [--portrait] [--drop-blockquotes] [--line-height 1.07]

Pipeline: Markdown -> CommonMark HTML (markdown-it) -> dense multi-column CSS
-> headless Chrome/Edge print-to-PDF -> binary-search the largest font that
fits in --pages -> word-for-word completeness check against the source.
"""
import argparse
import collections
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

from markdown_it import MarkdownIt
from markdown_it.token import Token
import pymupdf

BROWSERS = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
]


def find_browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    sys.exit("No Chrome/Edge found for print-to-PDF.")


def preprocess(md, drop_blockquotes):
    if drop_blockquotes:
        md = re.sub(r"(?m)^>.*\n", "", md)
    md = re.sub(r"(?m)^\s*(---|\*\*\*|___)\s*$", "", md)  # horizontal rules carry no content
    return md


def md_to_html(md):
    """CommonMark parse (2-space nested lists + fences inside lists work).
    Ordered-list numbers are written into the text as literal "N." because the
    CSS below turns nested lists inline, which would otherwise hide the markers."""
    mdi = MarkdownIt("commonmark")
    toks = mdi.parse(md)
    stack = []
    for i, t in enumerate(toks):
        if t.type == "ordered_list_open":
            stack.append(int(t.attrGet("start") or 1))
        elif t.type == "bullet_list_open":
            stack.append(None)
        elif t.type in ("ordered_list_close", "bullet_list_close"):
            stack.pop()
        elif t.type == "list_item_open" and stack and stack[-1] is not None:
            n = stack[-1]
            stack[-1] += 1
            for t2 in toks[i + 1:]:
                if t2.type == "inline":
                    num = Token("html_inline", "", 0)
                    num.content = f"<b class=n>{n}.</b> "
                    t2.children.insert(0, num)
                    break
    return mdi.renderer.render(toks, mdi.options, {})


def css(font, cols, lh, portrait):
    orient = "portrait" if portrait else "landscape"
    return f"""
@page {{ size: A4 {orient}; margin: 4mm; }}
* {{ box-sizing: border-box; }}
html,body {{ margin:0; padding:0; background:#fff; }}
body {{ font-family: "Arial Narrow", "Roboto Condensed", Arial, sans-serif; font-size:{font}pt; line-height:{lh};
  color:#000; column-count:{cols}; column-gap:2.2mm; column-rule:0.3pt solid #bbb; column-fill:auto;
  -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
h1 {{ font-size:1.45em; background:#1f3a6e; color:#fff; margin:1.2pt 0 0.8pt; padding:0.6pt 2pt; break-after:avoid; line-height:1.1; }}
h2 {{ font-size:1.12em; color:#8a1010; margin:1pt 0 0.3pt; border-bottom:0.3pt solid #8a1010; break-after:avoid; line-height:1.1; }}
h3,h4,h5,h6 {{ font-size:1.03em; color:#0b5a2a; margin:0.8pt 0 0.2pt; break-after:avoid; line-height:1.1; }}
p {{ margin:0.3pt 0; }}
blockquote {{ margin:0.4pt 0; padding:0 0 0 2pt; border-left:0.8pt solid #999; color:#333; }}
ul,ol {{ margin:0; padding-left:0; list-style:none; }}
li {{ margin:0; padding-left:3.2pt; text-indent:-3.2pt; }}
li::before {{ content:"\\2022  "; color:#1f3a6e; }}
li li, li ol li {{ padding:0; text-indent:0; }}
li ul, li ol {{ display:inline; padding:0; }}
li li {{ display:inline; }}
li li::before {{ content:" \\25B8 "; color:#1f3a6e; font-weight:bold; }}
li li li::before {{ content:" \\2219 "; color:#666; }}
ol > li::before, li ol > li::before {{ content:""; }}
li li:has(> ol:first-child)::before {{ content:" "; }}
.n {{ color:#1f3a6e; }}
table {{ border-collapse:collapse; margin:0.4pt 0; }}
td,th {{ border:0.3pt solid #999; padding:0 1pt; }}
code {{ font-family: "Arial Narrow", Consolas, monospace; background:#eef1f6; padding:0 0.6pt; border-radius:1pt; font-size:0.97em; }}
pre {{ margin:0.4pt 0; padding:0.6pt 1.5pt; background:#eef1f6; border-left:0.8pt solid #1f3a6e;
  white-space:pre-wrap; word-break:break-all; line-height:1.08; text-indent:0; }}
pre code {{ background:none; padding:0; font-family: Consolas, monospace; font-size:0.86em; }}
li pre {{ display:block; }}
"""


def render(body_html, title, font, args, workdir, browser):
    html = (f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title>"
            f"<style>{css(font, args.cols, args.line_height, args.portrait)}</style></head>"
            f"<body>{body_html}</body></html>")
    h = workdir / "sheet.html"
    h.write_text(html, encoding="utf-8")
    pdf = workdir / f"sheet_{font:.3f}.pdf"
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", h.resolve().as_uri()],
                   capture_output=True, timeout=180)
    with pymupdf.open(pdf) as d:
        return pdf, d.page_count


def verify(md_src, pdf, drop_blockquotes):
    """Every alphanumeric token in the source must appear in the PDF text.
    Tokens split by a forced line-break inside code are re-checked against
    the PDF text with newlines removed."""
    md = re.sub(r"(?m)^(\s*)```\w+", r"\1```", md_src)  # fence language labels are not content
    if drop_blockquotes:
        md = re.sub(r"(?m)^>.*\n", "", md)
    with pymupdf.open(pdf) as d:
        text = " ".join(p.get_text() for p in d)
    tok = lambda s: re.findall(r"[A-Za-z0-9]+", s)
    want, have = collections.Counter(tok(md)), collections.Counter(tok(text))
    joined = text.replace("\n", "")
    missing = {k: v - have[k] for k, v in want.items() if v > have[k] and k not in joined}
    return sum(want.values()), missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--output")
    ap.add_argument("--pages", type=int, default=1)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--line-height", type=float, default=1.07)
    ap.add_argument("--portrait", action="store_true")
    ap.add_argument("--drop-blockquotes", action="store_true",
                    help="omit '>' notes (only when they are meta, not content)")
    ap.add_argument("--max-font", type=float, default=9.0)
    ap.add_argument("--min-font", type=float, default=3.0)
    args = ap.parse_args()

    src = pathlib.Path(args.input).resolve()
    out = pathlib.Path(args.output).resolve() if args.output else src.with_name(src.stem + f"_{args.pages}page.pdf")
    md_src = src.read_text(encoding="utf-8")
    body = md_to_html(preprocess(md_src, args.drop_blockquotes))
    browser = find_browser()
    work = pathlib.Path(tempfile.mkdtemp(prefix="cheatpdf_"))

    # Binary search: largest font (0.05pt steps) that still fits in --pages.
    lo, hi, best = args.min_font, args.max_font, None
    pdf, n = render(body, src.stem, lo, args, work, browser)
    if n > args.pages:
        sys.exit(f"Even {lo}pt needs {n} pages. Add --cols, use --portrait/landscape, or lower --min-font.")
    best = (lo, pdf)
    while hi - lo > 0.05:
        mid = round((lo + hi) / 2, 3)
        pdf, n = render(body, src.stem, mid, args, work, browser)
        print(f"  {mid:.2f}pt -> {n} page(s)")
        if n <= args.pages:
            lo, best = mid, (mid, pdf)
        else:
            hi = mid
    font, pdf = best
    shutil.copyfile(pdf, out)

    total, missing = verify(md_src, out, args.drop_blockquotes)
    with pymupdf.open(out) as d:
        r = d[0].rect
        print(f"\nOK  {out}\n    font {font:.2f}pt, {d.page_count} page(s), "
              f"{r.width:.0f}x{r.height:.0f}pt (A4 {'portrait' if args.portrait else 'landscape'}), {args.cols} cols")
    print(f"    completeness: {total} source tokens, {sum(missing.values())} missing")
    if missing:
        print("    MISSING:", dict(list(missing.items())[:50]))
        sys.exit(1)


if __name__ == "__main__":
    main()
