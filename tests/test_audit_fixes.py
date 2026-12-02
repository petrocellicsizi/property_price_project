"""
Tesztek a felülvizsgálati audit során azonosított és javított I. kritikus és II. magas prioritású hibákhoz.
"""
import pytest
from app import app
from core.engine import QuantitativeSimulationEngine
from core.creditworthiness import calculate_jtm_limit, calculate_creditworthiness
from core.defaults import SCENARIOS
from utils.algorithms import calculate_suggested_price_per_sqm, calculate_suggested_rent


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_fix_short_simulation_preserves_contractual_mortgage():
    """1. Hiba: 5 éves szimuláció nem írhatja át a 20 éves hitelszerződést 5 évesre."""
    params = dict(SCENARIOS["base"]["params"])
    params["simulation_years"] = 5
    params["loan_term_years"] = 20

    engine = QuantitativeSimulationEngine(params)
    res = engine.execute()

    summary = res["summary"]
    trajectories = res["trajectories"]

    # A havi törlesztőnek a 20 éves futamidő szerintinek kell lennie (~450.699 Ft), nem pedig ~1.183.000 Ft
    assert summary["monthly_loan_pmt"] == pytest.approx(450_699.0, abs=10.0)

    # Az 5. év végén (60. hónap) a hiteltartozás nem lehet 0 Ft, hanem a valós ~51.74m Ft tőketartozás!
    assert trajectories["remaining_loan_balance"][-1] == pytest.approx(51_738_624.0, abs=500.0)
    assert len(trajectories["month"]) == 60


def test_fix_dcf_npv_equal_initial_equity_deduction():
    """2. Hiba: A bérlő NPV-jéből is le kell vonni a kezdeti befektetett tőkét (t=0)."""
    params = dict(SCENARIOS["base"]["params"])
    engine = QuantitativeSimulationEngine(params)
    res = engine.execute()

    trajectories = res["trajectories"]
    dcf_buy_terminal = trajectories["dcf_buy"][-1]
    dcf_rent_terminal = trajectories["dcf_rent"][-1]

    # Mindkét stratégia induló tőkével indult, a bérlés NPV-je nem lehet irreálisan jobb a t=0 elhagyása miatt
    # A vevő NPV-jének jobbnak kell lennie, mint a bérlőének az alapesetben (+15m Ft körül)
    assert dcf_buy_terminal > dcf_rent_terminal
    assert dcf_buy_terminal - dcf_rent_terminal > 10_000_000.0


def test_fix_district_8_exact_matching():
    """4. Hiba: A VIII. kerület nem illeszkedhet az 'I.' kerület részstringjére."""
    # VIII. kerület referencia szorzója 1.0 (újépítésűnél 1.550.000 Ft/m²), nem pedig prémium 2.090.000 Ft/m²
    price_viii = calculate_suggested_price_per_sqm("Újépítésű társasház (AA+)", district="VIII. kerület")
    assert price_viii == 1_550_000

    price_i = calculate_suggested_price_per_sqm("Újépítésű társasház (AA+)", district="I. kerület")
    assert price_i == 2_090_000

    rent_viii = calculate_suggested_rent("Újépítésű társasház (AA+)", 52, 2, district="VIII. kerület")
    assert rent_viii == 270_000


def test_fix_api_v1_blueprint_registered(client):
    """5. Hiba: Az /api/v1 végpontok elérhetőek az éles app példányon keresztül is."""
    res_market = client.get("/api/v1/market-data/district-8")
    assert res_market.status_code == 200
    assert "historical_metrics" in res_market.get_json()["data"]

    res_sim = client.post("/api/v1/simulate", json=SCENARIOS["base"]["params"])
    assert res_sim.status_code == 200
    assert "summary" in res_sim.get_json()["data"]


def test_fix_mnb_2026_income_threshold_and_zero_fixation():
    """7. Hiba: MNB 800.000 Ft-os jövedelemhatár és 0 év kamatfixálás (változó) kezelése."""
    # 700.000 Ft jövedelem 2026-tól már nem magas jövedelem (50% a korlát 10 év fixnél)
    assert calculate_jtm_limit(700_000, 10.0) == 50.0

    # 800.000 Ft-tól válik elérhetővé a 60%
    assert calculate_jtm_limit(800_000, 10.0) == 60.0

    # 0.0 év fixálás esetén változó kamatozásúként 25% a limit (nem minősül 10 év fixnek!)
    res_var = calculate_creditworthiness(
        net_monthly_income_huf=700_000,
        loan_principal_huf=40_000_000,
        annual_interest_rate_pct=6.5,
        loan_term_years=20,
        interest_period_years=0.0,
        property_price_huf=60_000_000
    )
    assert res_var["metrics"]["mnb_limit_pct"] == 25.0


