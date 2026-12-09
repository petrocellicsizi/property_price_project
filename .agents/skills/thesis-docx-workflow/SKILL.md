---
name: thesis-docx-workflow
description: >-
  Audits, edits, and verifies the BME GTK BSc thesis Word document
  (szakdoga/Szakdolgozat_EV7XLE.docx) against BME GTK formal guidelines and the
  Python/Flask financial simulation codebase. Use when the user asks to review
  the thesis as a strict opponent, check code-to-thesis sync, verify citations
  and formatting, apply edits to the .docx thesis, refresh the TOC, or run a
  pre-submission check.
---

# BME GTK Thesis `.docx` Review, Edit & Verification Workflow

This skill standardizes the full edit-audit-verify cycle for `szakdoga/Szakdolgozat_EV7XLE.docx`, preventing formatting regressions, Word file locks, false-positive reviews, and code-vs-text drift.

## Dependencies & Related Installed Skills

- **`scientific-literature` (`citation-checker` + `citation-check-viewer`)**: Use for external DOI/arXiv/CrossRef/OpenAlex bibliography verification and claim fact-checking.
- **`keenable-web`**: Use to verify institutional reports and Hungarian web sources (MNB, KSH, Eurostat, legislation).
- **`egm`**: Optionally invoke `egm-style`, `egm-structural`, or `egm-comprehension` subagents for independent fresh-eyes prose/structure passes.

## Modes of Operation

Choose the mode matching the user's request:

1. **Strict Opponent Audit (Text-Only Mode)** — When auditing the manuscript alone without touching code.
2. **Full 4-Phase Opponent & Code-Sync Audit** — When checking both the `.docx` thesis and the live Python engines (`core/engine.py`, `core/historical_engine.py`, `core/creditworthiness.py`, `core/crisis_replay.py`, `schemas/simulation.py`).
3. **Safe `.docx` Edit & Regression Verification** — When applying approved fixes to the thesis Word file.

---

## Step 1: Run Automated Structural & Format Audit

Always start by running the bundled audit script (never trust visual skimming alone):

```powershell
.\venv\Scripts\python.exe .agents\skills\thesis-docx-workflow\scripts\audit_thesis_docx.py --docx "szakdoga\Szakdolgozat_EV7XLE.docx" --out "audit_latest.json"
```

Inspect the JSON report and summary output for:
- **Lock warning**: Checks for `~$Szakdolgozat_EV7XLE.docx`. If open in Word, do **not** overwrite — tell the user to close Word first (or read a temporary copy when only auditing).
- **Character count (no spaces)**: Must stay within the BME GTK BSc range of **65.000–140.000** characters (see [bme_gtk_format_rules.md](./references/bme_gtk_format_rules.md)).
- **Heading & TOC hygiene**: Decimal numbering (`1.`, `1.1.`, `1.1.1.`), no trailing `.` or `:` on titles, no single orphan subchapters, no long "senki földje" intros before a first subheading.
- **Figures & Tables**: Sequential numbering, captions above tables and below figures, every `N. ábra` / `N. táblázat` referenced by number in body text, zero relative references (`az alábbi ábrán`, `a következő táblázatban`).
- **Equations & Formatting**: Native OMML (`<m:oMath>`) count, zero raw underscore variables leaking into prose (outside code appendices and file paths), dotted HUF thousands separators (`80.600.000 Ft`, never `80 600 000 Ft`).
- **Bibliography & Citations**: Alphabetical order and bidirectional match between in-text citations and `Irodalomjegyzék`.
- **Pre-Upload Cleanliness**: Zero unaccepted tracked changes (`w:ins` / `w:del`) and zero leftover Word margin comments (`word/comments.xml`).

---

## Step 2: Strict Opponent Review Protocol (Anti-False-Positive)

When acting as a strict BME GTK Department of Finance opponent:

### Mandatory Anti-False-Positive Rules
Before reporting **any** defect, verify it across the **entire extracted text + tables + appendices**:
1. **Citations**: Never flag a citation as missing from `Irodalomjegyzék` without checking every entry character-by-character.
2. **Figures, Tables & Variables**: Never flag an orphan figure/table or undefined variable without searching earlier chapters and the notation section.
3. **Explicit Assumptions**: If the author explicitly states and justifies a modeling simplification, do not flag it unless it is economically indefensible or contradicts another claim in the thesis.
4. **Proof Requirement**: Every reported defect **must** include exact location (`Fejezet / bekezdés vagy táblázat`) and a verbatim quote (`„...”`). Drop any finding that cannot be proven 100% from the text.

