#!/usr/bin/env python3
"""
verify_coverage.py
------------------
100% Content-Coverage Gate for Exam Cheatsheet Builder.

Proves that every piece of content on every source slide made it into the
compiled cheatsheet. For each slide in scratch/extracted_slides/*_extracted.md it
extracts every content term -- numbers, acronyms, and every non-stopword word
(>= 4 letters, lightly stemmed so "encrypts" matches "encryption") -- and checks
each one against the compiled cheatsheet.

A term counts as accounted for only if it is either:
  1. COVERED  -- present in the cheatsheet, or
  2. WAIVED   -- listed in the waivers file with a written reason
                 (e.g. instructor name, copyright footer, admin info).

Image-only / no-text slides cannot be checked by text, so each one MUST have an
"(image)" waiver confirming it was visually inspected and its content captured.

Exit code is 0 only when 100% of terms on 100% of slides are accounted for.

Usage:
    python verify_coverage.py --slides-dir scratch/extracted_slides \
        --cheatsheet Cheatsheet/MASTER_EXAM_CHEATSHEET.md \
        --waivers Cheatsheet/coverage_waivers.md \
        --report scratch/coverage_report.md

Waivers file format (one per line, reason after " -- " is required):
    - Lecture3 slide 12: (image) -- S-box diagram captured in Exercise 3.4
    - Lecture3 slide 7: instructor, office, hours -- admin info, not exam content
    - * slide *: copyright, reserved -- footer on every slide
  <deck> is matched case-insensitively as a substring of the extracted file name;
  "*" means every deck / every slide.

Limitation: Thai-script words are not tokenized (no spaces between Thai words),
so Thai-only slide text must be checked visually and waived as "(image)".
"""

import sys
import re
import argparse
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


STOPWORDS = {
    # function words / filler (only words >= 4 letters matter; shorter ones are dropped anyway)
    'that', 'this', 'with', 'from', 'have', 'been', 'will', 'they', 'their', 'them',
    'then', 'than', 'when', 'what', 'which', 'where', 'there', 'these', 'those',
    'into', 'onto', 'also', 'only', 'such', 'each', 'more', 'most', 'some', 'many',
    'much', 'very', 'just', 'over', 'under', 'about', 'after', 'before', 'between',
    'through', 'both', 'either', 'neither', 'other', 'another', 'same', 'does',
    'done', 'make', 'makes', 'made', 'well', 'within', 'without', 'while', 'would',
    'could', 'should', 'must', 'need', 'needs', 'like', 'your', 'yours', 'ours',
    'here', 'next', 'last', 'because', 'since', 'different', 'even', 'every',
    'here', 'into', 'itself', 'less', 'like', 'once', 'same', 'were', 'being',
    'upon', 'whom', 'whose', 'why', 'how', 'can', 'may', 'might', 'shall', 'yet',
    'still', 'thus', 'hence', 'therefore', 'however', 'although', 'though', 'unless',
    'until', 'again', 'further', 'already', 'always', 'never', 'often', 'usually',
    'what', 'whatever', 'whenever', 'wherever', 'whether', 'among', 'against',
    'above', 'below', 'across', 'along', 'around', 'behind', 'beyond', 'during',
    'toward', 'towards', 'via', 'etc', 'i.e', 'e.g',
    # generic verbs (carry no exam fact on their own)
    'use', 'uses', 'used', 'using', 'propose', 'proposed', 'proposes', 'provide',
    'provides', 'provided', 'allow', 'allows', 'allowed', 'require', 'requires',
    'required', 'include', 'includes', 'included', 'including', 'contain', 'contains',
    'consist', 'consists', 'describe', 'describes', 'described', 'show', 'shows',
    'shown', 'give', 'gives', 'given', 'take', 'takes', 'taken', 'keep', 'keeps',
    'call', 'called', 'calls', 'known', 'become', 'becomes', 'mean', 'means',
    'apply', 'applies', 'applied', 'perform', 'performs', 'performed', 'help', 'helps',
    'want', 'wants', 'find', 'finds', 'found', 'work', 'works', 'worked', 'need',
    'needed', 'based', 'following', 'follows', 'consider', 'considered', 'refer',
    'refers', 'note', 'notes', 'example', 'examples', 'instead', 'rather', 'able',
    # slide chrome / course boilerplate
    'slide', 'slides', 'lecture', 'lectures', 'page', 'figure', 'source', 'sources',
    'reference', 'references', 'today', 'agenda', 'outline', 'overview', 'contents',
    'thank', 'thanks', 'question', 'questions', 'quote', 'break', 'good', 'luck',
    'mahidol', 'university', 'faculty', 'wisdom', 'land', 'http', 'https', 'html',
    'youtube', 'watch', 'wikipedia', 'wiki', 'extractable', 'text', 'image',
    'potential', 'exercise', 'exercises',
}

BOILERPLATE_MARKERS = ("quote of the day", "have a break", "good luck for the final", "related video")