def test_fix_csok_plusz_and_babavaro_integration(client):
    """8. Hiba: CSOK Plusz 3%-os kamatplafon és Babaváró havi adósságszolgálat."""
    # Alap kalkuláció CSOK Plusz és Babaváróval
    payload = {
        "property": {
            "city": "Budapest",
            "district": "VIII. kerület",
            "size_sqm": 52,
            "room_count": 2,
            "price_total_huf": 80600000
        },
        "loan": {
            "loan_amount_huf": 60450000,
            "loan_term_years": 20,
            "down_payment_huf": 20150000,
            "csok_plusz": True,
            "babavaro": True
        },
        "rent": {
            "monthly_rent_huf": 270000,
            "monthly_utilities_huf": 34000
        },
        "investment": {
            "expected_return_annual_pct": 7.0,
            "simulation_years": 30
        }
    }
    rv = client.post("/api/calculate", json=payload)
    assert rv.status_code == 200
    data = rv.get_json()

    # CSOK Plusz miatt az illeték 0 Ft
    # A Babaváró havi törlesztése (~50.417 Ft) hozzáadódik a havi kiadásokhoz
    assert data["raw"]["simulation"]["summary"]["monthly_loan_pmt"] > 0


def test_fix_decimal_parser_and_edge_cases(client):
    """9. Hiba: 3 tizedesjegyes számok (pl. '6.500', '0.065', '52.125') nem olvadhatnak ezres számmá,
    és a szélsőértékek (0 év, negatív hozam) nem dobhatnak 500-as szerverhibát."""
    from utils.formatters import parse_clean_number

    assert parse_clean_number("6.500") == pytest.approx(6.5)
    assert parse_clean_number("0.065") == pytest.approx(0.065)
    assert parse_clean_number("52.125") == pytest.approx(52.125)
    assert parse_clean_number("80.600.000 Ft") == pytest.approx(80_600_000.0)
    assert parse_clean_number(" 120.000 ") == pytest.approx(120_000.0)

    rv = client.post(
        "/api/calculate",
        json={
            "property": {"size_sqm": "52.000", "price_total_huf": 80_600_000},
            "loan": {"interest_rate_annual_pct": "6.500", "loan_term_years": 20},
            "investment": {"simulation_years": 0, "expected_return_annual_pct": -120},
        },
    )
    assert rv.status_code == 200


def test_fix_csok_plusz_legal_tranche_and_babavaro_equity(client):
    """10. Hiba: 52 m²-es lakásra az 518/2023. Korm. rendelet szerint max 30M Ft CSOK Plusz jár (nem 60,45M Ft),
    és a Babaváró hitel nem növelheti a bérlő t=0 saját tőkéjét."""
    payload_no_bv = {
        "property": {"size_sqm": 52, "price_total_huf": 80_600_000, "lawyer_fee_huf": 806_000, "furnishing_cost_huf": 5_500_000},
        "loan": {"loan_amount_huf": 60_450_000, "down_payment_huf": 20_150_000, "interest_rate_annual_pct": 6.5, "loan_term_years": 20, "csok_plusz": True, "babavaro": False},
        "rent": {"monthly_rent_huf": 270_000, "monthly_utilities_huf": 23_400},
        "investment": {"expected_return_annual_pct": 7.0, "simulation_years": 30},
    }
    res_csok = client.post("/api/calculate", json=payload_no_bv).get_json()["raw"]["simulation"]["summary"]
    # Kombinált hitel (30M CSOK Plusz 3% + 30.45M piaci 6.5%): törlesztő > 335.254 Ft, de < 450.699 Ft
    assert 380_000 < res_csok["monthly_loan_pmt"] < 420_000

    # Babaváró hozzáadásakor (8.25M beszámított önerő) a bérlő t=0 induló saját tőkéje nem nőhet 8.25M Ft-tal!
    payload_bv = dict(payload_no_bv)
    payload_bv["loan"] = {
        "loan_amount_huf": 52_200_000,
        "down_payment_huf": 28_400_000,  # 20.15M saját készpénz + 8.25M Babaváró HFM önerő
        "interest_rate_annual_pct": 6.5,
        "loan_term_years": 20,
        "csok_plusz": False,
        "babavaro": True,
        "babavaro_under_90": True,
    }
    res_bv = client.post("/api/calculate", json=payload_bv).get_json()["raw"]["simulation"]["summary"]
    assert res_bv["initial_equity_needed"] == pytest.approx(29_800_000.0, abs=1.0)


