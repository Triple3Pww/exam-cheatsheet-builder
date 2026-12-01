#!/usr/bin/env python3
"""
audit_cheatsheet.py
-------------------
Automated Regression & Slide-Parity Auditor for Exam Cheatsheet Builder.

Strictly verifies:
  1. Zero Markdown Tables (| ... |) -> Enforces pure bullet hierarchy for Canva.
  2. Zero LaTeX Dollar Signs ($) -> Prevents browser clipboard doubling bugs.
  3. Exercise Sequential Integrity & Step Schema -> Detects duplicates and verifies
     each exercise includes Slide Ref, Problem Statement, Step-by-Step, and Verified Final Answer.
  4. Optional Canonical CSV Check -> Guarantees 100% parity with source problem banks.
  5. Optional Inter-Step Slide-Parity Check (--slides-dir) -> Compares extracted slide
     decks against cheatsheet modules for numeric/technical token coverage and image-only slides.

Usage:
    python audit_cheatsheet.py --dir Cheatsheet/
    python audit_cheatsheet.py --dir Cheatsheet/ --slides-dir scratch/extracted_slides
    python audit_cheatsheet.py --dir Cheatsheet/ --csv Cheatsheet/Canva_CSV/All_Slide_Exercises_and_Solutions.csv
"""

import sys
import re
import csv
import argparse
from pathlib import Path

# Ensure UTF-8 console output
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


STOPWORDS = {
    'the', 'and', 'for', 'are', 'that', 'with', 'this', 'from', 'can', 'into',
    'when', 'used', 'use', 'each', 'one', 'two', 'three', 'four', 'all', 'not',
    'but', 'more', 'than', 'have', 'has', 'other', 'been', 'will', 'they',
    'their', 'such', 'only', 'also', 'how', 'between', 'which', 'what',
    'there', 'where', 'many', 'some', 'most', 'very', 'then', 'must', 'like',
    'these', 'those', 'because', 'since', 'about', 'different', 'example',
    'slide', 'mahidol', 'university', 'faculty', 'ict', 'wisdom', 'land',
    'lecture', 'today', 'agenda', 'quote', 'day', 'break', 'thanks', 'good',
    'luck', 'final', 'exam', 'related', 'video', 'references', 'https', 'http',
    'www', 'youtube', 'watch', 'com', 'org', 'net', 'edu', 'pdf', 'html',
    'wikipedia', 'wiki', 'geeksforgeeks', 'argenox', 'netgear', 'columbia',
    'extractable', 'text', 'image', 'only', 'potential', 'exercise', 'question',
}


def audit_file(file_path: Path):
    """Audit an individual markdown file for table lines, dollar signs, and exercises."""
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    lines = text.splitlines(keepends=True)

    table_errors = []
    dollar_errors = []
    exercises = []
    schema_warnings = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()

        if stripped.startswith('|') and stripped.endswith('|'):
            table_errors.append((idx, stripped))

        if '$' in line:
            dollar_errors.append((idx, stripped))

        match = re.match(r'###\s+Exercise\s+(\d+\.[\w-]+):?\s*(.*)', stripped)
        if match:
            exercises.append({
                'line': idx,
                'ex_num': match.group(1).strip(),
                'title': match.group(2).strip()
            })

    # Verify step-by-step schema for each exercise block
    ex_blocks = re.finditer(
        r'(###\s+Exercise\s+(\d+\.[\w-]+):?\s*([^\n]+)\n(.*?))(?=(?:\n###\s+Exercise\s+|\n##\s+|\Z))',
        text,
        re.DOTALL,
    )
    for m in ex_blocks:
        ex_num = m.group(2).strip()
        ex_title = m.group(3).strip()
        body = m.group(4)
        missing_parts = []
        if not re.search(r'slide', ex_title + " " + body, re.IGNORECASE):
            missing_parts.append("Slide ref")
        if "**Problem Statement:**" not in body:
            missing_parts.append("Problem Statement")
        if not re.search(r'\*\*Step-by-Step[^*]*:\*\*', body):
            missing_parts.append("Step-by-Step section")
        if "**Verified Final Answer:**" not in body:
            missing_parts.append("Verified Final Answer")
        if missing_parts:
            schema_warnings.append((ex_num, missing_parts))

    return {
        'file': file_path,
        'text': text,
        'line_count': len(lines),
        'table_errors': table_errors,
        'dollar_errors': dollar_errors,
        'exercises': exercises,
        'schema_warnings': schema_warnings,
    }


