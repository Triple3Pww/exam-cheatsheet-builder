#!/usr/bin/env python3
"""
assemble_cheatsheet.py
----------------------
Automated Cheatsheet Assembler for Exam Cheatsheet Builder.
Scans modular lecture markdown files, extracts exercises, and synthesizes:
  1. MASTER_EXAM_CHEATSHEET.md (Complete syllabus revision guide)
  2. ALL_IN_ONE_MASTER_CHEATSHEET.md (Mirrored standalone compilation)
  3. ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md (Standalone problem & solution bank)

Guarantees 100% synchronization and eliminates manual copy-pasting errors.

Usage:
    python assemble_cheatsheet.py --input-dir Cheatsheet/ --title "Security Architecture & Cryptography"
"""

import sys
import re
import argparse
from pathlib import Path


def parse_lecture_exercises(content: str, lecture_name: str):
    """
    Extracts all exercise sections from a lecture markdown content.
    Matches headings like: '### Exercise X.Y: ...' or '### Exercise X.Y ...'
    """
    exercises = []
    # Pattern to find ### Exercise ... until next ### Exercise or ## or end of file
    ex_pattern = re.compile(
        r'(### Exercise\s+(\d+\.[\w-]+):?\s*([^\n]+)\n(.*?))(?=(?:\n### Exercise\s+|\n##\s+|\Z))',
        re.DOTALL
    )
    for match in ex_pattern.finditer(content):
        full_block = match.group(1).strip()
        ex_num = match.group(2).strip()
        ex_title = match.group(3).strip()
        body = match.group(4).strip()
        exercises.append({
            'lecture': lecture_name,
            'ex_num': ex_num,
            'title': ex_title,
            'full_block': full_block,
            'body': body
        })
    return exercises


def clean_lecture_content(content: str) -> str:
    """Strip redundant master-level banners from individual lecture modules."""
    lines = content.splitlines()
    cleaned = []
    # Skip initial top banner if it contains generic copy-paste notes
    skip_header = False
    for line in lines:
        cleaned.append(line)
    return '\n'.join(cleaned).strip()


def assemble(input_dir: Path, output_dir: Path, title: str, pattern: str = "0*.md"):
    input_dir = input_dir.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Find matching files, excluding any previous master files
    excluded_names = {
        "MASTER_EXAM_CHEATSHEET.md",
        "ALL_IN_ONE_MASTER_CHEATSHEET.md",
        "ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md"
    }
    lecture_files = sorted([
        f for f in input_dir.glob(pattern)
        if f.name not in excluded_names and f.is_file()
    ])

    if not lecture_files:
        # Fallback to any *Lecture*.md if 0*.md yielded nothing
        lecture_files = sorted([
            f for f in input_dir.glob("*Lecture*.md")
            if f.name not in excluded_names and f.is_file()
        ])

    if not lecture_files:
        print(f"[!] Error: No lecture markdown files found in '{input_dir}' matching pattern '{pattern}'.", file=sys.stderr)
        sys.exit(1)

    print(f"[*] Found {len(lecture_files)} lecture file(s) to assemble:")
    for f in lecture_files:
        print(f"    - {f.name}")

    all_exercises = []
    master_sections = []

    for f in lecture_files:
        with open(f, 'r', encoding='utf-8') as handle:
            text = handle.read()

        # Deduce lecture label
        match = re.search(r'Lecture\s*(\d+)', f.name, re.IGNORECASE)
        lec_label = f"Lecture {match.group(1)}" if match else f.stem

        # Extract exercises
        exs = parse_lecture_exercises(text, lec_label)
        all_exercises.extend(exs)

        master_sections.append(text.strip())

    # 1. Build MASTER_EXAM_CHEATSHEET.md
    print(f"\n[*] Synthesizing MASTER_EXAM_CHEATSHEET.md...")
    master_content = "\n\n---\n\n".join(master_sections)
    
    master_file = output_dir / "MASTER_EXAM_CHEATSHEET.md"
    with open(master_file, 'w', encoding='utf-8') as f:
        f.write(master_content + "\n")
    print(f"[+] Written: {master_file} ({len(master_content.splitlines())} lines, {len(all_exercises)} exercises)")

    # 2. Build ALL_IN_ONE_MASTER_CHEATSHEET.md (Exact mirror)
    all_in_one_file = output_dir / "ALL_IN_ONE_MASTER_CHEATSHEET.md"
    with open(all_in_one_file, 'w', encoding='utf-8') as f:
        f.write(master_content + "\n")
    print(f"[+] Written: {all_in_one_file} (Mirrored)")

    # 3. Build ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md
    print(f"[*] Synthesizing ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md ({len(all_exercises)} exercises)...")
    sol_bank_lines = [
        f"# {title} - All Slide Exercises & Complete Solutions",
        "> High-Yield Problem Bank: Complete step-by-step arithmetic, logic, and proof walkthroughs.",
        "> Formatting Rule: Zero markdown tables (`| ... |`) and Zero LaTeX math markers to prevent clipboard bugs.",
        "",
        "---",
        "",
        "## Quick Navigation Index",
        ""
    ]

    for ex in all_exercises:
        sol_bank_lines.append(f"- **Exercise {ex['ex_num']} ({ex['lecture']}):** {ex['title']}")

    sol_bank_lines.extend(["", "---", ""])

    current_lec = None
    for ex in all_exercises:
        if ex['lecture'] != current_lec:
            current_lec = ex['lecture']
            sol_bank_lines.append(f"## {current_lec} Exercises")
            sol_bank_lines.append("")
        sol_bank_lines.append(ex['full_block'])
        sol_bank_lines.append("")
        sol_bank_lines.append("---")
        sol_bank_lines.append("")

    sol_file = output_dir / "ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md"
    with open(sol_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sol_bank_lines) + "\n")
    print(f"[+] Written: {sol_file} ({len(all_exercises)} exercises)")

    print("\n[SUCCESS] Cheatsheet assembly finished successfully!")


def main():
    parser = argparse.ArgumentParser(
        description="Automated compilation tool for exam cheatsheets and exercise banks."
    )
    parser.add_argument("--input-dir", "-i", type=Path, default=Path("Cheatsheet"),
                        help="Directory containing modular lecture markdown files (default: Cheatsheet)")
    parser.add_argument("--output-dir", "-o", type=Path, default=None,
                        help="Output directory (default: same as input-dir)")
    parser.add_argument("--pattern", "-p", type=str, default="0*.md",
                        help="Glob pattern for lecture markdown files (default: 0*.md)")
    parser.add_argument("--title", "-t", type=str, default="Exam Master Cheatsheet",
                        help="Course / Exam title for headings")

    args = parser.parse_args()
    out_dir = args.output_dir if args.output_dir else args.input_dir

    assemble(args.input_dir, out_dir, args.title, args.pattern)


if __name__ == "__main__":
    main()
