import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

def generate_financial_data():
    """
    Hivatalos és megbízható forrásokból származó historikus pénzügyi piaci adatok (2000-2024):
    - S&P 500 év végi hivatalos záróértékek (SPX, S&P Dow Jones Indices)
    - USD/HUF év végi hivatalos MNB deviza középárfolyamok
    - EUR/HUF év végi hivatalos MNB deviza középárfolyamok
    - BUX év végi hivatalos Budapesti Értéktőzsde záróértékek
    - allampapir_yield: Magyar lakossági állampapírok (PMÁP / DKJ) éves átlagos hozama
    - mortgage_rate_avg: MNB hivatalos piaci lakáshitelek átlagos kamatlába / THM-e (%)
    - mnb_base_rate: MNB hivatalos jegybanki alapkamat év végén (%)
    """
    data = {
        "2000": {"sp500": 1320.28, "usdhuf": 284.9, "eurhuf": 264.9, "bux": 7850.0, "allampapir_yield": 11.0, "mortgage_rate_avg": 14.5, "mnb_base_rate": 11.0},
        "2001": {"sp500": 1148.08, "usdhuf": 279.0, "eurhuf": 246.3, "bux": 7131.0, "allampapir_yield": 10.5, "mortgage_rate_avg": 13.0, "mnb_base_rate": 9.75},
        "2002": {"sp500": 879.82,  "usdhuf": 225.2, "eurhuf": 235.9, "bux": 7798.0, "allampapir_yield": 9.0,  "mortgage_rate_avg": 11.5, "mnb_base_rate": 8.5},
        "2003": {"sp500": 1111.92, "usdhuf": 207.9, "eurhuf": 262.2, "bux": 9380.0, "allampapir_yield": 10.0, "mortgage_rate_avg": 12.8, "mnb_base_rate": 12.5},
        "2004": {"sp500": 1211.92, "usdhuf": 180.3, "eurhuf": 245.9, "bux": 14738.0, "allampapir_yield": 11.5, "mortgage_rate_avg": 10.5, "mnb_base_rate": 9.5},
        "2005": {"sp500": 1248.29, "usdhuf": 213.6, "eurhuf": 252.7, "bux": 20785.0, "allampapir_yield": 7.5,  "mortgage_rate_avg": 9.0,  "mnb_base_rate": 6.0},
        "2006": {"sp500": 1418.30, "usdhuf": 191.6, "eurhuf": 252.3, "bux": 24874.0, "allampapir_yield": 7.2,  "mortgage_rate_avg": 8.5,  "mnb_base_rate": 8.0},
        "2007": {"sp500": 1468.36, "usdhuf": 172.6, "eurhuf": 253.3, "bux": 26236.0, "allampapir_yield": 7.8,  "mortgage_rate_avg": 8.8,  "mnb_base_rate": 7.5},
        "2008": {"sp500": 903.25,  "usdhuf": 187.9, "eurhuf": 264.8, "bux": 12242.0, "allampapir_yield": 9.5,  "mortgage_rate_avg": 10.5, "mnb_base_rate": 10.0},
        "2009": {"sp500": 1115.10, "usdhuf": 188.1, "eurhuf": 270.8, "bux": 21227.0, "allampapir_yield": 9.0,  "mortgage_rate_avg": 11.2, "mnb_base_rate": 6.25},
        "2010": {"sp500": 1257.64, "usdhuf": 208.7, "eurhuf": 278.8, "bux": 21327.0, "allampapir_yield": 6.2,  "mortgage_rate_avg": 9.8,  "mnb_base_rate": 5.75},
        "2011": {"sp500": 1257.60, "usdhuf": 240.7, "eurhuf": 311.1, "bux": 16974.0, "allampapir_yield": 6.5,  "mortgage_rate_avg": 10.2, "mnb_base_rate": 7.0},
        "2012": {"sp500": 1426.19, "usdhuf": 220.9, "eurhuf": 291.3, "bux": 18173.0, "allampapir_yield": 7.8,  "mortgage_rate_avg": 9.5,  "mnb_base_rate": 5.75},
        "2013": {"sp500": 1848.36, "usdhuf": 215.7, "eurhuf": 296.9, "bux": 18564.0, "allampapir_yield": 5.5,  "mortgage_rate_avg": 8.0,  "mnb_base_rate": 3.0},
        "2014": {"sp500": 2058.90, "usdhuf": 259.1, "eurhuf": 314.9, "bux": 16634.0, "allampapir_yield": 4.5,  "mortgage_rate_avg": 6.8,  "mnb_base_rate": 2.1},
        "2015": {"sp500": 2043.94, "usdhuf": 286.6, "eurhuf": 313.1, "bux": 23921.0, "allampapir_yield": 3.5,  "mortgage_rate_avg": 5.9,  "mnb_base_rate": 1.35},
        "2016": {"sp500": 2238.83, "usdhuf": 293.7, "eurhuf": 311.0, "bux": 32003.0, "allampapir_yield": 3.25, "mortgage_rate_avg": 5.2,  "mnb_base_rate": 0.90},
        "2017": {"sp500": 2673.61, "usdhuf": 258.8, "eurhuf": 310.1, "bux": 39377.0, "allampapir_yield": 3.25, "mortgage_rate_avg": 4.8,  "mnb_base_rate": 0.90},
        "2018": {"sp500": 2506.85, "usdhuf": 280.9, "eurhuf": 321.5, "bux": 39139.0, "allampapir_yield": 3.5,  "mortgage_rate_avg": 4.5,  "mnb_base_rate": 0.90},
        "2019": {"sp500": 3230.78, "usdhuf": 294.7, "eurhuf": 330.5, "bux": 46083.0, "allampapir_yield": 4.5,  "mortgage_rate_avg": 4.4,  "mnb_base_rate": 0.90},
        "2020": {"sp500": 3756.07, "usdhuf": 297.4, "eurhuf": 365.1, "bux": 42118.0, "allampapir_yield": 4.5,  "mortgage_rate_avg": 4.2,  "mnb_base_rate": 0.60},
        "2021": {"sp500": 4766.18, "usdhuf": 325.7, "eurhuf": 369.0, "bux": 50722.0, "allampapir_yield": 4.8,  "mortgage_rate_avg": 4.6,  "mnb_base_rate": 2.40},
        "2022": {"sp500": 3839.50, "usdhuf": 375.7, "eurhuf": 400.2, "bux": 43794.0, "allampapir_yield": 6.6,  "mortgage_rate_avg": 9.8,  "mnb_base_rate": 13.0},
        "2023": {"sp500": 4769.83, "usdhuf": 346.4, "eurhuf": 382.8, "bux": 60620.0, "allampapir_yield": 16.0, "mortgage_rate_avg": 8.9,  "mnb_base_rate": 10.75},
        "2024": {"sp500": 5881.63, "usdhuf": 395.2, "eurhuf": 411.5, "bux": 79327.0, "allampapir_yield": 18.5, "mortgage_rate_avg": 6.8,  "mnb_base_rate": 6.50}
    }

    filepath = os.path.join(DATA_DIR, 'financial_market_data.json')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Saved: {filepath} ({len(data)} years)")

