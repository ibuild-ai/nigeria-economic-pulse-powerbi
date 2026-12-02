# Nigeria Economic Pulse (Power BI)

**A Power BI dashboard on Nigeria's economy from 2000 to 2025, covering inflation, the naira, growth, living standards and remittances, benchmarked against Ghana, Kenya, Egypt and South Africa.**

![Nigeria at a glance](images/economy-overview.png)

🗣️ **[Findings deck (PDF)](deck/Nigeria_Economic_Pulse_Briefing.pdf)** · [PowerPoint](deck/Nigeria_Economic_Pulse_Briefing.pptx) · 📊 [Download the Power BI file (.pbix)](powerbi/NigeriaEconomicPulse.pbix) · 📄 [Report pages as PDF](images/NigeriaEconomicPulse.pdf) · 🗂️ [Power BI project source (PBIP)](powerbi/)

## Key findings

| | |
|---|---|
| **The naira lost 87% of its dollar value in a decade** | ₦192 per US$ in 2015 → ₦645 in 2023 → **₦1,479 in 2024** → ₦1,518 in 2025 (official yearly averages) |
| **Inflation peaked at 33.2% in 2024** | It was single-digit in 2014–15, then rose every year from 2019 to 2024 before easing to 23% in 2025 |
| **Dollar incomes fell by two-thirds** | GDP per person fell from **$3,190 (2019)** to **$1,084 (2024)**, as the currency adjustments outweighed real growth of about 3–4% a year |
| **The diaspora is a steady lifeline** | Remittances held at **$17–24bn a year**, more stable than reserves or the exchange rate |
| **Peers took different paths** | Kenya kept inflation near 4–5% and the shilling broadly stable. Ghana and Egypt went through similar currency crises and are recovering faster. |
| **Power is still a constraint** | **62.5%** of Nigerians had access to electricity in 2024, up only 8 points in a decade |

![Peer comparison](images/economy-peers.png)

## Pages

1. **Nigeria at a glance:** cards for the selected year (inflation, naira per dollar, naira value against 2015, GDP growth, GDP per person, electricity access), plus 25-year trends for each
2. **Peer comparison:** a scorecard for the selected year (inflation, growth, GDP per person, currency value against 2015, unemployment, reserves, current account), with inflation and GDP-per-person trends by country

## How it's built

- **Data:** 12 World Bank WDI indicators pulled from the public API ([`scripts/prepare_data.py`](scripts/prepare_data.py)) and reshaped into a tidy country-year table
- **Model:** `Economy` fact table with `Countries` and `Years` dimensions
- **DAX:** the cards use the year slicer through a `VAR y = MAX(Years[year])` pattern, the Nigeria series ignore the country filter with `REMOVEFILTERS`, currency change is indexed to 2015, and electricity access falls back to the latest available year

## Rebuild

```bash
# download each indicator, e.g.
curl -o raw/FP.CPI.TOTL.ZG.json "https://api.worldbank.org/v2/country/NGA;GHA;KEN;ZAF;EGY/indicator/FP.CPI.TOTL.ZG?format=json&per_page=1000&date=2000:2025&source=2"
python scripts/prepare_data.py raw/
python scripts/build_pbip.py
```

Open `powerbi/NigeriaEconomicPulse.pbip` in Power BI Desktop.

*Source: World Bank, World Development Indicators (CC BY 4.0). Exchange rates are official period averages. Parallel-market rates were higher before the 2023–24 unification.*

---
Abduljaleel AbdulSamad · [Portfolio](https://ibuild-ai.github.io/data-portfolio/) · [LinkedIn](https://www.linkedin.com/in/ibuild-ai)