### Review Phases
- **Phase 1 — Financial Math & Regulation**: Check DCF/NPV, annuity amortization, MNB 32/2014 JTM debt-brake rules, 4% property transfer tax vs. CSOK Plusz exemption (518/2023. Korm. rendelet), 15% SZJA / TBSZ rules, and internal numerical consistency across prose, tables, and charts.
- **Phase 2 — Code-to-Thesis Sync** *(skip in Text-Only mode)*: Run the Python engines against the thesis base case (e.g., `schemas/simulation.py` defaults vs. Table 1) and verify Break-Even `T`, Tables 2–5, sensitivity matrices, formulas (1)–(10), and Appendix 1 code listings match the live codebase.
- **Phase 3 — Academic Coherence & Formal Compliance**: Check logical arc from research questions/hypotheses to conclusions, critical depth, terminology consistency, and [bme_gtk_format_rules.md](./references/bme_gtk_format_rules.md).
- **Phase 4 — Final Self-Filter**: Re-check every candidate issue against the full document; delete anything uncertain or refutable.

### Output Format for Reviews
Unless the user explicitly asks for defense questions, **do not include defense/opponent questions**. Provide strictly:
1. **Opponensi értékelés és becsült érdemjegy (1–5)** — Concise strengths, weaknesses, and justified grade.
2. **Feltárt hibák jegyzéke (Súlyosság szerint csökkenő sorrendben, 1–10 skálán)** — Include a quick summary table (`# | Hiba | Rövid leírás | Súlyosság (X/10)`) plus detailed items:
   - `8–10/10 (Kritikus)` | `4–7/10 (Közepes)` | `1–3/10 (Kisebb)`
   - Format per item:
     - **[Súlyosság: X/10]** | **[Kategória: Pénzügyi / Módszertani / Szabályozási / Hivatkozási / Formai]** | **[Fejezet / Hely]**
     - **Szó szerinti idézet:** „...”
     - **Hiba leírása:** 1–2 concise sentences explaining why it is indefensible.
     - **Javasolt javítás:** Concrete fix.

---

## Step 3: Safe `.docx` Editing Procedure

When applying fixes to `szakdoga/Szakdolgozat_EV7XLE.docx`:

1. **Check file lock**: Verify no `~$Szakdolgozat_EV7XLE.docx` lock exists before writing. If locked, ask the user to close Microsoft Word.
2. **Create a timestamped backup** (in `szakdoga/` or scratch) before modifying XML/paragraphs.
3. **Preserve Word formatting & XML**:
   - Prefer editing run text in place or cloning existing run properties (`rPr`) rather than overwriting `paragraph.text` blindly when inline formatting (italics, bold, `<m:oMath>` equations, footnotes) exists.
   - Never inject raw underscore notation (`W_sajat`) into prose; use native OMML equations (see the global `docx-omml-equations` skill) or properly formatted italics/subscripts.
   - Format all HUF amounts with dot thousands separators (`80.600.000 Ft`, `120.000 Ft`).
4. **Refresh TOC & Fields** (optional via Microsoft Word COM when Word is closed):
   ```powershell
   .\venv\Scripts\python.exe .agents\skills\thesis-docx-workflow\scripts\audit_thesis_docx.py --docx "szakdoga\Szakdolgozat_EV7XLE.docx" --refresh-toc
   ```
5. **Mandatory Post-Edit Regression Audit**:
   Re-run `audit_thesis_docx.py` after every edit batch and confirm:
   - Zero broken XML / readable by `python-docx`
   - Zero new regressions in character count, TOC, citations, figure/table links, or number formatting
   - All targeted defects are verified fixed in the saved file.

## Common Pitfalls

- **Overwriting `p.text` on paragraphs containing OMML equations**: Destroys `<m:oMath>` elements silently. Always inspect XML children first and edit specific `<w:t>` nodes when equations share the paragraph.
- **Word lock error (`PermissionError`)**: Always check for `~$*.docx` before saving.
- **Forgetting tracked changes or comments**: Hiding markup in Word does not remove it; the script flags `w:ins`, `w:del`, and `word/comments.xml` automatically.