SUFFIXES = ('ations', 'ation', 'ings', 'ing', 'ions', 'ion', 'ers', 'er',
            'ies', 'es', 'ed', 'ly', 's')


def stem(word: str) -> str:
    w = word.lower()
    for suf in SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            if suf == 'ies':
                w += 'y'
            break
    return w


def norm_numbers(text: str) -> str:
    return re.sub(r'(\d),(\d{3})', r'\1\2', text)


def slide_terms(body: str, slide_num: int):
    """Return {display_term: kind} for every content term on a slide."""
    cleaned = re.sub(r'https?://\S+|www\.\S+', ' ', body)
    cleaned = re.sub(r'MAHIDOL UNIVERSITY,?\s*FACULTY OF ICT', ' ', cleaned, flags=re.I)
    cleaned = norm_numbers(cleaned)
    terms = {}
    for n in re.findall(r'(?<![\w.])\d+(?:\.\d+)?(?![\w])', cleaned):
        if n != str(slide_num):          # ignore the slide-number footer
            terms[n] = 'num'
    for w in re.findall(r"[A-Za-z][A-Za-z0-9'\-]*[A-Za-z0-9]|[A-Za-z]", cleaned):
        w = w.strip("'-")
        if re.fullmatch(r'[A-Z][A-Z0-9\-]+', w) and len(w) >= 2:
            if w.lower() not in STOPWORDS:
                terms[w] = 'acr'
        elif len(w) >= 4 and w.lower() not in STOPWORDS:
            terms.setdefault(w.lower(), 'word')
    return terms


class Corpus:
    def __init__(self, text: str):
        text = norm_numbers(text)
        low = text.lower()
        self.numbers = set(re.findall(r'(?<![\w.])\d+(?:\.\d+)?(?![\w])', text))
        words = re.findall(r"[a-z][a-z0-9'\-]*[a-z0-9]|[a-z]", low)
        self.words = set()
        self.stems = set()
        for w in words:
            for part in {w, *re.split(r"[-']", w)}:
                if part:
                    self.words.add(part)
                    self.stems.add(stem(part))
        self.squashed = re.sub(r'[^a-z0-9]+', '', low)

    def has(self, term: str, kind: str) -> bool:
        if kind == 'num':
            return term in self.numbers
        if kind == 'acr':
            t = term.lower()
            return t in self.words or re.sub(r'[^a-z0-9]+', '', t) in self.squashed
        parts = [p for p in re.split(r"[-']", term) if p]
        return term in self.words or stem(term) in self.stems or \
            (len(parts) > 1 and all(stem(p) in self.stems for p in parts))


def load_waivers(path: Path):
    waivers = []
    if not path or not path.exists():
        return waivers, []
    bad = []
    rx = re.compile(r'^\s*[-*]\s*(?P<deck>\S+)\s+slide\s+(?P<slide>\d+|\*)\s*:\s*(?P<terms>.+?)\s+--\s+(?P<reason>\S.*)$', re.I)
    for i, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip().startswith(('-', '*')) or 'slide' not in line.lower():
            continue
        m = rx.match(line)
        if not m:
            bad.append((i, line.strip()))
            continue
        terms = {t.strip().lower() for t in m.group('terms').split(',') if t.strip()}
        waivers.append({
            'deck': m.group('deck').lower(),
            'slide': m.group('slide'),
            'terms': terms,
            'stems': {stem(t) for t in terms},
            'reason': m.group('reason').strip(),
            'line': i,
            'used': False,
        })
    return waivers, bad


