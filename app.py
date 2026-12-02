"""
Flask alkalmazás - Dashboard Bemeneti Adatkezelő és Kvantitatív Motor.
A teljes matematikai és ingatlanpiaci modellezés a Python utils modulokban fut.
"""
import json
import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory

from core.gemini_service import gemini_service
from core.logger import logger
from utils.formatters import format_huf, format_with_dots, parse_clean_number
from utils.algorithms import (
    calculate_suggested_furnishing,
    calculate_suggested_rent,
    calculate_suggested_utilities,
    calculate_ai_adjusted_suggestions,
    calculate_suggested_price_per_sqm,
)
from utils.finance import (
    calculate_monthly_installment,
    calculate_total_initial_outlay,
    calculate_monthly_return_rate,
    calculate_property_metrics,
    calculate_lawyer_fee_metrics,
    calculate_down_payment_metrics,
)
from core.defaults import SCENARIOS
from api.v1.endpoints import api_bp

app = Flask(__name__, template_folder="templates", static_folder="static")
app.register_blueprint(api_bp)

@app.before_request
def log_request_info():
    if request.path.startswith('/api/'):
        logger.debug(f"API Kérés: {request.method} {request.path}")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_FILE = os.path.join(DATA_DIR, "default_inputs.json")
SAVED_FILE = os.path.join(DATA_DIR, "saved_inputs.json")


