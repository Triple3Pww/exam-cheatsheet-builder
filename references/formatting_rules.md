# Cheatsheet Formatting & Canva Compatibility Rules

This reference defines the strict syntactic and structural rules for generating exam cheatsheets optimized for high retrieval speed, zero clipboard errors, and instant paste into Canva graphic design templates.

---

## 1. The Zero-Table Rule (Canva Clipboard Compatibility)

### The Problem
When you copy a Markdown table containing vertical pipes and header separators, pasting it into a Canva single text box (using keyboard shortcut `T`) results in:
- Broken tab delimiters and collapsed columns.
- Horizontal text overflow outside the canvas margins.
- Misaligned cells requiring manual per-row realignment.

### The Solution: Hierarchical Comparative Bullets
Always convert comparative tables into clean, hierarchical bullet clusters:

```markdown
- **DES (Data Encryption Standard):**
  - **Block Size:** 64 bits (processes 32-bit halves via Feistel network).
  - **Key Size:** 56 bits effective (64-bit input minus 8 parity bits dropped in PC-1).
  - **Rounds:** 16 rounds with 48-bit subkeys per round.
  - **Security Status:** Broken; insecure against brute force (key space is 2^56).

- **AES (Advanced Encryption Standard - 128 bit):**
  - **Block Size:** 128 bits (4x4 byte state array).
  - **Key Size:** 128 bits (10 rounds), 192 bits (12 rounds), or 256 bits (14 rounds).
  - **Structure:** Substitution-Permutation Network (SPN), non-Feistel.
  - **Security Status:** Secure; resistant to all known practical cryptanalysis.
```

When pasted into Canva, this structure preserves typography, indentation, and fits cleanly within single-column or multi-column A4 cheatsheet grids.

---

## 2. The Zero-LaTeX Rule (Preventing Clipboard Math Duplication)

### The Root Cause: Browser DOM Math Doubling
Web-based markdown previewers (GitHub, Notion, VS Code Webview) use MathJax or KaTeX to render LaTeX expressions (like LaTeX math blocks). Under the hood, these libraries create two DOM layers:
1. An invisible MathML/TeX source tag: `<annotation encoding="application/x-tex">p = 17</annotation>`
2. A visible HTML span tree: `<span class="mord mathnormal">p</span> = <span class="mord">17</span>`

When a user highlights and copies this text, the browser clipboard engine captures both the hidden TeX source and the visible text. Upon pasting into Canva or plain text editors, the result is duplicated text:
- `p = 17 p = 17`
- `(a + b) mod n (a + b) mod n`
- `C = M^e mod n C = M^e mod n`

### The Solution: Plain Unicode Math Notation
Never use literal dollar signs or double dollar signs anywhere in the document. Express mathematical formulas using clean standard ASCII / Unicode notation:

- **Modulo Arithmetic:** Use `C = (P + K) mod 26` (instead of LaTeX pmod syntax).
- **Modular Inverses:** Use `d = e^-1 mod phi(n)`.
- **Exponentiation:** Use `C = M^e mod n` or `2^56`.
- **Bitwise XOR:** Use `R_i = L_{i-1} XOR F(R_{i-1}, K_i)`.
- **Inequalities:** Use `0 <= addr < bounds` (instead of LaTeX le).
- **Not Equal:** Use `x != y` (instead of LaTeX neq).
- **Multiplication:** Use `a * b` or `a x b` (never times symbol).
- **Implication / Equivalence:** Use `A -> B`, `A <-> B`.
- **Square Root / Sets:** Use `sqrt(N)`, `x in S`.

### Code & Environment Variable Exception Rule
In shell or programming contexts, avoid using literal dollar signs for variables directly, as automated regex checkers flag it. Use:
- `%VAR%` (Windows format)
- `[VAR]` or `{VAR}`
- `VAR` without symbol

---

## 3. High-Yield Punchy Bullet Style Guide

Cheatsheets are designed for high-stress, rapid lookup under exam conditions. Every entry must maximize signal and eliminate narrative fluff.

### Structure of an Ideal Concept Bullet:
```markdown
- **Concept Name:** Core mechanism in 1-2 punchy sentences. Key formula or property highlighted in monospace.
  - **Property 1:** Direct factual attribute or constraint.
  - **Property 2:** Failure mode, countermeasure, or exam edge case.
```

