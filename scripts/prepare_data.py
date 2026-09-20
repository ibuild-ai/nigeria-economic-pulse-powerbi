"""Turn World Bank API responses into a tidy country-year table for Power BI.

Download (one file per indicator) with:
  https://api.worldbank.org/v2/country/NGA;GHA;KEN;ZAF;EGY/indicator/<CODE>?format=json&per_page=1000&date=2000:2025&source=2

Usage: python scripts/prepare_data.py <folder-with-json-files>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

INDICATORS = {
    "FP.CPI.TOTL.ZG": ("inflation_pct", 1),
    "PA.NUS.FCRF": ("lcu_per_usd", 1),
    "NY.GDP.MKTP.KD.ZG": ("gdp_growth_pct", 1),
    "NY.GDP.MKTP.CD": ("gdp_usd_bn", 1e-9),
    "NY.GDP.PCAP.CD": ("gdp_per_capita_usd", 1),
    "EG.ELC.ACCS.ZS": ("electricity_access_pct", 1),
    "SL.UEM.TOTL.ZS": ("unemployment_pct", 1),
    "BX.TRF.PWKR.CD.DT": ("remittances_usd_bn", 1e-9),
    "FI.RES.TOTL.CD": ("reserves_usd_bn", 1e-9),
    "BN.CAB.XOKA.GD.ZS": ("current_account_pct_gdp", 1),
    "SP.POP.TOTL": ("population_m", 1e-6),
    "FP.CPI.TOTL": ("cpi_2010_100", 1),
}
COUNTRIES = [
    ("NGA", "Nigeria", "West Africa", "Naira (NGN)", 1),
    ("GHA", "Ghana", "West Africa", "Cedi (GHS)", 2),
    ("KEN", "Kenya", "East Africa", "Shilling (KES)", 3),
    ("EGY", "Egypt", "North Africa", "Pound (EGP)", 4),
    ("ZAF", "South Africa", "Southern Africa", "Rand (ZAR)", 5),
]


def main() -> None:
    src = Path(sys.argv[1])
    rows = []
    for code, (name, scale) in INDICATORS.items():
        payload = json.loads((src / f"{code}.json").read_text(encoding="utf-8-sig"))
        for r in payload[1] or []:
            if r["value"] is not None:
                rows.append((r["countryiso3code"], int(r["date"]), name, r["value"] * scale))
    long = pd.DataFrame(rows, columns=["country_code", "year", "indicator", "value"])
    wide = long.pivot_table(index=["country_code", "year"], columns="indicator", values="value").reset_index()
    wide = wide[["country_code", "year"] + [v[0] for v in INDICATORS.values()]].round(3)
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    wide.to_csv(out / "fact_economy.csv", index=False)
    pd.DataFrame(COUNTRIES, columns=["country_code", "country", "region", "currency", "sort_order"]).to_csv(out / "dim_country.csv", index=False)
    pd.DataFrame({"year": range(2000, 2026)}).to_csv(out / "dim_year.csv", index=False)
    ng = wide[wide.country_code == "NGA"].set_index("year")
    print(ng[["inflation_pct", "lcu_per_usd", "gdp_growth_pct", "gdp_per_capita_usd", "electricity_access_pct", "reserves_usd_bn", "remittances_usd_bn"]].tail(12).round(1).to_string())


if __name__ == "__main__":
    main()