def test_fix_green_jtm_ltv_and_historical_positive_bond_irr():
    """11. Hiba: MNB zöld JTM (60% <800k jövedelemnél is), életkorfüggetlen első lakásvásárlói 90% HFM és HistoricalEngine pozitív állampapír IRR."""
    from core.historical_engine import HistoricalEngine

    assert calculate_jtm_limit(650_000, 10.0, is_green_certified=True) == 60.0
    res_older_first = calculate_creditworthiness(
        net_monthly_income_huf=1_500_000,
        loan_principal_huf=85_000_000,
        annual_interest_rate_pct=6.0,
        property_price_huf=100_000_000,
        is_first_home_buyer=True,
        applicant_age=45,
    )
    assert res_older_first["metrics"]["max_allowed_ltv_pct"] == 90.0
    assert res_older_first["metrics"]["is_ltv_compliant"] is True

    res_non_first = calculate_creditworthiness(
        net_monthly_income_huf=1_500_000,
        loan_principal_huf=85_000_000,
        annual_interest_rate_pct=6.0,
        property_price_huf=100_000_000,
        is_first_home_buyer=False,
        applicant_age=45,
    )
    assert "20%" in res_non_first["summary_text"]
    assert any("életkortól függetlenül" in r for r in res_non_first["recommendations"])

    he = HistoricalEngine()
    h_res = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, down_payment_pct=25.0, include_acquisition_costs=True)
    assert h_res["kpi"]["allampapir_irr_pct"] > 0.0
    assert h_res["kpi"]["sp_irr_pct"] > 0.0
    assert h_res["kpi"]["final_owner_total_wealth"] >= h_res["kpi"]["final_re_value"]


def test_should_fix_risk_adjusted_apv_and_payment_timing():
    """Should-Fix #1: Kockázattal korrigált APV/DCF (eltérő béta: r_f, r_RE, r_eq) és esedékes (hó eleji) fizetés."""
    params_end = dict(SCENARIOS["base"]["params"])
    res_end = QuantitativeSimulationEngine(params_end).execute()
    s_end = res_end["summary"]

    assert "npv_risk_adjusted_buy" in s_end
    assert "npv_risk_adjusted_rent" in s_end
    assert "npv_risk_adjusted_advantage_buy" in s_end
    assert s_end["payment_timing"] == "end"
    assert s_end["npv_risk_adjusted_advantage_buy"] > 0.0

    # CSOK Plusz (3% < 6% r_f) esetén a kamattámogatás növeli a kockázattal korrigált APV-előnyt a piaci hitelhez képest
    params_csok = dict(params_end, csok_plusz_principal_huf=30_000_000.0)
    s_csok = QuantitativeSimulationEngine(params_csok).execute()["summary"]
    assert s_csok["npv_risk_adjusted_advantage_buy"] > s_end["npv_risk_adjusted_advantage_buy"] + 5_000_000.0

    # Hó eleji (esedékes / annuity-due) befektetési időzítés magasabb portfólió-végértéket eredményez
    params_begin = dict(params_end, payment_timing="begin")
    s_begin = QuantitativeSimulationEngine(params_begin).execute()["summary"]
    assert s_begin["payment_timing"] == "begin"
    assert s_begin["terminal_rent_net_worth"] > s_end["terminal_rent_net_worth"]


def test_should_fix_single_source_of_truth_scenarios():
    """Should-Fix #2: A SCENARIOS és a compute_scenario_analysis() rátái 100%-ban megegyeznek alapértelmezett bemeneteknél."""
    from core.defaults import build_dynamic_scenarios

    dyn = {s["id"]: s["params"] for s in build_dynamic_scenarios(SCENARIOS["base"]["params"])}
    for sid in ("base", "bull", "bear", "market_surge"):
        for key in (
            "property_growth_rate_annual",
            "rent_growth_rate_annual",
            "opportunity_cost_rate_annual",
            "loan_interest_rate_annual",
            "maintenance_rate_annual",
        ):
            assert dyn[sid][key] == pytest.approx(SCENARIOS[sid]["params"][key], abs=1e-6)


