---
name: financial-sanity-check
description: >-
  Runs a strict senior financial-engineer sanity check, mathematical invariant
  verification, edge-case audit, and pytest coverage check on the calc_flask
  property-vs-rent simulation web app. Use when the user asks for a "sanity
  check", senior developer review, financial math verification, edge-case audit,
  or pytest coverage improvement after adding or modifying features.
---

# Financial Engine & Codebase Sanity Check

Use this skill whenever the user requests a sanity check, financial math review, senior-developer audit, or test-coverage check on `calc_flask`.

## Workflow

### 1. Run Automated Invariant & Test Suite
Execute the bundled sanity check script first:

```powershell
.\venv\Scripts\python.exe .agents\skills\financial-sanity-check\scripts\run_sanity_check.py --cov
```

This runs:
- **Forward engine invariants (`core/engine.py`)**: Base case (`SimulationInputSchema` defaults), 100% cash purchase (`loan_principal == 0`, `total_interest_paid == 0`), 0% subsidized interest loan, TBSZ tax-free vs. taxable (`tbsz_enabled=False`) comparison, CSOK Plusz 0% transfer tax (`transfer_tax_rate=0.0`), security deposit (`kaució`) sensitivity, sensitivity matrix dimensions, and 4-scenario probability analysis.
- **Historical engine invariants (`core/historical_engine.py`)**: Multi-location backtests (Budapest VIII., V., Debrecen, Szeged, Győr, Pécs, Miskolc), rolling 10-year windows, FX-hedged vs. unhedged S&P 500 attribution, and TBSZ / kaució toggles.
- **Creditworthiness / MNB JTM (`core/creditworthiness.py`)**: Debt-brake limit transitions across income brackets (`800.000 Ft` threshold) and interest-fixation periods, plus green-loan bonuses.
- **Crisis replay (`core/crisis_replay.py`)**: All crisis scenarios (`crisis_2008`, `crisis_2020`, `crisis_2022`) with fixed vs. variable loans and security deposit enabled.
- **Full `pytest` suite with coverage** (`--cov`).

### 2. Senior Financial-Engineer Code Audit
Inspect recently modified files in `core/`, `api/`, `schemas/`, `templates/`, and `static/` for:
- **Domain & regulatory accuracy**:
  - MNB 32/2014 JTM & HFM (min. 10–20% down payment) compliance.
  - 4% standard property transfer tax vs. 0% CSOK Plusz exemption.
  - Tax toggle semantics: `tbsz_enabled=True` → simplified 0% tax; `tbsz_enabled=False` and `gov_bond_enabled=False` → apply SZJA/SZOCHO cleanly; `gov_bond_enabled` mutually exclusive with TBSZ.
  - Consistent `security_deposit_months` (kaució) handling across forward simulation, historical backtest, and crisis replay.
- **Frontend & input robustness (`static/main.js`, `templates/index.html`)**:
  - Empty/missing required inputs must be validated cleanly (never draw blank charts or save `undefined` profiles).
  - HUF values displayed with dot thousands separators (`80.600.000 Ft`, `120.000 Ft` per `GEMINI.md`).
  - No stray/hidden fields accidentally mutating unrelated inputs (e.g., Gemini AI "Egyéb mező").
- **Numerical safety**: No division by zero, `NaN`/`Infinity`, negative amortization drift, or floating-point rounding anomalies.

### 3. Report, Fix & Re-Verify
1. Categorize findings clearly by priority (`Kritikus` / `Magas` / `Közepes` / `Alacsony`) with exact file/line references and concrete fixes.
2. When fixing issues (or closing pytest coverage gaps), write targeted unit tests in `tests/` covering the exact bug or uncovered branch.
3. **Mandatory re-check**: Re-run `run_sanity_check.py --cov` after all edits and confirm 100% pass rate and zero regressions.

## Common Pitfalls

- **Modifying one engine but forgetting sibling engines**: Whenever changing rent deposits (`kaució`), TBSZ tax rules, or acquisition costs, check all three: `core/engine.py`, `core/historical_engine.py`, and `core/crisis_replay.py`.
- **Silent drift with the thesis**: After fixing any financial formula or default parameter in `core/` or `schemas/`, remind the user (or invoke `thesis-docx-workflow`) if `szakdoga/Szakdolgozat_EV7XLE.docx` tables/numbers may now need syncing.
