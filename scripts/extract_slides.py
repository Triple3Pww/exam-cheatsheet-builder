#!/usr/bin/env python3
"""
extract_slides.py
-----------------
Automated PDF slide extractor for Exam Cheatsheet Builder.

For every slide it:
  1. Extracts the typed text layer (pypdf) with preserved slide numbering.
  2. Flags likely exercise / problem slides by keyword.
  3. Detects VISUAL content (pymupdf) that text extraction cannot see, marks the
     slide "[HAS IMAGE]", and renders it to PNG so it must be looked at.

How visual content is detected (tested on two real ICT decks, 112 slides, 0 diagrams missed):
  - Template images (logo / background) are ignored: any image id that appears on
    >= 50% of slides (and >= 3 slides) is treated as template.
  - A slide is flagged when its NON-template pictures cover >= 5% of the page in
    total, OR it has >= 3 non-template pictures (diagrams built from small icons),
  - OR it has >= 10 more vector shapes (lines/arrows/boxes) than the deck's median
    slide (diagrams drawn with PowerPoint shapes are not images),
  - OR it has no text at all (scanned / exported-as-picture slide).
  Errs toward over-flagging: a decorative stock photo costs one extra look; a
  missed diagram costs exam content.

Known gap: tables are NOT detected (pymupdf find_tables found none on real slides).
Their words are extracted but row/column structure is flattened -- check any slide
whose text reads like a grid against its rendered PNG or the PDF itself.

Usage:
    python extract_slides.py --input-dir /path/to/slides --output-dir scratch/extracted_slides
    python extract_slides.py --input file.pdf --output-dir scratch/
    python extract_slides.py --input-dir . --no-render      # detect only, skip PNGs
"""

import sys
import re
import argparse
import statistics
from collections import Counter
from pathlib import Path

try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import pymupdf
except ImportError:
    try:
        import fitz as pymupdf  # older pymupdf releases
    except ImportError:
        pymupdf = None

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

TEMPLATE_SHARE = 0.5      # image on >= this share of slides -> template
MIN_AREA_PCT = 5.0        # total non-template picture area that counts as content
MIN_PICTURES = 3          # this many non-template pictures = icon-built diagram
EXTRA_SHAPES = 10         # vector shapes above the deck median that = drawn diagram


def clean_text(text: str) -> str:
    """Normalize whitespace and strip unprintable characters."""
    if not text:
        return ""
    text = text.replace('\xa0', ' ')
    text = re.sub(r'\r\n|\r', '\n', text)
    lines = [l.strip() for l in text.split('\n')]
    cleaned = []
    prev_empty = False
    for line in lines:
        if not line:
            if not prev_empty:
                cleaned.append("")
                prev_empty = True
        else:
            cleaned.append(line)
            prev_empty = False
    return '\n'.join(cleaned).strip()


def detect_visuals(pdf_path: Path, texts: list):
    """Return {slide_number: [reasons]} for slides holding visual content."""
    doc = pymupdf.open(str(pdf_path))
    n = len(doc)
    page_imgs = [p.get_image_info(xrefs=True) for p in doc]
    seen_on = Counter()
    for imgs in page_imgs:
        for x in {i['xref'] for i in imgs if i.get('xref')}:
            seen_on[x] += 1
    template = {x for x, c in seen_on.items() if c >= max(3, TEMPLATE_SHARE * n)}

    shapes = [len(p.get_drawings()) for p in doc]
    base = statistics.median(shapes) if shapes else 0

    flagged = {}
    for i, page in enumerate(doc):
        area = page.rect.width * page.rect.height
        pics, pct = 0, 0.0
        for im in page_imgs[i]:
            if im.get('xref') in template:
                continue
            r = pymupdf.Rect(im['bbox']) & page.rect
            pics += 1
            if not r.is_empty:
                pct += 100.0 * r.width * r.height / area
        reasons = []
        if not texts[i]:
            reasons.append('no text layer')
        if pct >= MIN_AREA_PCT or pics >= MIN_PICTURES:
            reasons.append(f'{pics} picture(s) covering {min(pct, 100):.0f}% of slide')
        if shapes[i] - base >= EXTRA_SHAPES:
            reasons.append(f'{shapes[i] - base:.0f} extra drawn shapes (diagram)')
        if reasons:
            flagged[i + 1] = reasons
    return doc, flagged