def waived(waivers, deck: str, slide: int, term: str) -> bool:
    t = term.lower()
    for w in waivers:
        if (w['deck'] == '*' or w['deck'] in deck.lower()) and \
           (w['slide'] == '*' or int(w['slide']) == slide) and \
           (t in w['terms'] or stem(t) in w['stems']):
            w['used'] = True
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description="Fail unless 100% of slide content is in the cheatsheet (or explicitly waived).")
    ap.add_argument('--slides-dir', '-s', type=Path, default=Path('scratch/extracted_slides'))
    ap.add_argument('--cheatsheet', '-c', type=Path, nargs='+', default=[Path('Cheatsheet/MASTER_EXAM_CHEATSHEET.md')],
                    help='Compiled cheatsheet file(s) to check against (default: Cheatsheet/MASTER_EXAM_CHEATSHEET.md)')
    ap.add_argument('--waivers', '-w', type=Path, default=Path('Cheatsheet/coverage_waivers.md'))
    ap.add_argument('--report', '-r', type=Path, default=None, help='Write the full per-slide missing-term report here')
    args = ap.parse_args()

    missing_files = [p for p in args.cheatsheet if not p.exists()]
    if missing_files:
        print(f"[!] Cheatsheet file(s) not found: {', '.join(map(str, missing_files))}", file=sys.stderr)
        sys.exit(1)
    corpus = Corpus("\n".join(p.read_text(encoding='utf-8') for p in args.cheatsheet))

    decks = sorted(args.slides_dir.glob('*_extracted.md'))
    if not decks:
        print(f"[!] No '*_extracted.md' files in '{args.slides_dir}'. Run extract_slides.py first.", file=sys.stderr)
        sys.exit(1)

    waivers, bad_waivers = load_waivers(args.waivers)

    print('=' * 70)
    print('100% CONTENT-COVERAGE GATE  (slides -> cheatsheet)')
    print('=' * 70)
    print(f"Cheatsheet: {', '.join(p.name for p in args.cheatsheet)}")
    print(f"Waivers:    {args.waivers if args.waivers.exists() else '(none)'} -- {len(waivers)} entr(ies)")
    for i, line in bad_waivers:
        print(f"  [FAIL] Waiver L{i} unparseable (needs '- <deck> slide <N|*>: terms -- reason'): {line[:80]}")

    total = covered = waived_n = 0
    failing_slides = []
    report = ['# Coverage Report', '']

    for deck in decks:
        deck_name = deck.name.replace('_extracted.md', '')
        raw = deck.read_text(encoding='utf-8')
        slides = re.split(r'^## Slide ', raw, flags=re.M)[1:]
        d_ok = d_fail = d_skip = 0
        report.append(f'## {deck_name}')
        for s in slides:
            lines = s.splitlines()
            m = re.match(r'(\d+)', lines[0])
            s_num = int(m.group(1)) if m else 0
            body = "\n".join(l for l in lines[1:]
                             if l.strip() != '---' and not l.startswith('*(VISUAL CONTENT')).strip()

            # Slides with diagrams/pictures: the text check below can't see the visual part,
            # so an "(image)" waiver (= "I rendered it, inspected it, captured it") is required too.
            if '[HAS IMAGE]' in lines[0] and body and 'No extractable text' not in body:
                if not waived(waivers, deck_name, s_num, '(image)'):
                    d_fail += 1
                    failing_slides.append((deck_name, s_num, ['([HAS IMAGE] slide: visual part not verified / no "(image)" waiver)']))
                    report.append(f'- Slide {s_num}: HAS IMAGE, needs visual check + "(image)" waiver')
                    continue

            if 'No extractable text or image-only slide' in body or not body:
                if waived(waivers, deck_name, s_num, '(image)'):
                    d_ok += 1
                else:
                    d_fail += 1
                    failing_slides.append((deck_name, s_num, ['(image-only slide: not visually verified / no "(image)" waiver)']))
                    report.append(f'- Slide {s_num}: IMAGE-ONLY, needs visual check + "(image)" waiver')
                continue
            if any(k in body.lower() for k in BOILERPLATE_MARKERS):
                d_skip += 1
                report.append(f'- Slide {s_num}: skipped (boilerplate: quote/break/good-luck/video)')
                continue

            terms = slide_terms(body, s_num)
            miss = []
            for t, kind in terms.items():
                total += 1
                if corpus.has(t, kind):
                    covered += 1
                elif waived(waivers, deck_name, s_num, t):
                    waived_n += 1
                else:
                    miss.append(t)
            if miss:
                d_fail += 1
                failing_slides.append((deck_name, s_num, sorted(miss)))
                report.append(f'- Slide {s_num}: MISSING {len(miss)}/{len(terms)} -> {", ".join(sorted(miss))}')
            else:
                d_ok += 1
        status = '[OK]  ' if d_fail == 0 else '[FAIL]'
        print(f"{status} {deck_name:<40} slides {len(slides):>3} | complete {d_ok:>3} | incomplete {d_fail:>3} | boilerplate {d_skip:>2}")
        report.append('')

    for w in waivers:
        if not w['used']:
            print(f"  [WARN] Waiver L{w['line']} matched nothing (stale?): {w['deck']} slide {w['slide']}: {', '.join(sorted(w['terms']))}")

    pct = 100.0 * (covered + waived_n) / total if total else 100.0
    print('-' * 70)
    print(f"Content terms: {total} | in cheatsheet: {covered} | waived: {waived_n} | MISSING: {total - covered - waived_n}")
    print(f"Coverage: {pct:.2f}%  |  incomplete slides: {len(failing_slides)}")

    if failing_slides:
        print('-' * 70)
        for deck_name, s_num, miss in failing_slides[:25]:
            shown = ', '.join(miss[:12]) + (f' ... (+{len(miss) - 12})' if len(miss) > 12 else '')
            print(f"  {deck_name} slide {s_num}: {shown}")
        if len(failing_slides) > 25:
            print(f"  ... and {len(failing_slides) - 25} more slide(s) -- see --report")

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text("\n".join(report) + "\n", encoding='utf-8')
        print(f"Full report: {args.report}")

    ok = not failing_slides and not bad_waivers
    print('=' * 70)
    print('[COVERAGE PASSED] 100% of slide content is in the cheatsheet (or explicitly waived).' if ok
          else '[COVERAGE FAILED] Add each missing term to the cheatsheet, or waive it with a reason. Then re-run.')
    print('=' * 70)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