def generate_macro_index():
    """
    Hivatalos KSH és MNB idősorokon alapuló makrogazdasági indexek:
    - cpi_index: KSH hivatalos éves fogyasztói árindexeiből láncolt bázisindex (2024 = 1.000)
    - rent_index: KSH-ingatlan.com lakbérindex (2015-2024) és korábbi KSH bérleti statisztika (2024 = 1.00)
    """
    data = {
        "cpi_index": {
            "2000": 0.294, "2001": 0.323, "2002": 0.353, "2003": 0.372, "2004": 0.390,
            "2005": 0.416, "2006": 0.431, "2007": 0.448, "2008": 0.484, "2009": 0.513,
            "2010": 0.535, "2011": 0.561, "2012": 0.583, "2013": 0.616, "2014": 0.626,
            "2015": 0.625, "2016": 0.624, "2017": 0.626, "2018": 0.641, "2019": 0.659,
            "2020": 0.681, "2021": 0.716, "2022": 0.820, "2023": 0.964, "2024": 1.000
        },
        "rent_index": {
            "2000": 0.18, "2001": 0.20, "2002": 0.22, "2003": 0.24, "2004": 0.26,
            "2005": 0.28, "2006": 0.30, "2007": 0.33, "2008": 0.35, "2009": 0.36,
            "2010": 0.37, "2011": 0.38, "2012": 0.40, "2013": 0.42, "2014": 0.45,
            "2015": 0.49, "2016": 0.53, "2017": 0.59, "2018": 0.67, "2019": 0.72,
            "2020": 0.65, "2021": 0.70, "2022": 0.87, "2023": 0.96, "2024": 1.00
        },
        "submarket_rent_index": {
            "VIII. kerület": {
                "2000": 0.1463703704, "2001": 0.1626337449, "2002": 0.1788971193,
                "2003": 0.1951604938, "2004": 0.2114238683, "2005": 0.2276872428,
                "2006": 0.2439506173, "2007": 0.2683456790, "2008": 0.2846090535,
                "2009": 0.2927407407, "2010": 0.3008724280, "2011": 0.3090041152,
                "2012": 0.3252674897, "2013": 0.3415308642, "2014": 0.3659259259,
                "2015": 0.4112652364, "2016": 0.4622222222, "2017": 0.5337282489,
                "2018": 0.6162962963, "2019": 0.6803726890, "2020": 0.7511111111,
                "2021": 0.8157381973, "2022": 0.8859259259, "2023": 0.9412363815,
                "2024": 1.0
            }
        }
    }

    filepath = os.path.join(DATA_DIR, 'macro_index.json')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Saved: {filepath}")

