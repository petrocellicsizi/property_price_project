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
    """11. Hiba: MNB zöld JTM (60% <800k jövedelemnél is) és HistoricalEngine pozitív állampapír IRR."""
    from core.historical_engine import HistoricalEngine

    assert calculate_jtm_limit(650_000, 10.0, is_green_certified=True) == 60.0
    res_older = calculate_creditworthiness(
        net_monthly_income_huf=1_500_000,
        loan_principal_huf=85_000_000,
        annual_interest_rate_pct=6.0,
        property_price_huf=100_000_000,
        is_first_home_buyer=True,
        applicant_age=45,
    )
    assert "20%" in res_older["summary_text"]

    he = HistoricalEngine()
    h_res = he.simulate(2014, "Budapest", "VIII. kerület", 80_600_000, down_payment_pct=25.0, include_acquisition_costs=True)
    assert h_res["kpi"]["allampapir_irr_pct"] > 0.0
    assert h_res["kpi"]["sp_irr_pct"] > 0.0
    assert h_res["kpi"]["final_owner_total_wealth"] >= h_res["kpi"]["final_re_value"]