### Examples:
- **Good (High-Yield):**
  - **Same-Origin Policy (SOP):** Browser sandbox restricting scripts from accessing resources across different origins. Origin is defined as the exact tuple `(Protocol, Host, Port)`. Paths are ignored during origin matching.
- **Bad (Verbose Fluff):**
  - *In today's web ecosystem, web browsers have implemented a security mechanism known as the Same-Origin Policy. The basic idea behind this policy is that when a script runs on a web page, we don't want it to access another web page unless they share the same origin, which consists of three elements...*

---

## 4. Exercise & Problem Structure Standards

Every exercise in the cheatsheet must follow this exact schema:

```markdown
### Exercise X.Y: Problem Title (Slide Ref)
- **Problem Statement:** Exact question text, numerical constraints, and target unknowns.
- **Step-by-Step Arithmetic / Rationale:**
  - 1. Identify given variables with units.
  - 2. State governing mathematical formula in plain text.
  - 3. Detail all intermediate arithmetic steps (divisions, remainders, bit XORs).
  - 4. Address edge cases (e.g., negative modulo wrapping: `-3 mod 26 = 23`).
- **Verified Final Answer:** Bolded, unmistakable final result with units and sanity checks.
```

---

## 5. Target Volume & Line-Depth Standards (~1,200 Lines / 1-Page & ~2,500 Lines / 2-Page)

Target **~1,200 lines** in `MASTER_EXAM_CHEATSHEET.md` for a **1-page A4 landscape PDF** (`>= 3.0pt` minimum font), or **~2,500 lines** (**~280–350 lines per modular lecture file** across 7–8 decks) for a **2-page A4 landscape PDF**.

### How to Hit Target Line Depth with High Signal (Zero Fluff)
- **Decompress Semicolon Packing into Hierarchical Sub-Bullets:** Never cram 5 comparisons onto a single long bullet line; give each attribute (`Mechanism`, `OSI Layer`, `Key Size`, `Strength`, `Weakness`, `Countermeasure`) its own 2-space indented bullet.
- **Capture All Concrete Slide Artifacts:** Include exact CLI/Docker commands, code blocks (`bcrypt`, `SQLi`, `Spring Security`, `web.xml`, `HMAC`), packet/header layouts, statistical metrics, historical dates/numbers, and threshold values.
- **Inspect Image-Only Slides:** Whenever `extract_slides.py` shows `*(No extractable text or image-only slide)*` or sparse text on diagram/code slides, render those pages with `pymupdf` and transcribe every rule set, protocol arrow, code line, and worked table into zero-table hierarchical bullets.
- **Promote Every Slide Example & Activity to a Worked Exercise:** Every numbered example, case study (e.g., EchoLeak, Adobe 2013, LAION-400M), and in-class spot-the-bug activity should have a dedicated `### Exercise X.Y` block with numbered derivation steps and a bold **Verified Final Answer**.
- **PDF Packing Compatibility:** Keeping strict 2-space CommonMark indentation allows `scripts/build_cheatsheet_pdf.py` to pack a ~1,200-line cheatsheet onto **1 A4 landscape page** (or ~2,500 lines onto **2 A4 landscape pages**) at **`>= 3.0pt` font** with `0 missing tokens` when the user requests a printable cram sheet.

---

## 6. Inter-Step Slide Parity Audit Checklist

Run slide parity verification **between steps** (after drafting/exercises and again after assembly) via `python scripts/audit_cheatsheet.py --dir Cheatsheet/ --slides-dir scratch/extracted_slides`:
- **Slide-by-Slide Token & Numeric Parity:** Every slide's technical terms, acronyms, thresholds, frequencies, bit widths, and data rates appear accurately in the corresponding lecture module.
- **Image/Diagram & Handwritten Annotation Parity:** Every slide containing diagrams, embedded tables, or instructor handwriting has been rendered via `pymupdf` and transcribed into zero-table hierarchical bullets.
- **Exercise Step-Schema Integrity:** Every `### Exercise X.Y` block contains a slide reference, `- **Problem Statement:**`, `- **Step-by-Step ...:**` with matching intermediate values/labels, and `- **Verified Final Answer:**`.