def load_inputs():
    """Betölti a legutóbb elmentett adatokat, vagy a default értékeket."""
    target_file = SAVED_FILE if os.path.exists(SAVED_FILE) else DEFAULT_FILE
    if os.path.exists(target_file):
        with open(target_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_inputs(data):
    """Elmenti a beérkezett adatokat JSON fájlba."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(SAVED_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    """Dashboard nézet megjelenítése."""
    current_data = load_inputs()
    return render_template("index.html", initial_data=current_data)


@app.route("/favicon.ico")
def favicon():
    """Favicon kiszolgálása a böngészők számára."""
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )


@app.route("/api/inputs", methods=["GET"])
def get_inputs():
    """Visszaadja a jelenleg tárolt bemeneti adatokat."""
    data = load_inputs()
    is_custom = os.path.exists(SAVED_FILE)
    return jsonify({
        "status": "success",
        "is_custom": is_custom,
        "data": data
    }), 200

@app.route("/api/inputs", methods=["DELETE"])
def delete_inputs():
    """Törli a mentett adatokat, így a rendszer visszaáll az alapértékekre."""
    if os.path.exists(SAVED_FILE):
        os.remove(SAVED_FILE)
    return jsonify({"status": "success", "message": "Alapértékek visszaállítva."}), 200


@app.route("/api/calculate", methods=["POST"])
def calculate_metrics():
    """
    Kvantitatív pénzügyi és piaci számítások végrehajtása (Python backend).
    Kiszámítja a javasolt berendezési díjat, bérleti díjat, rezsit,
    a havi hiteltörlesztőt, az induló tőkét és a havi hozamrátát.
    Támogatja a Gemini AI által meghatározott felárak/diszkontok érvényesítését is.
    """
    data = request.get_json(silent=True) or {}
    
    logger.info("Szimulációs kalkuláció indítása...")
    logger.debug(f"Kalkulációs payload: {data}")
    
    prop = data.get("property", {})
    loan = data.get("loan", {})
    rent = data.get("rent", {})
    inv = data.get("investment", {})
    ai_evaluations = data.get("ai_evaluations") or {}

    # 1. Piaci és rezsi alap ajánló algoritmusok
    ptype = prop.get("property_type", "Újépítésű társasház (AA+)")
    condition = prop.get("condition", "Jó állapotú")
    size = parse_clean_number(prop.get("size_sqm", 52))
    rooms = parse_clean_number(prop.get("room_count", 2))
    city = prop.get("city", "Budapest")
    district = prop.get("district", "VIII. kerület")

    base_furnishing = calculate_suggested_furnishing(ptype, size, rooms)
    base_rent = calculate_suggested_rent(ptype, size, rooms, city, district)
    base_utilities = calculate_suggested_utilities(ptype, size)
    base_price_per_sqm = calculate_suggested_price_per_sqm(ptype, city, district, condition)
    base_price_total = int(base_price_per_sqm * size)

    # 2. AI korrekciók figyelembevétele, ha rendelkezésre állnak
    if ai_evaluations:
        base_suggestions = {
            "suggested_furnishing_huf": base_furnishing,
            "suggested_rent_huf": base_rent,
            "suggested_utilities_huf": base_utilities,
            "suggested_price_per_sqm_huf": base_price_per_sqm,
            "suggested_price_total_huf": base_price_total,
        }
        adjusted = calculate_ai_adjusted_suggestions(base_suggestions, ai_evaluations)
        suggested_furnishing = adjusted["suggested_furnishing_huf"]
        suggested_rent = adjusted["suggested_rent_huf"]
        suggested_utilities = adjusted["suggested_utilities_huf"]
        suggested_price_per_sqm = adjusted.get("suggested_price_per_sqm_huf", base_price_per_sqm)
        suggested_price_total = adjusted.get("suggested_price_total_huf", base_price_total)
        adjustments_info = adjusted.get("adjustments_applied", {})
    else:
        suggested_furnishing = base_furnishing
        suggested_rent = base_rent
        suggested_utilities = base_utilities
        suggested_price_per_sqm = base_price_per_sqm
        suggested_price_total = base_price_total
        adjustments_info = {}

    # 3. Pénzügyi és törlesztési számítások
    base_params = SCENARIOS["base"]["params"]
    price_total = parse_clean_number(prop.get("price_total_huf", suggested_price_total))
    
    # Calculate fallback loan amount based on base scenario's down payment ratio
    default_down_payment_ratio = base_params.get("down_payment_ratio", 0.25)
    default_down_payment = price_total * default_down_payment_ratio
    default_loan_amount = price_total - default_down_payment
    
    loan_amount = parse_clean_number(loan.get("loan_amount_huf", default_loan_amount))
    interest_pct = parse_clean_number(loan.get("interest_rate_annual_pct", base_params.get("loan_interest_rate_annual", 0.065) * 100))
    term_years = max(1, min(50, int(parse_clean_number(loan.get("loan_term_years", base_params.get("loan_term_years", 20))) or 20)))
    manual_pmt_raw = loan.get("monthly_payment_huf")
    manual_pmt = parse_clean_number(manual_pmt_raw) if manual_pmt_raw not in (None, "") else 0.0

    csok_plusz = bool(loan.get("csok_plusz", False))
    is_first_shared_home = bool(loan.get("is_first_shared_home", False))
    csok_price_limit = 100_000_000.0 if is_first_shared_home else 150_000_000.0

    # 518/2023. (XI. 30.) Korm. rendelet: hasznos alapterület és vételárkorlát szerinti CSOK Plusz plafon
    csok_cap = 0.0
    if csok_plusz and price_total <= csok_price_limit:
        if size >= 60.0:
            csok_cap = 50_000_000.0
        elif size >= 50.0:
            csok_cap = 30_000_000.0
        elif size >= 40.0:
            csok_cap = 15_000_000.0

    csok_eligible = csok_plusz and csok_cap > 0.0
    applied_transfer_tax_rate = 0.0 if csok_eligible else base_params.get("transfer_tax_rate", 0.04)
    csok_plusz_principal = min(loan_amount, csok_cap) if csok_eligible else 0.0
    csok_second_child_forgiveness = bool(loan.get("csok_second_child_forgiveness", False))
    csok_forgiveness_children = max(0, int(parse_clean_number(loan.get("csok_forgiveness_children", 0))))
    forgiveness_count = max(csok_forgiveness_children, 1 if csok_second_child_forgiveness else 0)
    csok_child_forgiveness_huf = (forgiveness_count * 10_000_000.0) if csok_eligible else 0.0
    csok_forgiveness_month = max(1, int(parse_clean_number(loan.get("csok_forgiveness_month", 36)) or 36))

    babavaro = bool(loan.get("babavaro", False))
    babavaro_under_90 = bool(loan.get("babavaro_under_90", True))
    # Babaváró havi törlesztési terhe (11M Ft 20 évre kamatmentesen ~45.833 Ft + állami kezességvállalási díj ~4.583 Ft/hó = 50.417 Ft/hó)
    babavaro_monthly = 50_417.0 if babavaro else 0.0
    babavaro_hfm_equity = (8_250_000.0 if babavaro_under_90 else 11_000_000.0) if babavaro else 0.0

    # Induló tőkeigény (a Babaváró kölcsön nem saját készpénzes vagyon!)
    down_payment = parse_clean_number(loan.get("down_payment_huf", default_down_payment))
    babavaro_in_down = babavaro_hfm_equity if (babavaro and down_payment >= babavaro_hfm_equity) else 0.0
    own_cash_down_payment = max(0.0, down_payment - babavaro_in_down)
    
    default_lawyer_fee = price_total * base_params.get("legal_fee_rate", 0.01)
    lawyer_fee = parse_clean_number(prop.get("lawyer_fee_huf", default_lawyer_fee))
    other_fees = parse_clean_number(loan.get("other_fees_huf", 120000))
    furnishing = parse_clean_number(prop.get("furnishing_cost_huf", suggested_furnishing))

    total_initial_outlay = calculate_total_initial_outlay(
        down_payment_huf=own_cash_down_payment,
        lawyer_fee_huf=lawyer_fee,
        other_fees_huf=other_fees,
        furnishing_cost_huf=furnishing,
        price_total_huf=price_total,
        transfer_tax_rate=applied_transfer_tax_rate
    )

    # Befektetési havi ráta
    inv_return_pct = parse_clean_number(inv.get("expected_return_annual_pct", base_params.get("opportunity_cost_rate_annual", 0.07) * 100))
    monthly_return_rate = calculate_monthly_return_rate(inv_return_pct)

    # Bérlői havi összes kiadás és bérleti kaució (t=0 forgótőke-lekötés)
    rent_monthly = parse_clean_number(rent.get("monthly_rent_huf", suggested_rent))
    rent_utilities = parse_clean_number(rent.get("monthly_utilities_huf", suggested_utilities))
    deposit_months_raw = rent.get("security_deposit_months")
    deposit_months = (
        max(0.0, min(12.0, parse_clean_number(deposit_months_raw)))
        if deposit_months_raw not in (None, "")
        else float(base_params.get("security_deposit_months", 2.0))
    )
    security_deposit_huf = int(round(deposit_months * rent_monthly))
    total_rent_outlay = int(round(rent_monthly + rent_utilities))

    # 6. Szimulációs Motor Meghívása
    from core.engine import QuantitativeSimulationEngine
    
    effective_price_per_sqm = int(round(price_total / size)) if (size > 0 and price_total > 0) else int(prop.get("price_per_sqm_huf", suggested_price_per_sqm))
    effective_down_payment_ratio = (down_payment / price_total) if price_total > 0 else parse_clean_number(loan.get("down_payment_pct", base_params.get("down_payment_ratio", 0.25) * 100)) / 100.0
    raw_sim_years = int(parse_clean_number(inv.get("simulation_years", 30)) or 30)
    safe_sim_years = max(1, min(60, raw_sim_years))

    sim_params = {
        "simulation_years": safe_sim_years,
        "loan_term_years": term_years,
        "property_size_sqm": max(1.0, size),
        "price_per_sqm": effective_price_per_sqm,
        "property_price_huf": price_total,
        "down_payment_ratio": effective_down_payment_ratio,
        "down_payment_huf": down_payment,
        "loan_principal_huf": loan_amount,
        "babavaro_principal_huf": babavaro_in_down,
        "csok_plusz_principal_huf": csok_plusz_principal,
        "csok_child_forgiveness_huf": csok_child_forgiveness_huf,
        "csok_forgiveness_month": csok_forgiveness_month,
        "monthly_payment_override_huf": manual_pmt if manual_pmt > 0 else None,
        "transfer_tax_rate": applied_transfer_tax_rate,
        "legal_fee_rate": (lawyer_fee / price_total) if price_total > 0 else parse_clean_number(prop.get("lawyer_fee_pct", base_params.get("legal_fee_rate", 0.01) * 100)) / 100.0,
        "renovation_cost_initial": furnishing,
        "other_fees_huf": other_fees,
        "loan_interest_rate_annual": interest_pct / 100.0,
        "babavaro_monthly_pmt": babavaro_monthly,
        "property_growth_rate_annual": parse_clean_number(inv.get("property_growth_pct", base_params.get("property_growth_rate_annual", 0.055) * 100)) / 100.0,
        "maintenance_rate_annual": base_params.get("maintenance_rate_annual", 0.01),
        "common_cost_monthly": rent_utilities,
        "rent_growth_rate_annual": parse_clean_number(inv.get("rent_inflation_pct", base_params.get("rent_growth_rate_annual", 0.045) * 100)) / 100.0,
        "initial_rent_monthly": rent_monthly,
        "security_deposit_months": deposit_months,
        "opportunity_cost_rate_annual": inv_return_pct / 100.0,
        "gov_bond_enabled": bool(inv.get("gov_bond_enabled", False)),
        "tbsz_enabled": False if bool(inv.get("gov_bond_enabled", False)) else bool(inv.get("tbsz_enabled", True)),
        "payment_timing": inv.get("payment_timing", "end"),
    }
    if "risk_free_rate_annual_pct" in inv and inv.get("risk_free_rate_annual_pct") is not None:
        sim_params["risk_free_rate_annual"] = parse_clean_number(inv["risk_free_rate_annual_pct"]) / 100.0
    if "real_estate_discount_rate_annual_pct" in inv and inv.get("real_estate_discount_rate_annual_pct") is not None:
        sim_params["real_estate_discount_rate_annual"] = parse_clean_number(inv["real_estate_discount_rate_annual_pct"]) / 100.0
    if "discount_rate_annual_pct" in inv and inv.get("discount_rate_annual_pct") is not None:
        sim_params["discount_rate_annual"] = parse_clean_number(inv["discount_rate_annual_pct"]) / 100.0
    
    engine = QuantitativeSimulationEngine(sim_params)
    simulation_results = engine.execute()

    monthly_installment = int(round(simulation_results["summary"]["monthly_loan_pmt"]))
    if babavaro:
        monthly_installment += int(round(babavaro_monthly))

    response_data = {
        "status": "success",
        "raw": {
            "suggested_price_per_sqm_huf": suggested_price_per_sqm,
            "suggested_price_total_huf": suggested_price_total,
            "suggested_furnishing_huf": suggested_furnishing,
            "suggested_rent_huf": suggested_rent,
            "suggested_utilities_huf": suggested_utilities,
            "estimated_monthly_payment_huf": monthly_installment,
            "total_initial_outlay_huf": total_initial_outlay,
            "total_rent_outlay_huf": total_rent_outlay,
            "security_deposit_months": deposit_months,
            "security_deposit_huf": security_deposit_huf,
            "monthly_return_rate_pct": monthly_return_rate,
            "adjustments_info": adjustments_info,
            "simulation": simulation_results,
            "sensitivity": engine.compute_sensitivity_matrix(),
            "scenarios": engine.compute_scenario_analysis()
        },
        "formatted": {
            "suggested_price_per_sqm": f"{format_huf(suggested_price_per_sqm)}/m²",
            "suggested_price_total": format_huf(suggested_price_total),
            "suggested_furnishing": format_huf(suggested_furnishing),
            "suggested_rent": format_huf(suggested_rent),
            "suggested_utilities": format_huf(suggested_utilities),
            "estimated_monthly_payment": f"{format_huf(monthly_installment)}/hó",
            "total_initial_outlay": format_huf(total_initial_outlay),
            "total_rent_outlay": f"{format_huf(total_rent_outlay)}/hó",
            "security_deposit": format_huf(security_deposit_huf),
            "monthly_return_rate": f"{monthly_return_rate:.2f}% / hó",
        }
    }
    return jsonify(response_data), 200

@app.route("/api/historical_simulation", methods=["POST"])
def historical_simulation():
    """
    Kiszámítja a historikus vagyonalakulást a megadott induló évtől napjainkig,
    visszaszámolva a jelenlegi lakásárból az induló tőkét.
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"status": "error", "message": "Érvénytelen vagy hiányzó JSON adat."}), 400
        
    start_year = int(payload.get("start_year", 2004))
    city = payload.get("city", "Budapest")
    district = payload.get("district", "XI. kerület")
    current_value = float(payload.get("current_property_value_huf", 60000000))
    down_payment_pct = float(payload.get("down_payment_pct", 20.0))
    loan_interest_pct = float(payload.get("loan_interest_pct", 6.5))
    loan_term_years = int(payload.get("loan_term_years", 20))
    current_rent_huf = float(payload.get("current_rent_huf", 200000))
    current_utilities_huf = float(payload.get("current_utilities_huf", 30000))
    gov_bond_enabled = bool(payload.get("gov_bond_enabled", False))
    tbsz_enabled = bool(payload.get("tbsz_enabled", True)) or gov_bond_enabled
    use_historical_rates = payload.get("use_historical_rates", False)
    include_acquisition_costs = payload.get("include_acquisition_costs", False)
    acquisition_cost_pct = float(payload.get("acquisition_cost_pct", 5.0))
    fx_hedged = payload.get("fx_hedged", False)
    security_deposit_months = float(payload.get("security_deposit_months", 2.0))
    end_year = payload.get("end_year", None)
    if end_year is not None:
        end_year = int(end_year)
    
    from core.historical_engine import HistoricalEngine
    engine = HistoricalEngine()
    result = engine.simulate(
        start_year, city, district, current_value,
        down_payment_pct, loan_interest_pct, loan_term_years,
        current_rent_huf, current_utilities_huf, tbsz_enabled,
        use_historical_rates=use_historical_rates,
        include_acquisition_costs=include_acquisition_costs,
        acquisition_cost_pct=acquisition_cost_pct,
        fx_hedged=fx_hedged,
        end_year=end_year,
        security_deposit_months=security_deposit_months
    )
    
    if "error" in result:
        return jsonify({"status": "error", "message": result["error"]}), 400
        
    return jsonify({"status": "success", "data": result}), 200