def extract_high_signal_tokens(slide_body: str):
    """Extract numeric/unit values and uppercase technical acronyms from slide text."""
    cleaned = re.sub(r'https?://\S+', ' ', slide_body)
    cleaned = re.sub(r'MAHIDOL UNIVERSITY,?\s*FACULTY OF ICT', ' ', cleaned, flags=re.I)
    numbers = set(re.findall(r'\b\d+(?:\.\d+)?\b', cleaned))
    acronyms = set(re.findall(r'\b[A-Z][A-Z0-9-]{1,}\b', cleaned))
    acronyms = {a for a in acronyms if a.lower() not in STOPWORDS and len(a) >= 2}
    return numbers, acronyms


def audit_slides_parity(slides_dir: Path, target_files: list, strict_slides: bool = False):
    """Compare extracted slides against lecture cheatsheet markdown files."""
    slides_dir = slides_dir.resolve()
    print("\n" + "-" * 70)
    print(f"INTER-STEP SLIDE PARITY AUDIT: {slides_dir}")
    print("-" * 70)

    extracted_files = sorted(slides_dir.glob("*_extracted.md"))
    if not extracted_files:
        print(f"[!] Warning: No '*_extracted.md' files found in '{slides_dir}'.")
        return False if strict_slides else True

    lecture_docs = {}
    combined_text = []
    for res in target_files:
        combined_text.append(res['text'])
        m = re.search(r'Lecture\s*(\d+)', res['file'].name, re.IGNORECASE)
        if m and res['file'].name.startswith('0'):
            lecture_docs[m.group(1)] = res
    full_corpus = "\n".join(combined_text).lower()

    parity_errors = False
    for ext_file in extracted_files:
        raw = ext_file.read_text(encoding='utf-8')
        lec_m = re.search(r'Lecture\s*(\d+)', ext_file.name, re.IGNORECASE)
        lec_id = lec_m.group(1) if lec_m else None
        target_res = lecture_docs.get(lec_id)
        target_raw = target_res['text'] if target_res else "\n".join(combined_text)
        target_text = re.sub(r'(\d),(\d{3})', r'\1\2', target_raw).lower()
        target_norm = re.sub(r'[^a-z0-9]+', '', target_text)
        target_name = target_res['file'].name if target_res else "MASTER corpus"

        slides = re.split(r'^## Slide ', raw, flags=re.M)[1:]
        image_only = []
        flagged_exs = []
        slide_gaps = []
        covered_slides = 0

        for s in slides:
            lines = s.splitlines()
            hdr = lines[0]
            num_m = re.match(r'(\d+)', hdr)
            s_num = int(num_m.group(1)) if num_m else 0
            body = "\n".join(l for l in lines[1:] if not l.startswith('*(VISUAL CONTENT')).strip()
            if "[POTENTIAL EXERCISE / QUESTION]" in hdr:
                flagged_exs.append(s_num)
            if "No extractable text or image-only slide" in body:
                image_only.append(s_num)
                continue

            # Skip boilerplate title / quote / break / references slides
            low = body.lower()
            if s_num == 1 or any(k in low for k in ("quote of the day", "have a break", "good luck for the final", "related video")):
                covered_slides += 1
                continue

            nums, acrs = extract_high_signal_tokens(body)
            # Ignore lone slide-number footer matching s_num
            nums.discard(str(s_num))
            missing_nums = sorted([n for n in nums if n not in target_text])
            missing_acrs = sorted([
                a for a in acrs
                if a.lower() not in target_text
                and re.sub(r'[^a-z0-9]+', '', a.lower()) not in target_norm
            ])

            if missing_nums or missing_acrs:
                slide_gaps.append((s_num, missing_nums, missing_acrs))
            else:
                covered_slides += 1

        print(f"  {ext_file.name} -> {target_name}")
        print(f"    Slides: {len(slides)} | Clean text-matched: {covered_slides} | Image-only/sparse: {image_only or 'None'} | Flagged ex slides: {flagged_exs or 'None'}")
        if slide_gaps:
            print(f"    [INFO] {len(slide_gaps)} slide(s) have numeric/acronym tokens not matched verbatim (verify against diagrams/rounded values):")
            for s_num, m_nums, m_acrs in slide_gaps[:10]:
                print(f"           Slide {s_num:2d}: nums={m_nums[:6]} acronyms={m_acrs[:6]}")
            if len(slide_gaps) > 10:
                print(f"           ... and {len(slide_gaps) - 10} more slide(s)")
            if strict_slides:
                parity_errors = True
        else:
            print("    [OK] 100% of slide numbers and technical acronyms matched!")

    return not parity_errors


