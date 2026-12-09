"""Automated financial invariant sanity check and pytest coverage runner for calc_flask."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

# Ensure repo root is on sys.path
REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.creditworthiness import calculate_creditworthiness, calculate_jtm_limit
from core.crisis_replay import CRISIS_DEFINITIONS, run_crisis_replay
from core.engine import QuantitativeSimulationEngine
from core.historical_engine import HistoricalEngine
from schemas.simulation import SimulationInputSchema


def assert_finite(val, label: str) -> None:
    if isinstance(val, (int, float)) and not math.isfinite(val):
        raise AssertionError(f"Non-finite value for {label}: {val}")


def check_forward_engine() -> list[str]:
    notes = []
    base_params = SimulationInputSchema().model_dump()
    base_res = QuantitativeSimulationEngine(base_params).execute()
    s = base_res["summary"]
    for k, v in s.items():
        assert_finite(v, f"base.summary.{k}")
    notes.append(f"[PASS] Base case executed (break_even_year={s.get('break_even_year')})")

    # 100% cash purchase
    cash_params = dict(base_params, down_payment_ratio=1.0)
    cash_res = QuantitativeSimulationEngine(cash_params).execute()
    cs = cash_res["summary"]
    assert cs["loan_principal_initial"] == 0, f"Expected 0 loan, got {cs['loan_principal_initial']}"
    assert cs["monthly_loan_pmt"] == 0, f"Expected 0 PMT, got {cs['monthly_loan_pmt']}"
    assert cs["total_interest_paid"] == 0, f"Expected 0 interest, got {cs['total_interest_paid']}"
    notes.append("[PASS] 100% cash purchase invariants hold")

    # 0% interest subsidized loan
    zero_int = dict(base_params, down_payment_ratio=0.2, loan_interest_rate_annual=0.0)
    zi_res = QuantitativeSimulationEngine(zero_int).execute()
    assert zi_res["summary"]["total_interest_paid"] == 0, "0% interest should yield 0 total interest"
    notes.append("[PASS] 0% interest loan invariant holds")

    # TBSZ tax-free vs taxable renter wealth comparison
    taxable_params = dict(base_params, tbsz_enabled=False, gov_bond_enabled=False)
    taxable_res = QuantitativeSimulationEngine(taxable_params).execute()
    tbsz_renter = base_res["summary"]["terminal_rent_net_worth"]
    tax_renter = taxable_res["summary"]["terminal_rent_net_worth"]
    assert tbsz_renter >= tax_renter, f"TBSZ renter ({tbsz_renter}) should be >= taxable renter ({tax_renter})"
    notes.append("[PASS] TBSZ vs taxable renter wealth monotonicity holds")

    # Security deposit (kaució) impact check
    no_dep = dict(base_params, security_deposit_months=0.0)
    hi_dep = dict(base_params, security_deposit_months=6.0)
    r_no = QuantitativeSimulationEngine(no_dep).execute()
    r_hi = QuantitativeSimulationEngine(hi_dep).execute()
    assert_finite(r_no["summary"]["terminal_rent_net_worth"], "no_dep_renter")
    assert_finite(r_hi["summary"]["terminal_rent_net_worth"], "hi_dep_renter")
    notes.append("[PASS] Security deposit (kaució) corner cases finite")

    # Sensitivity matrix & scenario analysis
    eng = QuantitativeSimulationEngine(base_params)
    sm = eng.compute_sensitivity_matrix()
    assert len(sm["wealth_difference_matrix"]) == len(sm["property_growth_rates_pct"])
    sc = eng.compute_scenario_analysis()
    assert len(sc["scenarios"]) >= 3
    notes.append("[PASS] Sensitivity matrix & scenario analysis valid")
    return notes


def check_historical_engine() -> list[str]:
    notes = []
    he = HistoricalEngine()
    assert len(he.real_estate_data) >= 20, f"Unexpectedly small dataset: {len(he.real_estate_data)}"
    for city, dist in [("Budapest", "VIII. kerület"), ("Budapest", "V. kerület"), ("Debrecen", ""), ("Győr", "")]:
        res = he.simulate(
            start_year=2015,
            city=city,
            district=dist,
            current_property_value_huf=80_600_000,
            current_rent_huf=270_000,
            down_payment_pct=25.0,
            include_acquisition_costs=True,
            security_deposit_months=2.0,
        )
        assert "kpi" in res and "error" not in res, f"Historical failed for {city} {dist}: {res.get('error')}"
    rw = he.calculate_rolling_windows(
        city="Budapest",
        district="VIII. kerület",
        current_property_value_huf=80_600_000,
        holding_years=10,
    )
    assert len(rw.get("windows", [])) > 0, "Expected non-empty rolling windows"
    h_unhedged = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, fx_hedged=False)
    h_hedged = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, fx_hedged=True)
    assert h_unhedged["kpi"]["final_sp_value"] != h_hedged["kpi"]["final_sp_value"]
    notes.append(f"[PASS] Historical engine ({len(he.real_estate_data)} locations, rolling windows, FX hedge) valid")
    return notes


def check_creditworthiness_and_crisis() -> list[str]:
    notes = []
    jtm_low = calculate_jtm_limit(net_income=500_000, interest_period_years=10.0)
    jtm_high = calculate_jtm_limit(net_income=1_000_000, interest_period_years=10.0)
    assert jtm_high >= jtm_low, f"High-income JTM ({jtm_high}) should be >= low-income JTM ({jtm_low})"
    cw = calculate_creditworthiness(
        net_monthly_income_huf=1_000_000,
        loan_principal_huf=60_000_000,
        annual_interest_rate_pct=6.5,
        loan_term_years=20,
        property_price_huf=80_600_000,
    )
    assert isinstance(cw, dict) and len(cw) > 0
    notes.append("[PASS] MNB JTM & creditworthiness invariants hold")

    for cid in CRISIS_DEFINITIONS:
        res = run_crisis_replay(
            crisis_id=cid,
            property_val_0=80_600_000,
            down_payment_ratio=0.25,
            loan_annual_rate=0.065,
            loan_term_years=20,
            initial_rent_monthly=270_000,
            security_deposit_months=2.0,
        )
        assert isinstance(res, dict) and "error" not in res, f"Crisis replay failed for {cid}: {res}"
    notes.append(f"[PASS] Crisis replay ({', '.join(CRISIS_DEFINITIONS.keys())}) valid")
    return notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Run calc_flask financial sanity checks and pytest")
    parser.add_argument("--cov", action="store_true", help="Also run pytest with coverage report")
    parser.add_argument("--skip-pytest", action="store_true", help="Skip running pytest")
    args = parser.parse_args()

    all_notes = []
    all_notes.extend(check_forward_engine())
    all_notes.extend(check_historical_engine())
    all_notes.extend(check_creditworthiness_and_crisis())
    for line in all_notes:
        print(line)

    if not args.skip_pytest:
        cmd = [sys.executable, "-m", "pytest"]
        if args.cov:
            cmd.extend(["--cov=core", "--cov=api", "--cov=schemas", "--cov-report=term-missing"])
        print("\nRunning:", " ".join(cmd))
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT))
        return proc.returncode

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