@app.route("/api/historical_rolling_windows", methods=["POST"])
def historical_rolling_windows():
    """
    Kiszámítja az összes lehetséges holding_years hosszúságú befektetési periódust
    2000 és napjaink között (Rolling Windows elemzés).
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"status": "error", "message": "Érvénytelen vagy hiányzó JSON adat."}), 400
        
    city = payload.get("city", "Budapest")
    district = payload.get("district", "XI. kerület")
    current_value = float(payload.get("current_property_value_huf", 60000000))
    holding_years = int(payload.get("holding_years", 10))
    down_payment_pct = float(payload.get("down_payment_pct", 20.0))
    loan_interest_pct = float(payload.get("loan_interest_pct", 6.5))
    loan_term_years = int(payload.get("loan_term_years", 20))
    current_rent_huf = float(payload.get("current_rent_huf", 200000))
    current_utilities_huf = float(payload.get("current_utilities_huf", 30000))
    gov_bond_enabled = bool(payload.get("gov_bond_enabled", False))
    tbsz_enabled = bool(payload.get("tbsz_enabled", True)) or gov_bond_enabled
    use_historical_rates = payload.get("use_historical_rates", False)
    include_acquisition_costs = payload.get("include_acquisition_costs", False)
    acquisition_cost_pct = float(payload.get("acquisition_cost_pct", 5.0))
    fx_hedged = payload.get("fx_hedged", False)
    security_deposit_months = float(payload.get("security_deposit_months", 2.0))
    
    from core.historical_engine import HistoricalEngine
    engine = HistoricalEngine()
    result = engine.calculate_rolling_windows(
        city=city,
        district=district,
        current_property_value_huf=current_value,
        holding_years=holding_years,
        down_payment_pct=down_payment_pct,
        loan_interest_pct=loan_interest_pct,
        loan_term_years=loan_term_years,
        current_rent_huf=current_rent_huf,
        current_utilities_huf=current_utilities_huf,
        tbsz_enabled=tbsz_enabled,
        use_historical_rates=use_historical_rates,
        include_acquisition_costs=include_acquisition_costs,
        acquisition_cost_pct=acquisition_cost_pct,
        fx_hedged=fx_hedged,
        security_deposit_months=security_deposit_months
    )
    
    return jsonify({"status": "success", "data": result}), 200

@app.route("/api/creditworthiness", methods=["POST"])
def creditworthiness_endpoint():
    """
    Kiszámítja az MNB JTM (Jövedelemarányos Törlesztőrészlet) mutatót,
    a maximálisan felvehető hitelösszeget és a banki hitelbírálati minősítést.
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"status": "error", "message": "Érvénytelen vagy hiányzó JSON adat."}), 400

    from core.creditworthiness import calculate_creditworthiness
    
    net_income = float(payload.get("net_monthly_income_huf", 850_000.0))
    loan_principal = float(payload.get("loan_principal_huf", 60_000_000.0))
    annual_rate = float(payload.get("annual_interest_rate_pct", 6.5))
    loan_term = int(payload.get("loan_term_years", 20))
    prop_price = float(payload.get("property_price_huf", 80_000_000.0))
    size_sqm = float(payload.get("property_size_sqm", 52.0))
    is_green = bool(payload.get("is_green_certified", False))

    csok_plusz = bool(payload.get("csok_plusz", False))
    override_pmt = None
    if csok_plusz and loan_principal > 0 and loan_term > 0:
        # 518/2023. (XI. 30.) Korm. rendelet: alapterület szerinti CSOK Plusz plafon és 2–N. évi törlesztő JTM-vizsgálathoz
        csok_cap = 50_000_000.0 if size_sqm >= 60.0 else (30_000_000.0 if size_sqm >= 50.0 else (15_000_000.0 if size_sqm >= 40.0 else 0.0))
        csok_tranche = min(loan_principal, csok_cap)
        mkt_tranche = max(0.0, loan_principal - csok_tranche)
        total_m = loan_term * 12
        rem_csok_m = max(1, total_m - 12)
        r_csok_m = (min(3.0, annual_rate) / 100.0) / 12.0
        eff_mkt_rate = max(0.0, annual_rate - (0.5 if is_green else 0.0))
        r_mkt_m = (eff_mkt_rate / 100.0) / 12.0

        pmt_c = (
            csok_tranche * (r_csok_m * (1.0 + r_csok_m) ** rem_csok_m) / ((1.0 + r_csok_m) ** rem_csok_m - 1.0)
            if (csok_tranche > 0 and r_csok_m > 0)
            else (csok_tranche / rem_csok_m if csok_tranche > 0 else 0.0)
        )
        pmt_m = (
            mkt_tranche * (r_mkt_m * (1.0 + r_mkt_m) ** total_m) / ((1.0 + r_mkt_m) ** total_m - 1.0)
            if (mkt_tranche > 0 and r_mkt_m > 0)
            else (mkt_tranche / total_m if mkt_tranche > 0 else 0.0)
        )
        override_pmt = pmt_c + pmt_m

    interest_period = payload.get("interest_period_years")
    if interest_period is not None:
        interest_period = float(interest_period)
    else:
        interest_period = 10.0

    existing_loans = float(payload.get("existing_monthly_loans_huf", 0.0))
    babavaro = bool(payload.get("babavaro", False))
    if babavaro:
        # Babaváró havi adósságszolgálata (~50.417 Ft/hó)
        existing_loans += 50_417.0

    credit_card_limits = float(payload.get("credit_card_limits_huf", 0.0))
    is_first_buyer = bool(payload.get("is_first_home_buyer", False))
    applicant_age = payload.get("applicant_age")
    if applicant_age is not None:
        applicant_age = int(applicant_age)
    bank_appraised_val = payload.get("bank_appraised_value_huf")
    if bank_appraised_val is not None:
        bank_appraised_val = float(bank_appraised_val)

    result = calculate_creditworthiness(
        net_monthly_income_huf=net_income,
        loan_principal_huf=loan_principal,
        annual_interest_rate_pct=annual_rate,
        loan_term_years=loan_term,
        interest_period_years=interest_period,
        existing_monthly_loans_huf=existing_loans,
        credit_card_limits_huf=credit_card_limits,
        property_price_huf=prop_price,
        is_first_home_buyer=is_first_buyer,
        is_green_certified=is_green,
        applicant_age=applicant_age,
        bank_appraised_value_huf=bank_appraised_val,
        override_monthly_payment_huf=override_pmt,
    )

    return jsonify({"status": "success", "data": result}), 200