def audit_directory(target_dir: Path, csv_path: Path = None, slides_dir: Path = None, strict_slides: bool = False):
    target_dir = target_dir.resolve()
    print("=" * 70)
    print(f"EXAM CHEATSHEET DEEP REGRESSION AUDIT: {target_dir}")
    print("=" * 70)

    md_files = sorted(list(target_dir.glob("*.md")))
    if not md_files:
        print(f"[!] No markdown files found in '{target_dir}'.", file=sys.stderr)
        return False

    all_found_exercises = set()
    has_errors = False
    audited_results = []

    for md_file in md_files:
        res = audit_file(md_file)
        audited_results.append(res)
        num_tables = len(res['table_errors'])
        num_dollars = len(res['dollar_errors'])
        num_exs = len(res['exercises'])
        num_schema = len(res['schema_warnings'])

        status = "[OK]" if num_tables == 0 and num_dollars == 0 and num_schema == 0 else "[FAIL]"
        print(f"{status:6} {md_file.name:<44} | Lines: {res['line_count']:<5} | Ex: {num_exs:<2} | Tables: {num_tables:<2} | Dollars: {num_dollars:<2} | SchemaErr: {num_schema:<2}")

        if num_tables > 0:
            has_errors = True
            for line_no, sample in res['table_errors'][:3]:
                print(f"       -> [TABLE] L{line_no}: {sample[:80]}")
            if num_tables > 3:
                print(f"       -> ... and {num_tables - 3} more table line(s)")

        if num_dollars > 0:
            has_errors = True
            for line_no, sample in res['dollar_errors'][:3]:
                print(f"       -> [DOLLAR] L{line_no}: {sample[:80]}")
            if num_dollars > 3:
                print(f"       -> ... and {num_dollars - 3} more dollar sign(s)")

        if num_schema > 0:
            has_errors = True
            for ex_num, missing_parts in res['schema_warnings']:
                print(f"       -> [SCHEMA] Exercise {ex_num} missing: {', '.join(missing_parts)}")

        for ex in res['exercises']:
            all_found_exercises.add(ex['ex_num'])

    print("\n" + "-" * 70)
    print("EXERCISE NUMBERING & CONTINUITY CHECK:")
    print("-" * 70)

    lecture_files = [r for r in audited_results if re.match(r'0\d_.*\.md', r['file'].name)]
    for res in lecture_files:
        ex_nums = [e['ex_num'] for e in res['exercises']]
        print(f"  {res['file'].name:<44} -> {len(ex_nums)} exercises: {', '.join(ex_nums) if ex_nums else 'None'}")

        seen = set()
        for num in ex_nums:
            if num in seen:
                print(f"       [!] DUPLICATE EXERCISE DETECTED: {num} in {res['file'].name}")
                has_errors = True
            seen.add(num)

    if csv_path:
        csv_path = csv_path.resolve()
        print("\n" + "-" * 70)
        print(f"CANONICAL SOURCE CSV CHECK: {csv_path.name}")
        print("-" * 70)
        if not csv_path.exists():
            print(f"[!] Warning: Specified CSV file '{csv_path}' does not exist.")
        else:
            canonical_exs = []
            with open(csv_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                next(reader, None)
                for row in reader:
                    if len(row) >= 2:
                        canonical_exs.append(row[1].strip())

            print(f"Canonical exercises in CSV: {len(canonical_exs)}")
            missing = [num for num in canonical_exs if num not in all_found_exercises]
            if missing:
                print(f"[FAIL] Missing {len(missing)} exercise(s) from cheatsheet: {', '.join(missing)}")
                has_errors = True
            else:
                print(f"[SUCCESS] All {len(canonical_exs)} canonical exercises present across cheatsheet files!")

    if slides_dir:
        slides_ok = audit_slides_parity(slides_dir, audited_results, strict_slides=strict_slides)
        if not slides_ok:
            has_errors = True

    print("\n" + "=" * 70)
    if has_errors:
        print("[AUDIT FAILED] Regression violations detected. Please resolve above issues.")
        print("=" * 70)
        return False
    else:
        print("[AUDIT PASSED] 100% Compliant: Zero Tables, Zero Dollars, Clean Exercises & Steps!")
        print("=" * 70)
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Regression & slide-parity auditor verifying 0 tables, 0 dollar signs, exercise step schemas, and slide coverage."
    )
    parser.add_argument("--dir", "-d", type=Path, default=Path("Cheatsheet"),
                        help="Cheatsheet directory to audit (default: Cheatsheet)")
    parser.add_argument("--csv", "-c", type=Path, default=None,
                        help="Optional canonical CSV problem bank to verify completeness")
    parser.add_argument("--slides-dir", "-s", type=Path, default=None,
                        help="Optional directory containing *_extracted.md files for inter-step slide parity check")
    parser.add_argument("--strict-slides", action="store_true",
                        help="Fail exit code if any extracted slide has unmatched numeric/acronym tokens")

    args = parser.parse_args()
    success = audit_directory(args.dir, args.csv, args.slides_dir, args.strict_slides)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