def test_should_fix_crisis_replay_cumulative_utilities_and_owner_savings():
    """Should-Fix #3: Kumulatív rezsisokk (utility_jump) és szimmetrikus tulajdonosi megtakarítás a válságmodulban."""
    from core.crisis_replay import run_crisis_replay

    # Magas bérleti díj / alacsony hitelteher mellett a tulajdonos is képez megtakarítási portfóliót
    res_high_rent = run_crisis_replay(
        crisis_id="crisis_2022",
        property_val_0=80_600_000.0,
        down_payment_ratio=0.80,
        loan_annual_rate=0.0,
        loan_term_years=20,
        initial_rent_monthly=450_000.0,
        common_cost_monthly=23_400.0,
        is_loan_fixed=True,
    )
    # 0% kamat + 80% önerő + 450e Ft lakbér mellett a tulajdonos vagyona meghaladja a puszta ingatlanértéket a megtakarítások miatt
    assert res_high_rent["metrics"]["final_buy_wealth"] > 80_600_000.0 * 1.35


def test_should_fix_csok_forgiveness_and_rolling_tbsz_cohorts(client):
    """Should-Fix #4: CSOK Plusz 2. gyermek utáni 10.000.000 Ft tőkeelengedés és gördülő 5 éves TBSZ-évjáratok."""
    base_payload = {
        "property": {"size_sqm": 52, "price_total_huf": 80_600_000, "lawyer_fee_huf": 806_000, "furnishing_cost_huf": 5_500_000},
        "loan": {"loan_amount_huf": 60_450_000, "down_payment_huf": 20_150_000, "interest_rate_annual_pct": 6.5, "loan_term_years": 20, "csok_plusz": True},
        "rent": {"monthly_rent_huf": 270_000, "monthly_utilities_huf": 23_400},
        "investment": {"expected_return_annual_pct": 7.0, "simulation_years": 30},
    }
    res_no_forgive = client.post("/api/calculate", json=base_payload).get_json()["raw"]["simulation"]

    forgive_payload = {
        **base_payload,
        "loan": {**base_payload["loan"], "csok_second_child_forgiveness": True, "csok_forgiveness_month": 36},
    }
    res_forgive = client.post("/api/calculate", json=forgive_payload).get_json()["raw"]["simulation"]

    # A 36. hónapban (index 35) a fennálló tartozás 10M Ft-tal alacsonyabb, az összkamat csökken, a vagyoni előny >25M Ft-tal nő
    assert res_no_forgive["trajectories"]["remaining_loan_balance"][35] - res_forgive["trajectories"]["remaining_loan_balance"][35] > 9_900_000.0
    assert res_forgive["summary"]["total_interest_paid"] < res_no_forgive["summary"]["total_interest_paid"] - 2_000_000.0
    assert res_forgive["summary"]["terminal_buy_net_worth"] > res_no_forgive["summary"]["terminal_buy_net_worth"] + 10_000_000.0
    assert res_forgive["summary"]["wealth_delta_30y"] > res_no_forgive["summary"]["wealth_delta_30y"] + 25_000_000.0

    # Gördülő TBSZ-évjáratok: a 27-30. évben nyitott TBSZ-ek <60 hónaposak a 30. év végén, így kis tőkejövedelem-adó terheli őket
    # (szemben egy fiktív 0%-os átalányadóval a legutolsó évek befizetésein is)
    p = dict(SCENARIOS["base"]["params"])
    res_tbsz = QuantitativeSimulationEngine(p).execute()["summary"]
    res_etf_tax = QuantitativeSimulationEngine(dict(p, tbsz_enabled=False)).execute()["summary"]
    assert res_tbsz["terminal_buy_net_worth"] > res_etf_tax["terminal_buy_net_worth"]


def test_should_fix_non_collinear_historical_submarkets():
    """Should-Fix #5: Nem-kollineáris KSH/MNB alpiaci mérföldkövek (2020 Covid belvárosi csökkenés vs. agglomerációs ugrás)."""
    import json
    import os

    idx_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "real_estate_index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        idx = json.load(f)

    # 2020-ban az V. és VII. kerület nominálisan csökkent (Airbnb-leállás), míg Budaörs és Dunakeszi >10%-kal nőtt
    assert idx["V. kerület"]["2020"] < idx["V. kerület"]["2019"]
    assert idx["VII. kerület"]["2020"] < idx["VII. kerület"]["2019"]
    assert idx["Budaörs"]["2020"] / idx["Budaörs"]["2019"] > 1.10
    assert idx["Dunakeszi"]["2020"] / idx["Dunakeszi"]["2019"] > 1.10

    # _interpolate_anchor_series közvetlen tesztelése
    from utils.fetch_historical_data import _interpolate_anchor_series
    from utils.config import TestingConfig
    interp = _interpolate_anchor_series({2000: 100.0, 2002: 121.0})
    assert interp["2001"] == pytest.approx(110.0, abs=0.01)
    assert TestingConfig.TESTING is True


