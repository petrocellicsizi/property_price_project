"""
Kvantitatív Pénzügyi Szimulációs Motor
Diszkontált Cash-Flow (DCF), Francia annuitás, tőkeáttétel és vagyonegyenleg-alapú modellezés.
"""
from typing import Dict, Any, List, Optional
import numpy as np

from core.logger import logger

class QuantitativeSimulationEngine:
    """
    Saját lakás vs. Bérlés pénzügyi szimulációs motor Budapest VIII. kerületi
    újépítésű lakáspiaci paraméterekre kalibrálva.
    """

    def __init__(self, params: Dict[str, Any]):
        self.params = params
        
        # Alapméretek és futamidők (hónapokban) - biztonságos tartományra korlátozva
        raw_sim_years = params.get("simulation_years", 30)
        self.sim_years = max(1, min(60, int(raw_sim_years if raw_sim_years is not None else 30) or 1))
        self.total_months = self.sim_years * 12
        raw_loan_years = params.get("loan_term_years", 20)
        self.loan_term_years = max(1, min(50, int(raw_loan_years if raw_loan_years is not None else 20) or 1))
        self.contract_loan_months = self.loan_term_years * 12
        self.active_loan_months = min(self.contract_loan_months, self.total_months)
        self.loan_months = self.contract_loan_months
        
        self.t = np.arange(1, self.total_months + 1)

    @staticmethod
    def _compute_annuity_schedule(
        principal: float,
        annual_rate: float,
        contract_months: int,
        total_months: int,
        moratorium_months: int = 0,
        manual_pmt: Optional[float] = None,
        forgiveness_amount: float = 0.0,
        forgiveness_month: int = 36,
    ):
        """Francia annuitásos (vagy 1. évi tőketörlesztési moratóriumos és gyermekvállalási tőkeelengedéses CSOK Plusz) törlesztési pálya."""
        balance = np.zeros(total_months)
        interest_paid = np.zeros(total_months)
        principal_paid = np.zeros(total_months)
        monthly_pmt_vec = np.zeros(total_months)
        headline_pmt = 0.0

        if principal <= 0 or contract_months <= 0:
            return headline_pmt, monthly_pmt_vec, balance, interest_paid, principal_paid

        r_m = max(0.0, min(1.0, annual_rate)) / 12.0
        active_months = min(contract_months, total_months)
        mora_m = max(0, min(moratorium_months, contract_months - 1))
        forgive_amt = max(0.0, float(forgiveness_amount))
        forgive_idx = max(0, int(forgiveness_month) - 1)  # 1-alapú hónap -> 0-alapú index

        if (mora_m > 0 or forgive_amt > 0) and manual_pmt is None:
            # CSOK Plusz (518/2023. Korm. rendelet): első 12 hónapban csak kamatfizetés,
            # 2. gyermektől pedig 10.000.000 Ft tőkeelengedés és törlesztő-újraszámítás
            rem_contract = contract_months - mora_m
            if r_m > 0:
                factor = (1.0 + r_m) ** rem_contract
                amort_pmt = principal * (r_m * factor) / (factor - 1.0)
            else:
                amort_pmt = principal / rem_contract
            headline_pmt = amort_pmt
            cur_bal = principal
            for m in range(active_months):
                if forgive_amt > 0 and m == forgive_idx and cur_bal > 0:
                    cur_bal = max(0.0, cur_bal - forgive_amt)
                    rem_m = max(1, contract_months - m)
                    if cur_bal <= 0:
                        amort_pmt = 0.0
                    elif r_m > 0:
                        f_rem = (1.0 + r_m) ** rem_m
                        amort_pmt = cur_bal * (r_m * f_rem) / (f_rem - 1.0)
                    else:
                        amort_pmt = cur_bal / rem_m

                if cur_bal <= 0:
                    balance[m] = 0.0
                    continue

                if m < mora_m:
                    m_int = cur_bal * r_m
                    monthly_pmt_vec[m] = m_int
                    interest_paid[m] = m_int
                    principal_paid[m] = 0.0
                    balance[m] = cur_bal
                else:
                    m_int = cur_bal * r_m
                    m_pmt = min(amort_pmt, cur_bal + m_int)
                    m_prin = max(0.0, m_pmt - m_int)
                    cur_bal = max(0.0, cur_bal - m_prin)
                    monthly_pmt_vec[m] = m_pmt
                    interest_paid[m] = m_int
                    principal_paid[m] = m_prin
                    balance[m] = cur_bal
            return headline_pmt, monthly_pmt_vec, balance, interest_paid, principal_paid

        if r_m > 0:
            factor_n = (1.0 + r_m) ** contract_months
            calc_pmt = principal * (r_m * factor_n) / (factor_n - 1.0)
        else:
            calc_pmt = principal / contract_months

        if manual_pmt is not None and manual_pmt > principal * r_m:
            headline_pmt = float(manual_pmt)
            cur_bal = principal
            for m in range(active_months):
                if cur_bal <= 0:
                    break
                m_int = cur_bal * r_m
                m_pmt = min(headline_pmt, cur_bal + m_int)
                m_prin = max(0.0, m_pmt - m_int)
                cur_bal = max(0.0, cur_bal - m_prin)
                monthly_pmt_vec[m] = m_pmt
                interest_paid[m] = m_int
                principal_paid[m] = m_prin
                balance[m] = cur_bal
            return headline_pmt, monthly_pmt_vec, balance, interest_paid, principal_paid

        headline_pmt = calc_pmt
        if r_m > 0:
            t_active = np.arange(1, active_months + 1)
            factor_n = (1.0 + r_m) ** contract_months
            balance_active = principal * ((factor_n - (1.0 + r_m) ** t_active) / (factor_n - 1.0))
            balance_active = np.maximum(balance_active, 0.0)
            balance[:active_months] = balance_active

            prev_balance = np.empty(active_months)
            prev_balance[0] = principal
            if active_months > 1:
                prev_balance[1:] = balance_active[:-1]

            interest_during = prev_balance * r_m
            principal_during = headline_pmt - interest_during
            interest_paid[:active_months] = interest_during
            principal_paid[:active_months] = principal_during
            monthly_pmt_vec[:active_months] = headline_pmt
        else:
            principal_during = np.full(active_months, headline_pmt)
            principal_paid[:active_months] = principal_during
            balance[:active_months] = np.maximum(principal - np.cumsum(principal_during), 0.0)
            monthly_pmt_vec[:active_months] = headline_pmt

        return headline_pmt, monthly_pmt_vec, balance, interest_paid, principal_paid

    def execute(self) -> Dict[str, Any]:
        """
        Lefuttatja a teljes 30 éves havi szimulációt vektorizált NumPy műveletekkel.
        """
        logger.debug(f"Szimulációs motor indítása: {self.sim_years} év, {self.params.get('property_size_sqm', 0)} m2, Vételár/m2: {self.params.get('price_per_sqm', 0)}")
        # 1. Ingatlan alapadatok és kezdeti tőkeszükséglet (t = 0)
        size = max(1.0, float(self.params.get("property_size_sqm", 52.0)))
        price_sqm = max(0.0, float(self.params.get("price_per_sqm", 1_550_000.0)))
        explicit_prop_price = self.params.get("property_price_huf")
        property_val_0 = float(explicit_prop_price) if (explicit_prop_price is not None and float(explicit_prop_price) > 0) else (size * price_sqm)
        
        down_payment_ratio = max(0.0, min(1.0, float(self.params.get("down_payment_ratio", 0.25))))
        explicit_down_huf = self.params.get("down_payment_huf")
        down_payment = float(explicit_down_huf) if explicit_down_huf is not None else (property_val_0 * down_payment_ratio)
        
        tax_rate = max(0.0, float(self.params.get("transfer_tax_rate", 0.04)))
        legal_rate = max(0.0, float(self.params.get("legal_fee_rate", 0.01)))
        renovation_initial = max(0.0, float(self.params.get("renovation_cost_initial", 5_500_000.0)))
        other_fees = max(0.0, float(self.params.get("other_fees_huf", self.params.get("other_fees_initial", 120_000.0))))
        
        initial_upfront_fees = (property_val_0 * (tax_rate + legal_rate)) + renovation_initial + other_fees
        # Babaváró hitel elkülönítése: a felvett Babaváró kölcsön nem a háztartás saját készpénzvagyona,
        # ezért a bérlő t=0 kezdőportfóliójába nem adható át ingyen tőkeként!
        babavaro_principal = max(0.0, float(self.params.get("babavaro_principal_huf", 0.0)))
        own_cash_down_payment = max(0.0, down_payment - babavaro_principal)
        initial_equity_needed = own_cash_down_payment + initial_upfront_fees

        explicit_loan_huf = self.params.get("loan_principal_huf")
        if explicit_loan_huf is not None:
            loan_principal_0 = max(0.0, float(explicit_loan_huf))
        else:
            loan_principal_0 = max(0.0, property_val_0 - down_payment)

        # 2. Hitel amortizációs pálya (Francia annuitás + opcionális CSOK Plusz tranche bontás és tőkeelengedés)
        loan_annual_rate = max(0.0, min(1.0, float(self.params.get("loan_interest_rate_annual", 0.065))))
        csok_plusz_principal = max(0.0, min(loan_principal_0, float(self.params.get("csok_plusz_principal_huf", 0.0))))
        csok_moratorium_m = int(self.params.get("csok_moratorium_months", 12 if csok_plusz_principal > 0 else 0))
        csok_forgiveness_huf = max(0.0, float(self.params.get("csok_child_forgiveness_huf", 0.0)))
        csok_forgiveness_m = max(1, int(self.params.get("csok_forgiveness_month", 36)))
        manual_pmt_override = self.params.get("monthly_payment_override_huf")
        if manual_pmt_override is not None:
            manual_pmt_override = float(manual_pmt_override) if float(manual_pmt_override) > 0 else None

        if csok_plusz_principal > 0:
            csok_rate = min(0.03, loan_annual_rate) if loan_annual_rate > 0 else 0.0
            mkt_principal = max(0.0, loan_principal_0 - csok_plusz_principal)
            pmt_csok, vec_csok, bal_csok, int_csok, prin_csok = self._compute_annuity_schedule(
                csok_plusz_principal,
                csok_rate,
                self.contract_loan_months,
                self.total_months,
                moratorium_months=csok_moratorium_m,
                forgiveness_amount=csok_forgiveness_huf,
                forgiveness_month=csok_forgiveness_m,
            )
            pmt_mkt, vec_mkt, bal_mkt, int_mkt, prin_mkt = self._compute_annuity_schedule(
                mkt_principal, loan_annual_rate, self.contract_loan_months, self.total_months, moratorium_months=0
            )
            pmt_monthly = pmt_csok + pmt_mkt
            monthly_buy_pmt = vec_csok + vec_mkt
            loan_balance = bal_csok + bal_mkt
            loan_interest_paid = int_csok + int_mkt
            loan_principal_paid = prin_csok + prin_mkt
        else:
            pmt_monthly, monthly_buy_pmt, loan_balance, loan_interest_paid, loan_principal_paid = self._compute_annuity_schedule(
                loan_principal_0,
                loan_annual_rate,
                self.contract_loan_months,
                self.total_months,
                moratorium_months=0,
                manual_pmt=manual_pmt_override,
            )

        r_loan_m = loan_annual_rate / 12.0

        # 3. Ingatlan piaci értékének időbeli növekedése
        prop_growth_annual = max(-0.95, min(1.50, float(self.params.get("property_growth_rate_annual", 0.055))))
        g_prop_m = (1.0 + prop_growth_annual)**(1.0 / 12.0) - 1.0
        property_value_traj = property_val_0 * (1.0 + g_prop_m)**self.t

        # 4. Tulajdonosi fenntartási költségek és havi összkiadás
        maint_rate_annual = max(0.0, float(self.params.get("maintenance_rate_annual", 0.01)))
        common_cost_base = max(0.0, float(self.params.get("common_cost_monthly", 23_400.0)))
        # Közös költség és karbantartás inflálódása a bérleti díj növekedési ütemével arányosan (általános infláció proxy)
        rent_growth_annual = max(-0.95, min(1.50, float(self.params.get("rent_growth_rate_annual", 0.045))))
        g_rent_m = (1.0 + rent_growth_annual)**(1.0 / 12.0) - 1.0
        common_cost_traj = common_cost_base * (1.0 + g_rent_m)**self.t
        
        # Karbantartás: az induló érték 1%-a, amely az általános inflációs proxyval (g_rent_m) indexálódik
        maintenance_traj = (property_val_0 * (maint_rate_annual / 12.0)) * (1.0 + g_rent_m)**self.t

        babavaro_monthly_pmt = float(self.params.get("babavaro_monthly_pmt", 0.0))
        if babavaro_monthly_pmt > 0:
            babavaro_active_months = min(240, self.total_months)
            monthly_buy_pmt[:babavaro_active_months] += babavaro_monthly_pmt
            bv_debt_0 = max(babavaro_principal, float(self.params.get("babavaro_total_debt_huf", babavaro_principal)))
            if bv_debt_0 > 0:
                bv_balance_traj = bv_debt_0 * np.maximum(0.0, 1.0 - (self.t / 240.0))
                loan_balance = loan_balance + bv_balance_traj

        monthly_buy_outflow = monthly_buy_pmt + maintenance_traj + common_cost_traj

        # Tulajdonosi Nettó Vagyon (Net Worth) - 1.5% eladási tranzakciós költséggel diszkontálva
        sale_fee_rate = float(self.params.get("sale_transaction_fee_rate", 0.015))
        buy_net_worth = (property_value_traj * (1.0 - sale_fee_rate)) - loan_balance

        # 5. Bérlői pálya és Alternatív Tőkepiaci Portfólió (gördülő TBSZ-évjáratokkal és időzítéssel)
        if "monthly_rent" in self.params and (
            "initial_rent_monthly" not in self.params or float(self.params["initial_rent_monthly"]) == 270_000.0
        ):
            raw_rent_init = self.params["monthly_rent"]
        else:
            raw_rent_init = self.params.get("initial_rent_monthly", 270_000.0)
        rent_initial_monthly = max(0.0, float(raw_rent_init))
        security_deposit_months = max(0.0, min(24.0, float(self.params.get("security_deposit_months", 2.0))))
        security_deposit_huf = security_deposit_months * rent_initial_monthly
        rent_traj = rent_initial_monthly * (1.0 + g_rent_m)**self.t
        
        # A bérlő havi kiadása: Bérleti díj + Rezsi (ugyanaz a rezsi, mint a tulajdonosnál)
        monthly_rent_outflow = rent_traj + common_cost_traj
        
        # Szimmetrikus t=0 kezdőtőke (Common Budget): a bérlő D_kaució összeget kamatmentes óvadékként (0% nominális hozammal)
        # leköt a bérbeadónál, így kizárólag a fennmaradó (initial_budget_0 - D_kaució) összeget fekteti be a 0. TBSZ-kohorszba!
        initial_budget_0 = max(initial_equity_needed, security_deposit_huf)
        rent_init_invested = initial_budget_0 - security_deposit_huf
        buy_init_invested = initial_budget_0 - initial_equity_needed

        r_opp_annual = max(-0.95, min(1.50, float(self.params.get("opportunity_cost_rate_annual", 0.07))))
        is_gov_bond = bool(self.params.get("gov_bond_enabled", False))
        # A TBSZ és az Állampapír kölcsönösen kizáró opciók: ha Állampapír aktív, a TBSZ kikapcsolt
        is_tbsz = False if is_gov_bond else bool(self.params.get("tbsz_enabled", True))
        # Adómentesség: TBSZ (Szja tv. 67/B. §) vagy 2019.06.01. utáni magyar lakossági állampapír -> 0% adó;
        # mindkettő kikapcsolása esetén normál értékpapírszámla (Szja tv. 67/A. § ETÜ -> 15% SZJA, 0% szocho)
        is_tax_free = is_tbsz or is_gov_bond
        payment_timing = str(self.params.get("payment_timing", "end")).lower()
        is_annuity_due = payment_timing in ("begin", "due", "annuity_due", "esedekes")
        r_opp_m = (1.0 + r_opp_annual)**(1.0 / 12.0) - 1.0
        
        # Közös költségvetés: A havi maximális kiadás a kettő közül
        budget_m = np.maximum(monthly_buy_outflow, monthly_rent_outflow)
        
        # Befektetésre szánt havi összegek az alapesetekben:
        rent_investment_monthly = budget_m - monthly_rent_outflow
        buy_investment_monthly = budget_m - monthly_buy_outflow
        
        # 3. Szcenárió: Befektetési célú lakásvásárlás (Buy-to-Let / BTL)
        # Adózás a bérleti díj után: 15% SZJA a bevétel 90%-a után (10% költséghányad) -> effektív 13.5% adó
        tax_on_rent_rate = 0.135 
        btl_vacancy_rate = float(self.params.get("btl_vacancy_rate", 0.05))
        btl_management_rate = float(self.params.get("btl_management_rate", 0.05))
        collected_rent = rent_traj * (1.0 - btl_vacancy_rate)
        rent_traj_net = collected_rent * (1.0 - tax_on_rent_rate - btl_management_rate)
        
        btl_investment_monthly = (
            budget_m
            - monthly_rent_outflow
            + rent_traj_net
            - monthly_buy_pmt
            - maintenance_traj
            - (btl_vacancy_rate * common_cost_traj)
        )
        
        rent_tbsz_portfolio = np.zeros(self.total_months)
        buy_portfolio = np.zeros(self.total_months)
        btl_portfolio = np.zeros(self.total_months)
        
        # Egyszerűsített tőkepiaci adózási logika:
        # - TBSZ vagy Magyar Állampapír aktív: 0% adó (teljes adómentes kamatos kamat)
        # - Mindkettő inaktív (normál ÉP számla, Szja tv. 67/A. § ETÜ): 15% SZJA a realizált hozamra (0% szocho)
        rent_gross = rent_init_invested
        rent_inv_cum = rent_init_invested
        buy_gross = buy_init_invested
        buy_inv_cum = buy_init_invested
        btl_wealth = buy_init_invested
        btl_inv_cum = buy_init_invested

        headline_tax_rate = 0.0 if is_tax_free else 0.15

        for m in range(self.total_months):
            if is_annuity_due:
                rent_gross = (rent_gross + rent_investment_monthly[m]) * (1.0 + r_opp_m)
                buy_gross = (buy_gross + buy_investment_monthly[m]) * (1.0 + r_opp_m)
            else:
                rent_gross = rent_gross * (1.0 + r_opp_m) + rent_investment_monthly[m]
                buy_gross = buy_gross * (1.0 + r_opp_m) + buy_investment_monthly[m]

            rent_inv_cum += rent_investment_monthly[m]
            buy_inv_cum += buy_investment_monthly[m]

            if is_tax_free:
                rent_tbsz_portfolio[m] = rent_gross
                buy_portfolio[m] = buy_gross
            else:
                rent_tbsz_portfolio[m] = rent_gross - max(0.0, rent_gross - rent_inv_cum) * 0.15
                buy_portfolio[m] = buy_gross - max(0.0, buy_gross - buy_inv_cum) * 0.15

            btl_inv_cum += btl_investment_monthly[m]
            if btl_wealth >= 0:
                btl_wealth = (btl_wealth + btl_investment_monthly[m]) * (1.0 + r_opp_m) if is_annuity_due else btl_wealth * (1.0 + r_opp_m) + btl_investment_monthly[m]
            else:
                borrow_rate_m = r_loan_m if r_loan_m > 0 else 0.05 / 12.0
                btl_wealth = (btl_wealth + btl_investment_monthly[m]) * (1.0 + borrow_rate_m) if is_annuity_due else btl_wealth * (1.0 + borrow_rate_m) + btl_investment_monthly[m]
            if not is_tax_free and btl_wealth > 0:
                btl_portfolio[m] = btl_wealth - max(0.0, btl_wealth - max(0.0, btl_inv_cum)) * 0.15
            else:
                btl_portfolio[m] = btl_wealth

        # A bérlő likvidálható nettó vagyona a tőkepiaci TBSZ-portfólió és a kiköltözéskor névértéken visszajáró kaució összege
        rent_portfolio = rent_tbsz_portfolio + security_deposit_huf

        # Ingatlan tőkeértéke (eladási költséggel és hitellel csökkentve)
        property_equity = buy_net_worth
        
        # Hozzáadjuk a felhalmozott értékpapír portfóliókat a lakásvagyonhoz
        buy_net_worth = property_equity + buy_portfolio
        btl_net_worth = property_equity + btl_portfolio

        # 6. Break-Even Point (Fordulópont) keresése
        wealth_delta = buy_net_worth - rent_portfolio
        
        # Első keresztezési pont
        first_bep_indices = np.where(wealth_delta >= 0)[0]
        first_bep_month: Optional[int] = None
        first_bep_year: Optional[float] = None
        if len(first_bep_indices) > 0:
            first_bep_month = int(first_bep_indices[0]) + 1
            first_bep_year = round(first_bep_month / 12.0, 2)

        # Tartós fordulópont: ahonnan kezdve végig pozitív marad a delta
        durable_month: Optional[int] = None
        durable_year: Optional[float] = None
        for i in range(len(wealth_delta)):
            if np.all(wealth_delta[i:] >= 0):
                durable_month = i + 1
                durable_year = round(durable_month / 12.0, 2)
                break

        # A (9) egyenlet értelmében kizárólag a tartós fordulópont (durable_month) minősül megtérülésnek
        bep_month = durable_month
        bep_year = durable_year

        # 7. Diszkontált Cash-Flow (DCF), Esedékességi korrekció és Kockázattal korrigált jelenérték (APV)
        raw_disc = self.params.get("discount_rate_annual")
        eff_opp_after_tax = r_opp_annual * (1.0 - headline_tax_rate)
        discount_annual = max(-0.95, min(1.50, float(raw_disc if raw_disc is not None else eff_opp_after_tax)))
        r_disc_m = (1.0 + discount_annual)**(1.0 / 12.0) - 1.0
        t_flow = (self.t - 1) if is_annuity_due else self.t
        df_flow = 1.0 / ((1.0 + r_disc_m)**t_flow)
        df_term = 1.0 / ((1.0 + r_disc_m)**self.t)
        
        # Egységes diszkontrátájú DCF-pályák
        total_outflow_buy = monthly_buy_outflow + buy_investment_monthly
        total_outflow_rent = monthly_rent_outflow + rent_investment_monthly
        dcf_buy = np.cumsum(-total_outflow_buy * df_flow) - initial_budget_0 + (buy_net_worth * df_term)
        dcf_rent = np.cumsum(-total_outflow_rent * df_flow) - initial_budget_0 + (rent_portfolio * df_term)

        # Kockázattal korrigált jelenérték (Adjusted Present Value - APV, Myers 1974):
        # - Szerződéses hitel-adósságszolgálat diszkontálása a piaci jelzáloghitel-kamattal (r_d):
        #   piaci hitelnél a finanszírozási NPV = 0 Ft, míg a 3%-os CSOK Plusz kamatszubvenció jelenértéke egzaktul elkülönül
        # - Ingatlanüzemeltetési/lakbér-pénzáramlások, bérleti kaució és ingatlan-maradványérték diszkontálása
        #   tőkeáttétel nélküli ingatlanhozammal (r_RE = 7,0% > r_d^eff = 6,70%)
        # - Tőkepiaci részvényportfólió pénzáramlásainak diszkontálása részvénypiaci elvárt hozammal (r_eq)
        default_mkt_debt = loan_annual_rate if loan_annual_rate > 0.03 else 0.065
        mkt_debt_annual = max(0.0, min(1.50, float(self.params.get("market_debt_discount_rate_annual", default_mkt_debt))))
        re_disc_annual = max(-0.95, min(1.50, float(self.params.get("real_estate_discount_rate_annual", 0.070))))
        r_debt_m = mkt_debt_annual / 12.0
        r_re_m = (1.0 + re_disc_annual)**(1.0 / 12.0) - 1.0
        r_eq_m = (1.0 + max(-0.95, min(1.50, r_opp_annual)))**(1.0 / 12.0) - 1.0

        df_debt_flow = 1.0 / ((1.0 + r_debt_m)**t_flow)
        df_debt_term = 1.0 / ((1.0 + r_debt_m)**self.t)
        df_re_flow = 1.0 / ((1.0 + r_re_m)**t_flow)
        df_re_term = 1.0 / ((1.0 + r_re_m)**self.t)
        df_eq_flow = 1.0 / ((1.0 + r_eq_m)**t_flow)
        df_eq_term = 1.0 / ((1.0 + r_eq_m)**self.t)

        net_prop_terminal = property_value_traj * (1.0 - sale_fee_rate)
        dcf_risk_adj_buy = (
            -initial_budget_0
            + np.cumsum(-monthly_buy_pmt * df_debt_flow)
            - (loan_balance * df_debt_term)
            + np.cumsum(-(maintenance_traj + common_cost_traj) * df_re_flow)
            + (net_prop_terminal * df_re_term)
            + np.cumsum(-buy_investment_monthly * df_eq_flow)
            + (buy_portfolio * df_eq_term)
        )
        dcf_risk_adj_rent = (
            -initial_budget_0
            + np.cumsum(-monthly_rent_outflow * df_re_flow)
            + (security_deposit_huf * df_re_term)
            + np.cumsum(-rent_investment_monthly * df_eq_flow)
            + (rent_tbsz_portfolio * df_eq_term)
        )

        # Összegző metrikák
        total_interest = float(np.sum(loan_interest_paid))
        total_rent_paid = float(np.sum(rent_traj))
        total_maintenance_paid = float(np.sum(maintenance_traj + common_cost_traj))

        # 8. Kimutatások: Dead Money, LTV, Real Wealth, Vagyontöbbszöröző CAGR és valódi saját tőke IRR (ROE)
        total_buy_dead_money = float(initial_upfront_fees) + float(total_interest) + float(total_maintenance_paid)
        total_rent_dead_money = float(total_rent_paid) + float(np.sum(common_cost_traj))
        
        # Vagyontöbbszöröző ráta az induló saját tőkére vetítve ((W_T / E_0)^(1/N) - 1)
        cagr_equity = 0.0
        if initial_budget_0 > 0:
            if buy_net_worth[-1] <= 0:
                cagr_equity = -1.0
            else:
                cagr_equity = (buy_net_worth[-1] / initial_budget_0) ** (1.0 / self.sim_years) - 1.0

        # Módosított belső megtérülési ráta (zárt alakú MIRR - r_opp finanszírozási és TBSZ-újrabefektetési rátával),
        # végvagyon-alapú hibrid saját tőke IRR és tiszta ingatlan-IRR:
        mirr_equity = 0.0
        irr_equity = 0.0
        pure_re_irr = 0.0
        unlevered_re_irr = 0.0
        if initial_budget_0 > 0 and buy_net_worth[-1] > 0:
            pv_neg_equity = initial_budget_0 + float(np.sum(rent_investment_monthly * df_eq_flow))
            if pv_neg_equity > 0:
                mirr_equity = (float(buy_net_worth[-1]) / pv_neg_equity) ** (1.0 / self.sim_years) - 1.0
            exponents = self.t
            # 1) Végvagyon-alapú hibrid saját tőke IRR (ingatlan + TBSZ-újrabefektetés belső rátája):
            low_r, high_r = -0.05, 0.15
            excess_buy_cf = -rent_investment_monthly
            term_val = float(buy_net_worth[-1])
            for _ in range(60):
                mid_r = 0.5 * (low_r + high_r)
                disc_vec = (1.0 + mid_r) ** (-exponents)
                npv_val = -initial_budget_0 + float(np.sum(excess_buy_cf * disc_vec)) + term_val * float(disc_vec[-1])
                if npv_val > 0:
                    low_r = mid_r
                else:
                    high_r = mid_r
            irr_equity = (1.0 + 0.5 * (low_r + high_r)) ** 12.0 - 1.0

            # 2) Tiszta tőkeáttételes ingatlan-IRR (TBSZ-mellékportfólió nélkül, köztes pozitív lakhatási CF-ekkel):
            low_p, high_p = -0.05, 0.15
            pure_cf = monthly_rent_outflow - monthly_buy_outflow
            pure_term = float(property_equity[-1])
            if initial_equity_needed > 0 and (pure_term > 0 or np.any(pure_cf > 0)):
                for _ in range(60):
                    mid_p = 0.5 * (low_p + high_p)
                    disc_vec = (1.0 + mid_p) ** (-exponents)
                    npv_p = -initial_equity_needed + float(np.sum(pure_cf * disc_vec)) + pure_term * float(disc_vec[-1])
                    if npv_p > 0:
                        low_p = mid_p
                    else:
                        high_p = mid_p
                pure_re_irr = (1.0 + 0.5 * (low_p + high_p)) ** 12.0 - 1.0

            # 3) Tőkeáttétel nélküli (100% saját tőkés) nettó ingatlan-IRR:
            unlev_init = property_val_0 + initial_upfront_fees
            unlev_cf = rent_traj - maintenance_traj
            unlev_term = float(net_prop_terminal[-1])
            if unlev_init > 0 and unlev_term > 0:
                low_u, high_u = -0.05, 0.15
                for _ in range(60):
                    mid_u = 0.5 * (low_u + high_u)
                    disc_vec = (1.0 + mid_u) ** (-exponents)
                    npv_u = -unlev_init + float(np.sum(unlev_cf * disc_vec)) + unlev_term * float(disc_vec[-1])
                    if npv_u > 0:
                        low_u = mid_u
                    else:
                        high_u = mid_u
                unlevered_re_irr = (1.0 + 0.5 * (low_u + high_u)) ** 12.0 - 1.0
            
        # LTV (Loan-to-Value) pálya
        ltv_traj = loan_balance / property_value_traj
        
        # Infláció-korrigált reálvagyon pálya (CPI inflációt használva, alapértelmezetten 3.5% jegybanki célérték)
        cpi_annual = float(self.params.get("inflation_rate_annual", self.params.get("cpi_annual", 0.035)))
        g_cpi_m = (1.0 + cpi_annual)**(1.0 / 12.0) - 1.0
        real_buy_net_worth = buy_net_worth / ((1.0 + g_cpi_m)**self.t)
        real_rent_net_worth = rent_portfolio / ((1.0 + g_cpi_m)**self.t)
        
        # Price-to-Rent Ratio, Bruttó Hozam és 1. évi teljes vs. folyó működési ROE
        annual_rent = rent_initial_monthly * 12.0
        price_to_rent = property_val_0 / annual_rent if annual_rent > 0 else 0.0
        gross_yield = annual_rent / property_val_0 if property_val_0 > 0 else 0.0

        w0_liquidation = (property_val_0 * (1.0 - sale_fee_rate)) - loan_principal_0 + buy_init_invested
        yr1_idx = min(11, self.total_months - 1)
        yr1_excess_outflow = float(np.sum(rent_investment_monthly[:yr1_idx + 1]))
        roe_year1_total = (
            (float(buy_net_worth[yr1_idx]) - initial_budget_0 - yr1_excess_outflow) / initial_budget_0
            if initial_budget_0 > 0 else 0.0
        )
        roe_year1_operating = (
            (float(buy_net_worth[yr1_idx]) - w0_liquidation - yr1_excess_outflow) / w0_liquidation
            if w0_liquidation > 0 else 0.0
        )

        # Éves mintavételezés a grafikonokhoz (hogy a JSON válasz kompakt és gyors maradjon)
        sample_step = 1  # 360 adatpont havi felbontásban teljesen jól kezelhető a kliensen
        sampled_indices = np.arange(0, self.total_months, sample_step)
        
        logger.debug(f"Szimuláció véget ért. Break-Even év: {bep_year}, NPV(Buy): {dcf_buy[-1]:.0f}, NPV(Rent): {dcf_rent[-1]:.0f}")
        
        return {
            "summary": {
                "break_even_month": bep_month,
                "break_even_year": bep_year,
                "first_crossover_month": first_bep_month,
                "first_crossover_year": first_bep_year,
                "durable_break_even_month": durable_month,
                "durable_break_even_year": durable_year,
                "break_even_status": "Elérve" if bep_year is not None else "Nem térül meg a vizsgált időtávon",
                "initial_equity_needed": round(float(initial_equity_needed), 0),
                "security_deposit_months": round(float(security_deposit_months), 2),
                "security_deposit_huf": round(float(security_deposit_huf), 0),
                "initial_rent_invested_huf": round(float(rent_init_invested), 0),
                "property_initial_value": round(float(property_val_0), 0),
                "loan_principal_initial": round(float(loan_principal_0), 0),
                "monthly_loan_pmt": round(float(pmt_monthly), 0),
                "total_interest_paid": round(total_interest, 0),
                "total_rent_paid_30y": round(total_rent_paid, 0),
                "total_maintenance_30y": round(total_maintenance_paid, 0),
                "terminal_buy_net_worth": round(float(buy_net_worth[-1]), 0),
                "terminal_rent_net_worth": round(float(rent_portfolio[-1]), 0),
                "wealth_delta_10y": round(float(wealth_delta[min(119, self.total_months - 1)]), 0),
                "wealth_delta_20y": round(float(wealth_delta[min(239, self.total_months - 1)]), 0),
                "wealth_delta_30y": round(float(wealth_delta[-1]), 0),
                # Új metrikák:
                "total_buy_dead_money": round(total_buy_dead_money, 0),
                "total_rent_dead_money": round(total_rent_dead_money, 0),
                "cagr_equity_pct": round(cagr_equity * 100.0, 2),
                "irr_equity_pct": round(irr_equity * 100.0, 2),
                "mirr_equity_pct": round(mirr_equity * 100.0, 2),
                "pure_re_irr_pct": round(pure_re_irr * 100.0, 2),
                "unlevered_re_irr_pct": round(unlevered_re_irr * 100.0, 2),
                "roe_year1_total_pct": round(roe_year1_total * 100.0, 2),
                "roe_year1_operating_pct": round(roe_year1_operating * 100.0, 2),
                "price_to_rent_ratio": round(price_to_rent, 2),
                "gross_yield_pct": round(gross_yield * 100.0, 2),
                "terminal_real_buy_net_worth": round(float(real_buy_net_worth[-1]), 0),
                "terminal_real_rent_net_worth": round(float(real_rent_net_worth[-1]), 0),
                "npv_buy": round(float(dcf_buy[-1]), 0),
                "npv_rent": round(float(dcf_rent[-1]), 0),
                "npv_advantage_buy": round(float(dcf_buy[-1] - dcf_rent[-1]), 0),
                "npv_risk_adjusted_buy": round(float(dcf_risk_adj_buy[-1]), 0),
                "npv_risk_adjusted_rent": round(float(dcf_risk_adj_rent[-1]), 0),
                "npv_risk_adjusted_advantage_buy": round(float(dcf_risk_adj_buy[-1] - dcf_risk_adj_rent[-1]), 0),
                "payment_timing": "begin" if is_annuity_due else "end",
                "tbsz_enabled": is_tbsz,
                "gov_bond_enabled": is_gov_bond,
                "tax_free_investment": is_tax_free,
                "applied_investment_tax_rate_pct": round(headline_tax_rate * 100.0, 1),
            },
            "trajectories": {
                "month": self.t[sampled_indices].tolist(),
                "year": (self.t[sampled_indices] / 12.0).round(2).tolist(),
                "buy_net_worth": buy_net_worth[sampled_indices].round(0).tolist(),
                "rent_net_worth": rent_portfolio[sampled_indices].round(0).tolist(),
                "btl_net_worth": btl_net_worth[sampled_indices].round(0).tolist(),
                "wealth_delta": wealth_delta[sampled_indices].round(0).tolist(),
                "property_market_value": property_value_traj[sampled_indices].round(0).tolist(),
                "remaining_loan_balance": loan_balance[sampled_indices].round(0).tolist(),
                "monthly_buy_outflow": monthly_buy_outflow[sampled_indices].round(0).tolist(),
                "monthly_rent_outflow": monthly_rent_outflow[sampled_indices].round(0).tolist(),
                "dcf_buy": dcf_buy[sampled_indices].round(0).tolist(),
                "dcf_rent": dcf_rent[sampled_indices].round(0).tolist(),
                "dcf_risk_adjusted_buy": dcf_risk_adj_buy[sampled_indices].round(0).tolist(),
                "dcf_risk_adjusted_rent": dcf_risk_adj_rent[sampled_indices].round(0).tolist(),
                # Új pályák:
                "ltv": ltv_traj[sampled_indices].round(4).tolist(),
                "real_buy_net_worth": real_buy_net_worth[sampled_indices].round(0).tolist(),
                "real_rent_net_worth": real_rent_net_worth[sampled_indices].round(0).tolist(),
            }
        }

    def compute_sensitivity_matrix(
        self,
        etf_return_range: Optional[List[float]] = None,
        property_growth_range: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Kétváltozós érzékenységi mátrixot generál az ETF hozam és az ingatlanáremelkedés rácsán.
        Eredménye a 30. év végi Nettó Vagyon Különbség (Saját Lakás - Bérlés).
        Ha pozitív, a saját lakás nyert. Ha negatív, a bérlés nyert.
        """
        if etf_return_range is None:
            etf_return_range = [0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.12]
        if property_growth_range is None:
            property_growth_range = [0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09]

        matrix = []
        base_params = dict(self.params)

        for growth in property_growth_range:
            row = []
            for etf in etf_return_range:
                sim_params = dict(base_params)
                sim_params["opportunity_cost_rate_annual"] = etf
                sim_params["property_growth_rate_annual"] = growth
                
                sub_engine = QuantitativeSimulationEngine(sim_params)
                res = sub_engine.execute()
                diff = res["summary"]["terminal_buy_net_worth"] - res["summary"]["terminal_rent_net_worth"]
                row.append(diff)
            matrix.append(row)

        return {
            "etf_rates_pct": [round(e * 100.0, 2) for e in etf_return_range],
            "property_growth_rates_pct": [round(g * 100.0, 2) for g in property_growth_range],
            "wealth_difference_matrix": matrix
        }

    def compute_scenario_analysis(self) -> Dict[str, Any]:
        """
        Kiszámítja több makrogazdasági és piaci forgatókönyv kimenetét,
        bekövetkezési valószínűségeit, és az összesített valószínűségi mutatókat,
        feloldva a modell determinisztikus 'fekete doboz' jellegét.
        """
        from core.defaults import build_dynamic_scenarios
        from utils.formatters import format_huf

        scenario_defs = build_dynamic_scenarios(self.params)

        scenarios_results = []
        buy_win_prob = 0.0
        rent_win_prob = 0.0
        expected_diff_30y = 0.0
        valid_bep_weighted_sum = 0.0
        valid_bep_prob_sum = 0.0

        for s in scenario_defs:
            sub_engine = QuantitativeSimulationEngine(s["params"])
            res = sub_engine.execute()
            sum_data = res["summary"]

            bep_yr = sum_data["break_even_year"]
            diff_10y = sum_data["wealth_delta_10y"]
            diff_20y = sum_data["wealth_delta_20y"]
            diff_30y = sum_data["wealth_delta_30y"]
            prob = s["probability_pct"]

            is_buy_winner = diff_30y > 0
            if is_buy_winner:
                buy_win_prob += prob
            else:
                rent_win_prob += prob

            expected_diff_30y += (prob / 100.0) * diff_30y

            if bep_yr is not None:
                valid_bep_weighted_sum += (prob / 100.0) * bep_yr
                valid_bep_prob_sum += (prob / 100.0)

            # Éves felbontású mintavételezés a legyeződiagramhoz (Fan Chart)
            traj_data = res["trajectories"]
            w_delta_traj = traj_data.get("wealth_delta", [])
            w_buy_traj = traj_data.get("buy_net_worth", [])
            w_rent_traj = traj_data.get("rent_net_worth", [])
            n_months = len(w_delta_traj)

            annual_wealth_delta = []
            annual_buy_net_worth = []
            annual_rent_net_worth = []

            init_prop_val = sum_data["property_initial_value"]
            init_loan_val = sum_data["loan_principal_initial"]
            init_eq_val = max(sum_data["initial_equity_needed"], sum_data.get("security_deposit_huf", 0.0))
            sale_fee_s = float(s["params"].get("sale_transaction_fee_rate", 0.015))
            buy_0 = (init_prop_val * (1.0 - sale_fee_s)) - init_loan_val + max(0.0, init_eq_val - sum_data["initial_equity_needed"])
            rent_0 = init_eq_val
            delta_0 = buy_0 - rent_0

            for yr in range(self.sim_years + 1):
                if yr == 0:
                    annual_wealth_delta.append(round(float(delta_0), 0))
                    annual_buy_net_worth.append(round(float(buy_0), 0))
                    annual_rent_net_worth.append(round(float(rent_0), 0))
                else:
                    idx = min(int(yr * 12) - 1, n_months - 1) if n_months > 0 else 0
                    annual_wealth_delta.append(float(w_delta_traj[idx]) if n_months > 0 else 0.0)
                    annual_buy_net_worth.append(float(w_buy_traj[idx]) if n_months > 0 else 0.0)
                    annual_rent_net_worth.append(float(w_rent_traj[idx]) if n_months > 0 else 0.0)

            scenarios_results.append({
                "id": s["id"],
                "name": s["name"],
                "description": s["description"],
                "probability_pct": prob,
                "badge_class": s["badge_class"],
                "progress_class": s["progress_class"],
                "property_growth_pct": round(s["params"]["property_growth_rate_annual"] * 100.0, 1),
                "rent_growth_pct": round(s["params"]["rent_growth_rate_annual"] * 100.0, 1),
                "opportunity_cost_pct": round(s["params"]["opportunity_cost_rate_annual"] * 100.0, 1),
                "break_even_year": bep_yr,
                "break_even_display": f"{bep_yr} év" if bep_yr is not None else "Nem térül meg (30+ év)",
                "terminal_buy_net_worth": sum_data["terminal_buy_net_worth"],
                "terminal_rent_net_worth": sum_data["terminal_rent_net_worth"],
                "wealth_delta_10y": diff_10y,
                "wealth_delta_20y": diff_20y,
                "wealth_delta_30y": diff_30y,
                "wealth_delta_terminal": diff_30y,
                "formatted_delta_10y": format_huf(diff_10y),
                "formatted_delta_30y": format_huf(diff_30y),
                "formatted_delta_terminal": format_huf(diff_30y),
                "annual_wealth_delta": annual_wealth_delta,
                "annual_buy_net_worth": annual_buy_net_worth,
                "annual_rent_net_worth": annual_rent_net_worth,
                "winner": "Saját lakás" if is_buy_winner else "Bérlés & Befektetés",
                "winner_class": "badge bg-success" if is_buy_winner else "badge bg-danger"
            })

        if valid_bep_prob_sum > 0:
            expected_bep = round(valid_bep_weighted_sum / valid_bep_prob_sum, 1)
            if valid_bep_prob_sum >= 0.99:
                bep_display = f"{expected_bep} év"
            else:
                bep_display = f"{expected_bep} év ({round(valid_bep_prob_sum * 100)}% eséllyel)"
        else:
            expected_bep = None
            bep_display = "Nem térül meg (30+ év)"

        if buy_win_prob >= 70:
            risk_profile = "Alacsony kockázat / Magas saját lakás valószínűség"
            recommendation = "A különböző piaci szcenáriók túlnyomó többségében a saját lakás vásárlása bizonyul pénzügyileg kedvezőbbnek."
        elif buy_win_prob >= 50:
            risk_profile = "Kiegyensúlyozott / Mérsékelt piaci kockázat"
            recommendation = "A megtérülés erősen függ a jövőbeli piaci pályától; konjunktúrában a vásárlás, magas alternatív hozamok esetén a bérlés a kedvezőbb."
        else:
            risk_profile = "Magas alternatív költség kockázat"
            recommendation = "A jelenlegi piaci árazás és kamatok mellett a bérlés és a tőkepiaci befektetés kombinációja magasabb valószínűséggel vezet nagyobb vagyonhoz."

        # Várható érték éves pályája a Fan Chart EV vonalához
        expected_annual_wealth_delta = [0.0] * (self.sim_years + 1)
        for yr in range(self.sim_years + 1):
            expected_annual_wealth_delta[yr] = round(
                sum((s["probability_pct"] / 100.0) * s["annual_wealth_delta"][yr] for s in scenarios_results),
                0
            )

        return {
            "scenarios": scenarios_results,
            "metrics": {
                "simulation_years": self.sim_years,
                "timeline_years": list(range(self.sim_years + 1)),
                "buy_win_probability_pct": round(buy_win_prob, 1),
                "rent_win_probability_pct": round(rent_win_prob, 1),
                "expected_wealth_delta_30y": round(expected_diff_30y, 0),
                "formatted_expected_wealth_delta_30y": format_huf(round(expected_diff_30y, 0)),
                "expected_wealth_delta_terminal": round(expected_diff_30y, 0),
                "formatted_expected_wealth_delta_terminal": format_huf(round(expected_diff_30y, 0)),
                "expected_annual_wealth_delta": expected_annual_wealth_delta,
                "expected_break_even_year": expected_bep,
                "expected_break_even_display": bep_display,
                "risk_profile": risk_profile,
                "recommendation": recommendation
            }
        }
