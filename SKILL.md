---
name: exam-cheatsheet-builder
description: >-
  Builds, formats, verifies, audits, and exports exhaustive, high-yield exam cheatsheets and revision materials from lecture slides, PDFs, and exercise banks. Enforces strict zero-table formatting (Canva clipboard ready), zero LaTeX dollar signs (preventing clipboard text doubling bugs), punchy single-sentence explanations, step-by-step arithmetic calculations, ~1,200-line (1-page) to ~2,500-line (2-page) master markdown depth targets, automated assembly, inter-step slide parity & regression audit scripts, and zero-loss fixed-page A4 PDF packing (default 1 page, minimum 3.0pt font via binary-searched font sizing). Use whenever creating or updating exam cheatsheets, study guides, formula cards, slide solution banks, or printable cram-sheet PDFs ("make this md a 1-page PDF", "make this md a 2-page PDF", "fit all of it on N pages", "ทำชีทสอบ", "ย่อให้เหลือ 1 หน้า").
---

# Exam Cheatsheet Builder

A systematic, production-grade skill for turning complex lecture slide decks, syllabus PDFs, and problem sets into exhaustive, high-density exam cheatsheets optimized for quick memorization, exam-room retrieval, and flawless Canva copy-pasting.

---

## Core Tenets & Non-Negotiable Constraints

1. **Zero Markdown Tables (`| ... |`):**
   - **Why:** Markdown tables break column alignment, wrap awkwardly, and overflow when pasted into Canva text boxes (`T`).
   - **Enforcement:** All tabular comparisons must be converted into clean hierarchical bullet points with bold sub-keys or monospace formatted blocks.
2. **Zero LaTeX Dollar Signs (`$` / `$$`):**
   - **Why:** Browser clipboard rendering copies both raw LaTeX and formatted math (the notorious `p=17 p=17` duplication bug).
   - **Enforcement:** Use plain Unicode math symbols (`mod`, `^`, `*`, `/`, `XOR`, `!=`, `<=`, `>=`, `->`, `~=`). Never include literal `$` characters anywhere in output files (use `%VAR%` or `[VAR]` for code/env variables).
3. **Punchy, Single-Sentence Bullet Format:**
   - **Why:** Multi-clause paragraphs and narrative fluff reduce scan speed during timed exams.
   - **Enforcement:** Every concept must be expressed in 1-2 concise, high-yield sentences: `- **Term / Concept:** Clear, direct definition and key mechanism.`
4. **Complete Step-by-Step Calculation Walkthroughs:**
   - **Why:** Students need exact arithmetic steps in the exam room to verify intermediate numbers.
   - **Enforcement:** Show full divisions, quotients, remainders, bit-by-bit truth tables, matrix lookups, and memory offset formulas.
5. **No Exercise Shadowing / Numbering Collisions:**
   - **Why:** Inserting newly discovered slide exercises into existing numbering can accidentally overwrite original exercises.
   - **Enforcement:** Always append and reconcile against the canonical source database; maintain strict sequential ordering across all modules.

---

## The 6-Phase End-to-End Workflow (with Inter-Step Slide Parity Gates)

```
[Phase 1: Discovery]   --> Extract slide text + render visual/diagram/handwritten slides via pymupdf
  |-- Gate 1->2: Confirm image-only, table, and diagram slides were visually inspected
[Phase 2: Drafting]    --> Write modular chapters (~280-350 lines/deck; ~2,500 lines full course)
[Phase 3: Solutions]   --> Detail full step-by-step walkthroughs for all slide exercises & examples
  |-- Gate 3->4: Audit every intermediate step & slide number against source slides before assembly
[Phase 4: Assembly]    --> Automatically build MASTER, ALL-IN-ONE, and EXERCISE BANK compilations
[Phase 5: Audit]       --> Run automated regex + slide-parity audit (0 tables, 0 dollars, 100% slide match)
[Phase 6: PDF Export]  --> Pack compiled .md into fixed N-page A4 PDF (default 2 pages) with 0 missing tokens
```

---

### Phase 1: Material Discovery & Source Extraction
1. **Locate and Extract Slide PDFs:**
   - Extract raw text from all lecture PDFs using `pypdf` to capture every slide header, diagram caption, code snippet, and problem statement:
     ```bash
     python scripts/extract_slides.py --input-dir . --output-dir scratch/extracted_slides
     ```