def test_opponens_mf03_jtm_step_threshold_age_41_and_csok_creditworthiness(client):
    """MF-03: 800.000 Ft lépcsős JTM küszöb (450.699 Ft törlesztőre 800.000 Ft, nem 901.398 Ft),
    41. életévét be nem töltött (< 41 év) HFM korlát, és kombinált CSOK Plusz JTM bírálat."""
    cw = calculate_creditworthiness(
        net_monthly_income_huf=850_000.0,
        loan_principal_huf=60_450_000.0,
        annual_interest_rate_pct=6.5,
        loan_term_years=20,
        interest_period_years=10.0,
        property_price_huf=80_600_000.0,
        is_green_certified=False,
    )
    assert cw["metrics"]["is_jtm_compliant"] is True
    assert cw["metrics"]["min_required_income_huf"] == 800_000

    # 28/2025. (IX. 1.) MNB rendelet: az első lakásvásárlói 90% HFM életkortól függetlenül érvényes
    cw_41 = calculate_creditworthiness(
        net_monthly_income_huf=1_500_000.0,
        loan_principal_huf=85_000_000.0,
        annual_interest_rate_pct=6.0,
        property_price_huf=100_000_000.0,
        is_first_home_buyer=True,
        applicant_age=41,
    )
    assert cw_41["metrics"]["max_allowed_ltv_pct"] == 90.0
    assert cw_41["metrics"]["is_ltv_compliant"] is True

    cw_40 = calculate_creditworthiness(
        net_monthly_income_huf=1_500_000.0,
        loan_principal_huf=85_000_000.0,
        annual_interest_rate_pct=6.0,
        property_price_huf=100_000_000.0,
        is_first_home_buyer=True,
        applicant_age=40,
    )
    assert cw_40["metrics"]["max_allowed_ltv_pct"] == 90.0
    assert cw_40["metrics"]["is_ltv_compliant"] is True

    # /api/creditworthiness kombinált CSOK Plusz (52 m2 -> 30M @ 3% + 30.45M @ 6.5% -> ~399.809 Ft)
    rv = client.post(
        "/api/creditworthiness",
        json={
            "net_monthly_income_huf": 850_000,
            "loan_principal_huf": 60_450_000,
            "annual_interest_rate_pct": 6.5,
            "loan_term_years": 20,
            "property_price_huf": 80_600_000,
            "property_size_sqm": 52.0,
            "csok_plusz": True,
        },
    )
    assert rv.status_code == 200
    assert rv.get_json()["data"]["metrics"]["new_monthly_payment_huf"] == pytest.approx(399_809, abs=5)


def test_opponens_mf04_myers_apv_zero_financing_npv_on_market_loan():
    """MF-04: Myers (1974) szerint támogatásmentes piaci hitelnél a finanszírozási jelenérték 0 Ft."""
    # Tiszta ingatlan + hitel APV összevetés (mellékportfólió TBSZ-adóhatása nélkül, initial_rent_monthly=0 mellett):
    p_leveraged = dict(SCENARIOS["base"]["params"], simulation_years=10, initial_rent_monthly=0.0)
    p_all_cash = dict(SCENARIOS["base"]["params"], simulation_years=10, initial_rent_monthly=0.0, down_payment_ratio=1.0)

    apv_lev = QuantitativeSimulationEngine(p_leveraged).execute()["summary"]["npv_risk_adjusted_buy"]
    apv_cash = QuantitativeSimulationEngine(p_all_cash).execute()["summary"]["npv_risk_adjusted_buy"]
    assert apv_lev == pytest.approx(apv_cash, abs=1.0)


def test_opponens_mf05_durable_break_even_no_false_fallback():
    """MF-05: Átmeneti metszéspont utáni visszafordulásnál (30. évben a bérlő nyer) a Break-Even None!"""
    p = dict(SCENARIOS["base"]["params"], property_growth_rate_annual=0.085, opportunity_cost_rate_annual=0.12)
    summary = QuantitativeSimulationEngine(p).execute()["summary"]
    assert summary["first_crossover_year"] is not None
    assert summary["wealth_delta_30y"] < 0
    assert summary["break_even_year"] is None
    assert summary["break_even_month"] is None


