#!/usr/bin/env python3
"""
extract_slides.py
-----------------
Automated PDF slide text extractor for Exam Cheatsheet Builder.
Extracts slide decks into structured markdown files with preserved slide numbering
and automated exercise / problem keyword detection.

Usage:
    python extract_slides.py --input-dir /path/to/slides --output-dir scratch/extracted_slides
    python extract_slides.py --input file.pdf --output-dir scratch/
"""

import os
import sys
import re
import argparse
from pathlib import Path

try:
    import pypdf
except ImportError:
    pypdf = None


def clean_text(text: str) -> str:
    """Normalize whitespace and strip unprintable characters."""
    if not text:
        return ""
    # Normalize unicode spaces
    text = text.replace('\xa0', ' ')
    # Normalize line breaks
    text = re.sub(r'\r\n|\r', '\n', text)
    # Strip trailing whitespace on each line
    lines = [l.strip() for l in text.split('\n')]
    # Remove consecutive empty lines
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


def extract_pdf_slides(pdf_path: Path, output_dir: Path) -> Path:
    """Extract slides from a single PDF into a structured markdown document."""
    if pypdf is None:
        raise RuntimeError("pypdf is required. Install via: pip install pypdf")

    reader = pypdf.PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    base_name = pdf_path.stem
    out_file = output_dir / f"{base_name}_extracted.md"

    print(f"[*] Processing '{pdf_path.name}' ({num_pages} slides)...")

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

    for idx, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""
        cleaned = clean_text(raw_text)

        # Keyword detection for problem sets
        has_exercise = bool(exercise_keywords.search(cleaned))
        flag = " [POTENTIAL EXERCISE / QUESTION]" if has_exercise else ""
        if has_exercise:
            detected_exercises.append(idx)

        markdown_lines.append(f"## Slide {idx}{flag}")
        if cleaned:
            markdown_lines.append(cleaned)
        else:
            markdown_lines.append("*(No extractable text or image-only slide)*")
        markdown_lines.append("")
        markdown_lines.append("---")
        markdown_lines.append("")

    # Summary header injection
    summary = [
        "## Extraction Summary",
        f"- Total Slides Processed: {num_pages}",
        f"- Potential Exercises Flagged on Slides: {', '.join(map(str, detected_exercises)) if detected_exercises else 'None detected'}",
        "",
        "---",
        ""
    ]
    markdown_lines = markdown_lines[:5] + summary + markdown_lines[5:]

    output_dir.mkdir(parents=True, exist_ok=True)
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(markdown_lines))

    print(f"[+] Saved extracted slides to: {out_file} (Flagged {len(detected_exercises)} exercises)")
    return out_file


def main():
    parser = argparse.ArgumentParser(
        description="Extract PDF lecture slides into structured Markdown for exam cheatsheet generation."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", "-i", type=Path, help="Single PDF slide deck to extract")
    group.add_argument("--input-dir", "-d", type=Path, help="Directory containing PDF slide decks")
    parser.add_argument("--output-dir", "-o", type=Path, default=Path("scratch/extracted_slides"),
                        help="Output directory (default: scratch/extracted_slides)")

    args = parser.parse_args()

    if pypdf is None:
        print("[!] Error: pypdf library not found. Run 'pip install pypdf' to install.", file=sys.stderr)
        sys.exit(1)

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
    for pdf_path in target_files:
        try:
            extract_pdf_slides(pdf_path, args.output_dir)
        except Exception as e:
            print(f"[!] Failed to extract '{pdf_path.name}': {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