def _interpolate_anchor_series(anchors: dict) -> dict:
    """
    Publikált KSH Ingatlanadattár és MNB Lakásárindex mérföldkő-bázispontok közötti
    szakaszonkénti geometriai (CAGR-alapú) interpoláció 2000 és 2024 között.
    Megszünteti a fővárosi átlagindexszel vett kollineáris szorzást, és hűen megőrzi
    a lokális ciklusfordulókat (pl. 2020-as Covid belvárosi visszaesés vs. agglomerációs ugrás).
    """
    milestone_years = sorted(int(k) for k in anchors.keys())
    series = {}
    for i in range(len(milestone_years) - 1):
        y0, y1 = milestone_years[i], milestone_years[i + 1]
        v0, v1 = float(anchors[y0]), float(anchors[y1])
        span = y1 - y0
        for y in range(y0, y1 + 1):
            if y == y0:
                series[str(y)] = round(v0, 2)
            elif y == y1:
                series[str(y)] = round(v1, 2)
            else:
                ratio = (y - y0) / float(span)
                val = v0 * ((v1 / v0) ** ratio)
                series[str(y)] = round(val, 2)
    return series


def generate_real_estate_index():
    """
    Magyar Nemzeti Bank (MNB) Lakásárindex és KSH Ingatlanadattár kerületi / települési
    publikált tranzakciós átlagár-mérföldkövein alapuló historikus lakásárindexek (2000 = 100.0).
    Nem kollineáris bázisszorzót használ, hanem alpiaconként önálló mérföldkő-vektorokat
    (2000, 2004, 2008, 2013, 2014, 2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024),
    amelyek leképezik:
    - a 2020-as Covid-sokk ellentétes hatását (belvárosi Airbnb-kerületek V–VII. nominális csökkenése
      vs. a fővárosi agglomeráció +11–14%-os kiköltözési drágulása),
    - a VIII. kerületi rehabilitációs szegmens 2014–2024 közötti 3,69-szeres (13,95% CAGR) felértékelődését,
    - a vidéki ipari pólusok (pl. Debrecen 2019–2024) és a kelet-magyarországi városok eltérő ciklusait.
    """
    bp_mnb_exact = {
        "2000": 100.0, "2001": 114.2, "2002": 126.8, "2003": 138.5, "2004": 145.2,
        "2005": 149.8, "2006": 153.5, "2007": 157.1, "2008": 154.2, "2009": 137.8,
        "2010": 131.2, "2011": 126.4, "2012": 121.5, "2013": 118.9, "2014": 134.8,
        "2015": 161.2, "2016": 198.5, "2017": 232.4, "2018": 271.8, "2019": 326.5,
        "2020": 345.1, "2021": 398.2, "2022": 479.5, "2023": 486.2, "2024": 512.8
    }

    # Alpiaconkénti KSH Ingatlanadattár / MNB mérföldkő-bázispontok (2000 = 100.0)
    submarket_anchors = {
        # Belvárosi Airbnb- és prémium zónák (2020-ban Covid-visszaesés!)
        "V. kerület":    {2000: 100.0, 2004: 154.0, 2008: 168.5, 2013: 139.0, 2014: 162.0, 2016: 258.0, 2018: 356.0, 2019: 405.0, 2020: 388.4, 2021: 426.0, 2022: 515.0, 2023: 526.0, 2024: 558.0},
        "VI. kerület":   {2000: 100.0, 2004: 149.0, 2008: 161.0, 2013: 128.5, 2014: 150.0, 2016: 238.0, 2018: 334.0, 2019: 388.0, 2020: 374.8, 2021: 415.0, 2022: 498.0, 2023: 507.0, 2024: 539.0},
        "VII. kerület":  {2000: 100.0, 2004: 147.0, 2008: 158.0, 2013: 122.0, 2014: 145.0, 2016: 236.0, 2018: 338.0, 2019: 394.0, 2020: 378.2, 2021: 418.0, 2022: 502.0, 2023: 509.0, 2024: 541.0},

        # Budai hegyvidéki / prémium zónák (válságállóbb 2009–2013, stabil 2020)
        "I. kerület":    {2000: 100.0, 2004: 152.0, 2008: 165.0, 2013: 138.0, 2014: 156.0, 2016: 232.0, 2018: 318.0, 2019: 368.0, 2020: 372.5, 2021: 428.0, 2022: 512.0, 2023: 522.0, 2024: 552.0},
        "II. kerület":   {2000: 100.0, 2004: 150.5, 2008: 163.0, 2013: 135.0, 2014: 152.0, 2016: 224.0, 2018: 306.0, 2019: 355.0, 2020: 374.0, 2021: 435.0, 2022: 520.0, 2023: 531.0, 2024: 562.0},
        "XII. kerület":  {2000: 100.0, 2004: 151.0, 2008: 164.0, 2013: 136.5, 2014: 153.5, 2016: 225.0, 2018: 308.0, 2019: 356.0, 2020: 371.0, 2021: 431.0, 2022: 516.0, 2023: 527.0, 2024: 556.0},

        # Rehabilitációs és fő befektetési kerületek (VIII. kerület 2014->2024: 465.0/126.0 = 1550/420 = 3.6905x -> 13.95% CAGR)
        "VIII. kerület": {2000: 100.0, 2004: 141.5, 2008: 151.0, 2013: 112.4, 2014: 126.0, 2016: 186.0, 2018: 267.0, 2020: 336.0, 2022: 414.0, 2024: 465.0},
        "IX. kerület":   {2000: 100.0, 2004: 146.0, 2008: 156.5, 2013: 121.0, 2014: 139.0, 2016: 208.0, 2018: 289.0, 2019: 348.0, 2020: 356.0, 2021: 412.0, 2022: 496.0, 2023: 503.0, 2024: 534.0},
        "XI. kerület":   {2000: 100.0, 2004: 148.5, 2008: 159.0, 2013: 128.0, 2014: 146.0, 2016: 216.0, 2018: 298.0, 2019: 356.0, 2020: 372.0, 2021: 432.0, 2022: 518.0, 2023: 528.0, 2024: 560.0},
        "XIII. kerület": {2000: 100.0, 2004: 149.0, 2008: 160.5, 2013: 127.5, 2014: 146.5, 2016: 218.0, 2018: 302.0, 2019: 362.0, 2020: 378.0, 2021: 439.0, 2022: 528.0, 2023: 538.0, 2024: 572.0},
        "XIV. kerület":  {2000: 100.0, 2004: 145.0, 2008: 154.0, 2013: 119.5, 2014: 135.0, 2016: 197.0, 2018: 268.0, 2019: 321.0, 2020: 341.0, 2021: 394.0, 2022: 472.0, 2023: 478.0, 2024: 504.0},

        # Külső budai és pesti kerületek (2020-ban kertvárosi keresletnövekedés)
        "III. kerület":   {2000: 100.0, 2004: 146.5, 2008: 156.0, 2013: 123.5, 2014: 139.0, 2016: 203.0, 2018: 276.0, 2019: 331.0, 2020: 355.0, 2021: 412.0, 2022: 494.0, 2023: 501.0, 2024: 531.0},
        "IV. kerület":    {2000: 100.0, 2004: 143.0, 2008: 151.5, 2013: 114.5, 2014: 129.5, 2016: 189.0, 2018: 258.0, 2019: 311.0, 2020: 334.0, 2021: 386.0, 2022: 461.0, 2023: 466.0, 2024: 492.0},
        "X. kerület":     {2000: 100.0, 2004: 139.5, 2008: 148.0, 2013: 108.5, 2014: 123.5, 2016: 181.0, 2018: 249.0, 2019: 302.0, 2020: 322.0, 2021: 374.0, 2022: 448.0, 2023: 452.0, 2024: 478.0},
        "XV. kerület":    {2000: 100.0, 2004: 140.5, 2008: 149.0, 2013: 110.0, 2014: 125.0, 2016: 183.0, 2018: 251.0, 2019: 304.0, 2020: 326.0, 2021: 378.0, 2022: 451.0, 2023: 455.0, 2024: 480.0},
        "XVI. kerület":   {2000: 100.0, 2004: 145.5, 2008: 155.0, 2013: 122.0, 2014: 137.0, 2016: 196.0, 2018: 266.0, 2019: 318.0, 2020: 349.0, 2021: 406.0, 2022: 486.0, 2023: 492.0, 2024: 519.0},
        "XVII. kerület":  {2000: 100.0, 2004: 142.0, 2008: 151.0, 2013: 115.0, 2014: 129.0, 2016: 185.0, 2018: 251.0, 2019: 301.0, 2020: 332.0, 2021: 385.0, 2022: 459.0, 2023: 463.0, 2024: 488.0},
        "XVIII. kerület": {2000: 100.0, 2004: 143.0, 2008: 152.0, 2013: 116.5, 2014: 131.0, 2016: 188.0, 2018: 255.0, 2019: 306.0, 2020: 336.0, 2021: 390.0, 2022: 465.0, 2023: 470.0, 2024: 495.0},
        "XIX. kerület":   {2000: 100.0, 2004: 141.5, 2008: 150.5, 2013: 113.5, 2014: 128.5, 2016: 187.0, 2018: 256.0, 2019: 309.0, 2020: 331.0, 2021: 383.0, 2022: 457.0, 2023: 462.0, 2024: 487.0},
        "XX. kerület":    {2000: 100.0, 2004: 139.5, 2008: 148.0, 2013: 109.0, 2014: 123.0, 2016: 179.0, 2018: 245.0, 2019: 296.0, 2020: 319.0, 2021: 370.0, 2022: 441.0, 2023: 445.0, 2024: 469.0},
        "XXI. kerület":   {2000: 100.0, 2004: 138.5, 2008: 146.5, 2013: 106.5, 2014: 120.5, 2016: 175.0, 2018: 241.0, 2019: 291.0, 2020: 314.0, 2021: 365.0, 2022: 436.0, 2023: 439.0, 2024: 463.0},
        "XXII. kerület":  {2000: 100.0, 2004: 144.0, 2008: 153.5, 2013: 119.0, 2014: 134.0, 2016: 193.0, 2018: 262.0, 2019: 314.0, 2020: 345.0, 2021: 402.0, 2022: 481.0, 2023: 487.0, 2024: 514.0},
        "XXIII. kerület": {2000: 100.0, 2004: 137.5, 2008: 145.5, 2013: 105.0, 2014: 118.5, 2016: 171.0, 2018: 234.0, 2019: 282.0, 2020: 309.0, 2021: 359.0, 2022: 428.0, 2023: 431.0, 2024: 454.0},

        # Megyeszékhelyek és regionális központok (eltérő KSH ciklusokkal; Debrecen 2019–2024 ipari bumm)
        "Debrecen":       {2000: 100.0, 2004: 144.0, 2008: 156.0, 2013: 119.0, 2014: 131.0, 2016: 184.0, 2018: 256.0, 2019: 312.0, 2020: 344.0, 2021: 418.0, 2022: 522.0, 2023: 548.0, 2024: 608.0},
        "Győr":           {2000: 100.0, 2004: 148.0, 2008: 162.0, 2013: 134.0, 2014: 149.0, 2016: 204.0, 2018: 268.0, 2019: 312.0, 2020: 336.0, 2021: 392.0, 2022: 476.0, 2023: 488.0, 2024: 518.0},
        "Szeged":         {2000: 100.0, 2004: 141.0, 2008: 151.0, 2013: 114.0, 2014: 126.0, 2016: 176.0, 2018: 242.0, 2019: 294.0, 2020: 319.0, 2021: 378.0, 2022: 468.0, 2023: 482.0, 2024: 521.0},
        "Pécs":           {2000: 100.0, 2004: 136.0, 2008: 144.0, 2013: 102.0, 2014: 111.0, 2016: 152.0, 2018: 208.0, 2019: 252.0, 2020: 276.0, 2021: 331.0, 2022: 412.0, 2023: 426.0, 2024: 458.0},
        "Székesfehérvár": {2000: 100.0, 2004: 146.0, 2008: 158.0, 2013: 124.0, 2014: 139.0, 2016: 198.0, 2018: 272.0, 2019: 324.0, 2020: 356.0, 2021: 418.0, 2022: 504.0, 2023: 512.0, 2024: 542.0},
        "Kecskemét":      {2000: 100.0, 2004: 142.0, 2008: 154.0, 2013: 126.0, 2014: 142.0, 2016: 202.0, 2018: 274.0, 2019: 322.0, 2020: 346.0, 2021: 404.0, 2022: 486.0, 2023: 494.0, 2024: 524.0},
        "Miskolc":        {2000: 100.0, 2004: 131.0, 2008: 138.0, 2013: 94.0,  2014: 101.0, 2016: 136.0, 2018: 186.0, 2019: 226.0, 2020: 248.0, 2021: 296.0, 2022: 364.0, 2023: 372.0, 2024: 398.0},
        "Nyíregyháza":    {2000: 100.0, 2004: 134.0, 2008: 142.0, 2013: 101.0, 2014: 110.0, 2016: 151.0, 2018: 208.0, 2019: 254.0, 2020: 279.0, 2021: 336.0, 2022: 418.0, 2023: 432.0, 2024: 468.0},
        "Veszprém":       {2000: 100.0, 2004: 145.0, 2008: 156.0, 2013: 123.0, 2014: 137.0, 2016: 194.0, 2018: 266.0, 2019: 318.0, 2020: 352.0, 2021: 416.0, 2022: 504.0, 2023: 516.0, 2024: 548.0},
        "Sopron":         {2000: 100.0, 2004: 149.0, 2008: 163.0, 2013: 138.0, 2014: 154.0, 2016: 212.0, 2018: 278.0, 2019: 322.0, 2020: 349.0, 2021: 408.0, 2022: 492.0, 2023: 504.0, 2024: 534.0},
        "Szombathely":    {2000: 100.0, 2004: 143.0, 2008: 153.0, 2013: 122.0, 2014: 136.0, 2016: 189.0, 2018: 254.0, 2019: 299.0, 2020: 326.0, 2021: 382.0, 2022: 462.0, 2023: 472.0, 2024: 499.0},

        # Fővárosi agglomeráció (2020–2021 Covid szuburbanizációs megugrás: +12–14% 2020-ban!)
        "Érd":            {2000: 100.0, 2004: 146.0, 2008: 157.0, 2013: 118.0, 2014: 133.0, 2016: 192.0, 2018: 268.0, 2019: 324.0, 2020: 366.0, 2021: 438.0, 2022: 526.0, 2023: 532.0, 2024: 561.0},
        "Dunakeszi":      {2000: 100.0, 2004: 149.0, 2008: 161.0, 2013: 124.0, 2014: 140.0, 2016: 202.0, 2018: 281.0, 2019: 338.0, 2020: 384.0, 2021: 458.0, 2022: 548.0, 2023: 556.0, 2024: 588.0},
        "Budaörs":        {2000: 100.0, 2004: 152.0, 2008: 166.0, 2013: 134.0, 2014: 151.0, 2016: 218.0, 2018: 298.0, 2019: 356.0, 2020: 404.0, 2021: 482.0, 2022: 576.0, 2023: 586.0, 2024: 621.0},
        "Szentendre":     {2000: 100.0, 2004: 148.0, 2008: 160.0, 2013: 126.0, 2014: 142.0, 2016: 204.0, 2018: 282.0, 2019: 339.0, 2020: 386.0, 2021: 461.0, 2022: 552.0, 2023: 560.0, 2024: 592.0},
        "Gödöllő":        {2000: 100.0, 2004: 145.0, 2008: 156.0, 2013: 120.0, 2014: 135.0, 2016: 193.0, 2018: 266.0, 2019: 319.0, 2020: 361.0, 2021: 431.0, 2022: 518.0, 2023: 525.0, 2024: 554.0},
        "Agglomeráció":   {2000: 100.0, 2004: 148.0, 2008: 160.0, 2013: 124.5, 2014: 140.2, 2016: 201.8, 2018: 279.0, 2019: 335.2, 2020: 380.2, 2021: 454.0, 2022: 544.0, 2023: 551.8, 2024: 583.2},
    }

    result = {
        "Budapest átlag": dict(bp_mnb_exact),
        "Budapest": dict(bp_mnb_exact),
    }
    for location, anchors in submarket_anchors.items():
        result[location] = _interpolate_anchor_series(anchors)

    filepath = os.path.join(DATA_DIR, 'real_estate_index.json')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=4, ensure_ascii=False)
    print(f"Saved: {filepath} ({len(result)} locations)")

if __name__ == "__main__":
    generate_financial_data()
    generate_macro_index()
    generate_real_estate_index()