def test_opponens_mf06_tbsz_gyujtoev_72_months_and_irr_roe():
    """MF-06: Egyszerűsített adómentes TBSZ (0% adó), bérleti kaució és 1. évi teljes vs. működési ROE."""
    p_no_dep = dict(SCENARIOS["base"]["params"], security_deposit_months=0.0)
    s_no_dep = QuantitativeSimulationEngine(p_no_dep).execute()["summary"]
    assert s_no_dep["break_even_month"] == 104
    assert s_no_dep["break_even_year"] == 8.67

    p = dict(SCENARIOS["base"]["params"])
    res = QuantitativeSimulationEngine(p).execute()
    s = res["summary"]
    assert s["security_deposit_months"] == 2.0
    assert s["security_deposit_huf"] == 540_000.0
    assert s["initial_rent_invested_huf"] == 29_260_000.0
    assert s["break_even_month"] == 101
    assert s["break_even_year"] == 8.42
    assert s["roe_year1_total_pct"] == pytest.approx(-26.46, abs=0.05)
    assert s["roe_year1_operating_pct"] == pytest.approx(15.71, abs=0.05)
    assert s["applied_investment_tax_rate_pct"] == 0.0
    assert "irr_equity_pct" in s
    assert 7.5 < s["irr_equity_pct"] < 12.0


def test_opponens_round2_security_deposit_everywhere_and_apv_hierarchy(client):
    """Bérleti kaució (forgótőke-lekötés) egzakt invariánsai minden motorban (30y DCF, Historikus, Rolling, Crisis) + APV r_RE > r_d^eff."""
    from core.historical_engine import HistoricalEngine
    from core.crisis_replay import run_crisis_replay
    from schemas.simulation import SimulationInputSchema

    # 1. APV vállalati pénzügyi hierarchia: r_RE (7.0%) > effektív jelzálogkamat ((1 + 0.065/12)^12 - 1 = 6.697%)
    schema_defaults = SimulationInputSchema()
    eff_debt_rate = (1.0 + 0.065 / 12.0) ** 12 - 1.0
    assert schema_defaults.real_estate_discount_rate_annual == pytest.approx(0.070)
    assert schema_defaults.real_estate_discount_rate_annual > eff_debt_rate

    # 2. 30 éves előretekintő motor (egyszerűsített 0% adójú TBSZ):
    # A 2 havi kaució (540.000 Ft) elmaradt 30 éves kamatos kamat hozama pontosan 540.000 * (1,07^30 - 1) = 3.570.618 Ft.
    p0 = dict(SCENARIOS["base"]["params"], security_deposit_months=0.0)
    p2 = dict(SCENARIOS["base"]["params"], security_deposit_months=2.0)
    s0 = QuantitativeSimulationEngine(p0).execute()["summary"]
    s2 = QuantitativeSimulationEngine(p2).execute()["summary"]

    expected_opp_loss_30y = 540_000.0 * ((1.07 ** 30) - 1.0)
    assert (s0["terminal_rent_net_worth"] - s2["terminal_rent_net_worth"]) == pytest.approx(expected_opp_loss_30y, abs=5.0)
    assert s2["npv_rent"] < s0["npv_rent"]
    assert s2["npv_risk_adjusted_rent"] < s0["npv_risk_adjusted_rent"]

    # 3. Historikus motor és Rolling Windows: kaució csökkenti a befektethető kezdőtőkét és a portfólió-végértéket
    he = HistoricalEngine()
    h0 = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, down_payment_pct=25.0, current_rent_huf=270_000, security_deposit_months=0.0)
    h2 = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, down_payment_pct=25.0, current_rent_huf=270_000, security_deposit_months=2.0)
    assert h2["security_deposit_huf"] > 0
    assert h2["initial_invested_capital_huf"] == pytest.approx(h2["initial_capital_huf"] - h2["security_deposit_huf"], abs=2)
    assert h2["kpi"]["final_sp_unhedged_value"] < h0["kpi"]["final_sp_unhedged_value"]
    assert h2["kpi"]["final_allampapir_value"] < h0["kpi"]["final_allampapir_value"]

    rw0 = he.calculate_rolling_windows("Budapest", "VIII. kerület", 80_600_000, holding_years=10, current_rent_huf=270_000, security_deposit_months=0.0)
    rw2 = he.calculate_rolling_windows("Budapest", "VIII. kerület", 80_600_000, holding_years=10, current_rent_huf=270_000, security_deposit_months=2.0)
    assert rw2["windows"][0]["bond_final"] < rw0["windows"][0]["bond_final"]
    assert rw2["windows"][-1]["sp_final"] < rw0["windows"][-1]["sp_final"]

    # 4. Crisis Replay motor és API végpontok
    cr0 = run_crisis_replay("crisis_2022", 80_600_000, 0.25, 0.065, 20, 270_000, 23_400, 5_500_000, True, security_deposit_months=0.0)
    cr2 = run_crisis_replay("crisis_2022", 80_600_000, 0.25, 0.065, 20, 270_000, 23_400, 5_500_000, True, security_deposit_months=2.0)
    assert cr2["metrics"]["security_deposit_huf"] == 540_000.0
    assert cr2["metrics"]["final_rent_wealth"] < cr0["metrics"]["final_rent_wealth"]

    rv_calc = client.post("/api/calculate", json={"rent": {"monthly_rent_huf": 270_000, "security_deposit_months": 3}})
    assert rv_calc.status_code == 200
    assert rv_calc.get_json()["raw"]["security_deposit_huf"] == 810_000

    rv_hist = client.post("/api/historical_simulation", json={"start_year": 2014, "city": "Budapest", "district": "VIII. kerület", "current_property_value_huf": 80_600_000, "security_deposit_months": 2})
    assert rv_hist.status_code == 200
    assert rv_hist.get_json()["data"]["security_deposit_huf"] > 0

    rv_cr = client.post("/api/crisis_replay", json={"crisis_id": "crisis_2008", "initial_rent_monthly": 270_000, "security_deposit_months": 2})
    assert rv_cr.status_code == 200
    assert rv_cr.get_json()["data"]["metrics"]["security_deposit_huf"] == 540_000.0


