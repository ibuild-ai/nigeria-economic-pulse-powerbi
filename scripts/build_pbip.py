"""Build the Nigeria Economic Pulse Power BI project (PBIP) from data/.

Open powerbi/NigeriaEconomicPulse.pbip in Power BI Desktop.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pbip import Column as C, Measure as M, Page, Table, Visual as V, col, color, lit, meas, write_project  # noqa: E402

NAVY, GREEN, ORANGE, GREY = "#0F2A44", "#008751", "#E07A1F", "#8A94A6"
E = "Economy"


def ng(expr: str) -> str:
    """Nigeria value for the latest year in the current selection."""
    return (f"VAR y = MAX(Years[year])\nRETURN CALCULATE({expr}, Countries[country_code] = \"NGA\", "
            f"Years[year] = y, REMOVEFILTERS(Countries))")


economy = Table("Economy", "fact_economy.csv", [
    C("country_code", "string", hidden=True), C("year", "int64", hidden=True, fmt="0"),
    C("inflation_pct", "double", fmt="0.0"), C("lcu_per_usd", "double", fmt="#,0.0"),
    C("gdp_growth_pct", "double", fmt="0.0"), C("gdp_usd_bn", "double", fmt="#,0.0"),
    C("gdp_per_capita_usd", "double", fmt="#,0"), C("electricity_access_pct", "double", fmt="0.0"),
    C("unemployment_pct", "double", fmt="0.0"), C("remittances_usd_bn", "double", fmt="#,0.0"),
    C("reserves_usd_bn", "double", fmt="#,0.0"), C("current_account_pct_gdp", "double", fmt="0.0"),
    C("population_m", "double", fmt="#,0.0"), C("cpi_2010_100", "double", fmt="#,0.0"),
], measures=[
    M("Inflation %", "DIVIDE(AVERAGE(Economy[inflation_pct]), 100)", "0.0%", "Indicators"),
    M("GDP Growth %", "DIVIDE(AVERAGE(Economy[gdp_growth_pct]), 100)", "+0.0%;-0.0%", "Indicators"),
    M("GDP per Capita (US$)", "AVERAGE(Economy[gdp_per_capita_usd])", "$#,0", "Indicators"),
    M("GDP (US$ bn)", "SUM(Economy[gdp_usd_bn])", "$#,0bn", "Indicators"),
    M("Electricity Access %", "DIVIDE(AVERAGE(Economy[electricity_access_pct]), 100)", "0.0%", "Indicators"),
    M("Unemployment %", "DIVIDE(AVERAGE(Economy[unemployment_pct]), 100)", "0.0%", "Indicators"),
    M("Remittances (US$ bn)", "SUM(Economy[remittances_usd_bn])", "$#,0.0bn", "Indicators"),
    M("Reserves (US$ bn)", "SUM(Economy[reserves_usd_bn])", "$#,0.0bn", "Indicators"),
    M("Current Account % GDP", "DIVIDE(AVERAGE(Economy[current_account_pct_gdp]), 100)", "+0.0%;-0.0%", "Indicators"),
    M("Local Currency per US$", "AVERAGE(Economy[lcu_per_usd])", "#,0.0", "Indicators"),
    M("Currency Value vs 2015", """VAR base = CALCULATE(AVERAGE(Economy[lcu_per_usd]), Years[year] = 2015)
VAR now = AVERAGE(Economy[lcu_per_usd])
RETURN DIVIDE(base, now) - 1""", "+0%;-0%", "Indicators"),
    M("Price Level vs 2015", """VAR base = CALCULATE(AVERAGE(Economy[cpi_2010_100]), Years[year] = 2015)
