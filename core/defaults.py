"""
Budapesti VIII. kerületi (Józsefváros) újépítésű lakáspiaci historikus adatok
és referencia szcenáriók (2014-2024 tényadatok és előrejelzések alapján).
"""

# VIII. kerületi historikus adatok (Corvin-negyed, Orczy-kert, Középső-Józsefváros)
DISTRICT_8_HISTORICAL_DATA = {
    "location": "Budapest VIII. kerület (Józsefváros) - Újépítésű szegmens",
    "historical_timeframe": "2014-2024",
    "historical_sqm_price_2014": 420_000,       # HUF / m2
    "historical_sqm_price_2024": 1_550_000,     # HUF / m2
    "cagr_property_price_historical": 0.1395,    # 13.95% p.a. ((1550000/420000)**(1/10) - 1)
    "historical_rent_sqm_2014": 1_900,          # HUF / m2 / hó
    "historical_rent_sqm_2024": 5_200,          # HUF / m2 / hó
    "cagr_rent_historical": 0.106,              # 10.6% p.a.
    "average_gross_yield_historical": 0.048,    # 4.8% átlagos bruttó bérleti hozam
    "typical_common_cost_sqm": 450,             # HUF / m2 / hó (újépítésű AA+ üzemeltetés)
    "transfer_tax_rate": 0.04                   # 4% vagyonszerzési illeték
}

# Előre definiált piaci szcenáriók a szimulációhoz
SCENARIOS = {
    "base": {
        "name": "Alap forgatókönyv (Base Case)",
        "probability_pct": 50,
        "description": "Kiegyensúlyozott piaci konvergencia, mérsékelt gazdasági növekedés és konszolidált infláció.",
        "params": {
            "property_size_sqm": 52.0,
            "price_per_sqm": 1_550_000.0,
            "renovation_cost_initial": 5_500_000.0,
            "transfer_tax_rate": 0.04,
            "legal_fee_rate": 0.01,
            "down_payment_ratio": 0.25,
            "loan_term_years": 20,
            "loan_interest_rate_annual": 0.065,
            "property_growth_rate_annual": 0.055,
            "initial_rent_monthly": 270_000.0,
            "rent_growth_rate_annual": 0.045,
            "security_deposit_months": 2.0,
            "opportunity_cost_rate_annual": 0.070,
            "maintenance_rate_annual": 0.010,
            "common_cost_monthly": 23_400.0
        }
    },
    "bear": {
        "name": "Pesszimista / Magas kamatkörnyezet (Bear Case)",
        "probability_pct": 20,
        "description": "Tartósan magas kamatszintek, stagnáló reálbérek és visszafogott ingatlanár-növekedés.",
        "params": {
            "property_size_sqm": 52.0,
            "price_per_sqm": 1_550_000.0,
            "renovation_cost_initial": 5_500_000.0,
            "transfer_tax_rate": 0.04,
            "legal_fee_rate": 0.01,
            "down_payment_ratio": 0.25,
            "loan_term_years": 20,
            "loan_interest_rate_annual": 0.085,
            "property_growth_rate_annual": 0.020,
            "initial_rent_monthly": 270_000.0,
            "rent_growth_rate_annual": 0.025,
            "security_deposit_months": 2.0,
            "opportunity_cost_rate_annual": 0.085,
            "maintenance_rate_annual": 0.015,
            "common_cost_monthly": 23_400.0
        }
    },
    "bull": {
        "name": "Ingatlanpiaci konjunktúra (Bull Case)",
        "probability_pct": 20,
        "description": "Erőteljes gazdasági expanzió, olcsó hitelezés és gyorsuló bérleti díj növekedés a Corvin-negyedben.",
        "params": {
            "property_size_sqm": 52.0,
            "price_per_sqm": 1_550_000.0,
            "renovation_cost_initial": 5_500_000.0,
            "transfer_tax_rate": 0.04,
            "legal_fee_rate": 0.01,
            "down_payment_ratio": 0.25,
            "loan_term_years": 20,
            "loan_interest_rate_annual": 0.050,
            "property_growth_rate_annual": 0.090,
            "initial_rent_monthly": 270_000.0,
            "rent_growth_rate_annual": 0.070,
            "security_deposit_months": 2.0,
            "opportunity_cost_rate_annual": 0.060,
            "maintenance_rate_annual": 0.008,
            "common_cost_monthly": 23_400.0
        }
    },
    "market_surge": {
        "name": "Tőkepiaci szárnyalás (Tech/Market Surge)",
        "probability_pct": 10,
        "description": "Kiemelkedő globális tőkepiaci hozamok (S&P 500 / MSCI World rally) normál hazai lakáspiac mellett.",
        "params": {
            "property_size_sqm": 52.0,
            "price_per_sqm": 1_550_000.0,
            "renovation_cost_initial": 5_500_000.0,
            "transfer_tax_rate": 0.04,
            "legal_fee_rate": 0.01,
            "down_payment_ratio": 0.25,
            "loan_term_years": 20,
            "loan_interest_rate_annual": 0.065,
            "property_growth_rate_annual": 0.050,
            "initial_rent_monthly": 270_000.0,
            "rent_growth_rate_annual": 0.045,
            "security_deposit_months": 2.0,
            "opportunity_cost_rate_annual": 0.120,
            "maintenance_rate_annual": 0.010,
            "common_cost_monthly": 23_400.0
        }
    }
}