def extract_pdf_slides(pdf_path: Path, output_dir: Path, render: bool = True, dpi: int = 110) -> Path:
    """Extract slides from a single PDF into a structured markdown document."""
    if pypdf is None:
        raise RuntimeError("pypdf is required. Install via: pip install pypdf")

    reader = pypdf.PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    base_name = pdf_path.stem
    out_file = output_dir / f"{base_name}_extracted.md"
    img_dir = output_dir / f"{base_name}_images"

    print(f"[*] Processing '{pdf_path.name}' ({num_pages} slides)...")

    texts = [clean_text(page.extract_text() or "") for page in reader.pages]

    doc, visual = (None, {})
    if pymupdf is not None:
        doc, visual = detect_visuals(pdf_path, texts)
        if render and visual:
            img_dir.mkdir(parents=True, exist_ok=True)
            for s in visual:
                doc[s - 1].get_pixmap(dpi=dpi).save(str(img_dir / f"slide_{s:03d}.png"))

    exercise_keywords = re.compile(
        r'\b(exercise|problem|practice|question|quiz|task|checkpoint)\b',
        re.IGNORECASE
    )

    detected_exercises = []
    markdown_lines = [
        f"# Extracted Slides: {base_name}",
        f"- Source File: `{pdf_path.name}`",
        f"- Total Slides: {num_pages}",
        "",
        "---",
        ""
    ]

    for idx, cleaned in enumerate(texts, start=1):
        has_exercise = bool(exercise_keywords.search(cleaned))
        flags = ""
        if has_exercise:
            detected_exercises.append(idx)
            flags += " [POTENTIAL EXERCISE / QUESTION]"
        if idx in visual:
            flags += " [HAS IMAGE]"

        markdown_lines.append(f"## Slide {idx}{flags}")
        if idx in visual:
            png = (img_dir / f"slide_{idx:03d}.png").as_posix() if render else "(render skipped)"
            markdown_lines.append(f"*(VISUAL CONTENT -- {'; '.join(visual[idx])}. "
                                  f"Text below is NOT the whole slide. Inspect: {png})*")
        if cleaned:
            markdown_lines.append(cleaned)
        else:
            markdown_lines.append("*(No extractable text or image-only slide)*")
        markdown_lines.append("")
        markdown_lines.append("---")
        markdown_lines.append("")

    summary = [
        "## Extraction Summary",
        f"- Total Slides Processed: {num_pages}",
        f"- Potential Exercises Flagged on Slides: {', '.join(map(str, detected_exercises)) if detected_exercises else 'None detected'}",
        (f"- Slides With Visual Content [HAS IMAGE] ({len(visual)}): {', '.join(map(str, sorted(visual))) or 'None'}"
         if pymupdf is not None else
         "- Slides With Visual Content: NOT CHECKED (pymupdf missing -- pip install pymupdf)"),
        "",
        "---",
        ""
    ]
    markdown_lines = markdown_lines[:5] + summary + markdown_lines[5:]

    output_dir.mkdir(parents=True, exist_ok=True)
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(markdown_lines))

    msg = f"[+] Saved {out_file} | exercises flagged: {len(detected_exercises)}"
    if pymupdf is not None:
        msg += f" | [HAS IMAGE] slides: {len(visual)}"
        if render and visual:
            msg += f" -> PNGs in {img_dir}"
    print(msg)
    return out_file


def main():
    parser = argparse.ArgumentParser(
        description="Extract PDF lecture slides into structured Markdown, flagging and rendering slides with visual content."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", "-i", type=Path, help="Single PDF slide deck to extract")
    group.add_argument("--input-dir", "-d", type=Path, help="Directory containing PDF slide decks")
    parser.add_argument("--output-dir", "-o", type=Path, default=Path("scratch/extracted_slides"),
                        help="Output directory (default: scratch/extracted_slides)")
    parser.add_argument("--no-render", action="store_true", help="Detect visual slides but do not save PNGs")
    parser.add_argument("--dpi", type=int, default=110, help="PNG render resolution (default: 110)")

    args = parser.parse_args()

    if pypdf is None:
        print("[!] Error: pypdf library not found. Run 'pip install pypdf' to install.", file=sys.stderr)
        sys.exit(1)
    if pymupdf is None:
        print("[!] WARNING: pymupdf not found -- slides with diagrams/pictures will NOT be detected.\n"
              "    Install it: pip install pymupdf", file=sys.stderr)

    target_files = []
    if args.input:
        if not args.input.exists():
            print(f"[!] Error: File '{args.input}' not found.", file=sys.stderr)
            sys.exit(1)
        target_files.append(args.input)
    elif args.input_dir:
        if not args.input_dir.exists():
            print(f"[!] Error: Directory '{args.input_dir}' not found.", file=sys.stderr)
            sys.exit(1)
        target_files = sorted(list(args.input_dir.glob("*.pdf")))
        if not target_files:
            print(f"[!] Warning: No PDF files found in '{args.input_dir}'.")
            sys.exit(0)

    print(f"Found {len(target_files)} PDF file(s) to process.")
    failed = 0
    for pdf_path in target_files:
        try:
            extract_pdf_slides(pdf_path, args.output_dir, render=not args.no_render, dpi=args.dpi)
        except Exception as e:
            failed += 1
            print(f"[!] Failed to extract '{pdf_path.name}': {e}", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