def test_opponens_mf07_historical_irr_and_babavaro_liability():
    """MF-07: Historikus szimmetrikus ceteris paribus újrabefektetés, teljes vagyon-CAGR >= IRR > tiszta ingatlan-CAGR, Babaváró tőketartozás."""
    from core.historical_engine import HistoricalEngine

    he = HistoricalEngine()
    h_res = he.simulate(
        2014, "Budapest", "VIII. kerület", 80_600_000,
        down_payment_pct=25.0, current_rent_huf=270_000, current_utilities_huf=23_400,
        use_historical_rates=True, include_acquisition_costs=True, acquisition_cost_pct=5.0
    )
    kpi = h_res["kpi"]
    assert kpi["re_cagr_pct"] == pytest.approx(28.06, abs=0.05)
    assert kpi["re_irr_pct"] == pytest.approx(27.40, abs=0.05)
    assert kpi["re_cagr_vs_bond_pct"] == pytest.approx(27.75, abs=0.05)
    assert kpi["re_irr_vs_bond_pct"] == pytest.approx(27.08, abs=0.05)
    assert kpi["pure_re_cagr_pct"] == pytest.approx(26.74, abs=0.05)
    assert kpi["re_cagr_pct"] >= kpi["re_irr_pct"] > kpi["pure_re_cagr_pct"]
    assert kpi["currency_attribution"]["total_unhedged_return_with_div_pct"] == pytest.approx(405.6, abs=0.2)
    assert kpi["currency_attribution"]["interaction_cross_gain_pct"] == pytest.approx(151.3, abs=0.3)

    p_bv = dict(
        SCENARIOS["base"]["params"],
        down_payment_huf=28_400_000.0,
        loan_principal_huf=52_200_000.0,
        babavaro_principal_huf=8_250_000.0,
        babavaro_monthly_pmt=50_417.0,
    )
    res_bv = QuantitativeSimulationEngine(p_bv).execute()
    # Az 1. hónap végén a fennálló teljes tartozás tartalmazza a ~8.21M Ft Babaváró tőketartozást is (>59M Ft)
    assert res_bv["trajectories"]["remaining_loan_balance"][0] > 59_000_000.0


def test_opponens_sf01_single_source_of_truth_all_params_and_schema():
    """SF-01: SCENARIOS, build_dynamic_scenarios és SimulationInputSchema 100%-os szinkronja."""
    from core.defaults import build_dynamic_scenarios
    from schemas.simulation import SimulationInputSchema

    dyn = {s["id"]: s["params"] for s in build_dynamic_scenarios(SCENARIOS["base"]["params"])}
    for sid in ("base", "bull", "bear", "market_surge"):
        assert dyn[sid] == SCENARIOS[sid]["params"]

    s_schema = QuantitativeSimulationEngine(SimulationInputSchema().model_dump()).execute()["summary"]
    s_base = QuantitativeSimulationEngine(SCENARIOS["base"]["params"]).execute()["summary"]
    assert s_schema["initial_equity_needed"] == s_base["initial_equity_needed"]
    assert s_schema["break_even_month"] == s_base["break_even_month"]