def build_dynamic_scenarios(base_params: dict) -> list:
    """
    Központi, egységesített szcenárió-generátor (egyetlen igazságforrás - Single Source of Truth),
    amely a felhasználó aktuális bemenetei (base_params) köré építi fel a 4 piaci forgatókönyvet,
    és alapértelmezett bemeneteknél pontosan reprodukálja a SCENARIOS paramétereit.
    """
    b = dict(base_params)
    b.setdefault("security_deposit_months", 2.0)
    base_growth = float(b.get("property_growth_rate_annual", 0.055))
    base_rent_growth = float(b.get("rent_growth_rate_annual", 0.045))
    base_etf = float(b.get("opportunity_cost_rate_annual", 0.070))
    base_maint = float(b.get("maintenance_rate_annual", 0.010))
    base_loan_rate = float(b.get("loan_interest_rate_annual", 0.065))

    return [
        {
            "id": "base",
            "name": SCENARIOS["base"]["name"],
            "probability_pct": SCENARIOS["base"]["probability_pct"],
            "description": SCENARIOS["base"]["description"],
            "badge_class": "bg-primary text-white",
            "progress_class": "bg-primary",
            "params": dict(b),
        },
        {
            "id": "bull",
            "name": SCENARIOS["bull"]["name"],
            "probability_pct": SCENARIOS["bull"]["probability_pct"],
            "description": SCENARIOS["bull"]["description"],
            "badge_class": "bg-success text-white",
            "progress_class": "bg-success",
            "params": {
                **b,
                "property_growth_rate_annual": round(min(0.14, base_growth + 0.035), 4),
                "rent_growth_rate_annual": round(min(0.12, base_rent_growth + 0.025), 4),
                "opportunity_cost_rate_annual": round(max(0.03, base_etf - 0.010), 4),
                "loan_interest_rate_annual": round(max(0.03, base_loan_rate - 0.015), 4),
                "maintenance_rate_annual": round(max(0.005, base_maint * 0.8), 4),
            },
        },
        {
            "id": "bear",
            "name": SCENARIOS["bear"]["name"],
            "probability_pct": SCENARIOS["bear"]["probability_pct"],
            "description": SCENARIOS["bear"]["description"],
            "badge_class": "bg-danger text-white",
            "progress_class": "bg-danger",
            "params": {
                **b,
                "property_growth_rate_annual": round(max(-0.05, base_growth - 0.035), 4),
                "rent_growth_rate_annual": round(max(0.01, base_rent_growth - 0.020), 4),
                "opportunity_cost_rate_annual": round(min(0.20, base_etf + 0.015), 4),
                "loan_interest_rate_annual": round(min(0.20, base_loan_rate + 0.020), 4),
                "maintenance_rate_annual": round(base_maint * 1.5, 4),
            },
        },
        {
            "id": "market_surge",
            "name": SCENARIOS["market_surge"]["name"],
            "probability_pct": SCENARIOS["market_surge"]["probability_pct"],
            "description": SCENARIOS["market_surge"]["description"],
            "badge_class": "bg-warning text-dark",
            "progress_class": "bg-warning",
            "params": {
                **b,
                "property_growth_rate_annual": round(max(0.0, base_growth - 0.005), 4),
                "opportunity_cost_rate_annual": round(min(0.25, base_etf + 0.050), 4),
            },
        },
    ]
