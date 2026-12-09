# BME GTK Formal Guidelines Quick Reference

Distilled from `formai_guide.txt` (*Útmutató a projektfeladatok, szakdolgozatok és diplomamunkák formai követelményei teljesítéséhez*):

## 1. Length & Structure
- **BSc thesis target length**: **65.000 – 140.000 characters without spaces** (includes figures/tables text, TOC, and bibliography).
- **MSc thesis target length**: 100.000 – 140.000 characters without spaces.
- **Required sections in order**:
  1. Címlap („Szakdolgozat” for BSc)
  2. Tartalmi kivonat (1–2 pages; executive summary / "mini dolgozat", **not** a prose table of contents)
  3. Tartalomjegyzék (all main & subheadings with exact matching titles and updated page numbers)
  4. Bevezetés (short — a few paragraphs stating topic, goal, and context; no deep background)
  5. Fő rész (arguments backed by data, calculations, and authoritative citations; facts clearly separated from opinions)
  6. Összegzés (narrative conclusions closing the main body — distinct from the standalone Tartalmi kivonat)
  7. Irodalomjegyzék
  8. Függelékek (mellékletek) — background data/code/long tables (~8–10 pages soft guideline)

## 2. Numbering, Headings & Paragraphs
- **Decimal numbering only**: `1.`, `1.1.`, `1.1.1.` — never mix Roman numerals or letters into chapter numbering.
- **Minimum two siblings**: Do not create `X.1.` unless `X.2.` also exists.
- **No "senki földje"**: A chapter containing subheadings may have at most a few introductory sentences before `X.1.`, never multiple paragraphs or pages.
- **Heading punctuation**: Never end a heading with a period (`.`) or colon (`:`), and never put citations inside a heading.
- **Spacing**: Do not insert blank lines between paragraphs or around headings (use the template's built-in paragraph styles).

## 3. Citations & Bibliography (Harvard Style)
- Every borrowed fact, number, or idea must be cited in-text at the exact point of use; every in-text citation must appear in `Irodalomjegyzék`, and every bibliography item should be cited in-text.
- Secondary citations use `id.:` (not `in:`), e.g. `(Neisser, 1997, id.: Goleman, 2002, 34)` — avoid whenever original source is accessible.
- Modified borrowings must state the modification, e.g. `(Orridge, 2009 alapján)`.
- Never put a raw URL in place of a proper Harvard in-text or figure/table source citation.

## 4. Figures & Tables
- **Captions**: Table titles go **above** the table (`N. táblázat: ...`); figure titles go **below** the figure (`N. ábra: ...`).
- **Single title only**: Remove embedded chart titles inside images if a caption already appears underneath.
- **Numbered references only**: Reference strictly by number (`a 3. ábrán`, `ld. 2. táblázat`); never use relative phrases like `az alábbi ábrán` or `a következő táblázatban`.
- **Layout**: Never start a chapter/subchapter directly with a figure or table. Keep captions on the same page as their figure/table. Keep single-page tables unbroken across pages.
- **Language & Axes**: Hungarian labels in Hungarian text (or translate foreign labels right below/in text); quantitative charts must label both axes and units.
- **Spacing**: Leave 1–2 empty lines before figures and after tables; if deleting a `"Forrás: ..."` line under a self-made figure, ensure spacing prevents the caption from colliding with body text.

## 5. Mathematical Formulas
- Number equations right-aligned in parentheses: `(1)`, `(2)`, etc., and reference them as `a (3) egyenletből`.
- Define every mathematical variable on first appearance; italicize mathematical variables in prose (`a` variable vs. `a` article).
- In this project (`GEMINI.md`), always format Hungarian Forint amounts with dot thousands separators (e.g., `80.600.000 Ft`, `120.000 Ft`).

## 6. Pre-Upload Checklist
1. Refresh the entire Table of Contents (`mezőfrissítés`).
2. **Accept all tracked changes** (hiding markup does not delete it).
3. **Delete every margin comment** individually.