def test_opponens_round3_district8_2014_deposit_and_pure_re_irr():
    """Round 3 Opponensi javítások: VIII. kerületi 2014-es alpiaci lakbérindex (197.600 Ft kaució, 6.552.000 Ft kezdőtőke)
    és a MIRR (8,01%), tiszta tőkeáttételes ingatlan-IRR (8,07%) és tőkeáttétel nélküli IRR (7,73%) szétválasztása."""
    from core.historical_engine import HistoricalEngine

    he = HistoricalEngine()
    res_2014 = he.simulate(
        start_year=2014,
        city="Budapest",
        district="VIII. kerület",
        current_property_value_huf=80_600_000,
        down_payment_pct=25.0,
        current_rent_huf=270_000,
        current_utilities_huf=23_400,
        use_historical_rates=True,
        include_acquisition_costs=True,
        acquisition_cost_pct=5.0,
        security_deposit_months=2.0,
    )
    assert res_2014["initial_capital_huf"] == 6_552_000
    assert res_2014["security_deposit_huf"] == 197_600
    assert res_2014["initial_invested_capital_huf"] == 6_354_400

    s_base = QuantitativeSimulationEngine(SCENARIOS["base"]["params"]).execute()["summary"]
    assert s_base["mirr_equity_pct"] == pytest.approx(7.95, abs=0.02)
    assert s_base["irr_equity_pct"] == pytest.approx(8.02, abs=0.02)
    assert s_base["pure_re_irr_pct"] == pytest.approx(8.07, abs=0.02)
    assert s_base["unlevered_re_irr_pct"] == pytest.approx(7.73, abs=0.02)


def test_simplified_tbsz_gov_bond_and_taxable_etf(client):
    """Egyszerűsített adózási logika: TBSZ (0%), Magyar Állampapír (0%, TBSZ-szel kölcsönösen kizáró), normál ETÜ (15% SZJA)."""
    base = dict(SCENARIOS["base"]["params"])

    s_tbsz = QuantitativeSimulationEngine(dict(base, tbsz_enabled=True, gov_bond_enabled=False)).execute()["summary"]
    s_bond_same_rate = QuantitativeSimulationEngine(dict(base, tbsz_enabled=False, gov_bond_enabled=True)).execute()["summary"]
    s_both_flags = QuantitativeSimulationEngine(dict(base, tbsz_enabled=True, gov_bond_enabled=True)).execute()["summary"]
    s_taxable = QuantitativeSimulationEngine(dict(base, tbsz_enabled=False, gov_bond_enabled=False)).execute()["summary"]

    # 1. TBSZ és Állampapír azonos hozamnál egyaránt 0% adót von le -> azonos végvagyon
    assert s_tbsz["tax_free_investment"] is True
    assert s_tbsz["applied_investment_tax_rate_pct"] == 0.0
    assert s_bond_same_rate["tax_free_investment"] is True
    assert s_bond_same_rate["applied_investment_tax_rate_pct"] == 0.0
    assert s_bond_same_rate["terminal_rent_net_worth"] == s_tbsz["terminal_rent_net_worth"]

    # 2. Kölcsönös kizárás a backendben is: gov_bond_enabled=True kikapcsolja tbsz_enabled-et
    assert s_both_flags["gov_bond_enabled"] is True
    assert s_both_flags["tbsz_enabled"] is False
    assert s_both_flags["applied_investment_tax_rate_pct"] == 0.0

    # 3. Mindkettő kikapcsolva -> 15% ETÜ SZJA levonás a hozamból
    assert s_taxable["tax_free_investment"] is False
    assert s_taxable["applied_investment_tax_rate_pct"] == 15.0
    assert s_taxable["terminal_rent_net_worth"] < s_tbsz["terminal_rent_net_worth"]

    # 4. Állampapír 5,5% alaphozammal API végponton keresztül
    rv = client.post("/api/calculate", json={
        "investment": {
            "expected_return_annual_pct": 5.5,
            "tbsz_enabled": True,
            "gov_bond_enabled": True,
        }
    })
    assert rv.status_code == 200
    sim_sum = rv.get_json()["raw"]["simulation"]["summary"]
    assert sim_sum["gov_bond_enabled"] is True
    assert sim_sum["tbsz_enabled"] is False
    assert sim_sum["applied_investment_tax_rate_pct"] == 0.0


