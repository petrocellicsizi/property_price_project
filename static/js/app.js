/**
 * Bemeneti Dashboard Kliens (Frontend UI Vezérlő)
 * - Architektúra: A teljes pénzügyi és ingatlanpiaci üzleti logika és algoritmus
 *   a Python backendben (utils modulok és /api/calculate végpont) fut!
 * - A JavaScript réteg kizárólag a felhasználói felületért, eseménykezelésért,
 *   a beviteli pontozott számformázásért és a szerverkommunikációért felel.
 */

document.addEventListener('DOMContentLoaded', () => {
    // --- 0. Sötét / Világos Téma (Dark Theme Toggle) ---
    const btnToggleTheme = document.getElementById('btnToggleTheme');
    const iconThemeToggle = document.getElementById('iconThemeToggle');
    const lblThemeToggle = document.getElementById('lblThemeToggle');

    function syncChartsTheme(isDark) {
        if (typeof Chart === 'undefined') return;
        const textColor = isDark ? '#cbd5e1' : '#475569';
        const gridColor = isDark ? 'rgba(148, 163, 184, 0.16)' : 'rgba(0, 0, 0, 0.08)';
        Chart.defaults.color = textColor;
        Chart.defaults.borderColor = gridColor;

        const instances = Chart.instances ? Object.values(Chart.instances) : [];
        instances.forEach(chart => {
            if (!chart || !chart.options) return;
            if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
                chart.options.plugins.legend.labels.color = textColor;
            }
            if (chart.options.scales) {
                Object.values(chart.options.scales).forEach(scale => {
                    if (!scale) return;
                    if (scale.ticks) scale.ticks.color = textColor;
                    if (scale.title) scale.title.color = textColor;
                    if (scale.grid) scale.grid.color = gridColor;
                });
            }
            chart.update('none');
        });
    }

    function applyTheme(theme) {
        const isDark = theme === 'dark';
        document.documentElement.setAttribute('data-bs-theme', isDark ? 'dark' : 'light');
        try {
            localStorage.setItem('calcTheme', isDark ? 'dark' : 'light');
        } catch (e) {}

        if (btnToggleTheme) {
            btnToggleTheme.setAttribute('aria-pressed', String(isDark));
            btnToggleTheme.classList.toggle('btn-outline-warning', isDark);
            btnToggleTheme.classList.toggle('btn-outline-light', !isDark);
        }
        if (iconThemeToggle) {
            iconThemeToggle.className = isDark ? 'bi bi-sun-fill text-warning' : 'bi bi-moon-stars-fill';
        }
        if (lblThemeToggle) {
            lblThemeToggle.textContent = isDark ? 'Világos mód' : 'Sötét mód';
        }
        syncChartsTheme(isDark);
    }

    const initialTheme = document.documentElement.getAttribute('data-bs-theme') || 'light';
    applyTheme(initialTheme);

    if (btnToggleTheme) {
        btnToggleTheme.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-bs-theme') === 'dark' ? 'dark' : 'light';
            applyTheme(current === 'dark' ? 'light' : 'dark');
        });
    }

    // --- 1. DOM Elemek ---

    // Helyszín és Lakatok (begépelhető input mezők)
    const propCity = document.getElementById('prop_city');
    const propDistrict = document.getElementById('prop_district');
    const btnToggleCityLock = document.getElementById('btnToggleCityLock');
    const btnToggleDistrictLock = document.getElementById('btnToggleDistrictLock');
    const iconLockCity = document.getElementById('iconLockCity');
    const iconLockDistrict = document.getElementById('iconLockDistrict');
    const badgeCityStatus = document.getElementById('badgeCityStatus');
    const badgeDistrictStatus = document.getElementById('badgeDistrictStatus');

    // Ingatlan mezők
    const propType = document.getElementById('prop_type');
    const propCondition = document.getElementById('prop_condition');
    const propSizeSqm = document.getElementById('prop_size_sqm');
    const propRooms = document.getElementById('prop_rooms');
    const propPriceTotal = document.getElementById('prop_price_total');
    const propPriceSqm = document.getElementById('prop_price_sqm');
    const btnResetPrice = document.getElementById('btnResetPrice');
    const badgeSuggestedPriceSqm = document.getElementById('badgeSuggestedPriceSqm');
    const propLawyerPct = document.getElementById('prop_lawyer_pct');
    const propLawyerHuf = document.getElementById('prop_lawyer_huf');
    const propFurnishingHuf = document.getElementById('prop_furnishing_huf');
    const badgeSuggestedFurnishing = document.getElementById('badgeSuggestedFurnishing');
    const btnResetFurnishing = document.getElementById('btnResetFurnishing');

    // Hitel mezők
    const loanDownPaymentPct = document.getElementById('loan_down_payment_pct');
    const loanDownPaymentHuf = document.getElementById('loan_down_payment_huf');
    const rngDownPayment = document.getElementById('rngDownPayment');
    const lblDownPaymentBadge = document.getElementById('lblDownPaymentBadge');
    const loanAmountHuf = document.getElementById('loan_amount_huf');
    const loanTermYears = document.getElementById('loan_term_years');
    const btnTerms = document.querySelectorAll('.btn-term');
    const loanInterestPct = document.getElementById('loan_interest_pct');
    const loanOtherFeesHuf = document.getElementById('loan_other_fees_huf');
    const loanMonthlyPayment = document.getElementById('loan_monthly_payment');
    const lblEstimatedPmt = document.getElementById('lblEstimatedPmt');

    // Bérlés mezők
    const rentMonthlyHuf = document.getElementById('rent_monthly_huf');
    const badgeSuggestedRent = document.getElementById('badgeSuggestedRent');
    const btnResetRent = document.getElementById('btnResetRent');
    const rentUtilitiesHuf = document.getElementById('rent_utilities_huf');
    const badgeSuggestedUtilities = document.getElementById('badgeSuggestedUtilities');
    const btnResetUtilities = document.getElementById('btnResetUtilities');
    const rentDepositMonths = document.getElementById('rent_deposit_months');
    const badgeDepositHuf = document.getElementById('badgeDepositHuf');
    const lblTotalRentOutlay = document.getElementById('lblTotalRentOutlay');

    // Befektetés és Makro mezők
    const invReturnPct = document.getElementById('inv_return_pct');
    const rngInvReturn = document.getElementById('rngInvReturn');
    const lblInvReturnBadge = document.getElementById('lblInvReturnBadge');
    const rngPropGrowth = document.getElementById('rngPropGrowth');
    const lblPropGrowthBadge = document.getElementById('lblPropGrowthBadge');
    const rngRentInflation = document.getElementById('rngRentInflation');
    const lblRentInflationBadge = document.getElementById('lblRentInflationBadge');
    const lblMonthlyReturnRate = document.getElementById('lblMonthlyReturnRate');
    const badgeTotalInitialOutlay = document.getElementById('badgeTotalInitialOutlay');

    // Állami támogatások mezők
    const chkCsokPlusz = document.getElementById('chk_csok_plusz');
    const chkBabavaro = document.getElementById('chk_babavaro');
    const babavaroOptions = document.getElementById('babavaro_options');
    const radBabavaroUnder90 = document.getElementById('rad_babavaro_under_90');
    const radBabavaroOver90 = document.getElementById('rad_babavaro_over_90');

    // Egyéb releváns információk (4 kategória szövegdobozai)
    const propOtherInfo = document.getElementById('prop_other_info');
    const loanOtherInfo = document.getElementById('loan_other_info');
    const rentOtherInfo = document.getElementById('rent_other_info');
    const invOtherInfo = document.getElementById('inv_other_info');

    // Gemini AI Elemzés panel elemei
    const cardGeminiAnalysis = document.getElementById('cardGeminiAnalysis');
    const containerGeminiResults = document.getElementById('containerGeminiResults');
    const badgeGeminiModel = document.getElementById('badgeGeminiModel');

    // Gombok és visszajelzők
    const btnSaveTop = document.getElementById('btnSaveTop');
    const btnResetDefaults = document.getElementById('btnResetDefaults');
    const statusAlert = document.getElementById('statusAlert');
    const statusAlertTitle = document.getElementById('statusAlertTitle');
    const statusAlertMessage = document.getElementById('statusAlertMessage');
    const btnCloseAlert = document.getElementById('btnCloseAlert');

    // ÚJ: Mezők független szerkesztése és AI árhatás gomb / modál elemek
    const chkLockFieldCoupling = document.getElementById('chk_lock_field_coupling');
    const lblFieldCouplingStatus = document.getElementById('lblFieldCouplingStatus');
    const btnShowAiImpact = document.getElementById('btnShowAiImpact');
    const modalAiImpactEl = document.getElementById('modalAiImpact');
    const modalAiImpactBody = document.getElementById('modalAiImpactBody');
    const btnApplyAiAdjustmentsModal = document.getElementById('btnApplyAiAdjustmentsModal');

    function isFieldCouplingLocked() {
        return chkLockFieldCoupling && chkLockFieldCoupling.checked;
    }

    function updateAiImpactButtonVisibility() {
        const hasOtherInfo = (propOtherInfo && propOtherInfo.value.trim().length > 0) ||
                             (loanOtherInfo && loanOtherInfo.value.trim().length > 0) ||
                             (rentOtherInfo && rentOtherInfo.value.trim().length > 0) ||
                             (invOtherInfo && invOtherInfo.value.trim().length > 0);
        
        if (btnShowAiImpact) {
            if (hasOtherInfo) {
                btnShowAiImpact.classList.remove('d-none');
            } else {
                btnShowAiImpact.classList.add('d-none');
            }
        }
    }

    if (chkLockFieldCoupling) {
        chkLockFieldCoupling.addEventListener('change', () => {
            if (lblFieldCouplingStatus) {
                if (chkLockFieldCoupling.checked) {
                    lblFieldCouplingStatus.innerHTML = '<span class="text-primary fw-semibold"><i class="bi bi-lock-fill me-1"></i>Független szerkesztés aktív: a mezők nem írják át egymást.</span>';
                } else {
                    lblFieldCouplingStatus.innerHTML = '<span class="text-muted"><i class="bi bi-link-45deg me-1"></i>Automatikus mezőkapcsolatok aktívak (pl. m² szorozza a vételárat).</span>';
                }
            }
        });
    }

    // Felhasználói egyedi felülírás állapotjelzők
    // Alapértelmezetten true, így induláskor/betöltéskor nem írja felül a mentett értékeket az AI javaslattal.
    // Csak akkor váltanak false-ra, ha a user külön rányom a "Javaslat" gombra.
    let userCustomPrice = true;
    let userCustomFurnishing = true;
    let userCustomRent = true;
    let userCustomUtilities = true;

    // --- 2. Pontozott Formázó Segédfüggvények (UI Gépelési Élményhez) ---

    function formatWithDots(val) {
        if (val === null || val === undefined || val === '') return '';
        if (typeof val === 'number') {
            if (!isFinite(val)) return '';
            const sign = val < 0 ? '-' : '';
            return sign + Math.round(Math.abs(val)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
        }
        const raw = String(val).trim();
        const sign = raw.startsWith('-') ? '-' : '';
        const cleanStr = raw.replace(/\D/g, '');
        if (!cleanStr) return '';
        return sign + cleanStr.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    }

    function parseCleanNumber(val) {
        if (val === null || val === undefined || val === '') return 0;
        if (typeof val === 'number') return isFinite(val) ? val : 0;
        const raw = String(val).trim();
        const sign = raw.startsWith('-') ? -1 : 1;
        const cleanStr = raw.replace(/\D/g, '');
        return cleanStr ? sign * parseFloat(cleanStr) : 0;
    }

    function formatHUF(val) {
        if (val === null || val === undefined || isNaN(val) || val === '') return '0 Ft';
        const num = Math.round(Number(val));
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' Ft';
    }

    function formatSignedHuf(val) {
        if (val === null || val === undefined || isNaN(val) || val === '') return '0 Ft';
        const num = Math.round(Number(val));
        const sign = num > 0 ? '+' : (num < 0 ? '-' : '');
        const absStr = Math.abs(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
        return `${sign}${absStr} Ft`;
    }

    // Pontozott formázás minden .format-huf mezőre gépeléskor
    const moneyInputs = document.querySelectorAll('.format-huf');
    moneyInputs.forEach(input => {
        input.addEventListener('input', (e) => {
            const rawVal = e.target.value;
            const cursorPos = e.target.selectionStart;
            const prevLen = rawVal.length;

            const formatted = formatWithDots(rawVal);
            e.target.value = formatted;

            const newLen = formatted.length;
            const newCursor = cursorPos + (newLen - prevLen);
            e.target.setSelectionRange(newCursor, newCursor);
        });
    });

    // --- 3. Python Backend Számítási Motor Hívása (/api/calculate) ---

    let calcDebounceTimer = null;
    let currentAiEvaluations = null;
    let lastEvaluatedNotesSignature = null;

    function getOtherInfoSignature() {
        return [
            propOtherInfo ? propOtherInfo.value.trim() : "",
            loanOtherInfo ? loanOtherInfo.value.trim() : "",
            rentOtherInfo ? rentOtherInfo.value.trim() : "",
            invOtherInfo ? invOtherInfo.value.trim() : ""
        ].join("|||");
    }

    function triggerPythonCalculations() {
        if (calcDebounceTimer) clearTimeout(calcDebounceTimer);
        calcDebounceTimer = setTimeout(runPythonCalculations, 120);
    }

    async function runPythonCalculations() {
        const payload = collectFormData();
        if (currentAiEvaluations) {
            payload.ai_evaluations = currentAiEvaluations;
        }

        try {
            const response = await fetch('/api/calculate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) return;
            const res = await response.json();
            const raw = res.raw;
            const fmt = res.formatted;
            const adjInfo = raw.adjustments_info || {};

            // Python által számított ajánlások frissítése AI jelvénnyel (ha van AI korrekció)
            if (badgeSuggestedPriceSqm) {
                badgeSuggestedPriceSqm.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_price_per_sqm}`;
            }
            if (!userCustomPrice && !isFieldCouplingLocked() && propPriceSqm && propPriceTotal) {
                propPriceSqm.value = formatWithDots(raw.suggested_price_per_sqm_huf);
                propPriceTotal.value = formatWithDots(raw.suggested_price_total_huf);
                updateLoanFromDownPaymentPct();
            }
            if (badgeSuggestedFurnishing) {
                const furnishAdj = adjInfo.furnishing_adjustment_huf || 0;
                const extraBadge = furnishAdj !== 0 
                    ? ` <span class="badge bg-primary text-white ms-1" style="font-size: 0.7rem;">AI: ${furnishAdj > 0 ? '+' : ''}${formatHUF(furnishAdj)}</span>` 
                    : '';
                badgeSuggestedFurnishing.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_furnishing}${extraBadge}`;
            }
            if (!userCustomFurnishing && !isFieldCouplingLocked() && propFurnishingHuf) {
                propFurnishingHuf.value = formatWithDots(raw.suggested_furnishing_huf);
            }

            if (badgeSuggestedRent) {
                const rentAdjPct = adjInfo.rent_adjustment_pct || 0;
                const extraBadge = rentAdjPct !== 0 
                    ? ` <span class="badge ${rentAdjPct > 0 ? 'bg-danger' : 'bg-success'} text-white ms-1" style="font-size: 0.7rem;">AI: ${rentAdjPct > 0 ? '+' : ''}${rentAdjPct}%</span>` 
                    : '';
                badgeSuggestedRent.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_rent}${extraBadge}`;
            }
            if (!userCustomRent && !isFieldCouplingLocked() && rentMonthlyHuf) {
                rentMonthlyHuf.value = formatWithDots(raw.suggested_rent_huf);
            }

            if (badgeSuggestedUtilities) {
                const utilsAdjPct = adjInfo.utilities_adjustment_pct || 0;
                const extraBadge = utilsAdjPct !== 0 
                    ? ` <span class="badge ${utilsAdjPct > 0 ? 'bg-warning text-dark' : 'bg-success text-white'} ms-1" style="font-size: 0.7rem;">AI: ${utilsAdjPct > 0 ? '+' : ''}${utilsAdjPct}%</span>` 
                    : '';
                badgeSuggestedUtilities.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_utilities}${extraBadge}`;
            }
            if (!userCustomUtilities && !isFieldCouplingLocked() && rentUtilitiesHuf) {
                rentUtilitiesHuf.value = formatWithDots(raw.suggested_utilities_huf);
            }

            // Pénzügyi mutatók frissítése a Python backend válasza alapján
            if (lblEstimatedPmt) {
                lblEstimatedPmt.textContent = fmt.estimated_monthly_payment;
            }
            if (lblTotalRentOutlay) {
                lblTotalRentOutlay.textContent = fmt.total_rent_outlay;
            }
            if (badgeDepositHuf && fmt.security_deposit) {
                badgeDepositHuf.textContent = `Kaució (t=0): ${fmt.security_deposit}`;
            }
            if (lblMonthlyReturnRate) {
                lblMonthlyReturnRate.textContent = fmt.monthly_return_rate;
            }
            if (badgeTotalInitialOutlay) {
                badgeTotalInitialOutlay.textContent = fmt.total_initial_outlay;
            }

            // --- Új: Kvantitatív Megtérülési Szimuláció (Chart.js) Renderelése ---
            lastCalculationRaw = raw;
            lastCalculationFmt = fmt;
            if (raw.simulation) {
                lastSimulationData = raw.simulation;
                renderWealthChart(raw.simulation);
            }
            if (raw.sensitivity) {
                lastSensitivityData = raw.sensitivity;
                renderHeatmap(raw.sensitivity);
            }
            // --- ÚJ: Szcenárióelemzés & Valószínűségi Modell Táblázat Renderelése ---
            if (raw.scenarios) {
                lastScenariosData = raw.scenarios;
                renderScenarioAnalysis(raw.scenarios);
            }
        } catch (err) {
            console.error("Hiba a Python kvantitatív kalkuláció hívásakor:", err);
        }
    }

    function applyAiAdjustedSuggestionsToUI(adjData) {
        if (!adjData) return;
        const raw = adjData;
        const fmt = adjData.formatted || {};
        const applied = adjData.adjustments_applied || {};

        // 1. Albérlet javaslat AI felülbírálata
        if (badgeSuggestedRent && fmt.suggested_rent) {
            const rentPct = applied.rent_adjustment_pct || 0;
            const badgeExtra = rentPct !== 0 
                ? ` <span class="badge ${rentPct > 0 ? 'bg-danger' : 'bg-success'} text-white ms-1" style="font-size: 0.7rem;">AI: ${rentPct > 0 ? '+' : ''}${rentPct}%</span>` 
                : '';
            badgeSuggestedRent.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_rent}${badgeExtra}`;
        }
        if (!isFieldCouplingLocked() && (!userCustomRent || (applied.rent_adjustment_pct && applied.rent_adjustment_pct !== 0)) && raw.suggested_rent_huf) {
            rentMonthlyHuf.value = formatWithDots(raw.suggested_rent_huf);
            userCustomRent = false;
        }

        // 2. Rezsi javaslat AI felülbírálata
        if (badgeSuggestedUtilities && fmt.suggested_utilities) {
            const utilsPct = applied.utilities_adjustment_pct || 0;
            const badgeExtra = utilsPct !== 0 
                ? ` <span class="badge ${utilsPct > 0 ? 'bg-warning text-dark' : 'bg-success text-white'} ms-1" style="font-size: 0.7rem;">AI: ${utilsPct > 0 ? '+' : ''}${utilsPct}%</span>` 
                : '';
            badgeSuggestedUtilities.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_utilities}${badgeExtra}`;
        }
        if (!isFieldCouplingLocked() && (!userCustomUtilities || (applied.utilities_adjustment_pct && applied.utilities_adjustment_pct !== 0)) && raw.suggested_utilities_huf) {
            rentUtilitiesHuf.value = formatWithDots(raw.suggested_utilities_huf);
            userCustomUtilities = false;
        }

        // 3. Bútorozási javaslat AI felülbírálata
        if (badgeSuggestedFurnishing && fmt.suggested_furnishing) {
            const furnishHuf = applied.furnishing_adjustment_huf || 0;
            const badgeExtra = furnishHuf !== 0 
                ? ` <span class="badge ${furnishHuf > 0 ? 'bg-primary' : 'bg-success'} text-white ms-1" style="font-size: 0.7rem;">AI: ${furnishHuf > 0 ? '+' : ''}${formatHUF(furnishHuf)}</span>` 
                : '';
            badgeSuggestedFurnishing.innerHTML = `<i class="bi bi-magic me-1"></i>Javaslat: ${fmt.suggested_furnishing}${badgeExtra}`;
        }
        if (!isFieldCouplingLocked() && (!userCustomFurnishing || (applied.furnishing_adjustment_huf && applied.furnishing_adjustment_huf !== 0)) && raw.suggested_furnishing_huf) {
            propFurnishingHuf.value = formatWithDots(raw.suggested_furnishing_huf);
            userCustomFurnishing = false;
        }

        updateAiImpactButtonVisibility();
        runPythonCalculations();
    }

    // Felhasználói egyedi átírás figyelése
    propFurnishingHuf.addEventListener('input', () => {
        userCustomFurnishing = true;
        triggerPythonCalculations();
    });
    rentMonthlyHuf.addEventListener('input', () => {
        userCustomRent = true;
        triggerPythonCalculations();
    });
    rentUtilitiesHuf.addEventListener('input', () => {
        userCustomUtilities = true;
        triggerPythonCalculations();
    });
    if (rentDepositMonths) {
        rentDepositMonths.addEventListener('input', () => {
            triggerPythonCalculations();
        });
    }

    // Reset javaslat gombok (visszaállítja a Python algoritmus ajánlását)
    if (btnResetPrice) {
        btnResetPrice.addEventListener('click', (e) => {
            e.preventDefault();
            userCustomPrice = false;
            runPythonCalculations();
        });
    }
    if (btnResetFurnishing) {
        btnResetFurnishing.addEventListener('click', (e) => {
            e.preventDefault();
            userCustomFurnishing = false;
            runPythonCalculations();
        });
    }
    if (btnResetRent) {
        btnResetRent.addEventListener('click', (e) => {
            e.preventDefault();
            userCustomRent = false;
            runPythonCalculations();
        });
    }
    if (btnResetUtilities) {
        btnResetUtilities.addEventListener('click', (e) => {
            e.preventDefault();
            userCustomUtilities = false;
            runPythonCalculations();
        });
    }

    // --- 4. Lakat Kapcsolók (City & District) ---

    let cityLocked = true;
    let districtLocked = true;

    btnToggleCityLock.addEventListener('click', () => {
        cityLocked = !cityLocked;
        propCity.disabled = cityLocked;
        if (cityLocked) {
            iconLockCity.className = 'bi bi-lock-fill text-danger';
            badgeCityStatus.innerHTML = '<i class="bi bi-lock-fill"></i> Zárolva';
            badgeCityStatus.className = 'badge bg-danger-subtle text-danger p-1';
        } else {
            iconLockCity.className = 'bi bi-unlock-fill text-success';
            badgeCityStatus.innerHTML = '<i class="bi bi-unlock-fill"></i> Feloldva';
            badgeCityStatus.className = 'badge bg-success-subtle text-success p-1';
            propCity.focus();
        }
    });

    btnToggleDistrictLock.addEventListener('click', () => {
        districtLocked = !districtLocked;
        propDistrict.disabled = districtLocked;
        if (districtLocked) {
            iconLockDistrict.className = 'bi bi-lock-fill text-danger';
            badgeDistrictStatus.innerHTML = '<i class="bi bi-lock-fill"></i> Zárolva';
            badgeDistrictStatus.className = 'badge bg-danger-subtle text-danger p-1';
        } else {
            iconLockDistrict.className = 'bi bi-unlock-fill text-success';
            badgeDistrictStatus.innerHTML = '<i class="bi bi-unlock-fill"></i> Feloldva';
            badgeDistrictStatus.className = 'badge bg-success-subtle text-success p-1';
            propDistrict.focus();
        }
    });

    // --- 5. Kétirányú Szinkronizációk és Python hívások ---

    // A) Méret & m² ár -> Vételár
    function updatePriceFromSqm() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const size = parseFloat(propSizeSqm.value) || 0;
        const priceSqm = parseCleanNumber(propPriceSqm.value);
        const total = Math.round(size * priceSqm);
        propPriceTotal.value = formatWithDots(total);

        updateLawyerFeeFromPct();
        updateLoanFromDownPaymentPct();
        triggerPythonCalculations();
    }

    // Vételár -> m² ár
    function updateSqmFromTotalPrice() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const size = parseFloat(propSizeSqm.value) || 1;
        const total = parseCleanNumber(propPriceTotal.value);
        propPriceSqm.value = formatWithDots(Math.round(total / size));

        updateLawyerFeeFromPct();
        updateLoanFromDownPaymentPct();
        triggerPythonCalculations();
    }

    // B) Ügyvédi díj: Százalék -> Forint
    function updateLawyerFeeFromPct() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const total = parseCleanNumber(propPriceTotal.value);
        const pct = parseFloat(propLawyerPct.value) || 0;
        propLawyerHuf.value = formatWithDots(Math.round(total * (pct / 100.0)));
        triggerPythonCalculations();
    }

    // Ügyvédi díj: Forint -> Százalék
    function updateLawyerFeeFromHuf() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const total = parseCleanNumber(propPriceTotal.value) || 1;
        const huf = parseCleanNumber(propLawyerHuf.value);
        const pct = (huf / total) * 100.0;
        propLawyerPct.value = pct.toFixed(2);
        triggerPythonCalculations();
    }

    // C) Önerő: Százalék -> Forint és Hitelösszeg
    function updateLoanFromDownPaymentPct() {
        const pct = parseFloat(loanDownPaymentPct.value) || 0;
        rngDownPayment.value = Math.round(pct);
        lblDownPaymentBadge.textContent = `${pct}% önerő`;

        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }

        const total = parseCleanNumber(propPriceTotal.value);
        const downHuf = Math.round(total * (pct / 100.0));
        loanDownPaymentHuf.value = formatWithDots(downHuf);

        const loanAmount = Math.max(0, total - downHuf);
        loanAmountHuf.value = formatWithDots(loanAmount);
        triggerPythonCalculations();
    }

    // Önerő: Forint -> Százalék és Hitelösszeg
    function updateLoanFromDownPaymentHuf() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const total = parseCleanNumber(propPriceTotal.value) || 1;
        const downHuf = parseCleanNumber(loanDownPaymentHuf.value);
        const pct = Math.min(100, Math.max(0, (downHuf / total) * 100.0));
        loanDownPaymentPct.value = pct.toFixed(1);
        rngDownPayment.value = Math.round(pct);
        lblDownPaymentBadge.textContent = `${pct.toFixed(1)}% önerő`;

        const loanAmount = Math.max(0, total - downHuf);
        loanAmountHuf.value = formatWithDots(loanAmount);
        triggerPythonCalculations();
    }

    // Hitelösszeg közvetlen átírása
    function updateDownPaymentFromLoanAmount() {
        if (isFieldCouplingLocked()) {
            triggerPythonCalculations();
            return;
        }
        const total = parseCleanNumber(propPriceTotal.value);
        const loan = parseCleanNumber(loanAmountHuf.value);
        const downHuf = Math.max(0, total - loan);
        loanDownPaymentHuf.value = formatWithDots(downHuf);
        const pct = total > 0 ? (downHuf / total) * 100.0 : 0;
        loanDownPaymentPct.value = pct.toFixed(1);
        rngDownPayment.value = Math.round(pct);
        lblDownPaymentBadge.textContent = `${pct.toFixed(1)}% önerő`;
        triggerPythonCalculations();
    }

    // Futamidő gyorsgombok
    btnTerms.forEach(btn => {
        btn.addEventListener('click', () => {
            btnTerms.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            loanTermYears.value = btn.dataset.term;
            triggerPythonCalculations();
        });
    });

    loanTermYears.addEventListener('input', () => {
        const term = loanTermYears.value;
        btnTerms.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.term === term);
        });
        triggerPythonCalculations();
    });

    // Befektetési hozam csúszka szinkron + TBSZ / Állampapír kölcsönösen kizáró logika
    const DEFAULT_BASE_RETURN_PCT = 10.0;
    const GOV_BOND_DEFAULT_RETURN_PCT = 5.5;
    let savedReturnBeforeGovBond = DEFAULT_BASE_RETURN_PCT;

    const chkTbsz = document.getElementById('chk_tbsz_enabled');
    const chkGovBond = document.getElementById('chk_gov_bond_enabled');
    const lblInvTaxStatus = document.getElementById('lblInvTaxStatus');

    function setInvestmentReturnUI(ratePct) {
        const parsed = parseFloat(ratePct);
        const safeVal = Number.isFinite(parsed) ? parsed : DEFAULT_BASE_RETURN_PCT;
        invReturnPct.value = safeVal.toFixed(2);
        const minR = parseFloat(rngInvReturn.min) || 1.0;
        const maxR = parseFloat(rngInvReturn.max) || 15.0;
        rngInvReturn.value = Math.min(maxR, Math.max(minR, safeVal));
        lblInvReturnBadge.textContent = `${safeVal.toFixed(2)}%`;
    }

    function updateInvestmentTaxHelperText() {
        if (!lblInvTaxStatus) return;
        if (chkGovBond && chkGovBond.checked) {
            lblInvTaxStatus.textContent = 'Adómentes (0% SZJA és 0% szocho – magyar lakossági állampapír). A 5,5%-os hozam szabadon módosítható.';
        } else if (chkTbsz && chkTbsz.checked) {
            lblInvTaxStatus.textContent = 'Adómentes (0% SZJA és 0% szocho – egyszerűsített TBSZ modell).';
        } else {
            lblInvTaxStatus.textContent = 'Mindkettő kikapcsolva: 15% SZJA (Szja tv. 67/A. § ETÜ, 0% szocho) terheli a realizált hozamot.';
        }
    }

    rngInvReturn.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value);
        invReturnPct.value = val.toFixed(2);
        lblInvReturnBadge.textContent = `${invReturnPct.value}%`;
        if (!(chkGovBond && chkGovBond.checked) && Number.isFinite(val)) {
            savedReturnBeforeGovBond = val;
        }
        triggerPythonCalculations();
    });

    invReturnPct.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value || 0);
        rngInvReturn.value = e.target.value;
        lblInvReturnBadge.textContent = `${val.toFixed(2)}%`;
        if (!(chkGovBond && chkGovBond.checked) && Number.isFinite(val) && e.target.value !== '') {
            savedReturnBeforeGovBond = val;
        }
        triggerPythonCalculations();
    });

    rngPropGrowth.addEventListener('input', (e) => {
        lblPropGrowthBadge.textContent = `${parseFloat(e.target.value || 0).toFixed(1)}%`;
        triggerPythonCalculations();
    });

    rngRentInflation.addEventListener('input', (e) => {
        lblRentInflationBadge.textContent = `${parseFloat(e.target.value || 0).toFixed(1)}%`;
        triggerPythonCalculations();
    });

    const rngSimYears = document.getElementById('rngSimYears');
    const badgeSimYears = document.getElementById('badgeSimYears');
    if (rngSimYears && badgeSimYears) {
        rngSimYears.addEventListener('input', (e) => {
            const newVal = e.target.value;
            badgeSimYears.textContent = `${newVal} év`;
            
            // Update all dynamic-year elements in the UI
            const dynamicYears = document.querySelectorAll('.dynamic-year');
            dynamicYears.forEach(el => el.textContent = newVal);

            // Ha van már betöltött szcenárió adat, szinkronizáljuk a szcenárióelemzést és a legyeződiagramot
            if (lastScenariosData) {
                renderScenarioAnalysis(lastScenariosData, true);
            }
            
            triggerPythonCalculations();
        });
    }

    if (chkTbsz) {
        chkTbsz.addEventListener('change', () => {
            if (chkTbsz.checked && chkGovBond && chkGovBond.checked) {
                chkGovBond.checked = false;
                setInvestmentReturnUI(savedReturnBeforeGovBond);
            }
            updateInvestmentTaxHelperText();
            triggerPythonCalculations();
        });
    }

    if (chkGovBond) {
        chkGovBond.addEventListener('change', () => {
            if (chkGovBond.checked) {
                const cur = parseFloat(invReturnPct.value);
                savedReturnBeforeGovBond = (Number.isFinite(cur) && cur > 0) ? cur : DEFAULT_BASE_RETURN_PCT;
                if (chkTbsz) chkTbsz.checked = false;
                setInvestmentReturnUI(GOV_BOND_DEFAULT_RETURN_PCT);
            } else {
                setInvestmentReturnUI(savedReturnBeforeGovBond);
            }
            updateInvestmentTaxHelperText();
            triggerPythonCalculations();
        });
    }

    updateInvestmentTaxHelperText();

    // Eseményfigyelők mezőváltozásokra
    propType.addEventListener('change', triggerPythonCalculations);
    if (propCondition) {
        propCondition.addEventListener('change', triggerPythonCalculations);
    }
    propRooms.addEventListener('change', triggerPythonCalculations);
    propSizeSqm.addEventListener('input', updatePriceFromSqm);
    propPriceSqm.addEventListener('input', () => {
        userCustomPrice = true;
        updatePriceFromSqm();
    });
    propPriceTotal.addEventListener('input', () => {
        userCustomPrice = true;
        updateSqmFromTotalPrice();
    });
    propCity.addEventListener('input', triggerPythonCalculations);
    propDistrict.addEventListener('input', triggerPythonCalculations);

    propLawyerPct.addEventListener('input', updateLawyerFeeFromPct);
    propLawyerHuf.addEventListener('input', updateLawyerFeeFromHuf);

    loanDownPaymentPct.addEventListener('input', updateLoanFromDownPaymentPct);
    rngDownPayment.addEventListener('input', (e) => {
        loanDownPaymentPct.value = e.target.value;
        updateLoanFromDownPaymentPct();
    });
    loanDownPaymentHuf.addEventListener('input', updateLoanFromDownPaymentHuf);
    loanAmountHuf.addEventListener('input', updateDownPaymentFromLoanAmount);

    [loanInterestPct, loanOtherFeesHuf, loanMonthlyPayment].forEach(el => {
        el.addEventListener('input', triggerPythonCalculations);
    });

    // Állami támogatások események
    if (chkCsokPlusz) {
        chkCsokPlusz.addEventListener('change', triggerPythonCalculations);
    }

    let previousBabavaroValue = 0;
    function applyBabavaroDownPayment() {
        if (!chkBabavaro) return;
        
        let currentHuf = parseCleanNumber(loanDownPaymentHuf.value);
        // Előző hozzáadott érték levonása
        currentHuf = Math.max(0, currentHuf - previousBabavaroValue);
        
        let newBabavaroValue = 0;
        if (chkBabavaro.checked) {
            babavaroOptions.classList.remove('d-none');
            newBabavaroValue = radBabavaroUnder90.checked ? 8250000 : 11000000;
        } else {
            babavaroOptions.classList.add('d-none');
        }
        
        currentHuf += newBabavaroValue;
        previousBabavaroValue = newBabavaroValue;
        
        loanDownPaymentHuf.value = formatWithDots(currentHuf);
        updateLoanFromDownPaymentHuf(); // Ez frissíti az arányt és hitelt, és hívja a Pythont
    }

    if (chkBabavaro) chkBabavaro.addEventListener('change', applyBabavaroDownPayment);
    if (radBabavaroUnder90) radBabavaroUnder90.addEventListener('change', applyBabavaroDownPayment);
    if (radBabavaroOver90) radBabavaroOver90.addEventListener('change', applyBabavaroDownPayment);

    // Egyéb AI mezők figyelése (gomb dinamikus megjelenítése és állapotkezelés)
    function onOtherInfoChanged() {
        updateAiImpactButtonVisibility();
    }

    [propOtherInfo, loanOtherInfo, rentOtherInfo, invOtherInfo].forEach(el => {
        if (el) {
            el.addEventListener('input', onOtherInfoChanged);
        }
    });

    async function handleShowAiImpact(forceRefresh = false) {
        if (!modalAiImpactEl) return;
        const modal = bootstrap.Modal.getInstance(modalAiImpactEl) || new bootstrap.Modal(modalAiImpactEl);
        modal.show();

        const currentSig = getOtherInfoSignature();
        const hasText = currentSig.replace(/\|/g, "").trim().length > 0;
        const isDirty = !lastEvaluatedNotesSignature || currentSig !== lastEvaluatedNotesSignature;

        if ((forceRefresh || isDirty || !currentAiEvaluations) && hasText) {
            modalAiImpactBody.innerHTML = `
                <div class="text-center py-5">
                    <div class="spinner-border text-warning me-2" role="status" style="width: 2.8rem; height: 2.8rem;"></div>
                    <h5 class="fw-bold text-dark mt-3">Gemini AI szakértői elemzés folyamatban...</h5>
                    <p class="text-muted small mb-0">A beírt kiegészítő információk DCF modellre gyakorolt hatásának és piaci relevanciájának számítása...</p>
                </div>
            `;
            try {
                await saveInputsToServer('AI Árhatás Lekérés', false);
                lastEvaluatedNotesSignature = currentSig;
                if (currentAiEvaluations) {
                    renderAiImpactModalContent(currentAiEvaluations);
                } else {
                    modalAiImpactBody.innerHTML = `
                        <div class="alert alert-warning text-center my-3">
                            <i class="bi bi-exclamation-triangle me-2"></i>Az AI elemzés válasza nem volt elérhető. Kérjük próbáld újra!
                        </div>
                    `;
                }
            } catch (err) {
                console.error("AI elemzési hiba:", err);
                modalAiImpactBody.innerHTML = `
                    <div class="alert alert-danger text-center my-3">
                        <i class="bi bi-exclamation-circle me-2"></i>Hiba történt a szerverrel való kommunikáció során.
                    </div>
                `;
            }
        } else if (currentAiEvaluations) {
            renderAiImpactModalContent(currentAiEvaluations);
        } else {
            modalAiImpactBody.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <i class="bi bi-info-circle fs-3 text-secondary d-block mb-2"></i>
                    <p class="mb-0">Nem található egyedi kiegészítő információ az egyéb mezőkben.</p>
                </div>
            `;
        }
    }

    if (btnShowAiImpact) {
        btnShowAiImpact.addEventListener('click', () => handleShowAiImpact(false));
    }

    if (btnApplyAiAdjustmentsModal) {
        btnApplyAiAdjustmentsModal.addEventListener('click', () => {
            const modalInstance = bootstrap.Modal.getInstance(modalAiImpactEl);
            if (modalInstance) modalInstance.hide();
            if (btnRunSimulation) btnRunSimulation.click();
        });
    }

    // --- 6. Form Adatok Összegyűjtése ---
    function collectFormData() {
        const manualPmtStr = loanMonthlyPayment.value.trim();
        const manualPmt = manualPmtStr !== "" ? parseCleanNumber(manualPmtStr) : null;

        return {
            property: {
                city: propCity.value.trim(),
                district: propDistrict.value.trim(),
                location: `${propCity.value.trim()}, ${propDistrict.value.trim()}`,
                property_type: propType.value,
                condition: propCondition ? propCondition.value : "Jó állapotú",
                size_sqm: parseFloat(propSizeSqm.value) || 0,
                room_count: parseFloat(propRooms.value) || 1,
                price_total_huf: parseCleanNumber(propPriceTotal.value),
                price_per_sqm_huf: parseCleanNumber(propPriceSqm.value),
                lawyer_fee_pct: parseFloat(propLawyerPct.value) || 0,
                lawyer_fee_huf: parseCleanNumber(propLawyerHuf.value),
                furnishing_cost_huf: parseCleanNumber(propFurnishingHuf.value),
                other_info: propOtherInfo ? propOtherInfo.value.trim() : ""
            },
            loan: {
                down_payment_pct: parseFloat(loanDownPaymentPct.value) || 0,
                down_payment_huf: parseCleanNumber(loanDownPaymentHuf.value),
                loan_amount_huf: parseCleanNumber(loanAmountHuf.value),
                loan_term_years: parseInt(loanTermYears.value) || 20,
                interest_rate_annual_pct: parseFloat(loanInterestPct.value) || 0,
                other_fees_huf: parseCleanNumber(loanOtherFeesHuf.value),
                monthly_payment_huf: manualPmt,
                other_info: loanOtherInfo ? loanOtherInfo.value.trim() : "",
                csok_plusz: chkCsokPlusz ? chkCsokPlusz.checked : false,
                babavaro: chkBabavaro ? chkBabavaro.checked : false,
                babavaro_under_90: radBabavaroUnder90 ? radBabavaroUnder90.checked : true
            },
            rent: {
                monthly_rent_huf: parseCleanNumber(rentMonthlyHuf.value),
                monthly_utilities_huf: parseCleanNumber(rentUtilitiesHuf.value),
                security_deposit_months: rentDepositMonths ? parseFloat(rentDepositMonths.value || 0) : 2.0,
                other_info: rentOtherInfo ? rentOtherInfo.value.trim() : ""
            },
            investment: {
                expected_return_annual_pct: parseFloat(invReturnPct.value) || 0,
                gov_bond_enabled: chkGovBond ? chkGovBond.checked : false,
                tbsz_enabled: (chkGovBond && chkGovBond.checked) ? false : (chkTbsz ? chkTbsz.checked : true),
                property_growth_pct: parseFloat(rngPropGrowth ? rngPropGrowth.value : 5.0),
                rent_inflation_pct: parseFloat(rngRentInflation ? rngRentInflation.value : 4.0),
                other_info: invOtherInfo ? invOtherInfo.value.trim() : "",
                simulation_years: parseInt(document.getElementById('rngSimYears') ? document.getElementById('rngSimYears').value : 30)
            }
        };
    }

    // --- 7. Gemini AI Elemzés Renderelése ---
    function renderGeminiAnalysis(analysis) {
        if (!analysis || !cardGeminiAnalysis || !containerGeminiResults) return;

        if (badgeGeminiModel) {
            badgeGeminiModel.textContent = analysis.model_used || 'Gemini AI';
        }

        const overall = analysis.overall_summary || 'A megadott egyedi információk sikeresen rögzítésre kerültek.';
        const ev = analysis.evaluations || {};

        const sections = [
            {
                key: 'property',
                title: '1. Lakás & Ingatlan',
                icon: 'bi-house-door-fill',
                color: 'primary',
                data: ev.property || {}
            },
            {
                key: 'loan',
                title: '2. Hitel & Finanszírozás',
                icon: 'bi-bank2',
                color: 'success',
                data: ev.loan || {}
            },
            {
                key: 'rent',
                title: '3. Albérlet & Rezsi',
                icon: 'bi-key-fill',
                color: 'warning',
                data: ev.rent || {}
            },
            {
                key: 'investment',
                title: '4. Befektetés & TBSZ',
                icon: 'bi-piggy-bank-fill',
                color: 'info',
                data: ev.investment || {}
            }
        ];

        function getRelevanceBadge(score) {
            if (!score || score <= 0) {
                return `<span class="badge bg-secondary p-1 px-2" style="font-size:0.75rem;">0/10 (Nincs adat)</span>`;
            }
            if (score >= 8) {
                return `<span class="badge bg-danger p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-exclamation-triangle-fill me-1"></i>${score}/10 - Kiemelt hatás</span>`;
            }
            if (score >= 5) {
                return `<span class="badge bg-warning text-dark p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-info-circle-fill me-1"></i>${score}/10 - Közepes hatás</span>`;
            }
            return `<span class="badge bg-info text-dark p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-info-circle me-1"></i>${score}/10 - Csekély hatás</span>`;
        }

        let cardsHtml = '';
        let hasAnyData = false;

        sections.forEach(s => {
            const item = s.data;
            const score = item.relevance_score || 0;
            const isProvided = item.provided !== false && score > 0;
            
            // Ha nincs adat az adott szekcióhoz, akkor azt nem jelenítjük meg
            if (!isProvided) {
                return;
            }
            
            hasAnyData = true;
            
            const category = item.category || 'Standard tényező';
            const impact = item.impact_analysis || 'Alapértelmezett modell érvényesül.';
            const rec = item.quantitative_recommendation || 'Nincs szükség korrekcióra.';

            cardsHtml += `
                <div class="col-md-6">
                    <div class="card h-100 border border-secondary-subtle shadow-sm">
                        <div class="card-header bg-light d-flex justify-content-between align-items-center py-2">
                            <span class="fw-bold text-${s.color} small">
                                <i class="bi ${s.icon} me-1"></i>${s.title}
                            </span>
                            ${getRelevanceBadge(score)}
                        </div>
                        <div class="card-body p-3">
                            <div class="mb-2">
                                <span class="badge bg-secondary-subtle text-dark border small">${category}</span>
                            </div>
                            <div class="mb-3">
                                <div class="small fw-bold text-dark mb-1">
                                    <i class="bi bi-graph-up-arrow me-1 text-primary"></i>Hogyan szól bele a számolásba:
                                </div>
                                <p class="small mb-0 text-muted" style="line-height: 1.45; font-size: 0.82rem;">
                                    ${impact}
                                </p>
                            </div>
                            <div class="p-2 bg-light rounded border border-info-subtle">
                                <div class="small fw-bold text-info mb-1">
                                    <i class="bi bi-calculator me-1"></i>Kvantitatív korrekciós javaslat:
                                </div>
                                <p class="small mb-0 text-dark" style="line-height: 1.4; font-size: 0.8rem;">
                                    ${rec}
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });

        // Ha egyetlen szekcióhoz sincs adat, elrejtjük a teljes kártyát
        if (!hasAnyData) {
            cardGeminiAnalysis.classList.add('d-none');
            return;
        }

        cardGeminiAnalysis.classList.remove('d-none');

        containerGeminiResults.innerHTML = `
            <div class="alert alert-dark border-secondary p-3 mb-4 shadow-sm">
                <div class="d-flex align-items-start gap-3">
                    <div class="fs-2 text-warning lh-1 mt-1">
                        <i class="bi bi-stars"></i>
                    </div>
                    <div>
                        <h6 class="fw-bold text-white mb-1">
                            <i class="bi bi-robot me-1 text-warning"></i>Átfogó Kvantitatív Szakértői Értékelés (Gemini AI)
                        </h6>
                        <p class="mb-0 text-light small" style="line-height: 1.5; font-size: 0.85rem;">
                            ${overall}
                        </p>
                    </div>
                </div>
            </div>
            <div class="row g-3">
                ${cardsHtml}
            </div>
        `;
    }

    // --- 7/B. Egyéb AI Mezők Ár-befolyásoló Hatása Modal Renderelése ---
    function renderAiImpactModalContent(evaluations) {
        if (!modalAiImpactBody) return;
        const ev = evaluations || {};
        const propEv = ev.property || {};
        const loanEv = ev.loan || {};
        const rentEv = ev.rent || {};
        const invEv = ev.investment || {};

        function getRelevanceBadge(score) {
            if (!score || score <= 0) {
                return `<span class="badge bg-secondary-subtle text-secondary border p-1 px-2" style="font-size:0.75rem;">0/10 (Nincs adat)</span>`;
            }
            if (score >= 8) {
                return `<span class="badge bg-danger text-white p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-exclamation-triangle-fill me-1"></i>${score}/10 - Kiemelt hatás</span>`;
            }
            if (score >= 5) {
                return `<span class="badge bg-warning text-dark p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-info-circle-fill me-1"></i>${score}/10 - Közepes hatás</span>`;
            }
            return `<span class="badge bg-info text-dark p-1 px-2 fw-bold" style="font-size:0.75rem;"><i class="bi bi-info-circle me-1"></i>${score}/10 - Csekély hatás</span>`;
        }

        const priceTotal = parseCleanNumber(propPriceTotal.value) || 80600000;
        const currentRent = parseCleanNumber(rentMonthlyHuf.value) || 270000;

        const mktPct = propEv.market_value_adjustment_pct || 0;
        const mktHuf = Math.round(priceTotal * (mktPct / 100.0));

        const furnHuf = propEv.furnishing_adjustment_huf || 0;

        const rentPct = rentEv.rent_adjustment_pct || 0;
        const rentHufDiff = Math.round(currentRent * (rentPct / 100.0));

        const utilsPct = rentEv.utilities_adjustment_pct || 0;

        const propScore = propEv.relevance_score || 0;
        const loanScore = loanEv.relevance_score || 0;
        const rentScore = rentEv.relevance_score || 0;
        const invScore = invEv.relevance_score || 0;

        const propShow = propScore > 0 || Boolean(propOtherInfo && propOtherInfo.value.trim().length > 0);
        const loanShow = loanScore > 0 || Boolean(loanOtherInfo && loanOtherInfo.value.trim().length > 0);
        const rentShow = rentScore > 0 || Boolean(rentOtherInfo && rentOtherInfo.value.trim().length > 0);
        const invShow = invScore > 0 || Boolean(invOtherInfo && invOtherInfo.value.trim().length > 0);

        modalAiImpactBody.innerHTML = `
            <div class="row g-3 mb-4">
                <div class="col-sm-6 col-md-3">
                    <div class="card bg-white border-0 shadow-sm p-3 h-100 text-center border-top border-3 ${mktPct > 0 ? 'border-danger' : (mktPct < 0 ? 'border-success' : 'border-secondary')}">
                        <small class="text-muted fw-bold text-uppercase" style="font-size:0.75rem;">Lakás Vételár Hatás</small>
                        <h4 class="fw-bold mb-0 mt-2 ${mktPct > 0 ? 'text-danger' : (mktPct < 0 ? 'text-success' : 'text-secondary')}">
                            ${mktPct > 0 ? '+' : ''}${mktPct}%
                        </h4>
                        <small class="text-muted fw-semibold">${mktHuf !== 0 ? (mktHuf > 0 ? '+' : '') + formatHUF(mktHuf) : 'Nincs felár'}</small>
                    </div>
                </div>
                <div class="col-sm-6 col-md-3">
                    <div class="card bg-white border-0 shadow-sm p-3 h-100 text-center border-top border-3 ${furnHuf !== 0 ? 'border-warning' : 'border-secondary'}">
                        <small class="text-muted fw-bold text-uppercase" style="font-size:0.75rem;">Bútorozási Költség</small>
                        <h4 class="fw-bold mb-0 mt-2 ${furnHuf > 0 ? 'text-warning text-dark' : (furnHuf < 0 ? 'text-success' : 'text-secondary')}">
                            ${furnHuf !== 0 ? (furnHuf > 0 ? '+' : '') + formatHUF(furnHuf) : '0 Ft'}
                        </h4>
                        <small class="text-muted fw-semibold">${furnHuf !== 0 ? 'Egyedi berendezés' : 'Standard költség'}</small>
                    </div>
                </div>
                <div class="col-sm-6 col-md-3">
                    <div class="card bg-white border-0 shadow-sm p-3 h-100 text-center border-top border-3 ${rentPct > 0 ? 'border-danger' : (rentPct < 0 ? 'border-success' : 'border-secondary')}">
                        <small class="text-muted fw-bold text-uppercase" style="font-size:0.75rem;">Bérleti Díj Hatás</small>
                        <h4 class="fw-bold mb-0 mt-2 ${rentPct > 0 ? 'text-danger' : (rentPct < 0 ? 'text-success' : 'text-secondary')}">
                            ${rentPct > 0 ? '+' : ''}${rentPct}%
                        </h4>
                        <small class="text-muted fw-semibold">${rentHufDiff !== 0 ? (rentHufDiff > 0 ? '+' : '') + formatHUF(rentHufDiff) + '/hó' : 'Nincs felár'}</small>
                    </div>
                </div>
                <div class="col-sm-6 col-md-3">
                    <div class="card bg-white border-0 shadow-sm p-3 h-100 text-center border-top border-3 ${utilsPct !== 0 ? 'border-info' : 'border-secondary'}">
                        <small class="text-muted fw-bold text-uppercase" style="font-size:0.75rem;">Rezsi Hatás</small>
                        <h4 class="fw-bold mb-0 mt-2 ${utilsPct > 0 ? 'text-danger' : (utilsPct < 0 ? 'text-success' : 'text-secondary')}">
                            ${utilsPct > 0 ? '+' : ''}${utilsPct}%
                        </h4>
                        <small class="text-muted fw-semibold">${utilsPct !== 0 ? 'Energetikai korrekció' : 'Standard rezsi'}</small>
                    </div>
                </div>
            </div>

            <div class="bg-white p-3 rounded border shadow-sm mb-3">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h6 class="fw-bold mb-0 text-dark"><i class="bi bi-robot text-warning me-2"></i>Gemini AI Szakértői Hatáselemzés & Indoklás:</h6>
                    <button type="button" class="btn btn-sm btn-outline-primary" id="btnRefreshAiModal" title="Újraértékelés lekérése">
                        <i class="bi bi-arrow-clockwise me-1"></i>Újraelemzés
                    </button>
                </div>
                <div class="accordion" id="accordionAiImpact">
                    <div class="accordion-item border-0 mb-2 rounded bg-light">
                        <h2 class="accordion-header" id="headingProp">
                            <button class="accordion-button rounded fw-bold py-2 ${propShow ? '' : 'collapsed'}" type="button" data-bs-toggle="collapse" data-bs-target="#collapseProp" aria-expanded="${propShow ? 'true' : 'false'}" aria-controls="collapseProp">
                                <span class="d-flex justify-content-between align-items-center w-100 me-2">
                                    <span><i class="bi bi-house-door-fill text-primary me-2"></i>1. Lakás & Ingatlan: ${propEv.category || 'Alapértelmezett'}</span>
                                    ${getRelevanceBadge(propScore)}
                                </span>
                            </button>
                        </h2>
                        <div id="collapseProp" class="accordion-collapse collapse ${propShow ? 'show' : ''}" aria-labelledby="headingProp">
                            <div class="accordion-body small py-2">
                                <p class="mb-1"><strong>Kihatás:</strong> ${propEv.impact_analysis || 'Nincs egyedi hatás rögzítve.'}</p>
                                <p class="mb-0 text-primary fw-semibold"><strong>Javaslat:</strong> ${propEv.quantitative_recommendation || 'Nincs korrekció.'}</p>
                            </div>
                        </div>
                    </div>
                    <div class="accordion-item border-0 mb-2 rounded bg-light">
                        <h2 class="accordion-header" id="headingLoan">
                            <button class="accordion-button rounded fw-bold py-2 ${loanShow ? '' : 'collapsed'}" type="button" data-bs-toggle="collapse" data-bs-target="#collapseLoan" aria-expanded="${loanShow ? 'true' : 'false'}" aria-controls="collapseLoan">
                                <span class="d-flex justify-content-between align-items-center w-100 me-2">
                                    <span><i class="bi bi-bank2 text-success me-2"></i>2. Hitel & Finanszírozás: ${loanEv.category || 'Alapértelmezett'}</span>
                                    ${getRelevanceBadge(loanScore)}
                                </span>
                            </button>
                        </h2>
                        <div id="collapseLoan" class="accordion-collapse collapse ${loanShow ? 'show' : ''}" aria-labelledby="headingLoan">
                            <div class="accordion-body small py-2">
                                <p class="mb-1"><strong>Kihatás:</strong> ${loanEv.impact_analysis || 'Nincs egyedi hatás rögzítve.'}</p>
                                <p class="mb-0 text-success fw-semibold"><strong>Javaslat:</strong> ${loanEv.quantitative_recommendation || 'Nincs korrekció.'}</p>
                            </div>
                        </div>
                    </div>
                    <div class="accordion-item border-0 mb-2 rounded bg-light">
                        <h2 class="accordion-header" id="headingRent">
                            <button class="accordion-button rounded fw-bold py-2 ${rentShow ? '' : 'collapsed'}" type="button" data-bs-toggle="collapse" data-bs-target="#collapseRent" aria-expanded="${rentShow ? 'true' : 'false'}" aria-controls="collapseRent">
                                <span class="d-flex justify-content-between align-items-center w-100 me-2">
                                    <span><i class="bi bi-key-fill text-warning me-2"></i>3. Albérlet & Rezsi: ${rentEv.category || 'Alapértelmezett'}</span>
                                    ${getRelevanceBadge(rentScore)}
                                </span>
                            </button>
                        </h2>
                        <div id="collapseRent" class="accordion-collapse collapse ${rentShow ? 'show' : ''}" aria-labelledby="headingRent">
                            <div class="accordion-body small py-2">
                                <p class="mb-1"><strong>Kihatás:</strong> ${rentEv.impact_analysis || 'Nincs egyedi hatás rögzítve.'}</p>
                                <p class="mb-0 text-warning text-dark fw-semibold"><strong>Javaslat:</strong> ${rentEv.quantitative_recommendation || 'Nincs korrekció.'}</p>
                            </div>
                        </div>
                    </div>
                    <div class="accordion-item border-0 mb-0 rounded bg-light">
                        <h2 class="accordion-header" id="headingInv">
                            <button class="accordion-button rounded fw-bold py-2 ${invShow ? '' : 'collapsed'}" type="button" data-bs-toggle="collapse" data-bs-target="#collapseInv" aria-expanded="${invShow ? 'true' : 'false'}" aria-controls="collapseInv">
                                <span class="d-flex justify-content-between align-items-center w-100 me-2">
                                    <span><i class="bi bi-piggy-bank-fill text-info me-2"></i>4. Befektetés & TBSZ: ${invEv.category || 'Alapértelmezett'}</span>
                                    ${getRelevanceBadge(invScore)}
                                </span>
                            </button>
                        </h2>
                        <div id="collapseInv" class="accordion-collapse collapse ${invShow ? 'show' : ''}" aria-labelledby="headingInv">
                            <div class="accordion-body small py-2">
                                <p class="mb-1"><strong>Kihatás:</strong> ${invEv.impact_analysis || 'Nincs egyedi hatás rögzítve.'}</p>
                                <p class="mb-0 text-info fw-semibold"><strong>Javaslat:</strong> ${invEv.quantitative_recommendation || 'Nincs korrekció.'}</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        const btnRefreshAiModal = document.getElementById('btnRefreshAiModal');
        if (btnRefreshAiModal) {
            btnRefreshAiModal.addEventListener('click', () => handleShowAiImpact(true));
        }
    }

    // --- 7/C. Szcenárióelemzés & Valószínűségi Modell Renderelése (Fekete doboz feloldása) ---
    function getScenarioDeltaAtYear(s, targetYear) {
        if (s.annual_wealth_delta && s.annual_wealth_delta.length > 0) {
            const idx = Math.min(Math.max(0, targetYear), s.annual_wealth_delta.length - 1);
            return s.annual_wealth_delta[idx];
        }
        if (targetYear === 10 && s.wealth_delta_10y !== undefined) return s.wealth_delta_10y;
        if (targetYear === 20 && s.wealth_delta_20y !== undefined) return s.wealth_delta_20y;
        return s.wealth_delta_terminal ?? s.wealth_delta_30y ?? 0;
    }

    function renderScenarioFanChart(scenariosData, weights, mode, targetYear) {
        const ctxFan = document.getElementById('scenarioFanChart');
        if (!ctxFan || !scenariosData || !scenariosData.scenarios) return;

        const scenarios = scenariosData.scenarios;
        const safeTargetYear = Math.max(5, Math.min(50, targetYear || 30));
        const labels = [];
        for (let y = 0; y <= safeTargetYear; y++) {
            labels.push(`${y}. év`);
        }

        // Súlyozási összeg
        let totalWeight = 0;
        scenarios.forEach(s => {
            totalWeight += (weights[s.id] ?? s.probability_pct ?? 25);
        });

        // EV (súlyozott várható érték) görbe számítása évről évre
        const evAnnual = [];
        for (let y = 0; y <= safeTargetYear; y++) {
            let sumY = 0;
            scenarios.forEach(s => {
                const normW = totalWeight > 0 ? ((weights[s.id] ?? s.probability_pct ?? 25) / totalWeight) : (1.0 / scenarios.length);
                const valY = (s.annual_wealth_delta && y < s.annual_wealth_delta.length)
                    ? s.annual_wealth_delta[y]
                    : (y === 0 ? 0 : (s.wealth_delta_terminal ?? s.wealth_delta_30y ?? 0) * (y / safeTargetYear));
                sumY += normW * valY;
            });
            evAnnual.push(Math.round(sumY));
        }

        const datasets = [];

        if (mode === 'delta') {
            // 1. Break-Even 0 Ft határvonal
            datasets.push({
                label: 'Break-Even határ (0 Ft)',
                data: new Array(safeTargetYear + 1).fill(0),
                borderColor: 'rgba(108, 117, 125, 0.55)',
                borderWidth: 1.5,
                borderDash: [4, 4],
                pointRadius: 0,
                fill: false,
                order: 10
            });

            // 2. Egyedi szcenárió vonalak
            const styleMap = {
                'bull': { label: 'Bull Case (Konjunktúra)', color: '#198754', width: 2, dash: [] },
                'base': { label: 'Base Case (Alap forgatókönyv)', color: '#0d6efd', width: 2.5, dash: [] },
                'bear': { label: 'Bear Case (Pesszimista)', color: '#dc3545', width: 2, dash: [] },
                'market_surge': { label: 'Market Surge (Tőkepiaci rali)', color: '#ffc107', width: 2, dash: [4, 4] }
            };

            scenarios.forEach(s => {
                const style = styleMap[s.id] || { label: s.name, color: '#6c757d', width: 2, dash: [] };
                const curveData = [];
                for (let y = 0; y <= safeTargetYear; y++) {
                    const valY = (s.annual_wealth_delta && y < s.annual_wealth_delta.length)
                        ? s.annual_wealth_delta[y]
                        : (y === 0 ? 0 : (s.wealth_delta_terminal ?? s.wealth_delta_30y ?? 0) * (y / safeTargetYear));
                    curveData.push(Math.round(valY));
                }
                datasets.push({
                    label: style.label,
                    data: curveData,
                    borderColor: style.color,
                    backgroundColor: 'transparent',
                    borderWidth: style.width,
                    borderDash: style.dash,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.15,
                    fill: false,
                    order: 5
                });
            });

            // 3. Súlyozott Várható Érték (EV) kiemelt lila vonal
            datasets.push({
                label: 'Súlyozott Várható Érték (EV)',
                data: evAnnual,
                borderColor: '#6f42c1',
                backgroundColor: 'rgba(111, 66, 193, 0.08)',
                borderWidth: 3.5,
                borderDash: [6, 4],
                pointRadius: 0,
                pointHoverRadius: 7,
                tension: 0.15,
                fill: false,
                order: 1
            });
        } else {
            // Wealth Mode: Saját lakás vagyonpályák és Bérlés referencia
            const styleMap = {
                'bull': { label: 'Bull Case (Saját lakás vagyon)', color: '#198754', width: 2 },
                'base': { label: 'Base Case (Saját lakás vagyon)', color: '#0d6efd', width: 2.5 },
                'bear': { label: 'Bear Case (Saját lakás vagyon)', color: '#dc3545', width: 2 },
                'market_surge': { label: 'Market Surge (Saját lakás vagyon)', color: '#ffc107', width: 2 }
            };

            scenarios.forEach(s => {
                const style = styleMap[s.id] || { label: s.name, color: '#6c757d', width: 2 };
                const curveData = [];
                for (let y = 0; y <= safeTargetYear; y++) {
                    const valY = (s.annual_buy_net_worth && y < s.annual_buy_net_worth.length)
                        ? s.annual_buy_net_worth[y]
                        : 0;
                    curveData.push(Math.round(valY));
                }
                datasets.push({
                    label: style.label,
                    data: curveData,
                    borderColor: style.color,
                    borderWidth: style.width,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.15,
                    fill: false
                });
            });

            // Bérlés + ETF (Alap pálya) referenciavonal
            const baseScen = scenarios.find(s => s.id === 'base') || scenarios[0];
            if (baseScen && baseScen.annual_rent_net_worth) {
                const rentData = [];
                for (let y = 0; y <= safeTargetYear; y++) {
                    const valY = y < baseScen.annual_rent_net_worth.length ? baseScen.annual_rent_net_worth[y] : 0;
                    rentData.push(Math.round(valY));
                }
                datasets.push({
                    label: 'Bérlés + ETF (Alap pálya)',
                    data: rentData,
                    borderColor: '#fd7e14',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    tension: 0.15,
                    fill: false
                });
            }
        }

        if (scenarioFanChartInstance) {
            scenarioFanChartInstance.data.labels = labels;
            scenarioFanChartInstance.data.datasets = datasets;
            scenarioFanChartInstance.options.scales.y.title.text = mode === 'delta' 
                ? 'Vagyoni Különbség (Saját - Bérlés HUF)' 
                : 'Nettó Vagyon (HUF)';
            scenarioFanChartInstance.update();
        } else {
            scenarioFanChartInstance = new Chart(ctxFan, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {
                        mode: 'index',
                        intersect: false
                    },
                    plugins: {
                        legend: {
                            position: 'top',
                            labels: {
                                boxWidth: 14,
                                font: { size: 11 }
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    const val = context.parsed.y;
                                    const label = context.dataset.label || '';
                                    if (mode === 'delta') {
                                        return `${label}: ${formatSignedHuf(val)}`;
                                    } else {
                                        return `${label}: ${formatHUF(val)}`;
                                    }
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: { display: true, text: 'Szimulációs időtáv' },
                            ticks: { font: { size: 11 } }
                        },
                        y: {
                            title: { 
                                display: true, 
                                text: mode === 'delta' ? 'Vagyoni Különbség (Saját - Bérlés HUF)' : 'Nettó Vagyon (HUF)' 
                            },
                            ticks: {
                                callback: function(value) {
                                    return (value / 1000000).toFixed(0) + ' M Ft';
                                },
                                font: { size: 11 }
                            }
                        }
                    }
                }
            });
        }
    }

    function initScenarioControls() {
        const btnModeDelta = document.getElementById('btnScenarioModeDelta');
        const btnModeWealth = document.getElementById('btnScenarioModeWealth');
        if (btnModeDelta && btnModeWealth) {
            btnModeDelta.addEventListener('click', () => {
                currentScenarioChartMode = 'delta';
                btnModeDelta.classList.add('active', 'btn-outline-primary');
                btnModeDelta.classList.remove('btn-outline-secondary');
                btnModeWealth.classList.remove('active', 'btn-outline-primary');
                btnModeWealth.classList.add('btn-outline-secondary');
                const leg = document.getElementById('txtScenarioFanChartLegend');
                if (leg) {
                    leg.innerHTML = '<strong>0 Ft-os referenciavonal:</strong> A vízszintes tengely felett a saját lakás, alatta a bérlés & befektetés fölényét jelzi. A lila vonal az interaktívan súlyozott várható érték (EV).';
                }
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, false);
            });
            btnModeWealth.addEventListener('click', () => {
                currentScenarioChartMode = 'wealth';
                btnModeWealth.classList.add('active', 'btn-outline-primary');
                btnModeWealth.classList.remove('btn-outline-secondary');
                btnModeDelta.classList.remove('active', 'btn-outline-primary');
                btnModeDelta.classList.add('btn-outline-secondary');
                const leg = document.getElementById('txtScenarioFanChartLegend');
                if (leg) {
                    leg.innerHTML = '<strong>Vagyonpályák:</strong> A saját lakás nettó vagyonának alakulása az egyes piaci környezetekben a bérléshez képest.';
                }
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, false);
            });
        }

        // Gyorsprofil gombok
        const pDefault = document.getElementById('btnPresetDefault');
        const pBear = document.getElementById('btnPresetBear');
        const pBull = document.getElementById('btnPresetBull');
        const pTech = document.getElementById('btnPresetTech');
        const pNorm = document.getElementById('btnNormalizeProb');

        if (pDefault) {
            pDefault.addEventListener('click', () => {
                currentScenarioWeights = { base: 50, bull: 20, bear: 20, market_surge: 10 };
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, true);
            });
        }
        if (pBear) {
            pBear.addEventListener('click', () => {
                currentScenarioWeights = { base: 20, bull: 10, bear: 50, market_surge: 20 };
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, true);
            });
        }
        if (pBull) {
            pBull.addEventListener('click', () => {
                currentScenarioWeights = { base: 30, bull: 50, bear: 10, market_surge: 10 };
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, true);
            });
        }
        if (pTech) {
            pTech.addEventListener('click', () => {
                currentScenarioWeights = { base: 20, bull: 10, bear: 20, market_surge: 50 };
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, true);
            });
        }
        if (pNorm) {
            pNorm.addEventListener('click', () => {
                const ids = ['base', 'bull', 'bear', 'market_surge'];
                let sum = 0;
                ids.forEach(id => { sum += (currentScenarioWeights[id] || 0); });
                if (sum > 0) {
                    let allocated = 0;
                    ids.forEach((id, idx) => {
                        if (idx === ids.length - 1) {
                            currentScenarioWeights[id] = 100 - allocated;
                        } else {
                            const val = Math.round((currentScenarioWeights[id] / sum) * 100);
                            currentScenarioWeights[id] = val;
                            allocated += val;
                        }
                    });
                } else {
                    currentScenarioWeights = { base: 50, bull: 20, bear: 20, market_surge: 10 };
                }
                if (lastScenariosData) renderScenarioAnalysis(lastScenariosData, true);
            });
        }
    }

    function renderScenarioAnalysis(scenariosData, rebuildTable = true) {
        lastScenariosData = scenariosData;
        if (!scenariosData) return;
        const metrics = scenariosData.metrics || {};
        const scenarios = scenariosData.scenarios || [];
        if (!scenarios.length) return;

        // Időtáv szinkronizálása
        const targetYear = parseInt(document.getElementById('rngSimYears')?.value || 30);
        const midYear = targetYear <= 10 ? Math.max(1, Math.round(targetYear / 2)) : 10;

        // Címkék dinamikus frissítése
        const dynamicYears = document.querySelectorAll('.dynamic-year');
        dynamicYears.forEach(el => el.textContent = targetYear);

        const thMid = document.getElementById('thScenarioColMid');
        if (thMid) thMid.textContent = `${midYear}. Évi Előny`;
        const thTerm = document.getElementById('thScenarioColTerminal');
        if (thTerm) thTerm.innerHTML = `<span class="dynamic-year">${targetYear}</span>. Évi Végső Előny`;

        // Súlyozási összeg kiszámítása
        let totalWeight = 0;
        scenarios.forEach(s => {
            if (currentScenarioWeights[s.id] === undefined) {
                currentScenarioWeights[s.id] = s.probability_pct ?? 25;
            }
            totalWeight += currentScenarioWeights[s.id];
        });

        const badgeTotalProb = document.getElementById('badgeTotalProb');
        if (badgeTotalProb) {
            badgeTotalProb.textContent = `Összesen: ${totalWeight}%`;
            badgeTotalProb.className = `badge ${totalWeight === 100 ? 'bg-success' : 'bg-warning text-dark'}`;
        }

        // Metrikák újraszámítása az interaktív súlyok és az aktuális targetYear alapján
        let buyWinProb = 0.0;
        let rentWinProb = 0.0;
        let expectedDelta = 0.0;
        let validBepWeightedSum = 0.0;
        let validBepWeightSum = 0.0;

        scenarios.forEach(s => {
            const rawW = currentScenarioWeights[s.id] ?? s.probability_pct ?? 25;
            const normW = totalWeight > 0 ? (rawW / totalWeight) : (1.0 / scenarios.length);
            const deltaTarget = getScenarioDeltaAtYear(s, targetYear);
            const isBuyWinner = deltaTarget > 0;

            if (isBuyWinner) {
                buyWinProb += normW * 100.0;
            } else {
                rentWinProb += normW * 100.0;
            }

            expectedDelta += normW * deltaTarget;

            if (s.break_even_year !== null && s.break_even_year !== undefined) {
                validBepWeightedSum += normW * s.break_even_year;
                validBepWeightSum += normW;
            }
        });

        // KPI kártyák frissítése
        const valBuyWin = document.getElementById('valScenarioBuyWinProb');
        const valRentWin = document.getElementById('valScenarioRentWinProb');
        const barBuyWin = document.getElementById('barScenarioBuyWin');
        const barRentWin = document.getElementById('barScenarioRentWin');
        const valExpectedDelta = document.getElementById('valScenarioExpectedDelta');
        const valExpectedBep = document.getElementById('valScenarioExpectedBep');
        const badgeRiskProfile = document.getElementById('badgeScenarioRiskProfile');
        const valRec = document.getElementById('valScenarioRecommendation');

        if (valBuyWin) {
            valBuyWin.textContent = `${buyWinProb.toFixed(1)}%`;
            valBuyWin.className = `fw-bold mb-0 ${buyWinProb >= 60 ? 'text-success' : (buyWinProb >= 40 ? 'text-warning' : 'text-danger')}`;
        }
        if (valRentWin) valRentWin.textContent = `(Bérlés: ${rentWinProb.toFixed(1)}%)`;
        if (barBuyWin) barBuyWin.style.width = `${Math.min(100, Math.max(0, buyWinProb))}%`;
        if (barRentWin) barRentWin.style.width = `${Math.min(100, Math.max(0, rentWinProb))}%`;

        if (valExpectedDelta) {
            valExpectedDelta.textContent = formatSignedHuf(expectedDelta);
            valExpectedDelta.className = `fw-bold mb-0 mt-2 ${expectedDelta > 0 ? 'text-primary' : 'text-danger'}`;
        }

        if (valExpectedBep) {
            if (validBepWeightSum > 0) {
                const expBep = (validBepWeightedSum / validBepWeightSum).toFixed(1);
                valExpectedBep.textContent = validBepWeightSum >= 0.99 
                    ? `${expBep} év` 
                    : `${expBep} év (${Math.round(validBepWeightSum * 100)}% eséllyel)`;
            } else {
                valExpectedBep.textContent = `Nem térül meg (${targetYear}+ év)`;
            }
        }

        if (badgeRiskProfile) {
            if (buyWinProb >= 70) {
                badgeRiskProfile.innerHTML = `<i class="bi bi-shield-check me-1"></i>Alacsony kockázat / Magas saját lakás valószínűség`;
                badgeRiskProfile.className = 'badge bg-success-subtle text-success fw-semibold px-3 py-2';
                if (valRec) valRec.textContent = `A piaci szcenáriók döntő többségében (${buyWinProb.toFixed(0)}%) a saját lakás vásárlása bizonyul vagyongyarapítóbbnak.`;
            } else if (buyWinProb >= 45) {
                badgeRiskProfile.innerHTML = `<i class="bi bi-exclamation-triangle me-1"></i>Kiegyensúlyozott / Mérsékelt piaci kockázat`;
                badgeRiskProfile.className = 'badge bg-warning-subtle text-warning fw-semibold px-3 py-2';
                if (valRec) valRec.textContent = `A megtérülés erősen függ a jövőbeli piaci pályától; konjunktúrában a vásárlás, magas alternatív hozamok esetén a bérlés a kedvezőbb.`;
            } else {
                badgeRiskProfile.innerHTML = `<i class="bi bi-shield-slash me-1"></i>Magas alternatív költség kockázat`;
                badgeRiskProfile.className = 'badge bg-danger-subtle text-danger fw-semibold px-3 py-2';
                if (valRec) valRec.textContent = `A beállított piaci várakozások mellett a bérlés és a tőkepiaci befektetés kombinációja magasabb valószínűséggel vezet nagyobb vagyonhoz.`;
            }
        }

        // Táblázat feltöltése vagy frissítése
        const tbody = document.getElementById('tbodyScenarios');
        if (tbody && rebuildTable) {
            let rowsHtml = '';
            scenarios.forEach(s => {
                const rawW = currentScenarioWeights[s.id] ?? s.probability_pct ?? 25;
                const deltaMid = getScenarioDeltaAtYear(s, midYear);
                const deltaTarget = getScenarioDeltaAtYear(s, targetYear);
                const isBuyWinner = deltaTarget > 0;

                rowsHtml += `
                    <tr id="row_scenario_${s.id}">
                        <td>
                            <div class="d-flex align-items-center gap-2">
                                <span class="badge ${s.badge_class || 'bg-secondary'}">${rawW}%</span>
                                <div>
                                    <strong class="text-dark d-block">${s.name}</strong>
                                    <small class="text-muted d-block" style="font-size:0.75rem;">${s.description}</small>
                                </div>
                            </div>
                        </td>
                        <td>
                            <div class="d-flex align-items-center gap-2">
                                <input type="range" class="form-range scenario-prob-slider" data-scenario-id="${s.id}" min="0" max="100" step="5" value="${rawW}" style="width: 105px; cursor: pointer;">
                                <span class="badge ${s.badge_class || 'bg-secondary'} scenario-prob-badge" id="badgeProb_${s.id}" style="min-width: 48px; font-size: 0.8rem;">${rawW}%</span>
                            </div>
                        </td>
                        <td>
                            <small class="d-block text-muted">
                                <i class="bi bi-graph-up-arrow me-1"></i>Ingatlan: <strong>${s.property_growth_pct}%/év</strong>
                            </small>
                            <small class="d-block text-muted">
                                <i class="bi bi-cash me-1"></i>Bérlet: <strong>${s.rent_growth_pct}%/év</strong>
                            </small>
                            <small class="d-block text-muted">
                                <i class="bi bi-pie-chart me-1"></i>ETF hozam: <strong>${s.opportunity_cost_pct}%/év</strong>
                            </small>
                        </td>
                        <td class="text-center">
                            <strong class="${s.break_even_year ? 'text-primary' : 'text-muted'}">
                                ${s.break_even_display}
                            </strong>
                        </td>
                        <td class="text-end" id="colMid_${s.id}">
                            <strong class="${deltaMid > 0 ? 'text-success' : 'text-danger'}">
                                ${formatSignedHuf(deltaMid)}
                            </strong>
                        </td>
                        <td class="text-end" id="colTerminal_${s.id}">
                            <strong class="fs-6 ${deltaTarget > 0 ? 'text-success' : 'text-danger'}">
                                ${formatSignedHuf(deltaTarget)}
                            </strong>
                        </td>
                        <td class="text-center" id="colWinner_${s.id}">
                            <span class="badge ${isBuyWinner ? 'bg-success' : 'bg-danger'} px-2 py-1">
                                <i class="bi ${isBuyWinner ? 'bi-check-circle-fill' : 'bi-x-circle-fill'} me-1"></i>
                                ${isBuyWinner ? 'Saját lakás' : 'Bérlés & Befektetés'}
                            </span>
                        </td>
                    </tr>
                `;
            });

            tbody.innerHTML = rowsHtml;

            // Csúszka eseménykezelők rákötése
            const sliders = tbody.querySelectorAll('.scenario-prob-slider');
            sliders.forEach(slider => {
                slider.addEventListener('input', (e) => {
                    const scenId = e.target.getAttribute('data-scenario-id');
                    const newVal = parseInt(e.target.value) || 0;
                    currentScenarioWeights[scenId] = newVal;
                    const badge = document.getElementById(`badgeProb_${scenId}`);
                    if (badge) badge.textContent = `${newVal}%`;
                    renderScenarioAnalysis(lastScenariosData, false);
                });
            });
        } else if (!rebuildTable) {
            // Finom frissítés csúszkamozgatáskor (nem írja újra a DOM-ot, megmarad a gördülékeny drag)
            scenarios.forEach(s => {
                const rawW = currentScenarioWeights[s.id] ?? s.probability_pct ?? 25;
                const badge = document.getElementById(`badgeProb_${s.id}`);
                if (badge) badge.textContent = `${rawW}%`;
                const slider = document.querySelector(`.scenario-prob-slider[data-scenario-id="${s.id}"]`);
                if (slider && parseInt(slider.value) !== rawW) slider.value = rawW;
                const deltaMid = getScenarioDeltaAtYear(s, midYear);
                const deltaTarget = getScenarioDeltaAtYear(s, targetYear);
                const isBuyWinner = deltaTarget > 0;
                const colMid = document.getElementById(`colMid_${s.id}`);
                if (colMid) {
                    colMid.innerHTML = `<strong class="${deltaMid > 0 ? 'text-success' : 'text-danger'}">${formatSignedHuf(deltaMid)}</strong>`;
                }
                const colTerminal = document.getElementById(`colTerminal_${s.id}`);
                if (colTerminal) {
                    colTerminal.innerHTML = `<strong class="fs-6 ${deltaTarget > 0 ? 'text-success' : 'text-danger'}">${formatSignedHuf(deltaTarget)}</strong>`;
                }
                const colWinner = document.getElementById(`colWinner_${s.id}`);
                if (colWinner) {
                    colWinner.innerHTML = `<span class="badge ${isBuyWinner ? 'bg-success' : 'bg-danger'} px-2 py-1"><i class="bi ${isBuyWinner ? 'bi-check-circle-fill' : 'bi-x-circle-fill'} me-1"></i>${isBuyWinner ? 'Saját lakás' : 'Bérlés & Befektetés'}</span>`;
                }
            });
        }

        // Legyeződiagram rajzolása / frissítése
        renderScenarioFanChart(scenariosData, currentScenarioWeights, currentScenarioChartMode, targetYear);
    }

    // Vezérlők inicializálása
    initScenarioControls();

    // --- 8. Szerver Adatmentés (POST /api/inputs) ---
    async function saveInputsToServer(profileName, shouldSaveProfile = true) {
        if (!profileName) profileName = 'Utolsó szimuláció';
        const payload = collectFormData();

        // UI töltési állapot kijelzés
        const originalTopHtml = btnSaveTop.innerHTML;
        const btnRunSimulation = document.getElementById('btnRunSimulation');
        let originalRunHtml = '';
        if (btnRunSimulation) {
            originalRunHtml = btnRunSimulation.innerHTML;
            btnRunSimulation.disabled = true;
            btnRunSimulation.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Gemini AI elemzés futtatása...';
        }
        
        btnSaveTop.disabled = true;
        btnSaveTop.innerHTML = '<span class="spinner-border spinner-border-sm me-1" role="status"></span> Elemzés...';

        // Gemini kártya megjelenítése és spinner
        if (cardGeminiAnalysis && containerGeminiResults) {
            cardGeminiAnalysis.classList.remove('d-none');
            containerGeminiResults.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <div class="spinner-border text-warning me-2" role="status"></div>
                    <span class="fw-bold text-dark">Gemini AI szakértői elemzés folyamatban...</span>
                    <p class="small text-muted mt-2 mb-0">A 4 kiegészítő információ relevanciájának és DCF modellbeli kihatásának vizsgálata</p>
                </div>
            `;
        }

        try {
            const response = await fetch('/api/inputs', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const result = await response.json();
            if (response.ok) {
                if (shouldSaveProfile) {
                    showAlert('Sikeres mentés & AI elemzés!', `A(z) "${profileName}" profil sikeresen mentve.`, 'success');
                }
                if (result.gemini_analysis) {
                    renderGeminiAnalysis(result.gemini_analysis);
                }
                if (result.gemini_analysis && result.gemini_analysis.evaluations) {
                    currentAiEvaluations = result.gemini_analysis.evaluations;
                }
                if (result.ai_adjusted_suggestions) {
                    applyAiAdjustedSuggestionsToUI(result.ai_adjusted_suggestions);
                }
                
                // Mentsük el LocalStorage-be, de csak ha valóban mentés
                if (shouldSaveProfile) {
                    saveProfileToLocal(profileName, payload, result.gemini_analysis, result.ai_adjusted_suggestions);
                }
                
            } else {
                showAlert('Hiba a mentés során!', result.message || 'Ismeretlen hiba történt.', 'danger');
            }
        } catch (err) {
            showAlert('Hálózati hiba!', 'Nem sikerült elérni a Flask backend szervert.', 'danger');
            console.error(err);
        } finally {
            btnSaveTop.disabled = false;
            btnSaveTop.innerHTML = originalTopHtml;
            if (btnRunSimulation) {
                btnRunSimulation.disabled = false;
                btnRunSimulation.innerHTML = originalRunHtml;
            }
        }
    }

    function saveProfileToLocal(name, payload, geminiAnalysis, aiAdjustments) {
        let profiles = JSON.parse(localStorage.getItem('calcProfiles') || '{}');
        profiles[name] = {
            timestamp: new Date().toISOString(),
            inputs: payload,
            gemini_analysis: geminiAnalysis,
            ai_adjusted_suggestions: aiAdjustments
        };
        localStorage.setItem('calcProfiles', JSON.stringify(profiles));
        renderProfileDropdown();
    }

    function renderProfileDropdown() {
        const dropdown = document.getElementById('loadProfileDropdown');
        if (!dropdown) return;
        const noProfiles = document.getElementById('noProfilesMessage');
        const profiles = JSON.parse(localStorage.getItem('calcProfiles') || '{}');
        
        dropdown.querySelectorAll('.profile-item').forEach(el => el.remove());
        
        if (Object.keys(profiles).length === 0) {
            if (noProfiles) noProfiles.style.display = 'block';
        } else {
            if (noProfiles) noProfiles.style.display = 'none';
            
            for (const [name, data] of Object.entries(profiles)) {
                const li = document.createElement('li');
                li.className = 'profile-item';
                
                const a = document.createElement('a');
                a.className = 'dropdown-item d-flex justify-content-between align-items-center';
                a.href = '#';
                a.innerHTML = `<span><i class="bi bi-file-earmark-text me-2"></i>${name}</span>
                               <button class="btn btn-sm btn-link text-danger p-0 ms-2 delete-profile-btn" data-name="${name}">
                                   <i class="bi bi-trash"></i>
                               </button>`;
                
                a.addEventListener('click', (e) => {
                    if (e.target.closest('.delete-profile-btn')) return;
                    e.preventDefault();
                    
                    // Adatok betöltése
                    populateForm(data.inputs);
                    if (data.gemini_analysis) {
                        renderGeminiAnalysis(data.gemini_analysis);
                        if (data.gemini_analysis.evaluations) {
                            currentAiEvaluations = data.gemini_analysis.evaluations;
                        }
                    }
                    if (data.ai_adjusted_suggestions) {
                        applyAiAdjustedSuggestionsToUI(data.ai_adjusted_suggestions);
                    }
                    showAlert('Profil betöltve', `A(z) "${name}" profil sikeresen betöltve.`, 'info');
                });
                
                const delBtn = a.querySelector('.delete-profile-btn');
                delBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    delete profiles[name];
                    localStorage.setItem('calcProfiles', JSON.stringify(profiles));
                    renderProfileDropdown();
                });
                
                li.appendChild(a);
                dropdown.appendChild(li);
            }
        }
    }

    // Inicializáláskor futtassuk le a legördülő menü frissítését
    renderProfileDropdown();

    async function loadInputsFromServer() {
        try {
            const response = await fetch('/api/inputs');
            if (response.ok) {
                const res = await response.json();
                const data = res.data;
                const inputs = data.inputs || data;

                populateForm(inputs);

                // Ha van korábbi mentett elemzés az adatrekordban
                if (data.gemini_analysis) {
                    renderGeminiAnalysis(data.gemini_analysis);
                }
                if (data.gemini_analysis && data.gemini_analysis.evaluations) {
                    currentAiEvaluations = data.gemini_analysis.evaluations;
                }
                if (data.ai_adjusted_suggestions) {
                    applyAiAdjustedSuggestionsToUI(data.ai_adjusted_suggestions);
                }

                // Felhasználói kérés: Az 'Egyéb' szöveges cellák legyenek mindig teljesen üresek oldalbetöltéskor és alapértékre állításkor!
                if (propOtherInfo) propOtherInfo.value = "";
                if (loanOtherInfo) loanOtherInfo.value = "";
                if (rentOtherInfo) rentOtherInfo.value = "";
                if (invOtherInfo) invOtherInfo.value = "";
                lastEvaluatedNotesSignature = "";
                updateAiImpactButtonVisibility();
            }
        } catch (err) {
            console.error("Nem sikerült lekérni a mentett adatokat:", err);
        }
    }

    function populateForm(data) {
        if (!data) return;

        if (data.property) {
            if (data.property.city) propCity.value = data.property.city;
            if (data.property.district) propDistrict.value = data.property.district;
            propType.value = data.property.property_type || propType.value;
            propSizeSqm.value = data.property.size_sqm ?? '';
            propRooms.value = data.property.room_count ? data.property.room_count.toFixed(1) : '';
            propPriceTotal.value = formatWithDots(data.property.price_total_huf ?? '');
            propPriceSqm.value = formatWithDots(data.property.price_per_sqm_huf ?? '');
            propLawyerPct.value = data.property.lawyer_fee_pct ?? '';
            propLawyerHuf.value = formatWithDots(data.property.lawyer_fee_huf ?? '');

            if (data.property.furnishing_cost_huf !== undefined) {
                propFurnishingHuf.value = formatWithDots(data.property.furnishing_cost_huf);
            }
            if (propOtherInfo) {
                propOtherInfo.value = data.property.other_info || "";
            }
        }

        if (data.loan) {
            loanDownPaymentPct.value = data.loan.down_payment_pct ?? '';
            loanDownPaymentHuf.value = formatWithDots(data.loan.down_payment_huf ?? '');
            rngDownPayment.value = Math.round(data.loan.down_payment_pct ?? '');
            loanAmountHuf.value = formatWithDots(data.loan.loan_amount_huf ?? '');
            loanTermYears.value = data.loan.loan_term_years ?? '';
            loanInterestPct.value = data.loan.interest_rate_annual_pct ?? '';
            loanOtherFeesHuf.value = formatWithDots(data.loan.other_fees_huf ?? '');
            loanMonthlyPayment.value = data.loan.monthly_payment_huf ? formatWithDots(data.loan.monthly_payment_huf) : '';

            btnTerms.forEach(btn => {
                btn.classList.toggle('active', btn.dataset.term === String(data.loan.loan_term_years));
            });

            if (loanOtherInfo) {
                loanOtherInfo.value = data.loan.other_info || "";
            }
        }

        if (data.rent) {
            if (data.rent.monthly_rent_huf !== undefined) {
                rentMonthlyHuf.value = formatWithDots(data.rent.monthly_rent_huf);
            }
            if (data.rent.monthly_utilities_huf !== undefined) {
                rentUtilitiesHuf.value = formatWithDots(data.rent.monthly_utilities_huf);
            }
            if (data.rent.security_deposit_months !== undefined && rentDepositMonths) {
                rentDepositMonths.value = data.rent.security_deposit_months;
            }
            if (rentOtherInfo) {
                rentOtherInfo.value = data.rent.other_info || "";
            }
        }

        if (data.investment) {
            const loadedGovBond = Boolean(data.investment.gov_bond_enabled);
            const loadedTbsz = loadedGovBond ? false : (data.investment.tbsz_enabled !== undefined ? Boolean(data.investment.tbsz_enabled) : true);
            if (chkGovBond) chkGovBond.checked = loadedGovBond;
            if (chkTbsz) chkTbsz.checked = loadedTbsz;

            const loadedReturn = data.investment.expected_return_annual_pct ?? DEFAULT_BASE_RETURN_PCT;
            setInvestmentReturnUI(loadedReturn);
            if (!loadedGovBond) {
                const parsedLoaded = parseFloat(loadedReturn);
                savedReturnBeforeGovBond = Number.isFinite(parsedLoaded) ? parsedLoaded : DEFAULT_BASE_RETURN_PCT;
            } else {
                savedReturnBeforeGovBond = DEFAULT_BASE_RETURN_PCT;
            }
            updateInvestmentTaxHelperText();
            
            if (data.investment.property_growth_pct !== undefined && rngPropGrowth) {
                rngPropGrowth.value = data.investment.property_growth_pct;
                lblPropGrowthBadge.textContent = `${parseFloat(rngPropGrowth.value).toFixed(1)}%`;
            }
            if (data.investment.rent_inflation_pct !== undefined && rngRentInflation) {
                rngRentInflation.value = data.investment.rent_inflation_pct;
                lblRentInflationBadge.textContent = `${parseFloat(rngRentInflation.value).toFixed(1)}%`;
            }

            if (invOtherInfo) {
                invOtherInfo.value = data.investment.other_info || "";
            }
            if (data.investment.simulation_years !== undefined) {
                const rngSimYears = document.getElementById('rngSimYears');
                const badgeSimYears = document.getElementById('badgeSimYears');
                if (rngSimYears) rngSimYears.value = data.investment.simulation_years;
                if (badgeSimYears) badgeSimYears.textContent = `${data.investment.simulation_years} év`;
                
                const dynamicYears = document.querySelectorAll('.dynamic-year');
                dynamicYears.forEach(el => el.textContent = data.investment.simulation_years);
            }
        }

        updateAiImpactButtonVisibility();
        runPythonCalculations();
    }

    function showAlert(title, message, type = 'success') {
        statusAlertTitle.textContent = title;
        statusAlertMessage.textContent = message;
        statusAlert.className = `alert alert-${type} alert-dismissible fade show mb-3 shadow-sm`;
        statusAlert.classList.remove('d-none');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    btnCloseAlert.addEventListener('click', () => {
        statusAlert.classList.add('d-none');
    });

    const btnRunSimulation = document.getElementById('btnRunSimulation');
    const resultsSection = document.getElementById('resultsSection');

    btnSaveTop.addEventListener('click', () => {
        const payload = collectFormData();
        if (!payload.property.price_total_huf || !payload.property.size_sqm || !payload.rent.monthly_rent_huf) {
            showAlert('Hiányzó adatok', 'Kérjük, töltsd ki a kötelező mezőket (ingatlan vételára, alapterülete, havi albérlet díja) a mentéshez!', 'danger');
            return;
        }

        const profileName = prompt("Add meg a mentendő profil nevét:", "Saját szimuláció");
        if (!profileName || profileName.trim() === "") return;
        saveInputsToServer(profileName.trim());
        const resultsTabBtn = document.getElementById('tab-btn-results');
        if (resultsTabBtn) {
            const tab = new bootstrap.Tab(resultsTabBtn);
            tab.show();
        }
    });
    
    if (btnRunSimulation) {
        btnRunSimulation.addEventListener('click', () => {
            const payload = collectFormData();
            if (!payload.property.price_total_huf || !payload.property.size_sqm || !payload.rent.monthly_rent_huf) {
                showAlert('Hiányzó adatok', 'Kérjük, töltsd ki a kötelező mezőket (ingatlan vételára, alapterülete, havi albérlet díja) a szimuláció indításához!', 'danger');
                return;
            }

            saveInputsToServer('Utolsó szimuláció', false);
            if (cardAiSummary) cardAiSummary.classList.remove('d-none');
            
            // Bootstrap Tab váltás JS-ből
            const resultsTabBtn = document.getElementById('tab-btn-results');
            if (resultsTabBtn) {
                const tab = new bootstrap.Tab(resultsTabBtn);
                tab.show();
            }
            
            // Finom görgetés a tetejére (mivel a tab váltás után a tartalom átrendeződik)
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    btnResetDefaults.addEventListener('click', async () => {
        if (confirm('Biztosan visszaállítod az eredeti alapértékeket?')) {
            try {
                await fetch('/api/inputs', { method: 'DELETE' });
            } catch (e) {
                console.error('Reset failed', e);
            }
            window.location.reload();
        }
    });

    const btnGenerateSummary = document.getElementById('btnGenerateSummary');
    const containerAiSummary = document.getElementById('containerAiSummary');
    const cardAiSummary = document.getElementById('cardAiSummary');

    if (btnGenerateSummary) {
        btnGenerateSummary.addEventListener('click', async () => {
            btnGenerateSummary.disabled = true;
            btnGenerateSummary.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Generálás...';
            containerAiSummary.innerHTML = '<div class="text-center py-3 text-muted"><div class="spinner-border text-info spinner-border-sm me-2"></div> AI elemzés készül...</div>';
            
            try {
                const payload = collectFormData();
                if (currentAiEvaluations) {
                    payload.ai_evaluations = currentAiEvaluations;
                }
                
                // 1. Calculate to get the latest simulation results
                const calcRes = await fetch('/api/calculate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                if (!calcRes.ok) throw new Error("Calculation failed");
                const calcData = await calcRes.json();
                
                // 2. Request the summary
                const sumRes = await fetch('/api/generate_summary', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        inputs: payload,
                        simulation: calcData.raw.simulation
                    })
                });
                
                if (!sumRes.ok) throw new Error("Summary generation failed");
                const sumData = await sumRes.json();
                
                containerAiSummary.innerHTML = `<p class="mb-0 text-dark" style="font-size: 0.95rem; line-height: 1.6;">${sumData.summary_text.replace(/\n/g, '<br>')}</p>`;
                
            } catch (err) {
                console.error(err);
                containerAiSummary.innerHTML = '<p class="text-danger mb-0">Hiba történt az összefoglaló generálása során.</p>';
            } finally {
                btnGenerateSummary.disabled = false;
                btnGenerateSummary.innerHTML = '<i class="bi bi-magic me-1"></i>Újragenerálás';
            }
        });
    }

    // --- ÚJ: AI Lokáció Elemzés ---
    const btnAnalyzeLocation = document.getElementById('btnAnalyzeLocation');
    const propAddress = document.getElementById('propAddress');
    const locationAiResult = document.getElementById('locationAiResult');

    if (btnAnalyzeLocation && propAddress) {
        btnAnalyzeLocation.addEventListener('click', async () => {
            const address = propAddress.value.trim();
            if (!address) {
                alert("Kérlek adj meg egy pontos címet az elemzéshez!");
                return;
            }
            
            const originalHtml = btnAnalyzeLocation.innerHTML;
            btnAnalyzeLocation.disabled = true;
            btnAnalyzeLocation.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Elemzés...';
            locationAiResult.classList.add('d-none');
            
            try {
                const res = await fetch('/api/analyze_location', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ address: address })
                });
                
                if (res.ok) {
                    const data = await res.json();
                    
                    // Update slider (Befektetés Tab)
                    if (data.recommended_growth_pct !== undefined) {
                        const growthSlider = document.getElementById('rngPropGrowth');
                        const growthBadge = document.getElementById('lblPropGrowthBadge');
                        if (growthSlider) {
                            growthSlider.value = data.recommended_growth_pct;
                            if (growthBadge) growthBadge.textContent = `${data.recommended_growth_pct}%`;
                        }
                    }
                    
                    // Display text
                    locationAiResult.classList.remove('d-none');
                    locationAiResult.classList.remove('alert-info', 'alert-danger');
                    locationAiResult.classList.add('alert-success');
                    
                    let catHtml = data.category ? `<strong><i class="bi bi-robot me-1"></i>Lokációs Szakértő (${data.category}):</strong><br>` : `<strong><i class="bi bi-robot me-1"></i>Lokációs Szakértő:</strong><br>`;
                    let confHtml = data.confidence_score ? `<span class="badge bg-secondary mt-2 ms-1">Magabiztosság: ${data.confidence_score}/10</span>` : '';
                    
                    locationAiResult.innerHTML = `
                        ${catHtml}
                        ${data.location_analysis || 'Sikeres elemzés.'}<br>
                        <span class="badge bg-success mt-2">Javasolt értéknövekedés: ${data.recommended_growth_pct}%</span>
                        ${confHtml}
                    `;
                    
                    triggerPythonCalculations();
                } else {
                    const errData = await res.json();
                    throw new Error(errData.message || 'Szerver hiba');
                }
            } catch (err) {
                console.error(err);
                locationAiResult.classList.remove('d-none');
                locationAiResult.classList.remove('alert-info', 'alert-success');
                locationAiResult.classList.add('alert-danger');
                locationAiResult.innerHTML = `<i class="bi bi-exclamation-triangle"></i> ${err.message || 'Hiba történt a lokáció elemzésekor.'}`;
            } finally {
                btnAnalyzeLocation.disabled = false;
                btnAnalyzeLocation.innerHTML = originalHtml;
            }
        });
    }

    // --- 9. Vagyonfelhalmozási Chart.js Rajzolás ---
    let lastSimulationData = null;
    let lastSensitivityData = null;
    let lastScenariosData = null;
    let lastCalculationRaw = null;
    let lastCalculationFmt = null;

    let wealthChartInstance = null;
    let simCheaperChartInstance = null;
    let cashflowChartInstance = null;
    let equityChartInstance = null;
    let deadMoneyChartInstance = null;
    let ltvChartInstance = null;
    let scenarioFanChartInstance = null;
    let currentScenarioChartMode = 'delta';
    let currentScenarioWeights = { base: 50, bull: 20, bear: 20, market_surge: 10 };
    
    // Frissítjük a grafikonokat, amikor átváltunk a tabra (Chart.js hidden hiba megelőzése)
    const resultsTabEl = document.getElementById('tab-btn-results');
    if (resultsTabEl) {
        resultsTabEl.addEventListener('shown.bs.tab', function (event) {
            if (wealthChartInstance) wealthChartInstance.resize();
            if (simCheaperChartInstance) simCheaperChartInstance.resize();
            if (cashflowChartInstance) cashflowChartInstance.resize();
            if (equityChartInstance) equityChartInstance.resize();
            if (deadMoneyChartInstance) deadMoneyChartInstance.resize();
            if (ltvChartInstance) ltvChartInstance.resize();
        });
    }

    const scenariosTabEl = document.getElementById('tab-btn-scenarios');
    if (scenariosTabEl) {
        scenariosTabEl.addEventListener('shown.bs.tab', function (event) {
            if (scenarioFanChartInstance) {
                scenarioFanChartInstance.resize();
                scenarioFanChartInstance.update();
            } else if (lastScenariosData) {
                const simYearsInput = document.getElementById('rngSimYears');
                const targetYear = simYearsInput ? parseInt(simYearsInput.value) : 30;
                renderScenarioFanChart(lastScenariosData, currentScenarioWeights, currentScenarioChartMode, targetYear);
            }
        });
    }

    const badgeBreakEven = document.getElementById('badgeBreakEven');

    function renderWealthChart(simulation) {
        lastSimulationData = simulation;
        if (!simulation || !simulation.trajectories) return;

        const summary = simulation.summary;
        const traj = simulation.trajectories;

        // Break-even badge frissítése
        if (badgeBreakEven) {
            if (summary.break_even_month) {
                badgeBreakEven.textContent = `Megtérülés: ${summary.break_even_year} év (${summary.break_even_month}. hónap)`;
                badgeBreakEven.className = "badge bg-success fs-6 py-2";
            } else {
                badgeBreakEven.textContent = "Bérlés (ETF) jobban megéri a 30. év végén is!";
                badgeBreakEven.className = "badge bg-danger fs-6 py-2";
            }
        }
        
        // --- ÚJ Mutatók Kártyáinak Frissítése ---
        const elRoe = document.getElementById('valRoe');
        if (elRoe && summary.cagr_equity_pct !== undefined) {
            elRoe.textContent = `${summary.cagr_equity_pct}%`;
        }
        
        const elPriceToRent = document.getElementById('valPriceToRent');
        if (elPriceToRent && summary.price_to_rent_ratio !== undefined) {
            elPriceToRent.textContent = summary.price_to_rent_ratio.toFixed(1);
        }
        
        const elGrossYield = document.getElementById('valGrossYield');
        if (elGrossYield && summary.gross_yield_pct !== undefined) {
            elGrossYield.textContent = `${summary.gross_yield_pct}%`;
        }
        
        const elRealBuy = document.getElementById('valRealBuy');
        if (elRealBuy && summary.terminal_real_buy_net_worth !== undefined) {
            elRealBuy.textContent = formatWithDots(summary.terminal_real_buy_net_worth) + ' Ft';
        }
        
        const elRealRent = document.getElementById('valRealRent');
        if (elRealRent && summary.terminal_real_rent_net_worth !== undefined) {
            elRealRent.textContent = formatWithDots(summary.terminal_real_rent_net_worth) + ' Ft';
        }

        const ctxWealth = document.getElementById('wealthChart');
        const ctxSimCheaper = document.getElementById('simCheaperChart');
        const ctxCashflow = document.getElementById('cashflowChart');
        const ctxEquity = document.getElementById('equityChart');
        const ctxDeadMoney = document.getElementById('deadMoneyChart');
        const ctxLtv = document.getElementById('ltvChart');

        // Pusztítsuk el a régi grafikonokat
        if (wealthChartInstance) wealthChartInstance.destroy();
        if (simCheaperChartInstance) simCheaperChartInstance.destroy();
        if (cashflowChartInstance) cashflowChartInstance.destroy();
        if (equityChartInstance) equityChartInstance.destroy();
        if (deadMoneyChartInstance) deadMoneyChartInstance.destroy();
        if (ltvChartInstance) ltvChartInstance.destroy();

        // Közös opciók
        const commonOptions = {
            responsive: true,
            maintainAspectRatio: false,
            animation: { duration: 0 }, // Kikapcsolja a pattogó animációt csúszkahúzáskor
            interaction: { mode: 'index', intersect: false },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return (context.dataset.label || '') + ': ' + formatHUF(context.parsed.y);
                        },
                        title: function(context) { return context[0].label + '. év'; }
                    }
                },
                legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 8 } }
            },
            scales: {
                x: { ticks: { maxTicksLimit: 15 } },
                y: { ticks: { callback: function(value) { return (value / 1000000).toFixed(0) + ' M Ft'; } } }
            }
        };

        // 1. Vagyon Chart
        if (ctxWealth) {
            wealthChartInstance = new Chart(ctxWealth, {
                type: 'line',
                data: {
                    labels: traj.year,
                    datasets: [
                        {
                            label: 'Saját Lakás (Nettó Vagyon)', data: traj.buy_net_worth,
                            borderColor: '#0d6efd', backgroundColor: 'rgba(13, 110, 253, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                        },
                        {
                            label: 'Bérlés + ETF (Nettó Vagyon)', data: traj.rent_net_worth,
                            borderColor: '#ffc107', backgroundColor: 'rgba(255, 193, 7, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                        },
                        {
                            label: 'Befektetési célú vásárlás (BTL)', data: traj.btl_net_worth,
                            borderColor: '#20c997', backgroundColor: 'rgba(32, 201, 151, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1, hidden: true
                        },
                        {
                            label: 'Saját Lakás (Reálvagyon)', data: traj.real_buy_net_worth,
                            borderColor: '#0dcaf0', backgroundColor: 'transparent',
                            borderWidth: 1.5, borderDash: [5, 5], pointRadius: 0, pointHitRadius: 10, fill: false, tension: 0.1, hidden: true
                        },
                        {
                            label: 'Bérlés + ETF (Reálvagyon)', data: traj.real_rent_net_worth,
                            borderColor: '#fd7e14', backgroundColor: 'transparent',
                            borderWidth: 1.5, borderDash: [5, 5], pointRadius: 0, pointHitRadius: 10, fill: false, tension: 0.1, hidden: true
                        }
                    ]
                },
                options: Object.assign({}, commonOptions, {
                    scales: {
                        x: commonOptions.scales.x,
                        y: Object.assign({}, commonOptions.scales.y, { title: { display: true, text: 'Nettó Vagyon (HUF)' } })
                    }
                })
            });
        }

        // ÚJ: Szimuláció Olcsóbb Chart (Költségelőny)
        if (ctxSimCheaper) {
            const rentAdvantageSim = traj.monthly_buy_outflow.map((buyCost, i) => {
                const diff = buyCost - traj.monthly_rent_outflow[i];
                return diff > 0 ? diff : 0;
            });
            const buyAdvantageSim = traj.monthly_rent_outflow.map((rentCost, i) => {
                const diff = rentCost - traj.monthly_buy_outflow[i];
                return diff > 0 ? diff : 0;
            });
            
            simCheaperChartInstance = new Chart(ctxSimCheaper, {
                type: 'bar',
                data: {
                    labels: traj.year,
                    datasets: [
                        {
                            label: 'Bérlés előnye (Havi Ft)',
                            data: rentAdvantageSim,
                            backgroundColor: 'rgba(25, 135, 84, 0.7)'
                        },
                        {
                            label: 'Saját lakás előnye (Havi Ft)',
                            data: buyAdvantageSim,
                            backgroundColor: 'rgba(13, 110, 253, 0.7)'
                        }
                    ]
                },
                options: Object.assign({}, commonOptions, {
                    scales: {
                        x: Object.assign({}, commonOptions.scales.x, { stacked: true }),
                        y: Object.assign({}, commonOptions.scales.y, { 
                            stacked: true,
                            ticks: {
                                callback: function(value) {
                                    if (value >= 1000000) return (value / 1000000).toFixed(0) + ' MFt';
                                    return formatHUF(value);
                                }
                            }
                        })
                    }
                })
            });
        }

        // 2. Cash-Flow Chart
        if (ctxCashflow) {
            cashflowChartInstance = new Chart(ctxCashflow, {
                type: 'line',
                data: {
                    labels: traj.year,
                    datasets: [
                        {
                            label: 'Tulajdonos havi kiadása (Törlesztő + Rezsi + Amortizáció)', data: traj.monthly_buy_outflow,
                            borderColor: '#dc3545', backgroundColor: 'transparent',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, tension: 0.1
                        },
                        {
                            label: 'Bérlő havi kiadása (Bérleti díj + Rezsi)', data: traj.monthly_rent_outflow,
                            borderColor: '#198754', backgroundColor: 'transparent',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, tension: 0.1
                        }
                    ]
                },
                options: Object.assign({}, commonOptions, {
                    scales: {
                        x: commonOptions.scales.x,
                        y: { ticks: { callback: function(value) { return formatWithDots(value) + ' Ft'; } } }
                    }
                })
            });
        }

        // 3. Equity vs Debt Chart
        if (ctxEquity) {
            equityChartInstance = new Chart(ctxEquity, {
                type: 'line',
                data: {
                    labels: traj.year,
                    datasets: [
                        {
                            label: 'Ingatlan Piaci Értéke', data: traj.property_market_value,
                            borderColor: '#0dcaf0', backgroundColor: 'rgba(13, 202, 240, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                        },
                        {
                            label: 'Fennálló Banki Tartozás', data: traj.remaining_loan_balance,
                            borderColor: '#dc3545', backgroundColor: 'rgba(220, 53, 69, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                        }
                    ]
                },
                options: Object.assign({}, commonOptions, {
                    scales: {
                        x: commonOptions.scales.x,
                        y: Object.assign({}, commonOptions.scales.y, { title: { display: true, text: 'HUF' } })
                    }
                })
            });
        }

        // 4. Dead Money Pie Chart
        if (ctxDeadMoney) {
            deadMoneyChartInstance = new Chart(ctxDeadMoney, {
                type: 'doughnut',
                data: {
                    labels: ['Saját lakás "Halott Pénz"', 'Bérlés "Halott Pénz"'],
                    datasets: [{
                        data: [summary.total_buy_dead_money, summary.total_rent_dead_money],
                        backgroundColor: ['#dc3545', '#ffc107'],
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: { duration: 0 },
                    plugins: {
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return ' ' + formatHUF(context.parsed);
                                }
                            }
                        },
                        legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 8 } }
                    }
                }
            });
        }
        
        // 5. LTV Chart
        if (ctxLtv) {
            ltvChartInstance = new Chart(ctxLtv, {
                type: 'line',
                data: {
                    labels: traj.year,
                    datasets: [
                        {
                            label: 'LTV (Loan-to-Value) %', 
                            data: traj.ltv.map(v => v * 100),
                            borderColor: '#6f42c1', backgroundColor: 'rgba(111, 66, 193, 0.1)',
                            borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: { duration: 0 },
                    interaction: { mode: 'index', intersect: false },
                    plugins: {
                        tooltip: {
                            callbacks: {
                                label: function(context) { return context.dataset.label + ': ' + context.parsed.y.toFixed(1) + '%'; },
                                title: function(context) { return context[0].label + '. év'; }
                            }
                        },
                        legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 8 } }
                    },
                    scales: {
                        x: { ticks: { maxTicksLimit: 15 } },
                        y: { ticks: { callback: function(value) { return value + '%'; } } }
                    }
                }
            });
        }
    }

    // --- Új: Heatmap Renderelése ---
    function renderHeatmap(sensitivity) {
        lastSensitivityData = sensitivity;
        const container = document.getElementById('heatmapContainer');
        if (!container || !sensitivity) return;
        
        const etfRates = sensitivity.etf_rates_pct;
        const propRates = sensitivity.property_growth_rates_pct;
        const matrix = sensitivity.wealth_difference_matrix;
        
        let html = '<div class="table-responsive"><table class="table table-sm table-bordered text-center align-middle" style="font-size: 0.85rem;">';
        
        // Fejléc
        html += '<thead class="table-light"><tr>';
        html += '<th><div class="small text-muted">Ingatlan drágulás \u2193</div><div class="small text-muted">ETF hozam \u2192</div></th>';
        etfRates.forEach(etf => {
            html += `<th class="fw-bold">${etf}%</th>`;
        });
        html += '</tr></thead><tbody>';
        
        // Sorok
        propRates.forEach((prop, i) => {
            html += `<tr><th class="table-light fw-bold text-nowrap">${prop}% / év</th>`;
            
            matrix[i].forEach(diff => {
                let bgColor, textColor, icon;
                if (diff > 0) {
                    // Saját lakás nyer (Zöld)
                    const intensity = Math.min(1, diff / 50000000);
                    bgColor = `rgba(25, 135, 84, ${0.1 + (intensity * 0.4)})`;
                    textColor = 'text-success';
                    icon = '<i class="bi bi-house-door-fill"></i>';
                } else {
                    // Bérlés nyer (Piros)
                    const intensity = Math.min(1, Math.abs(diff) / 50000000);
                    bgColor = `rgba(220, 53, 69, ${0.1 + (intensity * 0.4)})`;
                    textColor = 'text-danger';
                    icon = '<i class="bi bi-piggy-bank-fill"></i>';
                }
                
                const formattedDiff = formatWithDots(Math.abs(Math.round(diff / 1000000))) + ' M Ft';
                html += `<td style="background-color: ${bgColor};" class="${textColor} fw-bold" title="Különbség: ${formatWithDots(Math.round(diff))} Ft">`;
                html += `<div class="d-flex flex-column align-items-center justify-content-center"><span>${icon}</span><span>+${formattedDiff}</span></div>`;
                html += `</td>`;
            });
            html += '</tr>';
        });
        
        html += '</tbody></table></div>';
        
        // Jelmagyarázat
        html += `
            <div class="d-flex justify-content-center gap-4 mt-2 small text-muted">
                <div><i class="bi bi-house-door-fill text-success"></i> Saját lakás vagyona nagyobb</div>
                <div><i class="bi bi-piggy-bank-fill text-danger"></i> Bérlés + ETF vagyona nagyobb</div>
            </div>
        `;
        
        container.innerHTML = html;
    }

    // --- Új: Dinamikus AI Chat Asszisztens ---
    const btnChatOpen = document.getElementById('btnChatOpen');
    const aiChatWidget = document.getElementById('aiChatWidget');
    const btnChatClose = document.getElementById('btnChatClose');
    const chatWidgetHeader = document.getElementById('chatWidgetHeader');
    const chatInput = document.getElementById('chatInput');
    const btnChatSend = document.getElementById('btnChatSend');
    const chatMessages = document.getElementById('chatMessages');

    let chatHistory = [];

    if (btnChatOpen && aiChatWidget) {
        const toggleChat = (e) => {
            if (e) e.stopPropagation();
            if (aiChatWidget.style.display === 'none' || aiChatWidget.style.display === '') {
                aiChatWidget.style.display = 'flex';
                btnChatOpen.style.display = 'none';
                chatInput.focus();
            } else {
                aiChatWidget.style.display = 'none';
                btnChatOpen.style.display = 'block';
            }
        };

        btnChatOpen.addEventListener('click', toggleChat);
        btnChatClose.addEventListener('click', toggleChat);
        chatWidgetHeader.addEventListener('click', toggleChat);

        const addMessage = (text, sender) => {
            const isUser = sender === 'user';
            const align = isUser ? 'text-end' : 'text-start';
            const bgClass = isUser ? 'bg-primary text-white' : 'bg-white text-dark border';
            const msgHtml = `
                <div class="mb-2 ${align}">
                    <span class="d-inline-block ${bgClass} p-2 rounded shadow-sm small" style="max-width: 85%;">
                        ${text}
                    </span>
                </div>
            `;
            chatMessages.insertAdjacentHTML('beforeend', msgHtml);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        };

        const applyAiUpdates = (updates) => {
            if (!updates || Object.keys(updates).length === 0) return;
            
            let changed = false;
            try {
                if (updates.price_total_huf !== undefined) {
                    const el = document.getElementById('prop_price_total');
                    if (el) el.value = formatWithDots(updates.price_total_huf);
                    userCustomPrice = true;
                    changed = true;
                }
                if (updates.property_size_sqm !== undefined) {
                    const el = document.getElementById('prop_size_sqm');
                    if (el) el.value = updates.property_size_sqm;
                    changed = true;
                }
                if (updates.down_payment_pct !== undefined) {
                    const el1 = document.getElementById('loan_down_payment_pct');
                    const el2 = document.getElementById('rngDownPayment');
                    if (el1) el1.value = formatWithDots(updates.down_payment_pct);
                    if (el2) el2.value = updates.down_payment_pct;
                    changed = true;
                }
                if (updates.loan_term_years !== undefined) {
                    const el = document.getElementById('loan_term_years');
                    if (el) el.value = updates.loan_term_years;
                    document.querySelectorAll('.btn-term').forEach(btn => {
                        btn.classList.toggle('active', btn.dataset.term === String(updates.loan_term_years));
                    });
                    changed = true;
                }
                if (updates.interest_rate_annual_pct !== undefined) {
                    const el1 = document.getElementById('loan_interest_pct');
                    const el2 = document.getElementById('rngInterestRate');
                    if (el1) el1.value = formatWithDots(updates.interest_rate_annual_pct);
                    if (el2) el2.value = updates.interest_rate_annual_pct;
                    changed = true;
                }
            } catch (err) {
                console.error("Hiba az adatok frissítésekor:", err);
            }
            try {
                if (updates.monthly_rent_huf !== undefined) {
                    const el = document.getElementById('rent_monthly_huf');
                    if (el) el.value = formatWithDots(updates.monthly_rent_huf);
                    userCustomRent = true;
                    changed = true;
                }
                if (updates.expected_return_annual_pct !== undefined) {
                    const el1 = document.getElementById('inv_return_pct');
                    const el2 = document.getElementById('rngInvReturn');
                    const el3 = document.getElementById('lblInvReturnBadge');
                    if (el1) el1.value = updates.expected_return_annual_pct;
                    if (el2) el2.value = updates.expected_return_annual_pct;
                    if (el3) el3.textContent = `${updates.expected_return_annual_pct}%`;
                    changed = true;
                }
                if (updates.property_growth_pct !== undefined) {
                    const el1 = document.getElementById('rngPropGrowth');
                    const el2 = document.getElementById('lblPropGrowthBadge');
                    if (el1) el1.value = updates.property_growth_pct;
                    if (el2) el2.textContent = `${updates.property_growth_pct}%`;
                    changed = true;
                }
            } catch (err) {
                console.error("Hiba az adatok frissítésekor:", err);
            }

            if (changed) {
                triggerPythonCalculations();
            }
        };

        const sendMessage = async () => {
            const text = chatInput.value.trim();
            if (!text) return;

            addMessage(text, 'user');
            chatHistory.push({ role: 'user', content: text });
            chatInput.value = '';
            
            // Show typing indicator
            const typingId = 'typing-' + Date.now();
            chatMessages.insertAdjacentHTML('beforeend', `
                <div class="mb-2 text-start" id="${typingId}">
                    <span class="d-inline-block bg-white p-2 rounded shadow-sm small text-muted border">
                        <span class="spinner-grow spinner-grow-sm" role="status"></span> Gépel...
                    </span>
                </div>
            `);
            chatMessages.scrollTop = chatMessages.scrollHeight;

            try {
                const currentParams = collectFormData();
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message: text,
                        history: chatHistory,
                        current_params: currentParams
                    })
                });

                document.getElementById(typingId).remove();

                if (response.ok) {
                    const data = await response.json();
                    
                    if (data.updates && Object.keys(data.updates).length > 0) {
                        applyAiUpdates(data.updates);
                    }
                    
                    if (data.text) {
                        addMessage(data.text, 'model');
                        chatHistory.push({ role: 'model', content: data.text });
                    }
                } else {
                    addMessage('Hiba történt a szerver elérésekor.', 'model');
                }
            } catch (err) {
                document.getElementById(typingId).remove();
                addMessage('Hálózati hiba.', 'model');
                console.error(err);
            }
        };

        btnChatSend.addEventListener('click', sendMessage);
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    }

    // Kezdeti indítás
    loadInputsFromServer();
    runPythonCalculations();

    // --- 9. Historikus Eredmények Kezelése ---
    const rngHistoricalYear = document.getElementById('rngHistoricalYear');
    const badgeHistoricalYear = document.getElementById('badgeHistoricalYear');
    const valHistInitial = document.getElementById('valHistInitial');
    const valHistSp500 = document.getElementById('valHistSp500');
    const valHistRe = document.getElementById('valHistRe');
    const valHistSpCagr = document.getElementById('valHistSpCagr');
    const valHistReCagr = document.getElementById('valHistReCagr');
    const valHistBond = document.getElementById('valHistBond');
    const valHistReIrr = document.getElementById('valHistReIrr');
    const valHistSpIrr = document.getElementById('valHistSpIrr');
    const valHistBondIrr = document.getElementById('valHistBondIrr');
    const valHistBondCagr = document.getElementById('valHistBondCagr');
    const chkHistUseRates = document.getElementById('chkHistUseRates');
    const chkHistAcquisitionCosts = document.getElementById('chkHistAcquisitionCosts');
    const chkHistFxHedged = document.getElementById('chkHistFxHedged');
    const attrSpUsd = document.getElementById('attrSpUsd');
    const attrFx = document.getElementById('attrFx');
    const attrDiv = document.getElementById('attrDiv');
    const attrTotal = document.getElementById('attrTotal');
    
    let historicalChartInstance = null;
    let histCheaperChartInstance = null;
    let histCashflowChartInstance = null;
    let histDeadMoneyChartInstance = null;
    let histLtvChartInstance = null;
    let histEquityChartInstance = null;

    async function fetchAndRenderHistorical() {
        const startYear = parseInt(rngHistoricalYear.value);
        const city = document.getElementById('prop_city').value || 'Budapest';
        const district = document.getElementById('prop_district').value || 'XI. kerület';
        const currentPrice = parseCleanNumber(document.getElementById('prop_price_total').value);
        const downPaymentPct = parseFloat(document.getElementById('loan_down_payment_pct').value) || 20;
        const loanInterestPct = parseFloat(document.getElementById('loan_interest_pct').value) || 6.5;
        const loanTermYears = parseInt(document.getElementById('loan_term_years').value) || 20;
        const currentRent = parseCleanNumber(document.getElementById('rent_monthly_huf').value) || 200000;
        const currentUtils = parseCleanNumber(document.getElementById('rent_utilities_huf').value) || 30000;
        const depositMonths = rentDepositMonths ? parseFloat(rentDepositMonths.value || 0) : 2.0;
        const govBondEnabled = chkGovBond ? chkGovBond.checked : false;
        const tbszEnabled = govBondEnabled ? false : (chkTbsz ? chkTbsz.checked : true);
        const useHistRates = chkHistUseRates ? chkHistUseRates.checked : false;
        const includeAcqCosts = chkHistAcquisitionCosts ? chkHistAcquisitionCosts.checked : false;
        const fxHedged = chkHistFxHedged ? chkHistFxHedged.checked : false;

        try {
            const response = await fetch('/api/historical_simulation', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    start_year: startYear,
                    city: city,
                    district: district,
                    current_property_value_huf: currentPrice,
                    down_payment_pct: downPaymentPct,
                    loan_interest_pct: loanInterestPct,
                    loan_term_years: loanTermYears,
                    current_rent_huf: currentRent,
                    current_utilities_huf: currentUtils,
                    security_deposit_months: depositMonths,
                    tbsz_enabled: tbszEnabled,
                    gov_bond_enabled: govBondEnabled,
                    use_historical_rates: useHistRates,
                    include_acquisition_costs: includeAcqCosts,
                    acquisition_cost_pct: 5.0,
                    fx_hedged: fxHedged
                })
            });

            if (!response.ok) return;
            const res = await response.json();
            if(res.status !== 'success') return;
            
            const data = res.data;
            const kpi = data.kpi;

            // UI Frissítés
            valHistInitial.textContent = formatHUF(data.initial_capital_huf);
            valHistSp500.textContent = formatHUF(kpi.final_sp_value);
            valHistRe.textContent = formatHUF(kpi.final_re_value);
            valHistSpCagr.textContent = kpi.sp_cagr_pct.toFixed(1) + '%';
            valHistReCagr.textContent = kpi.re_cagr_pct.toFixed(1) + '%';

            if (valHistBond && kpi.final_allampapir_value !== undefined) {
                valHistBond.textContent = formatHUF(kpi.final_allampapir_value);
            }
            if (valHistReIrr && kpi.re_irr_pct !== undefined) {
                valHistReIrr.textContent = kpi.re_irr_pct.toFixed(1) + '%';
            }
            if (valHistSpIrr && kpi.sp_irr_pct !== undefined) {
                valHistSpIrr.textContent = kpi.sp_irr_pct.toFixed(1) + '%';
            }
            if (valHistBondIrr && kpi.allampapir_irr_pct !== undefined) {
                valHistBondIrr.textContent = kpi.allampapir_irr_pct.toFixed(1) + '%';
            }
            if (valHistBondCagr && kpi.allampapir_cagr_pct !== undefined) {
                valHistBondCagr.textContent = kpi.allampapir_cagr_pct.toFixed(1) + '%';
            }

            // Devizahatás forrásbontás megjelenítése (Idea 4)
            if (kpi.currency_attribution) {
                const ca = kpi.currency_attribution;
                if (attrSpUsd) attrSpUsd.textContent = (ca.usd_price_gain_pct >= 0 ? '+' : '') + ca.usd_price_gain_pct.toFixed(1) + '%';
                if (attrFx) attrFx.textContent = (ca.fx_gain_pct >= 0 ? '+' : '') + ca.fx_gain_pct.toFixed(1) + '%';
                if (attrDiv) attrDiv.textContent = '+' + ca.dividend_est_gain_pct.toFixed(1) + '%';
                if (attrTotal) attrTotal.textContent = (ca.total_unhedged_market_growth_pct >= 0 ? '+' : '') + ca.total_unhedged_market_growth_pct.toFixed(1) + '%';
            }

            document.querySelectorAll('.dyn-start-year').forEach(el => el.textContent = startYear);
            document.querySelectorAll('.dyn-location').forEach(el => el.textContent = data.location_used);

            // Chart.js Rajzolás
            const ctx = document.getElementById('historicalChart');
            if(!ctx) return;
            
            if (historicalChartInstance) {
                historicalChartInstance.destroy();
            }

            const spLabel = fxHedged ? 'Bérlés (S&P 500 Devizafedezett)' : 'Bérlés (S&P 500 Részvény)';

            const chartDatasets = [
                {
                    label: 'Saját Lakás (Nettó Vagyon)',
                    data: data.real_estate_values,
                    borderColor: '#0d6efd',
                    backgroundColor: 'rgba(13, 110, 253, 0.1)',
                    borderWidth: 2.5,
                    tension: 0.3,
                    fill: true
                },
                {
                    label: spLabel,
                    data: data.sp500_values,
                    borderColor: '#198754',
                    backgroundColor: 'rgba(25, 135, 84, 0.1)',
                    borderWidth: 2.5,
                    tension: 0.3,
                    fill: true
                }
            ];

            if (data.allampapir_values && data.allampapir_values.length > 0) {
                chartDatasets.push({
                    label: 'Bérlés (Magyar Állampapír / PMÁP)',
                    data: data.allampapir_values,
                    borderColor: '#6f42c1',
                    backgroundColor: 'rgba(111, 66, 193, 0.08)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true
                });
            }

            historicalChartInstance = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.timeline,
                    datasets: chartDatasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return context.dataset.label + ': ' + formatHUF(context.raw);
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            ticks: {
                                callback: function(value) {
                                    if (value >= 1000000) return (value / 1000000).toFixed(0) + ' MFt';
                                    return formatHUF(value);
                                }
                            }
                        }
                    }
                }
            });

            // ÚJ: Olcsóbb Chart (Költségelőny)
            const ctxHistCheaper = document.getElementById('histCheaperChart');
            if (histCheaperChartInstance) histCheaperChartInstance.destroy();
            if (ctxHistCheaper) {
                const rentAdvantage = data.buy_cashflows.map((buyCost, i) => {
                    const diff = buyCost - data.rent_cashflows[i];
                    return diff > 0 ? diff : 0;
                });
                const buyAdvantage = data.rent_cashflows.map((rentCost, i) => {
                    const diff = rentCost - data.buy_cashflows[i];
                    return diff > 0 ? diff : 0;
                });
                
                histCheaperChartInstance = new Chart(ctxHistCheaper, {
                    type: 'bar',
                    data: {
                        labels: data.timeline,
                        datasets: [
                            {
                                label: 'Bérlés előnye (Ft)',
                                data: rentAdvantage,
                                backgroundColor: 'rgba(25, 135, 84, 0.7)'
                            },
                            {
                                label: 'Saját lakás előnye (Ft)',
                                data: buyAdvantage,
                                backgroundColor: 'rgba(13, 110, 253, 0.7)'
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            x: { stacked: true },
                            y: { 
                                stacked: true,
                                ticks: {
                                    callback: function(value) {
                                        if (value >= 1000000) return (value / 1000000).toFixed(0) + ' MFt';
                                        return formatHUF(value);
                                    }
                                }
                            }
                        },
                        plugins: { tooltip: { callbacks: { label: function(c) { return c.dataset.label + ': ' + formatHUF(c.raw); } } } }
                    }
                });
            }

            // 1. Cashflow Chart
            const ctxHistCashflow = document.getElementById('histCashflowChart');
            if (histCashflowChartInstance) histCashflowChartInstance.destroy();
            if (ctxHistCashflow) {
                histCashflowChartInstance = new Chart(ctxHistCashflow, {
                    type: 'bar',
                    data: {
                        labels: data.timeline,
                        datasets: [
                            {
                                label: 'Bérlés Havi Cash-flow (Ft)',
                                data: data.rent_cashflows,
                                backgroundColor: 'rgba(25, 135, 84, 0.7)'
                            },
                            {
                                label: 'Saját Lakás Havi Cash-flow (Ft)',
                                data: data.buy_cashflows,
                                backgroundColor: 'rgba(13, 110, 253, 0.7)'
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { tooltip: { callbacks: { label: function(c) { return c.dataset.label + ': ' + formatHUF(c.raw); } } } }
                    }
                });
            }

            // 2. Equity Chart
            const ctxHistEquity = document.getElementById('histEquityChart');
            if (histEquityChartInstance) histEquityChartInstance.destroy();
            if (ctxHistEquity) {
                histEquityChartInstance = new Chart(ctxHistEquity, {
                    type: 'line',
                    data: {
                        labels: data.timeline,
                        datasets: [
                            {
                                label: 'Ingatlan Piaci Értéke (HUF)',
                                data: data.property_market_values,
                                borderColor: '#0dcaf0',
                                backgroundColor: 'rgba(13, 202, 240, 0.1)',
                                borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                            },
                            {
                                label: 'Fennálló Banki Tartozás (HUF)',
                                data: data.loan_balances,
                                borderColor: '#dc3545',
                                backgroundColor: 'rgba(220, 53, 69, 0.1)',
                                borderWidth: 2, pointRadius: 0, pointHitRadius: 10, fill: true, tension: 0.1
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { tooltip: { callbacks: { label: function(c) { return c.dataset.label + ': ' + formatHUF(c.raw); } } } }
                    }
                });
            }

            // 3. Dead Money Chart (Line)
            const ctxHistDeadMoney = document.getElementById('histDeadMoneyChart');
            if (histDeadMoneyChartInstance) histDeadMoneyChartInstance.destroy();
            if (ctxHistDeadMoney) {
                histDeadMoneyChartInstance = new Chart(ctxHistDeadMoney, {
                    type: 'line',
                    data: {
                        labels: data.timeline,
                        datasets: [
                            {
                                label: 'Bérlés Halmozott Költségek (Bérleti díj + Rezsi)',
                                data: data.dead_money_rent,
                                borderColor: '#dc3545',
                                backgroundColor: 'rgba(220, 53, 69, 0.1)',
                                tension: 0.3,
                                fill: true
                            },
                            {
                                label: 'Saját Lakás Halmozott Költségek (Kamat + Karbantartás)',
                                data: data.dead_money_buy,
                                borderColor: '#ffc107',
                                backgroundColor: 'rgba(255, 193, 7, 0.1)',
                                tension: 0.3,
                                fill: true
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { tooltip: { callbacks: { label: function(c) { return c.dataset.label + ': ' + formatHUF(c.raw); } } } }
                    }
                });
            }

            // 3. LTV Chart
            const ctxHistLtv = document.getElementById('histLtvChart');
            if (histLtvChartInstance) histLtvChartInstance.destroy();
            if (ctxHistLtv) {
                histLtvChartInstance = new Chart(ctxHistLtv, {
                    type: 'line',
                    data: {
                        labels: data.timeline,
                        datasets: [{
                            label: 'LTV (%)',
                            data: data.ltv_values,
                            borderColor: '#fd7e14',
                            backgroundColor: 'rgba(253, 126, 20, 0.1)',
                            tension: 0.3,
                            fill: true
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { tooltip: { callbacks: { label: function(c) { return c.dataset.label + ': ' + c.raw.toFixed(1) + '%'; } } } }
                    }
                });
            }

        } catch (err) {
            console.error("Hiba a historikus adatok lekérésekor:", err);
        }
    }

    // --- Historikus Ciklus- és Időtáv-elemzés (Rolling Windows - Idea 3) ---
    let currentRollingYears = 10;

    async function fetchAndRenderRollingWindows(holdingYears = 10) {
        currentRollingYears = holdingYears;
        const labelRollingHorizon = document.getElementById('labelRollingHorizon');
        if (labelRollingHorizon) labelRollingHorizon.textContent = holdingYears;

        const city = document.getElementById('prop_city').value || 'Budapest';
        const district = document.getElementById('prop_district').value || 'XI. kerület';
        const currentPrice = parseCleanNumber(document.getElementById('prop_price_total').value);
        const downPaymentPct = parseFloat(document.getElementById('loan_down_payment_pct').value) || 20;
        const loanInterestPct = parseFloat(document.getElementById('loan_interest_pct').value) || 6.5;
        const loanTermYears = parseInt(document.getElementById('loan_term_years').value) || 20;
        const currentRent = parseCleanNumber(document.getElementById('rent_monthly_huf').value) || 200000;
        const currentUtils = parseCleanNumber(document.getElementById('rent_utilities_huf').value) || 30000;
        const depositMonths = rentDepositMonths ? parseFloat(rentDepositMonths.value || 0) : 2.0;
        const govBondEnabled = chkGovBond ? chkGovBond.checked : false;
        const tbszEnabled = govBondEnabled ? false : (chkTbsz ? chkTbsz.checked : true);
        const useHistRates = chkHistUseRates ? chkHistUseRates.checked : false;
        const includeAcqCosts = chkHistAcquisitionCosts ? chkHistAcquisitionCosts.checked : false;
        const fxHedged = chkHistFxHedged ? chkHistFxHedged.checked : false;

        const tbody = document.getElementById('tbodyRollingWindows');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted py-3"><div class="spinner-border spinner-border-sm text-primary me-2"></div> Rolling ciklusok számítása...</td></tr>';
        }

        try {
            const response = await fetch('/api/historical_rolling_windows', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    city: city,
                    district: district,
                    current_property_value_huf: currentPrice,
                    holding_years: holdingYears,
                    down_payment_pct: downPaymentPct,
                    loan_interest_pct: loanInterestPct,
                    loan_term_years: loanTermYears,
                    current_rent_huf: currentRent,
                    current_utilities_huf: currentUtils,
                    security_deposit_months: depositMonths,
                    tbsz_enabled: tbszEnabled,
                    gov_bond_enabled: govBondEnabled,
                    use_historical_rates: useHistRates,
                    include_acquisition_costs: includeAcqCosts,
                    acquisition_cost_pct: 5.0,
                    fx_hedged: fxHedged
                })
            });

            if (!response.ok) return;
            const res = await response.json();
            if (res.status !== 'success') return;

            const data = res.data;
            const stats = data.stats;

            // UI Stat Kártyák
            const badgeReWinRate = document.getElementById('badgeReWinRate');
            const valReWins = document.getElementById('valReWins');
            const valAvgReIrr = document.getElementById('valAvgReIrr');

            const badgeSpWinRate = document.getElementById('badgeSpWinRate');
            const valSpWins = document.getElementById('valSpWins');
            const valAvgSpIrr = document.getElementById('valAvgSpIrr');

            const badgeBondWinRate = document.getElementById('badgeBondWinRate');
            const valBondWins = document.getElementById('valBondWins');
            const valAvgBondIrr = document.getElementById('valAvgBondIrr');

            if (badgeReWinRate) badgeReWinRate.textContent = stats.re_win_rate_pct.toFixed(1) + '%';
            if (valReWins) valReWins.textContent = stats.re_wins + ' / ' + data.total_windows + ' ciklus';
            if (valAvgReIrr) valAvgReIrr.textContent = stats.avg_re_irr_pct.toFixed(1) + '%';

            if (badgeSpWinRate) badgeSpWinRate.textContent = stats.sp_win_rate_pct.toFixed(1) + '%';
            if (valSpWins) valSpWins.textContent = stats.sp_wins + ' / ' + data.total_windows + ' ciklus';
            if (valAvgSpIrr) valAvgSpIrr.textContent = stats.avg_sp_irr_pct.toFixed(1) + '%';

            if (badgeBondWinRate) badgeBondWinRate.textContent = stats.bond_win_rate_pct.toFixed(1) + '%';
            if (valBondWins) valBondWins.textContent = stats.bond_wins + ' / ' + data.total_windows + ' ciklus';
            if (valAvgBondIrr) valAvgBondIrr.textContent = stats.avg_bond_irr_pct.toFixed(1) + '%';

            // Táblázat sorainak generálása
            if (tbody) {
                tbody.innerHTML = '';
                data.windows.forEach(w => {
                    const tr = document.createElement('tr');

                    let badgeHtml = '';
                    if (w.winner === 'Ingatlan') {
                        badgeHtml = '<span class="badge bg-primary px-2 py-1"><i class="bi bi-house-door-fill me-1"></i>Ingatlan</span>';
                    } else if (w.winner === 'S&P 500') {
                        badgeHtml = '<span class="badge bg-success px-2 py-1"><i class="bi bi-graph-up-arrow me-1"></i>S&P 500</span>';
                    } else {
                        badgeHtml = '<span class="badge text-white px-2 py-1" style="background-color: #6f42c1;"><i class="bi bi-shield-shaded me-1"></i>Állampapír</span>';
                    }

                    const deltaFormatted = formatSignedHuf(w.re_sp_delta);
                    const deltaClass = w.re_sp_delta >= 0 ? 'text-primary fw-bold' : 'text-success fw-bold';

                    tr.innerHTML = `
                        <td class="fw-bold">${w.label}</td>
                        <td class="text-center">${badgeHtml}</td>
                        <td class="text-end">${formatHUF(w.re_final)} <br><span class="text-muted" style="font-size:0.75rem;">IRR: ${w.re_irr.toFixed(1)}%</span></td>
                        <td class="text-end">${formatHUF(w.sp_final)} <br><span class="text-muted" style="font-size:0.75rem;">IRR: ${w.sp_irr.toFixed(1)}%</span></td>
                        <td class="text-end">${formatHUF(w.bond_final)} <br><span class="text-muted" style="font-size:0.75rem;">IRR: ${w.bond_irr.toFixed(1)}%</span></td>
                        <td class="text-end ${deltaClass}">${deltaFormatted}</td>
                    `;
                    tbody.appendChild(tr);
                });
            }

        } catch (err) {
            console.error("Hiba a rolling adatok lekérésekor:", err);
            if (tbody) {
                tbody.innerHTML = '<tr><td colspan="6" class="text-center text-danger py-3">Hiba történt a rolling adatok betöltésekor.</td></tr>';
            }
        }
    }

    if (rngHistoricalYear) {
        rngHistoricalYear.addEventListener('input', (e) => {
            badgeHistoricalYear.textContent = e.target.value;
        });
        rngHistoricalYear.addEventListener('change', () => {
            fetchAndRenderHistorical();
            fetchAndRenderRollingWindows(currentRollingYears);
        });
    }

    if (chkHistUseRates) {
        chkHistUseRates.addEventListener('change', () => {
            fetchAndRenderHistorical();
            fetchAndRenderRollingWindows(currentRollingYears);
        });
    }

    if (chkHistAcquisitionCosts) {
        chkHistAcquisitionCosts.addEventListener('change', () => {
            fetchAndRenderHistorical();
            fetchAndRenderRollingWindows(currentRollingYears);
        });
    }

    if (chkHistFxHedged) {
        chkHistFxHedged.addEventListener('change', () => {
            fetchAndRenderHistorical();
            fetchAndRenderRollingWindows(currentRollingYears);
        });
    }

    // Rolling időtáv gombok eseménykezelése
    document.querySelectorAll('.btn-rolling-horizon').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.btn-rolling-horizon').forEach(b => {
                b.classList.remove('active', 'btn-primary');
                b.classList.add('btn-outline-primary');
            });
            btn.classList.remove('btn-outline-primary');
            btn.classList.add('active', 'btn-primary');
            const years = parseInt(btn.dataset.years) || 10;
            fetchAndRenderRollingWindows(years);
        });
    });
    
    // Frissítés tab váltáskor is, ha a historical tab aktív
    const tabBtnHistorical = document.getElementById('tab-btn-historical');
    if(tabBtnHistorical) {
        tabBtnHistorical.addEventListener('shown.bs.tab', () => {
            fetchAndRenderHistorical();
            fetchAndRenderRollingWindows(currentRollingYears);
        });
    }

    // ==========================================
    // 7. TÖRTÉNELMI VÁLSÁG STRESSZTESZTEK (Tab 3)
    // ==========================================
    let currentCrisisId = 'crisis_2008';
    let crisisReplayChartInstance = null;

    const chkCrisisLoanFixed = document.getElementById('chkCrisisLoanFixed');
    const crisisButtons = document.querySelectorAll('#crisisButtonGroup button');

    async function fetchAndRenderCrisisReplay(crisisId = currentCrisisId) {
        currentCrisisId = crisisId;
        const propPriceVal = parseCleanNumber(propPriceTotal ? propPriceTotal.value : 80600000);
        const downPctVal = parseCleanNumber(loanDownPaymentPct ? loanDownPaymentPct.value : 25) / 100.0;
        const loanRateVal = parseCleanNumber(loanInterestPct ? loanInterestPct.value : 6.5) / 100.0;
        const loanTermVal = parseInt(loanTermYears ? loanTermYears.value : 20) || 20;
        const rentVal = parseCleanNumber(rentMonthlyHuf ? rentMonthlyHuf.value : 270000);
        const utilsVal = parseCleanNumber(rentUtilitiesHuf ? rentUtilitiesHuf.value : 34000);
        const depositMonths = rentDepositMonths ? parseFloat(rentDepositMonths.value || 0) : 2.0;
        const furnishVal = parseCleanNumber(propFurnishingHuf ? propFurnishingHuf.value : 2800000);
        const isFixed = chkCrisisLoanFixed ? chkCrisisLoanFixed.checked : true;

        const payload = {
            crisis_id: crisisId,
            property_val_0: propPriceVal,
            down_payment_ratio: downPctVal,
            loan_annual_rate: loanRateVal,
            loan_term_years: loanTermVal,
            initial_rent_monthly: rentVal,
            common_cost_monthly: utilsVal,
            security_deposit_months: depositMonths,
            renovation_initial: furnishVal,
            is_loan_fixed: isFixed
        };

        try {
            const res = await fetch('/api/crisis_replay', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (!res.ok) return;
            const json = await res.json();
            const data = json.data;
            renderCrisisReplayUI(data);
        } catch (err) {
            console.error("Hiba a válság stresszteszt futtatásakor:", err);
        }
    }

    function renderCrisisReplayUI(data) {
        if (!data) return;
        const m = data.metrics;
        const traj = data.trajectories;

        const lblCrisisTitle = document.getElementById('lblCrisisTitle');
        const lblCrisisDesc = document.getElementById('lblCrisisDesc');
        const badgeCrisisPeriod = document.getElementById('badgeCrisisPeriod');
        const badgeCrisisTimeline = document.getElementById('badgeCrisisTimeline');
        const txtCrisisTakeaway = document.getElementById('txtCrisisTakeaway');

        if (lblCrisisTitle) lblCrisisTitle.textContent = data.name;
        if (lblCrisisDesc) lblCrisisDesc.textContent = data.description;
        if (badgeCrisisPeriod) {
            badgeCrisisPeriod.textContent = data.period;
            badgeCrisisPeriod.className = `badge ${data.badge} mb-1`;
        }
        if (badgeCrisisTimeline) badgeCrisisTimeline.textContent = `Válság időtartam: ${data.duration_years} év`;
        if (txtCrisisTakeaway) txtCrisisTakeaway.textContent = data.economic_takeaway;

        // KPI kártyák
        const valCrisisDelta = document.getElementById('valCrisisDelta');
        const badgeCrisisWinner = document.getElementById('badgeCrisisWinner');
        const valCrisisBuyDd = document.getElementById('valCrisisBuyDd');
        const valCrisisRentDd = document.getElementById('valCrisisRentDd');
        const valCrisisRealBuy = document.getElementById('valCrisisRealBuy');
        const valCrisisRealRent = document.getElementById('valCrisisRealRent');

        if (valCrisisDelta) valCrisisDelta.textContent = formatSignedHuf(m.wealth_delta);
        if (badgeCrisisWinner) {
            badgeCrisisWinner.textContent = m.winner;
            badgeCrisisWinner.className = m.winner_badge;
        }
        if (valCrisisBuyDd) valCrisisBuyDd.textContent = `-${m.max_buy_drawdown_pct}%`;
        if (valCrisisRentDd) valCrisisRentDd.textContent = `-${m.max_rent_drawdown_pct}%`;
        if (valCrisisRealBuy) valCrisisRealBuy.textContent = m.formatted_real_buy_wealth;
        if (valCrisisRealRent) valCrisisRealRent.textContent = `Bérlő reálvagyon: ${m.formatted_real_rent_wealth}`;

        // Chart.js renderelés
        const ctx = document.getElementById('crisisReplayChart');
        if (!ctx) return;

        if (crisisReplayChartInstance) {
            crisisReplayChartInstance.destroy();
        }

        crisisReplayChartInstance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: traj.timeline.map(yr => yr === 0 ? 'Indulás' : `${yr}. év`),
                datasets: [
                    {
                        label: 'Saját Lakás (Válság alatt)',
                        data: traj.crisis_buy_wealth,
                        borderColor: '#0d6efd',
                        backgroundColor: 'rgba(13, 110, 253, 0.15)',
                        borderWidth: 3,
                        tension: 0.25,
                        fill: false
                    },
                    {
                        label: 'Bérlés & Befektetés (Válság alatt)',
                        data: traj.crisis_rent_wealth,
                        borderColor: '#198754',
                        backgroundColor: 'rgba(25, 135, 84, 0.15)',
                        borderWidth: 3,
                        tension: 0.25,
                        fill: false
                    },
                    {
                        label: 'Saját Lakás (Normál alappálya)',
                        data: traj.baseline_buy_wealth,
                        borderColor: '#6c757d',
                        borderDash: [5, 5],
                        borderWidth: 1.5,
                        pointRadius: 2,
                        tension: 0.25,
                        fill: false
                    },
                    {
                        label: 'Bérlés & Befektetés (Normál alappálya)',
                        data: traj.baseline_rent_wealth,
                        borderColor: '#20c997',
                        borderDash: [5, 5],
                        borderWidth: 1.5,
                        pointRadius: 2,
                        tension: 0.25,
                        fill: false
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top' },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `${context.dataset.label}: ${formatHUF(context.parsed.y)}`;
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        ticks: {
                            callback: function(val) {
                                return (val / 1000000).toFixed(0) + ' M Ft';
                            }
                        }
                    }
                }
            }
        });
    }

    if (crisisButtons && crisisButtons.length > 0) {
        crisisButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                crisisButtons.forEach(b => {
                    b.classList.remove('active');
                });
                btn.classList.add('active');
                const crisisId = btn.dataset.crisis || 'crisis_2008';
                fetchAndRenderCrisisReplay(crisisId);
            });
        });
    }

    if (chkCrisisLoanFixed) {
        chkCrisisLoanFixed.addEventListener('change', () => {
            fetchAndRenderCrisisReplay(currentCrisisId);
        });
    }

    // ==========================================
    // 8. MNB HITELKÉPESSÉG & JTM DASHBOARD (Tab 5)
    // ==========================================
    let jtmDistributionChartInstance = null;
    let jtmIncomeSensitivityChartInstance = null;

    const jtmNetIncome = document.getElementById('jtm_net_income');
    const rngJtmNetIncome = document.getElementById('rngJtmNetIncome');
    const lblJtmNetIncomeBadge = document.getElementById('lblJtmNetIncomeBadge');
    const jtmExistingLoans = document.getElementById('jtm_existing_loans');
    const jtmCreditCards = document.getElementById('jtm_credit_cards');
    const jtmPropertyPrice = document.getElementById('jtm_property_price');
    const jtmLoanAmount = document.getElementById('jtm_loan_amount');
    const jtmInterestRate = document.getElementById('jtm_interest_rate');
    const jtmLoanTerm = document.getElementById('jtm_loan_term');
    const jtmInterestPeriod = document.getElementById('jtm_interest_period');
    const jtmChkFirstBuyer = document.getElementById('jtm_chk_first_buyer');
    const jtmChkGreen = document.getElementById('jtm_chk_green');
    const btnRecalculateJtm = document.getElementById('btnRecalculateJtm');
    const btnSyncFromSimulation = document.getElementById('btnSyncFromSimulation');

    // Formázott bevitel kezelése a JTM mezőkre
    [jtmNetIncome, jtmExistingLoans, jtmCreditCards, jtmPropertyPrice, jtmLoanAmount].forEach(inp => {
        if (!inp) return;
        inp.addEventListener('input', (e) => {
            const formatted = formatWithDots(e.target.value);
            e.target.value = formatted;
        });
    });

    if (rngJtmNetIncome && jtmNetIncome && lblJtmNetIncomeBadge) {
        rngJtmNetIncome.addEventListener('input', (e) => {
            jtmNetIncome.value = formatWithDots(e.target.value);
            lblJtmNetIncomeBadge.textContent = formatHUF(e.target.value);
        });
        rngJtmNetIncome.addEventListener('change', fetchCreditworthiness);

        jtmNetIncome.addEventListener('input', (e) => {
            const val = parseCleanNumber(e.target.value);
            rngJtmNetIncome.value = Math.min(3000000, Math.max(300000, val));
            lblJtmNetIncomeBadge.textContent = formatHUF(val);
        });
        jtmNetIncome.addEventListener('change', fetchCreditworthiness);
    }

    if (btnSyncFromSimulation) {
        btnSyncFromSimulation.addEventListener('click', () => {
            if (propPriceTotal && jtmPropertyPrice) jtmPropertyPrice.value = propPriceTotal.value;
            if (loanAmountHuf && jtmLoanAmount) jtmLoanAmount.value = loanAmountHuf.value;
            if (loanInterestPct && jtmInterestRate) jtmInterestRate.value = loanInterestPct.value;
            if (loanTermYears && jtmLoanTerm) jtmLoanTerm.value = loanTermYears.value;
            fetchCreditworthiness();
            if (typeof showNotification === 'function') {
                showNotification("Sikeres szinkronizáció!", "A szimuláció adatai átmásolva a Hitelképesség dashboardra.");
            }
        });
    }

    [jtmExistingLoans, jtmCreditCards, jtmPropertyPrice, jtmLoanAmount, jtmInterestRate, jtmLoanTerm, jtmInterestPeriod, jtmChkFirstBuyer, jtmChkGreen].forEach(el => {
        if (!el) return;
        el.addEventListener('change', fetchCreditworthiness);
    });

    if (btnRecalculateJtm) {
        btnRecalculateJtm.addEventListener('click', fetchCreditworthiness);
    }

    async function fetchCreditworthiness() {
        const payload = {
            net_monthly_income_huf: parseCleanNumber(jtmNetIncome ? jtmNetIncome.value : 850000),
            loan_principal_huf: parseCleanNumber(jtmLoanAmount ? jtmLoanAmount.value : 60450000),
            annual_interest_rate_pct: parseFloat(jtmInterestRate ? jtmInterestRate.value : 6.5) || 6.5,
            loan_term_years: parseInt(jtmLoanTerm ? jtmLoanTerm.value : 20) || 20,
            interest_period_years: parseFloat(jtmInterestPeriod ? jtmInterestPeriod.value : 10.0) || 10.0,
            existing_monthly_loans_huf: parseCleanNumber(jtmExistingLoans ? jtmExistingLoans.value : 0),
            credit_card_limits_huf: parseCleanNumber(jtmCreditCards ? jtmCreditCards.value : 0),
            property_price_huf: parseCleanNumber(jtmPropertyPrice ? jtmPropertyPrice.value : 80600000),
            is_first_home_buyer: jtmChkFirstBuyer ? jtmChkFirstBuyer.checked : false,
            is_green_certified: jtmChkGreen ? jtmChkGreen.checked : false
        };

        try {
            const res = await fetch('/api/creditworthiness', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (!res.ok) return;
            const json = await res.json();
            const data = json.data;
            renderCreditworthinessUI(data);
        } catch (err) {
            console.error("Hiba a hitelképességi bírálat lekérésekor:", err);
        }
    }

    function renderCreditworthinessUI(data) {
        if (!data) return;
        const m = data.metrics;
        const charts = data.charts;

        // Verdict Card
        const card = document.getElementById('jtmVerdictCard');
        const icon = document.getElementById('jtmVerdictIcon');
        const title = document.getElementById('jtmVerdictTitle');
        const summary = document.getElementById('jtmVerdictSummary');

        if (card) {
            card.className = `card border-0 shadow-sm p-4 mb-4 text-white ${data.verdict_badge}`;
        }
        if (icon) {
            icon.className = `bi ${data.verdict_icon} display-5`;
        }
        if (title) title.textContent = data.verdict;
        if (summary) summary.textContent = data.summary_text;

        // KPI Kártyák
        const valCalculatedJtm = document.getElementById('jtmValCalculatedJtm');
        const valMnbLimit = document.getElementById('jtmValMnbLimit');
        const progressBar = document.getElementById('jtmProgressBar');
        const badgeJtmCompliance = document.getElementById('badgeJtmCompliance');

        if (valCalculatedJtm) valCalculatedJtm.textContent = `${m.calculated_jtm_pct}%`;
        if (valMnbLimit) valMnbLimit.textContent = `${m.mnb_limit_pct}%`;
        if (progressBar) {
            const width = Math.min(100, m.calculated_jtm_pct);
            progressBar.style.width = `${width}%`;
            progressBar.className = `progress-bar ${m.is_jtm_compliant ? (m.calculated_jtm_pct > m.mnb_limit_pct - 7 ? 'bg-warning' : 'bg-success') : 'bg-danger'}`;
        }
        if (badgeJtmCompliance) {
            badgeJtmCompliance.textContent = m.is_jtm_compliant ? 'Megfelelő' : 'Limit Túllépés';
            badgeJtmCompliance.className = `badge ${m.is_jtm_compliant ? 'bg-success' : 'bg-danger'}`;
        }

        const valDisposable = document.getElementById('jtmValDisposableIncome');
        if (valDisposable) valDisposable.textContent = m.formatted_disposable_income;

        const valMaxLoan = document.getElementById('jtmValMaxLoanAmount');
        if (valMaxLoan) valMaxLoan.textContent = m.formatted_max_loan_amount;

        const valLtv = document.getElementById('jtmValLtv');
        const valMaxLtv = document.getElementById('jtmValMaxLtv');
        const badgeLtvCompliance = document.getElementById('badgeLtvCompliance');

        if (valLtv) valLtv.textContent = `${m.current_ltv_pct}%`;
        if (valMaxLtv) valMaxLtv.textContent = `${m.max_allowed_ltv_pct}% (${(100 - m.max_allowed_ltv_pct).toFixed(0)}% önerő)`;
        if (badgeLtvCompliance) {
            badgeLtvCompliance.textContent = m.is_ltv_compliant ? 'Megfelelő' : 'Túl alacsony önerő';
            badgeLtvCompliance.className = `badge ${m.is_ltv_compliant ? 'bg-success' : 'bg-danger'}`;
        }

        // Tippek & Javaslatok
        const recContainer = document.getElementById('jtmRecommendationsContainer');
        if (recContainer) {
            recContainer.innerHTML = '';
            if (data.recommendations && data.recommendations.length > 0) {
                data.recommendations.forEach(rec => {
                    const li = document.createElement('li');
                    li.className = 'mb-1 text-dark';
                    li.innerHTML = `<i class="bi bi-lightbulb text-warning me-2"></i>${rec}`;
                    recContainer.appendChild(li);
                });
            } else {
                recContainer.innerHTML = '<li class="mb-1 text-muted"><i class="bi bi-check2 text-success me-2"></i>A hitelkérelem banki és jogszabályi szempontból kifogástalan.</li>';
            }
        }

        // Grafikon A: Havi Jövedelem Felosztás (Doughnut)
        const distCtx = document.getElementById('jtmDistributionChart');
        if (distCtx && charts.distribution) {
            if (jtmDistributionChartInstance) {
                jtmDistributionChartInstance.destroy();
            }
            jtmDistributionChartInstance = new Chart(distCtx, {
                type: 'doughnut',
                data: {
                    labels: charts.distribution.labels,
                    datasets: [{
                        data: charts.distribution.values,
                        backgroundColor: [
                            '#0d6efd', // Hitel törlesztő (kék)
                            '#fd7e14', // Egyéb hitelek (narancs)
                            '#6c757d', // Szabad hitelkapacitás (szürke)
                            '#198754'  // Szabad jövedelem (zöld)
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 10 } } },
                        tooltip: {
                            callbacks: {
                                label: function(ctx) {
                                    return `${ctx.label}: ${formatHUF(ctx.parsed)}`;
                                }
                            }
                        }
                    }
                }
            });
        }

        // Grafikon B: Jövedelemérzékenységi Görbe (Bar Chart)
        const incCtx = document.getElementById('jtmIncomeSensitivityChart');
        if (incCtx && charts.income_sensitivity) {
            if (jtmIncomeSensitivityChartInstance) {
                jtmIncomeSensitivityChartInstance.destroy();
            }
            const sens = charts.income_sensitivity;
            jtmIncomeSensitivityChartInstance = new Chart(incCtx, {
                type: 'bar',
                data: {
                    labels: sens.income_labels,
                    datasets: [
                        {
                            label: '10+ év / Fix (50-60%)',
                            data: sens.max_loans_fix,
                            backgroundColor: '#0d6efd'
                        },
                        {
                            label: 'Változó / <5 év (25-30%)',
                            data: sens.max_loans_var,
                            backgroundColor: '#ffc107'
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 10 } } },
                        tooltip: {
                            callbacks: {
                                label: function(ctx) {
                                    return `${ctx.dataset.label}: ${formatHUF(ctx.parsed.y)}`;
                                }
                            }
                        }
                    },
                    scales: {
                        x: { ticks: { font: { size: 9 } } },
                        y: {
                            ticks: {
                                callback: function(val) {
                                    return (val / 1000000).toFixed(0) + ' M';
                                }
                            }
                        }
                    }
                }
            });
        }
    }

    // Tab váltáskor inicializáljuk
    const tabBtnCreditworthiness = document.getElementById('tab-btn-creditworthiness');
    if (tabBtnCreditworthiness) {
        tabBtnCreditworthiness.addEventListener('shown.bs.tab', () => {
            fetchCreditworthiness();
        });
    }

    const tabBtnScenarios = document.getElementById('tab-btn-scenarios');
    if (tabBtnScenarios) {
        tabBtnScenarios.addEventListener('shown.bs.tab', () => {
            fetchAndRenderCrisisReplay(currentCrisisId);
        });
    }

    // Kezdeti inicializálás
    fetchCreditworthiness();
    fetchAndRenderCrisisReplay('crisis_2008');

});