2. **Visual Inspection Gate (Before Phase 2 Drafting):**
   - Identify every slide with embedded non-template images, tables, diagrams, sparse text, or `*(No extractable text or image-only slide)*` using `pymupdf`.
   - Render those slides to PNGs (or 2x2 / 3x3 montage grids) and inspect them directly so diagrams, embedded tables, and handwritten instructor annotations are never missed.
3. **Parse Ground-Truth Exercise Tables:**
   - Check for existing CSV or question dumps (`Canva_CSV/*Exercises*.csv`).
   - Create a single master checklist of every question, slide reference number, and expected solution.

---

### Phase 2: Modular Chapter Drafting & Formatting
Draft each lecture module as an independent file (`01_Lecture1...md` to `08_Lecture8...md`).
- Follow the formatting rules and depth standards in [references/formatting_rules.md](./references/formatting_rules.md).
- **Target Line-Count & Exhaustiveness Note (~1,200 lines for 1-page / ~2,500 lines for 2-page):**
  - Target **~1,200 lines** in `MASTER_EXAM_CHEATSHEET.md` when packing onto **1 A4 landscape page** at `>= 3.0pt` (e.g., ~600 lines/deck for 2-deck sets), or **~2,500 lines** (~280–350 lines per module across 7–8 decks) for **2 A4 landscape pages**.
  - Achieve target line depth through **high-density coverage and hierarchical decomposition, never narrative fluff**:
    - Convert every slide table into **one hierarchical sub-bullet per attribute** (instead of packing 6 attributes onto one semicolon-separated line).
    - Include **complete code snippets, CLI/Docker commands, configuration XML/rules, protocol step-by-step message flows, and exact numbers/thresholds/dates** from every slide (render image-only diagram/code slides with `pymupdf` if `extract_slides.py` returns blank text).
    - Turn **every slide example, case study, and in-class activity** into a numbered `### Exercise X.Y` block with full trace steps.
    - Keep 2-space nested indentation (`- Parent` -> `  - Child` -> `    - Subchild`) so CommonMark renders nested lists cleanly both in Markdown and inline in Phase 6 PDFs.
- Structure each chapter into:
  - Top header with Canva copy-paste guide note.
  - Numbered concept sections covering all slide topics.
  - Dedicated final section: `## N. Worked Slide Exercises & Verified Solutions (Lecture X)`.

**Example Concept Bullet:**
```markdown
- **Base & Bounds Registers (Dynamic Relocation):**
  - **Base Register:** Stores the physical starting address of the active user process in RAM.
  - **Bounds (Limit) Register:** Stores the maximum allowable memory length allocated to the process.
  - **Hardware Check:** MMU verifies `0 <= Logical Address < Bounds`; if valid, computes `Physical Address = Base + Logical Address`; if invalid, triggers a segmentation fault trap.
```

---

### Phase 3: Detailed Step-by-Step Exercise Engineering
For every calculation or conceptual exercise:
1. Provide the exact problem statement and slide reference (`(Slide Z)` or `(Slides X-Y)`).
2. Follow standard derivation templates from [references/calculation_templates.md](./references/calculation_templates.md).
3. Walk through all arithmetic and state transitions step-by-step:
   - **Modulo Arithmetic:** Show dividend, divisor, quotient, remainder, and positive wrap for negative numbers (`-3 mod 26 = 23`).
   - **Bitwise XOR:** Show 8-bit or 48-bit binary truth tables with bit-by-bit evaluations.
   - **S-Box Lookups:** High nibble (row hex) and low nibble (column hex) coordinate mapping.
   - **Memory Layouts:** Exact byte offsets (`Buffer + Padding + Saved EBP = Offset to EIP`).
   - **Network/Switching Traces:** Show every intermediate hop, port, VCI/VPI swap, MAC table snapshot, stream order, and step letter (`a, b, c...`) matching the slide diagram.
4. End with a bold **Verified Final Answer** block for rapid verification.
5. **Inter-Step Parity Gate (Before Phase 4 Assembly):**
   - Cross-check each module against `scratch/extracted_slides/*_extracted.md` and rendered slide PNGs (`python scripts/audit_cheatsheet.py --dir Cheatsheet/ --slides-dir scratch/extracted_slides`) before assembling master files; resolve any missing numbers, diagram labels, or step mismatches first.

---

### Phase 4: Automated Cheatsheet Assembly
Never manually copy-paste chapters into the master files; always use the automated assembly script to guarantee 100% synchronization:

```bash
python scripts/assemble_cheatsheet.py --input-dir Cheatsheet/
```

**Outputs generated:**
- `MASTER_EXAM_CHEATSHEET.md`: Full combined cheatsheet across all modules.
- `ALL_IN_ONE_MASTER_CHEATSHEET.md`: Mirror copy for different export targets.
- `ALL_SLIDE_EXERCISES_AND_SOLUTIONS.md`: Dedicated problem bank containing all worked exercises and calculations.

---

### Phase 5: Deep Regression & Slide-Parity Audit
Run the automated verification script to validate every file against formatting constraints, exercise step structure, and slide-by-slide parity before delivering to the user:

```bash
python scripts/audit_cheatsheet.py --dir Cheatsheet/ --slides-dir scratch/extracted_slides
```

**Verification Checklist:**
- [ ] Table line count == 0 (`| ... |` check).
- [ ] Dollar sign count == 0 (`$` check).
- [ ] Every canonical exercise from source CSVs / flagged slides is present, sequentially numbered, and includes Slide Ref + Problem Statement + Step-by-Step walkthrough + Verified Final Answer.
- [ ] Every non-boilerplate slide's key technical terms, numbers, units, and diagram/handwritten values match the cheatsheet (`--slides-dir` audit).
- [ ] No dropped or shadowed exercises.
- [ ] Compiled `MASTER_EXAM_CHEATSHEET.md` meets depth target (~2,500 lines for full multi-lecture courses, unless user requests a shorter summary or fewer decks).

---

### Phase 6: Zero-Loss Fixed-Page A4 PDF Export (Optional / On Request)
When the user asks for a printable N-page PDF (e.g., "make this md a 1-page PDF", "fit all of it on 1 page", "ทำชีทสอบ", "ย่อให้เหลือ 1 หน้า"), pack the compiled Markdown into an N-page A4 PDF with **zero information loss** using `scripts/build_cheatsheet_pdf.py`:

```bash
python scripts/build_cheatsheet_pdf.py Cheatsheet/MASTER_EXAM_CHEATSHEET.md --pages 1
```

**How It Works (`markdown-it-py` + `pymupdf` + headless Chrome/Edge):**
1. **CommonMark Parsing (`markdown-it`):** Preserves 2-space nested lists and code fences inside lists (unlike `python-markdown`).
2. **Dense Multi-Column Packing:** Uses `Arial Narrow`, `pre-wrap` + `word-break: break-all` code blocks, and inline nested lists (`parent ▸ child • subchild`) with literal ordered-list numbers (`1.`).
3. **Binary-Search Font Sizing:** Searches `--min-font` (default `3.0pt`) to `--max-font` (`9.0pt`) in 0.05pt steps for the **largest font size** that fits strictly within `--pages N`.
4. **Word-for-Word Completeness Gate:** Counts every alphanumeric token in the Markdown source and verifies **0 missing tokens** in the rendered PDF text (exits `1` if anything is missing).

**Key Flags:**
- `--pages N` (default `1`): Target page budget.
- `--cols N` (default `5`): 5 columns suits A4 landscape (~1,200-line cheatsheets fit on 1 page at `>= 3.0pt`; ~2,500-line cheatsheets fit on 2 pages at ~3.0–3.5pt); try `6` if it barely overflows, or `3–4` with `--portrait`.
- `--min-font` (default `3.0`): Enforces minimum `3.0pt` font floor so printouts stay legible.
- `--portrait`: Switch from A4 landscape (default) to A4 portrait.
- `--line-height` (default `1.07`): Raise only if there is vertical slack.
- `--drop-blockquotes`: Omit `>` meta notes (e.g., Canva copy-paste banners) ONLY when they hold no exam facts—always report to the user what was dropped.

**Post-Export Verification & User Handoff:**
- Confirm `completeness: X source tokens, 0 missing` before reporting success.
- Render a 300-dpi crop via `pymupdf` (`page.get_pixmap(dpi=300, clip=Rect(...))`) and visually inspect to catch glyph/CSS glitches.
- Tell the user the **final font size** (e.g., `3.49pt`), page orientation (**A4 landscape** or **portrait**), and instruct them to print at **100% / Actual size** (fit-to-page shrinks text further).

---

## Editor Buffer Caching Notice
When external scripts update master cheatsheet files, open editor tabs (VS Code, Notepad, browser previews) may retain cached memory buffers:
- Instruct the user to **close and reopen the file tab** or reload their editor to see updated line counts and contents.