@app.route("/api/crisis_replay", methods=["POST"])
def crisis_replay_endpoint():
    """
    Lefuttatja a kiválasztott történelmi válság stressztesztet (2008 Lehman, 2020 Covid, 2022 Stagfláció).
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({"status": "error", "message": "Érvénytelen vagy hiányzó JSON adat."}), 400

    from core.crisis_replay import run_crisis_replay

    crisis_id = payload.get("crisis_id", "crisis_2008")
    prop_val = float(payload.get("property_val_0", 80_000_000.0))
    down_ratio = float(payload.get("down_payment_ratio", 0.20))
    annual_rate = float(payload.get("loan_annual_rate", 0.065))
    loan_term = int(payload.get("loan_term_years", 20))
    initial_rent = float(payload.get("initial_rent_monthly", 250_000.0))
    common_cost = float(payload.get("common_cost_monthly", 25_000.0))
    renovation = float(payload.get("renovation_initial", 2_500_000.0))
    is_fixed = bool(payload.get("is_loan_fixed", True))
    security_deposit_months = float(payload.get("security_deposit_months", 2.0))

    result = run_crisis_replay(
        crisis_id=crisis_id,
        property_val_0=prop_val,
        down_payment_ratio=down_ratio,
        loan_annual_rate=annual_rate,
        loan_term_years=loan_term,
        initial_rent_monthly=initial_rent,
        common_cost_monthly=common_cost,
        renovation_initial=renovation,
        is_loan_fixed=is_fixed,
        security_deposit_months=security_deposit_months
    )

    return jsonify({"status": "success", "data": result}), 200

@app.route("/api/inputs", methods=["POST"])
def store_inputs():
    """
    Fogadja a dashboardról érkező adatokat és letárolja.
    Meghívja a Gemini AI szolgáltatást az egyéb releváns információk
    szakmai kiértékelésére és a javaslatok számszerű AI korrekciójára (pl. Dunamenti felár).
    """
    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({
            "status": "error",
            "message": "Érvénytelen vagy hiányzó JSON adat."
        }), 400

    # 1. Gemini AI elemzés futtatása a kiegészítő megjegyzésekre
    gemini_analysis = gemini_service.evaluate_all_notes(payload)

    # 2. Alap piaci javaslatok kiszámítása az aktuális lakásadatok alapján
    prop = payload.get("property", {})
    ptype = prop.get("property_type", "Újépítésű társasház (AA+)")
    size = parse_clean_number(prop.get("size_sqm", 52))
    rooms = parse_clean_number(prop.get("room_count", 2))
    city = prop.get("city", "Budapest")
    district = prop.get("district", "VIII. kerület")

    base_suggestions = {
        "suggested_furnishing_huf": calculate_suggested_furnishing(ptype, size, rooms),
        "suggested_rent_huf": calculate_suggested_rent(ptype, size, rooms, city, district),
        "suggested_utilities_huf": calculate_suggested_utilities(ptype, size),
    }

    # 3. AI korrekciók hozzáadása a javaslatokhoz
    ai_evaluations = gemini_analysis.get("evaluations", {})
    ai_adjusted_suggestions = calculate_ai_adjusted_suggestions(base_suggestions, ai_evaluations)

    # Időbélyeg és elemzés hozzáadása az adatrekordhoz
    stored_payload = {
        "updated_at": datetime.now().isoformat(),
        "inputs": payload,
        "gemini_analysis": gemini_analysis,
        "ai_adjusted_suggestions": ai_adjusted_suggestions
    }

    try:
        save_inputs(stored_payload)
        return jsonify({
            "status": "saved",
            "message": "A bemeneti paraméterek és a Gemini AI elemzés sikeresen elmentve!",
            "data": stored_payload,
            "gemini_analysis": gemini_analysis,
            "ai_adjusted_suggestions": ai_adjusted_suggestions
        }), 200
    except Exception as exc:
        return jsonify({
            "status": "error",
            "message": f"Nem sikerült elmenteni az adatokat: {str(exc)}"
        }), 500
@app.route("/api/generate_summary", methods=["POST"])
def generate_summary():
    """
    Készít egy végső szöveges összefoglalót a szimuláció kimenetéről.
    """
    payload = request.get_json(silent=True)
    if not payload:
        logger.warning("generate_summary hívás hiányzó payload-dal.")
        return jsonify({"status": "error", "message": "Hiányzó adatok"}), 400

    logger.info("AI Összefoglaló generálása indult...")
    sim_results = payload.get("simulation", {})
    inputs = payload.get("inputs", {})

    summary_text = gemini_service.generate_simulation_summary(sim_results, inputs)
    logger.info("AI Összefoglaló generálása kész.")
    return jsonify({"summary_text": summary_text}), 200

@app.route("/api/chat", methods=["POST"])
def chat_endpoint():
    """
    Kezeli az AI Chat Asszisztens kéréseit.
    Várja a felhasználó üzenetét, a chat előzményeket és az aktuális bemeneteket.
    """
    payload = request.get_json(silent=True)
    if not payload:
        logger.warning("chat_endpoint hívás hiányzó payload-dal.")
        return jsonify({"status": "error", "message": "Hiányzó adatok"}), 400

    user_message = payload.get("message", "")
    history = payload.get("history", [])
    current_params = payload.get("current_params", {})

    if not user_message:
        logger.warning("chat_endpoint hívás üres üzenettel.")
        return jsonify({"status": "error", "message": "Üres üzenet"}), 400

    logger.info(f"AI Chat kérés érkezett. Üzenet: '{user_message[:50]}...' (Előzmények hossza: {len(history)})")
    ai_response = gemini_service.chat_with_assistant(user_message, current_params, history)
    
    if ai_response.get("updates"):
        logger.info(f"AI módosította a csúszkákat: {ai_response['updates']}")
        
    return jsonify(ai_response), 200

@app.route("/api/analyze_location", methods=["POST"])
def analyze_location():
    """
    AI mikrolokációs elemzés a megadott pontos cím alapján.
    """
    payload = request.get_json(silent=True)
    if not payload or not payload.get("address"):
        logger.warning("analyze_location hívás hiányzó címmel.")
        return jsonify({"status": "error", "message": "Hiányzó cím"}), 400

    address = payload.get("address")
    logger.info(f"AI Lokáció elemzés indul: {address}")
    
    result = gemini_service.analyze_location(address)
    if "error" in result:
        return jsonify({"status": "error", "message": result["error"]}), 500

    return jsonify(result), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)