RETURN DIVIDE(AVERAGE(Economy[cpi_2010_100]), base)""", "0.0x", "Indicators"),
    M("Selected Year", "MAX(Years[year])", "0", "Nigeria"),
    M("NG Inflation", ng("[Inflation %]"), "0.0%", "Nigeria"),
    M("NG Naira per US$", ng("[Local Currency per US$]"), "₦#,0", "Nigeria"),
    M("NG GDP Growth", ng("[GDP Growth %]"), "+0.0%;-0.0%", "Nigeria"),
    M("NG GDP per Capita", ng("[GDP per Capita (US$)]"), "$#,0", "Nigeria"),
    M("NG Electricity Access", """VAR y = MAX(Years[year])
VAR lastYear = CALCULATE(MAX(Economy[year]), Countries[country_code] = "NGA", Years[year] <= y, NOT ISBLANK(Economy[electricity_access_pct]), REMOVEFILTERS(Countries), REMOVEFILTERS(Years))
RETURN CALCULATE([Electricity Access %], Countries[country_code] = "NGA", Years[year] = lastYear, REMOVEFILTERS(Countries), REMOVEFILTERS(Years))""", "0.0%", "Nigeria"),
    M("NG Naira Value vs 2015", ng("[Currency Value vs 2015]"), "+0%;-0%", "Nigeria"),
    M("Nigeria Inflation Series", "CALCULATE([Inflation %], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "0.0%", "Nigeria"),
    M("Nigeria Naira per US$ Series", "CALCULATE([Local Currency per US$], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "₦#,0", "Nigeria"),
    M("Nigeria GDP Growth Series", "CALCULATE([GDP Growth %], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "+0.0%;-0.0%", "Nigeria"),
    M("Nigeria Reserves Series", "CALCULATE([Reserves (US$ bn)], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "$#,0.0bn", "Nigeria"),
    M("Nigeria Remittances Series", "CALCULATE([Remittances (US$ bn)], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "$#,0.0bn", "Nigeria"),
    *[M(f"{n} (Selected Year)", f"VAR y = MAX(Years[year])\nRETURN CALCULATE([{n}], Years[year] = y)", f, "Selected year")
      for n, f in [("Inflation %", "0.0%"), ("GDP Growth %", "+0.0%;-0.0%"), ("GDP per Capita (US$)", "$#,0"),
                   ("Currency Value vs 2015", "+0%;-0%"), ("Unemployment %", "0.0%"), ("Reserves (US$ bn)", "$#,0.0bn"),
                   ("Current Account % GDP", "+0.0%;-0.0%")]],
    M("Nigeria GDP per Capita Series", "CALCULATE([GDP per Capita (US$)], Countries[country_code] = \"NGA\", REMOVEFILTERS(Countries))", "$#,0", "Nigeria"),
])
countries = Table("Countries", "dim_country.csv", [
    C("country_code", "string", is_key=True, hidden=True), C("country", "string", sort_by="sort_order"),
    C("region", "string"), C("currency", "string"), C("sort_order", "int64", hidden=True),
])
years = Table("Years", "dim_year.csv", [C("year", "int64", fmt="0", is_key=True)])

RELS = [("Economy", "country_code", "Countries", "country_code"), ("Economy", "year", "Years", "year")]


def m(name):
    return meas(E, name)


def header(title, subtitle):
    return V("textbox", 24, 12, 900, 64, text=[(title, 20, True, NAVY), (subtitle, 10, False, GREY)])


def year_slicer():
    return V("slicer", 1100, 16, 156, 56, roles={"Values": [(col("Years", "year"), "Year")]},
             objects={"data": [{"properties": {"mode": lit("Dropdown")}}],
                      "header": [{"properties": {"show": lit(True), "text": lit("Year (cards)")}}]})


def card(x, y, measure, label, w=196, h=96):
    return V("card", x, y, w, h, roles={"Values": [(m(measure), label)]},
             objects={"labels": [{"properties": {"color": color(NAVY), "fontSize": lit(24)}}],
                      "categoryLabels": [{"properties": {"show": lit(True), "fontSize": lit(10)}}]})


def line(x, y, w, h, measure, label, title, by_country=False, colour=GREEN):
    roles = {"Category": [(col("Years", "year"), "Year")], "Y": [(m(measure), label)]}
    obj = {"categoryAxis": [{"properties": {"start": lit(2000), "end": lit(2025)}}]}
    if by_country:
        roles["Series"] = [(col("Countries", "country"), "Country")]
    else:
        obj["dataPoint"] = [{"properties": {"fill": color(colour)}}]
    return V("lineChart", x, y, w, h, roles=roles, title=title, objects=obj)


def column(x, y, w, h, measure, label, title, colour=NAVY):
    return V("clusteredColumnChart", x, y, w, h, roles={"Category": [(col("Years", "year"), "Year")], "Y": [(m(measure), label)]},
             title=title, objects={"dataPoint": [{"properties": {"fill": color(colour)}}],
                                   "categoryAxis": [{"properties": {"start": lit(2000), "end": lit(2025)}}]})


glance = Page("nigeria", "Nigeria at a glance", [
    header("Nigeria Economic Pulse", "Inflation, the naira, growth and living standards, 2000 to 2025 · Source: World Bank WDI"),
    year_slicer(),
    card(24, 92, "NG Inflation", "Inflation"),
    card(232, 92, "NG Naira per US$", "Naira per US$ (avg)"),
    card(440, 92, "NG Naira Value vs 2015", "Naira value vs 2015"),
    card(648, 92, "NG GDP Growth", "Real GDP growth"),
    card(856, 92, "NG GDP per Capita", "GDP per person (US$)"),
    card(1064, 92, "NG Electricity Access", "Access to electricity"),
    line(24, 204, 616, 248, "Nigeria Inflation Series", "Inflation", "Inflation (annual %)", colour=ORANGE),
    line(656, 204, 600, 248, "Nigeria Naira per US$ Series", "Naira per US$", "Naira per US dollar (official, yearly average)", colour=NAVY),
    column(24, 468, 400, 236, "Nigeria GDP Growth Series", "GDP growth", "Real GDP growth"),
    line(440, 468, 400, 236, "Nigeria GDP per Capita Series", "GDP per person", "GDP per person (current US$)", colour=GREEN),
    column(856, 468, 400, 236, "Nigeria Remittances Series", "Remittances", "Diaspora remittances (US$ bn)", colour=GREEN),
])

peers = Page("peers", "Peer comparison", [
    header("Nigeria vs African peers", "Ghana, Kenya, Egypt and South Africa · pick a year for the scorecard"),
    year_slicer(),
    V("tableEx", 24, 92, 1232, 220, roles={"Values": [
        (col("Countries", "country"), "Country"), (col("Countries", "currency"), "Currency"),
        (m("Inflation % (Selected Year)"), "Inflation"), (m("GDP Growth % (Selected Year)"), "GDP growth"),
        (m("GDP per Capita (US$) (Selected Year)"), "GDP per person"),
        (m("Currency Value vs 2015 (Selected Year)"), "Currency value vs 2015"), (m("Unemployment % (Selected Year)"), "Unemployment"),
        (m("Reserves (US$ bn) (Selected Year)"), "Reserves"), (m("Current Account % GDP (Selected Year)"), "Current account"),
    ]}, title="Scorecard for the selected year (latest year if none selected)",
      objects={"total": [{"properties": {"totals": lit(False)}}]}),
    line(24, 328, 616, 376, "Inflation %", "Inflation", "Inflation by country", by_country=True),
    line(656, 328, 600, 376, "GDP per Capita (US$)", "GDP per person", "GDP per person (current US$) by country", by_country=True),
])

THEME = {
    "name": "EconomicPulse",
    "dataColors": [GREEN, NAVY, ORANGE, "#7A5195", "#2A9D8F", GREY],
    "background": "#FFFFFF", "foreground": "#1F2933", "tableAccent": GREEN,
    "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": "#F5F7FA"}}, "transparency": 0}]}}},
}

if __name__ == "__main__":
    print(write_project(ROOT / "powerbi", "NigeriaEconomicPulse", ROOT / "data", [economy, countries, years], RELS,
                        [glance, peers], THEME))
