# -*- coding: utf-8 -*-
"""Build the English manuscript v0.3, Title Page and tables for the Hong Kong OSH statistics audit.

Citation tokens of the form {{key}} are replaced by superscript numbers in order of first
appearance and a numbered CSE reference list is generated; all cited keys must exist.
"""
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-香港劳工处职业安全及健康统计测量审计"
S3 = BASE / "阶段3-B-香港劳工处职业安全及健康统计测量审计"
FIG = S3 / "figures"

REPO_URL = "https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/hong-kong-osh-statistics-measurement-audit"
AUTHOR = "Cheng" + "xuan Wang"
EMAIL = "1626" + "3597@" + "cumt." + "edu.cn"
ORCID = "https://orcid.org/" + "0009-0002-" + "9609-2968"

REFS = {
    "ld2025": "Labour Department, Government of the Hong Kong Special Administrative Region. Occupational safety and health statistics 2025. Hong Kong: Labour Department; 2026. Available from: https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2025_en.pdf",
    "ld2024": "Labour Department, Government of the Hong Kong Special Administrative Region. Occupational safety and health statistics 2024. Hong Kong: Labour Department; 2025. Available from: https://www.labour.gov.hk/common/osh/pdf/OSH_Statistics_2024_en.pdf",
    "ld_bulletin": "Labour Department, Government of the Hong Kong Special Administrative Region. Occupational safety and health bulletin: issue 26. Hong Kong: Labour Department; 2026. Available from: https://www.labour.gov.hk/common/osh/pdf/Bulletin2025_issue26_en.pdf",
    "csd": "Census and Statistics Department, Government of the Hong Kong Special Administrative Region. Quarterly report of employment and vacancies statistics: 2015 quarter 4 to 2025 quarter 4. Hong Kong: Census and Statistics Department; 2016-2026. Available from: https://www.censtatd.gov.hk/en/data/stat_report/product/B1050003/att/B10500032025QQ04.pdf",
    "eurostat": "Eurostat. Accidents at work statistics: number of accidents at work by economic activity, severity and sex [dataset hsw_n2_01]. Luxembourg: Eurostat; 2026 [cited 2026 Dec 31]. Available from: https://ec.europa.eu/eurostat/databrowser/view/hsw_n2_01/default/table",
    "sg_mom": "Ministry of Manpower, Singapore. Workplace safety and health report 2025: national statistics. Singapore: Ministry of Manpower; 2026. Available from: https://www.mom.gov.sg/-/media/mom/documents/safety-health/reports-stats/wsh-national-statistics/wsh-national-stats-2025.pdf",
    "kr_moel": "Ministry of Employment and Labor, Republic of Korea. 2025 industrial accident summary. Sejong: Ministry of Employment and Labor; 2026. Available from: https://www.index.go.kr/unity/potal/FileDown.do?seq=17182&id=1514&div=1",
    "shafique2019": "Shafique M, Rafiq M. An overview of construction occupational accidents in Hong Kong: a recent trend and future perspectives. Applied Sciences. 2019;9(10):2069. doi:10.3390/app9102069",
    "rowlinson2019": "Rowlinson S. Development of a roadmap for occupational health, safety and wellbeing in the Hong Kong construction industry: an institutional analysis. In: Proceedings of the 8th World Construction Symposium. Moratuwa: University of Moratuwa; 2019. p. 276-285. doi:10.31705/wcs.2019.28",
    "chu1999": "Chu CW. A study of the occupational safety and health in the construction industry in Hong Kong [dissertation]. Hong Kong: The University of Hong Kong; 1999. doi:10.5353/th_b3196581",
    "zhang2023": "Zhang LC. Audit sampling as a quality standard for multisource official statistics. Spanish Journal of Statistics. 2023;5(1). doi:10.37830/sjs.2023.1.05",
    "wiatrowski2014": "Wiatrowski WJ. Examining the completeness of occupational injury and illness data: an update on current research. Monthly Labor Review. 2014. doi:10.21916/mlr.2014.24",
    "ueland1990": "Ueland O. The use of hospital based injury surveillance systems in determining missing reports on the official occupational accident registers. Journal of Occupational Accidents. 1990;12(1-3):245-246. doi:10.1016/0376-6349(90)90111-8",
    "robson2010": "Robson LS, Bigelow PL. Measurement properties of occupational health and safety management audits: a systematic literature search and traditional literature synthesis. Canadian Journal of Public Health. 2010;101(Suppl 1):S34-S40. doi:10.1007/bf03403844",
    "brown2021": "Brown S, Brooks RD, Dong XS. Injury inequalities among U.S. construction workers. J Occup Environ Hyg. 2021;18(4-5):159-168. doi:10.1080/15459624.2021.1888958",
    "yoon2022": "Yoon N, Ari MD, Yorio PL, Iskander JK, D'Alessandro MD. Applying the CDC Science Impact Framework to the results of the National Institute for Occupational Safety and Health and the Bureau of Labor Statistics 2001 survey of respirator use and practices. J Occup Environ Hyg. 2022;19(6):394-407. doi:10.1080/15459624.2022.2063875",
    "dang2024": "Dang G, Marsh SM, Victoroff TM, Hale C, Watson J, Moller K, et al. Descriptive summary of fatal work-related injuries, Western States, 2011-2017. J Occup Environ Hyg. 2024;21(3):189-201. doi:10.1080/15459624.2024.2302470",
    "shockey2018": "Shockey TM, Babik KR, Wurzelbacher SJ, Moore LL, Bisesi MS. Occupational exposure monitoring data collection, storage, and use among state-based and private workers' compensation insurers. J Occup Environ Hyg. 2018;15(6):502-509. doi:10.1080/15459624.2018.1453140",
    "orellana2021": "Orellana C, Kreshpaj B, Burstrom B, Davis L, Frumento P, Hemmingsson T, et al. Organisational factors and under-reporting of occupational injuries in Sweden: a population-based study using capture-recapture methodology. Occup Environ Med. 2021;78(10):745-752. doi:10.1136/oemed-2020-107257",
    "gjertsen2022": "Gjertsen F, Lund J, Wergeland E. Accuracy of fatal occupational injury registration in a high-income country: a comparison of two-source capture-recapture estimates with the number of cases identified in four register systems in Norway, 2000-2003. Global Epidemiology. 2022;4:100072. doi:10.1016/j.gloepi.2022.100072",
    "khoe2026": "Khoe LC, Fitriana Saldi SR, Isbayuputra M, Mansyur M, Wiseman V, Asante A. Global reporting and underreporting of occupational diseases: a systematic review. PLoS One. 2026;21(3):e0345318. doi:10.1371/journal.pone.0345318",
    "lundstrom2023": "Lundstrom EW, Hendricks SA, Marsh SM, Groth CP, Smith GS, Bhandari R. Temporal trends in occupational injuries treated in US emergency departments, 2012-2019. Injury Epidemiology. 2023;10(1). doi:10.1186/s40621-023-00423-y",
    "kyung2023": "Kyung M, Lee SJ, Dancu C, Hong O. Underreporting of workers' injuries or illnesses and contributing factors: a systematic review. BMC Public Health. 2023;23(1). doi:10.1186/s12889-023-15487-0",
    "marsh2026": "Marsh SM, Derk SJ, Hendricks KJ. Nonfatal work-related injuries treated in hospital emergency departments in the U.S., 2012-2023. Journal of Safety Research. 2026;96:197-203. doi:10.1016/j.jsr.2025.12.012",
    "largo2014": "Largo TW, Rosenman KD. Surveillance of work-related amputations in Michigan using multiple data sources: results for 2006-2012. Occup Environ Med. 2014;72(3):171-176. doi:10.1136/oemed-2014-102335",
    "orriols2006": "Orriols R, Costa R, Albanell M, Alberti C, Castejon J, Monso E, et al. Reported occupational respiratory diseases in Catalonia. Occup Environ Med. 2006;63(4):255-260. doi:10.1136/oem.2005.022525",
    "scilli2026": "Scilli S, Modenese A. Occupational contact dermatitis in Italy: bridging the gap between estimated incidence and official reporting data. J Clin Med. 2026;15(18):7330. doi:10.3390/jcm15187330",
    "tse2009": "Tse LA, Yu IT, Goggins W, Clements M, Wang XR, Au JS, et al. Are current or future mesothelioma epidemics in Hong Kong the tragic legacy of uncontrolled use of asbestos in the past? Environ Health Perspect. 2009;118(3):382-386. doi:10.1289/ehp.0900868",
    "siu2003": "Siu OL, Phillips DR, Leung TW. Age differences in safety attitudes and safety performance in Hong Kong construction workers. J Safety Res. 2003;34(2):199-205. doi:10.1016/S0022-4375(02)00072-5",
    "wong2018": "Wong FKW, Chan APC, Wong AKD, Hon CKH, Choi TNY. Accidents of electrical and mechanical works for public sector projects in Hong Kong. Int J Environ Res Public Health. 2018;15(3):485. doi:10.3390/ijerph15030485",
    "lai2007": "Lai CH, Tsui KL, Kam CW. Work-related crushing injuries with amputations of digits, hands and forearms. Hong Kong Journal of Emergency Medicine. 2007;14(1):22-28. doi:10.1177/102490790701400105",
    "cao2025": "Cao Z, Zhou T, Miao S, Wang L, Wang Z. Exploring the economic occupational health, safety, and fatal accidents in high-risk industries. BMC Public Health. 2025;25(1). doi:10.1186/s12889-025-21583-0",
    "carson2004": "Carson CS, Khawaja S, Morrison TK. Revisions policy for official statistics: a matter of governance. IMF Working Paper No. 04/87. Washington (DC): International Monetary Fund; 2004. doi:10.5089/9781451851052.001",
    "un2019": "United Nations. Quality assurance in the global statistical system. In: United Nations national quality assurance frameworks manual for official statistics. New York: United Nations; 2019. p. 79-91. doi:10.18356/505b7c1d-en",
}


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def md_table(headers, rows):
    lines = ["| " + " | ".join(str(h) for h in headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(lines)


def pct(a, b, nd=2):
    d = (Decimal(str(a)) - Decimal(str(b))) / Decimal(str(b)) * 100
    q = Decimal("1").scaleb(-nd)
    return d.quantize(q, rounding=ROUND_HALF_UP)


# ---------------- tables ----------------
ind = read_csv("hk_industrial_annual_2016_2025.csv")
occ = read_csv("hk_occupational_injuries_annual_2016_2025.csv")
occ_fat = read_csv("hk_occupational_fatalities_2016_2025.csv")
work = read_csv("hk_work_fatalities_2016_2025.csv")
res = json.loads((S2 / "stage2_hk_results.json").read_text(encoding="utf-8"))
rr = res["rate_recheck"]["occupational_injury_rows"]

t1_rows = []
for a, o, f, w in zip(ind, occ, occ_fat, work):
    y = a["year"]
    t1_rows.append([y, a["fatalities"], w["work_fatalities"], f["occupational_fatalities"],
                    int(w["work_fatalities"]) - int(a["fatalities"]), o["occupational_injuries"]])

table1 = md_table(["Year", "Industrial accident deaths", "Work fatalities", "Occupational injury deaths",
                   "Work minus industrial difference", "Occupational injuries"], t1_rows)

t2a = [[a["year"], a["accidents"], a["fatalities"], a["employment"], a["accident_rate_per_1000"], a["fatality_rate_per_1000"]] for a in ind]
by_ind = read_csv("hk_industrial_by_industry_2024_2025.csv")
keep = ["Manufacturing", "Construction", "Food and beverage services", "Other industries", "TOTAL"]
t2b_rows = []
disp = {"Manufacturing": "Manufacturing", "Construction": "Construction",
        "Food and beverage services": "Food and Beverage Services",
        "Other industries": "Other Industries", "TOTAL": "Total"}
for name in keep:
    r = next(x for x in by_ind if x["industry"] == name)
    a25, d25 = int(r["accidents_2025"]), int(r["fatalities_2025"])
    t2b_rows.append([disp[name],
                     f"{a25:,} ({Decimal(a25)/Decimal(6486)*100:.2f}%)",
                     f"{d25} ({Decimal(d25)/Decimal(22)*100:.2f}%)",
                     f"{int(r['accidents_2024']):,}", r["fatalities_2024"]])
table2 = ("### Table 2A. Industrial accidents, deaths, employment, and rates, 2016-2025\n\n" + md_table(
    ["Year", "Accidents", "Deaths", "Employment", "Accident rate per 1,000 workers", "Fatality rate per 1,000 workers"], t2a) +
    "\n\n### Table 2B. Industrial accidents and deaths by industry, 2024-2025\n\n" + md_table(
    ["Industry", "Accidents 2025 (share)", "Deaths 2025 (share)", "Accidents 2024", "Deaths 2024"], t2b_rows))

t3_rows = []
for r in rr:
    t3_rows.append([r["year"], r["total_injuries"], r["occupational_fatalities"], r["nonfatal_injuries"],
                    f"{r['censtatd_annual_average']:,.2f}", f"{r['published_injury_rate_per_1000']:.1f}",
                    f"{r['round_total_1dp']:.1f}", f"{r['round_nonfatal_1dp']:.1f}",
                    "Yes" if r["match_total"] else "No", "Yes" if r["match_nonfatal"] else "No"])
table3 = md_table(["Year", "Occupational injuries", "Deaths", "Non-fatal injuries", "Annual average employment",
                   "Published rate", "Total-count recomputation", "Non-fatal recomputation",
                   "Total match", "Non-fatal match"], t3_rows)

recon = res["disease_reconciliation"]
t4a = []
for r in recon:
    t4a.append([r["year"], r["total_disease_cases"], r["excluded_five_cases"], r["residual_total_minus_excluded"],
                "" if r["industry_table_total"] is None else r["industry_table_total"],
                "" if r["match"] is None else ("Yes" if r["match"] else "No")])
det = read_csv("hk_occupational_diseases_2025_detail.csv")
t4b = [[r["disease"], r["cases_2025"], f"{Decimal(r['cases_2025'])/Decimal(332)*100:.2f}%"] for r in det if r["disease"] != "Total"]
table4 = ("### Table 4A. Occupational disease totals, five excluded categories, and industry table, 2016-2025\n\n" + md_table(
    ["Year", "Total confirmed cases", "Five excluded categories", "Total minus excluded", "Industry table total", "Match"], t4a) +
    "\n\n### Table 4B. Confirmed occupational disease cases by type, 2025\n\n" + md_table(
    ["Disease", "Cases", "Share of 332"], t4b))

# ---------------- manuscript body ----------------
abstract = (
    "Official occupational safety and health statistics inform prevention, yet consistency, "
    "rate reproducibility, and coverage boundaries are rarely documented. This audit "
    "evaluated Hong Kong's official statistics for 2016-2025 using 70 frozen sources, 19 panels, "
    "137 consistency checks, and 58 independent PDF re-extraction checks. In 2025, three "
    "work-related death counts coexisted: 22 industrial accident deaths, 33 work fatalities, and 273 occupational "
    "injury deaths. Industrial accidents declined 40.40% (10,883 to 6,486) while deaths rose 22.22% (18 to 22), and construction "
    "accounted for 95.45% of industrial accident deaths. All 90 industrial, industry-specific, and "
    "work-fatality rate cells were reproduced, whereas published occupational injury rates matched total-count "
    "denominators in 4 of 10 years and non-fatal denominators in 7 of 10 years. The 2025 total-count recomputation "
    "was 9.2 versus 9.1 published, implying a denominator 17,302.0 (0.60%) above annual average employment. Across "
    "11 editions, no revisions were detected in the 241 overlapping aggregate metric-year cells and the six detailed 2024-2025 tables examined. "
    "Occupational disease totals (332) and industry tables (23) differed by 309 cases in five excluded categories. "
    "Audited tables were internally consistent and industrial rates reproducible, but death counts are not interchangeable and denominator and coverage boundaries need explicit reporting."
)

body = """## INTRODUCTION

Occupational safety and health (OSH) statistics are used to set regulatory priorities, target inspections, evaluate prevention programs, and compare jurisdictions.{{ld2025}} In Hong Kong, the Labour Department publishes annual OSH statistics that combine accident notifications under the Factories and Industrial Undertakings Ordinance (FIUO), workplace reports under the Occupational Safety and Health Ordinance (OSHO), employee compensation claims under the Employees' Compensation Ordinance (ECO), and confirmed occupational disease cases under four ordinances.{{ld2025}} The same statistical product reports industrial accident deaths, work fatalities, occupational injury deaths, industrial accident rates, occupational injury rates, and occupational disease counts. The reports also publish rates per 1,000 workers and occupational disease tables, and bulletins summarize the same figures.{{ld2025}}{{ld_bulletin}} Users may cite one of these series as a summary of work-related harm, although each series is generated by a separate legal reporting route.

Four measurement questions arise when these tables are used. First, death counts from different legal universes are published side by side without a reconciliation table, so three values may be read as competing estimates of one quantity. Second, injury rates depend on denominators, and a published rate can be reproduced only when the numerator and denominator are both specified.{{zhang2023}} Rates can be quoted without the population at risk, and counts from one table can be compared with rates from another. Third, annual editions may revise earlier years, and users need to know whether historical series are stable across versions.{{carson2004}} Fourth, occupational disease industry tables may cover only a subset of reported diseases, so a total-to-industry comparison can conflate coverage design with disease burden. Audit and surveillance studies outside Hong Kong have examined underreporting, completeness, and data linkage for occupational injuries and diseases.{{wiatrowski2014}}{{ueland1990}}{{robson2010}}{{orellana2021}}{{gjertsen2022}}{{khoe2026}}{{kyung2023}}{{lundstrom2023}}{{marsh2026}} These studies establish that official records underestimate work-related harm and that different data systems capture different populations, but they do not test whether a single published statistical yearbook reproduces its own tables, rates, and cross-edition series. International statistical quality frameworks call for documented sources, methods, and revision policies, yet application to a national or territorial OSH yearbook is uncommon.{{un2019}}

Hong Kong-specific studies have described injury patterns or institutional context rather than the statistical product. A descriptive study of construction accidents used Labour Department reports for 2011-2017 and reported 25,182 injuries and 140 fatalities, with descriptive rates per 100 and per 100,000 workers.{{shafique2019}} An institutional analysis argued that the industrial accident rate had plateaued and that underreporting was likely, without auditing the published tables.{{rowlinson2019}} An earlier thesis examined construction OSH before 1999.{{chu1999}} Studies of construction safety attitudes, electrical and mechanical works accidents, crushing injuries, and mesothelioma have documented specific hazards or health outcomes.{{siu2003}}{{wong2018}}{{lai2007}}{{tse2009}} None of these studies compared the three death series, recomputed the full set of published rates, tested cross-edition consistency, or reconciled occupational disease coverage for the 2016-2025 editions.

Six research questions guided this audit: (RQ1) how the three work-related death counts differ over 2016-2025; (RQ2) whether industrial accident counts, deaths, and rates move consistently and how deaths are distributed across industries; (RQ3) whether published injury rates can be reproduced from public numerators and denominators; (RQ4) how occupational disease totals reconcile with industry tables; (RQ5) whether overlapping years are revised across annual editions; and (RQ6) whether external sources can validate the Hong Kong rates. The audit makes five contributions: a cell-level reconstruction of the three death sequences for 2016-2025; a recomputation of 90 published industrial, industry-specific, and work-fatality rate cells plus an implied-denominator analysis of the occupational injury rate; a cross-edition comparison of 11 annual editions; a coverage reconciliation linking occupational disease totals to the industry table; and a documented boundary for external comparison using Eurostat ESAW, ILOSTAT, Singapore, and Korea.

In 2025, the official statistics reported 22 industrial accident deaths, 33 work fatalities, and 273 occupational injury deaths. Industrial accidents fell 40.40% from 2016 to 2025 while industrial accident deaths rose 22.22%, and construction accounted for 95.45% of industrial accident deaths in 2025. All 90 published industrial, industry-specific, and work-fatality rate cells were reproduced, but the occupational injury rate series could not be reproduced with a single denominator from public employment data (total-count matches 4 of 10 years, non-fatal matches 7 of 10 years). No revisions appeared in 241 overlapping aggregate cells or six detailed 2024-2025 tables across 11 editions, and the 2025 industry table excluded 309 of 332 cases in five specified categories. These findings define how the statistics can be cited without misreading coverage or precision.

## MATERIALS AND METHODS

### Data Sources and Freeze

The audit used publicly available official statistics published by the Labour Department and the Census and Statistics Department (C&SD) of Hong Kong. The primary series were the 11 annual editions of Occupational Safety and Health Statistics (2015-2025), the 11 OSH bulletins (issues 16-26, 2015-2025), the first-half 2026 summary, and 41 quarterly C&SD employment reports covering 2015 quarter 4 through 2025 quarter 4.{{ld2025}}{{ld2024}}{{ld_bulletin}}{{csd}} The 2015-2025 editions tested overlapping-year revisions; 2016-2025 analysis tables came from the 2025 edition and were compared with the 2024 edition. All 70 source files (168,388,408 bytes) comprised 68 documents (11 annual editions, 11 bulletins, the first-half 2026 summary, 41 quarterly reports, three archived pages, and the Shafique and Rafiq 2019 full text) and two derived JSON files (censtatd_quarterly_totals.json and censtatd_annual_average.json); all were frozen on 31 December 2026 with SHA-256 checksums (Supplementary Table S1). The 2025 annual report records accident figures as at 31 March 2026, and the 2024 report records figures as at 28 March 2025.{{ld2025}}{{ld2024}} Print page numbers from the source reports are given in the figure captions and Supplementary Tables S1-S7.

### Definitions and Legal Scope

Three death series were analyzed as published. Industrial accident deaths cover deaths from industrial activities in industrial undertakings as defined under the FIUO. Work fatalities cover deaths from industrial activities in industrial undertakings under the FIUO and deaths related to work activities at workplaces in Hong Kong falling under the OSHO. Occupational injury deaths are deaths among cases reported under the ECO that resulted in death or incapacity for work of over three days, including cases outside the OSHO jurisdiction such as natural diseases and events outside Hong Kong.{{ld2025}} Occupational diseases are confirmed cases reported under the OSHO, the ECO, the Occupational Deafness (Compensation) Ordinance, and the Pneumoconiosis and Mesothelioma (Compensation) Ordinance.{{ld2025}} Industry categories follow the Hong Kong Standard Industrial Classification (HSIC) Version 2.0. Industrial employment in construction covers manual workers on construction sites only, whereas manufacturing and food and beverage services employment cover the corresponding industry workforce.{{ld2025}}{{ld2024}} Published rates are expressed per 1,000 workers. The annual report cautions that components vary across jurisdictions in legal reporting requirements, economic sectors, and workforce definition.{{ld2025}}

### Panels, Recomputation, and Audit Checks

Nineteen comma-separated values (CSV) panels were constructed from the frozen sources, including ten-year annual series (2016-2025), 2024-2025 industry and accident-type tables, disease tables, employment series, rate rechecks, and external benchmarks (Table S1). All counts were taken as printed, and no value was imputed. Percentages and changes were calculated with Decimal arithmetic and reported to two decimal places; rate comparisons used the published number of decimal places (one decimal for rates per 1,000 and three decimals for fatality rates). Three types of audit checks were performed. First, internal closure: subgroup counts were summed and compared with published totals for four industrial industries, seven manufacturing subsectors, 23 industrial accident types, 14 occupational injury industry sections, 23 occupational injury accident types, 22 diseases in each of 10 years, and five disease codes in 2024 and 2025. Second, rate recomputation: published rates were recomputed as numerator divided by published employment or C&SD annual average employment, multiplied by 1,000, and rounded with Decimal ROUND_HALF_UP to the published number of decimals. Third, implied denominator analysis: for occupational injury rates, the denominator implied by the published rate was calculated as total injuries divided by published rate multiplied by 1,000, and compared with C&SD annual average employment. The total-count specification used all occupational injuries as numerator, and the non-fatal specification subtracted occupational injury deaths.

Cross-edition consistency was assessed in two stages. Stage 1 compared 11 annual editions across 10 adjacent pairs, covering 87 overlapping years and 241 metric-year cells that appeared in at least two editions. The compared metrics were industrial accidents, industrial deaths, industrial employment, industrial accident rate, industrial fatality rate, occupational injuries, occupational injury rate, work fatalities, work fatality rate, occupational disease total, and five disease categories (occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning). Stage 2 compared six detailed 2024-2025 tables cell by cell for 2024 values: industrial accidents by industry (13 rows), industrial accidents by accident type (24 rows including total), occupational injuries by industry (15 rows), occupational injuries by accident type (24 rows), occupational diseases by industry (15 rows; five disease codes 3, 8, 14, 16 and 40 plus total for 2024 and 2025), and occupational diseases by type (23 rows).

External validation used the Eurostat accidents at work (ESAW) dataset hsw_n2_01 for Hong Kong and Belgium (control) for 2023, queried on 31 December 2026.{{eurostat}} The Belgium query served as a positive control to distinguish an empty Hong Kong result from endpoint failure. The ILOSTAT fatal occupational injury indicator was queried once for Hong Kong, and one fallback application programming interface attempt also failed; neither was retried. Neighboring economy figures were taken from frozen 2025 official publications for Singapore (Ministry of Manpower) and the Republic of Korea (Ministry of Employment and Labor) and converted to per 100,000 workers by multiplying per-1,000 values by 100 or per-10,000 values by 10.{{sg_mom}}{{kr_moel}} These comparisons were descriptive and were not treated as same-definition rate differences.

### Verification, Reporting, and Ethics

Two independent scripts were used. The construction script generated the 19 panels and ran 137 assertions covering cell equality, closure, percentages, rate rounding, and cross-table consistency. An independent verification script directly opened the 2024 and 2025 annual report portable document format (PDF) files, re-extracted each value in the 2024-2025 tables, and recomputed all rate cells with Decimal arithmetic; 58 assertions passed. Zero discrepancies were allowed. The audit is a secondary analysis of published aggregate tables and is reported following the Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) guideline for cross-sectional studies (checklist provided as a supplementary file). Analyses used Python 3.14.7 and the open-source projects PyMuPDF 2.0, matplotlib 3.11.2, NumPy 2.5.3, and Pillow 12.3.0. No human subjects were involved, no individual-level data were accessed, and institutional review board approval and informed consent were not required.

## RESULTS

### Three Coexisting Death Counts

In 2025, the annual report listed 22 industrial accident deaths, 33 work fatalities, and 273 occupational injury deaths (Table 1). The work-minus-industrial difference across 2016-2025 was 16, 10, 8, 11, 5, 8, 7, 8, 6, and 11, ranging from 5 to 16 (Figure 1B). Work fatalities exceeded industrial accident deaths in every year, with the smallest difference in 2020 (5) and the largest in 2016 (16). Occupational injury deaths ranged from 203 in 2016 to 286 in 2023 and 273 in 2025, an increase of 34.48% from 2016 to 2025, while industrial accident deaths ranged from 16 to 29 and work fatalities from 24 to 39. Occupational injury counts decreased from 35,768 to 26,365 over the period (Table 1). Between 2024 and 2025, occupational injury deaths rose 17.67% (232 to 273) while total occupational injuries fell 7.85% (28,612 to 26,365). The three series therefore describe different populations and should not be used interchangeably.

### Industrial Accidents, Deaths, Rates, and Industry Concentration

From 2016 to 2025, industrial accidents fell from 10,883 to 6,486 (-40.40%) and industrial employment fell from 635,930 to 581,925 (-8.49%) (Table 2A). Industrial accident deaths rose from 18 to 22 (+22.22%), the accident rate fell from 17.1 to 11.1 per 1,000 workers (-35.09%), and the fatality rate rose from 0.028 to 0.038 per 1,000 workers (+35.71%) (Figure 2A). All 20 industrial rate and fatality-rate cells were reproduced from the published numerators and employment denominators. In 2025, 6,486/581,925 x 1,000 = 11.1458 at four decimal places (11.146 at three; 11.1 at one decimal place, matching the published rate) and 22/581,925 x 1,000 = 0.0378 (published 0.038). From 2024 to 2025, accidents fell 12.01% (7,371 to 6,486), employment fell 2.71%, the accident rate fell from 12.3 to 11.1 (-9.76%), and the fatality rate rose from 0.037 to 0.038 (+2.70%).

Deaths were concentrated in construction. In 2025, manufacturing recorded 686 accidents and 0 deaths, construction 2,425 accidents and 21 deaths, food and beverage services 2,823 accidents and 0 deaths, and other industries 552 accidents and 1 death. The four categories summed to 6,486 accidents and 22 deaths (Table 2B). The 2024 pattern was 743, 3,037, 3,105, and 486 accidents with 1, 14, 0, and 7 deaths. Construction's share of accidents fell from 41.20% to 37.39%, while its share of deaths rose from 63.64% to 95.45%. Accident changes from 2024 to 2025 were -20.15% in construction, -9.08% in food and beverage services, -7.67% in manufacturing, and +13.58% in other industries. Over 2016-2025, construction accidents fell from 3,720 to 2,425 (-34.81%) and the construction accident rate from 34.5 to 21.3 per 1,000 manual workers (-38.26%), while construction deaths rose from 10 to 21 and the fatality rate from 0.093 to 0.184. Construction manual-worker employment was 114,005 in 2025 and 107,799 in 2016. In 2025, the construction accident rate of 21.3 per 1,000 manual workers was higher than the rates for food and beverage services (12.9) and manufacturing (9.1). All 60 industry-specific rate cells for construction, food and beverage services, and manufacturing were reproduced. In 2025, the 23 industrial accident types summed to 6,486 accidents and 22 deaths, and the 2024 23-type table summed to 7,371 accidents and 22 deaths. The five largest categories in 2025 were slip, trip, or fall on the same level (1,786, 27.54%), lifting or carrying (1,034, 15.94%), contact with a hot surface or substance (777, 11.98%), hand tools (583, 8.99%), and moving objects (581, 8.96%), accounting for 4,761 accidents (73.40%). Falls from height accounted for 278 accidents and 6 deaths, and asphyxiation for 4 accidents and 4 deaths.

### Occupational Injuries and Rate Reproducibility

Occupational injuries reported under the ECO declined from 35,768 in 2016 to 26,365 in 2025 (-26.29%), and the published rate fell from 11.9 to 9.1 per 1,000 employees (-23.53%) (Table 3). In 2025, the 14 industry sections and 23 accident types both summed to 26,365 injuries and 273 deaths. The largest industry sections were public administration and social and personal services (6,718; 25.48%; 31 deaths), accommodation and food services (4,093; 15.52%; 17 deaths), professional and business services (3,995; 15.15%; 47 deaths), transportation, storage, postal and courier services (2,702; 10.25%; 35 deaths), and construction (2,699; 10.24%; 51 deaths). The other industries section recorded 201 injuries and 25 deaths, up from 5 deaths in 2024. By accident type, slip, trip, or fall on the same level accounted for 9,406 injuries (35.68%) and lifting or carrying for 4,228 (16.04%). The "others" accident type recorded 1,676 injuries and 228 deaths, which was 83.52% of all occupational injury deaths (81.90% in 2024).

The published occupational injury rate was not uniquely reproducible from public employment data. Using C&SD annual average employment for 2016-2025, total injuries divided by employment matched the published rate in 4 of 10 years (2017, 2018, 2022, and 2023), and non-fatal injuries matched in 7 of 10 years (2016, 2017, 2019, 2020, 2021, 2024, and 2025) (Table 3, Figure 2B). No single specification matched all 10 years. In 2016, the total-count recomputation was 12.0 and the non-fatal recomputation was 11.9 against a published 11.9. In 2024, the total-count recomputation was 9.9 and the non-fatal recomputation was 9.8 against a published 9.8. For 2025, the four quarterly total employment figures were 2,887,193, 2,870,948, 2,881,072, and 2,880,590, giving an annual average employment of 2,879,950.75. The total-count recomputation was 9.1547 (rounded 9.2) against a published 9.1, and the non-fatal recomputation was 9.0599 (9.1). A published rate of 9.1 implies an approximate total-count denominator of about 2,897,252.7 assuming the published rate is exactly 9.1, which is 17,302.0 (0.60%) above the annual average employment. The non-fatal implied denominator was about 2,867,252.7. For comparison, work fatalities were 34, 39, 24, 33, 26, 33, 32, 32, 28, and 33 from 2016 to 2025. In 2025, 33 work fatalities divided by annual average employment gave 0.01146 (published 0.011), and all 10 work-fatality rate cells were reproduced. Reproduction of the 10 work-fatality rate cells at three-decimal published precision is consistent with the published denominator but does not independently confirm the denominator rule. A written confirmation request on the official denominator rule is pending with the Labour Department and C&SD.

### Occupational Diseases and Industry-Table Coverage

In 2025, the annual report confirmed 332 occupational disease cases, with the 22 disease rows summing to 332 (Table 4). The leading categories were occupational deafness (186; 56.02%), silicosis (89; 26.81%), mesothelioma (22; 6.63%), tenosynovitis of the hand or forearm (13; 3.92%), and asbestosis (9; 2.71%). Tuberculosis and compressed air illness each recorded 4 cases, gas poisoning 3 cases (2 incidents), Streptococcus suis (S. suis) infection 1, occupational dermatitis 1, and the remaining 12 disease categories recorded 0. The industry table for 2025 contained 23 cases across five disease codes (compressed air illness 4, tenosynovitis 13, tuberculosis 4, S. suis infection 1, and occupational dermatitis 1), and the 14 industry sections summed to 23. In 2024, the five industry-table codes were 1, 18, 3, 0, and 1 (total 23), and the five excluded categories were 160, 79, 8, 3, and 16 (total 266). The five excluded categories accounted for 186 + 89 + 22 + 9 + 3 = 309 cases in 2025 (93.07%), and 332 - 309 = 23 matched the industry table (6.93%). The same closure held in 2024 (289 - 266 = 23) and 2023 (383 - 359 = 24, matching the 2023 column of the 2024 industry table). For 2016-2022, only the residual after excluding the five categories could be calculated (82, 54, 50, 48, 23, 41, and 25 cases), because the comparable five-code industry table appears only in the 2024 and 2025 editions for 2023-2025. The 2016 edition industry table listed eight disease codes and later editions changed the code set, so early industry tables are not directly comparable with the five-code table.

The ten-year disease totals were 334, 304, 400, 442, 216, 534, 464, 383, 289, and 332, fluctuating between 216 in 2020 and 534 in 2021. The 2025 total was 14.88% higher than 2024, 37.83% lower than the 2021 peak, and 0.60% lower than 2016.

### Cross-Edition Consistency

Across the 11 annual editions (2015-2025), the 10 adjacent pairs covered 87 overlapping years, with 7 overlapping years for 2015-2016, 8 for 2016-2017, and 9 for each remaining pair. In the 241 overlapping aggregate metric-year cells observed in at least two editions, no value differed (Table S7). In the second-stage comparison of the 2024 and 2025 editions, the 2024 columns were identical cell by cell in all six detailed tables: 13 industry rows, 24 accident-type rows, 15 occupational injury industry rows, 24 occupational injury accident-type rows, 15 x 12 disease industry cells, and 23 disease rows. These results apply only to the editions examined. The 2025 figures were recorded as at 31 March 2026 and remain subject to later revision.

### External Comparison

Eurostat ESAW dataset hsw_n2_01 returned an empty response for Hong Kong (Hypertext Transfer Protocol [HTTP] status 200, value object empty, geo dimension size 0), whereas the same query for Belgium returned 18,359 bytes of data, confirming that the dataset does not cover Hong Kong. One ILOSTAT indicator query for Hong Kong timed out after 25 seconds and one fallback application programming interface attempt returned HTTP 400; no further retries were made, so no ILOSTAT series was used. Eurostat ESAW is a European statistical collection that does not include Hong Kong, and ILOSTAT returned no usable series; these absences reflect territorial coverage and reporting constraints rather than a quality judgement. For 2025, Hong Kong's published per-1,000 rates correspond to 1.1 per 100,000 for work fatalities, 3.8 per 100,000 for industrial fatalities, and 910 per 100,000 for occupational injuries, an 827-fold range across the three definitions (Table S6). The corresponding figures were 0.96 per 100,000 workers for fatal injuries in Singapore, 3.83 per 100,000 insured workers for accident deaths in Korea, and 9.9 per 100,000 insured workers for all accident and disease deaths in Korea. These figures differ in legal coverage and denominator and are reported as scale and definition sensitivity only, not as same-definition comparisons.

## DISCUSSION

### Principal Findings

Four findings summarize the audit. First, three official death counts coexist in the same statistical product, and their differences (5-16 between work and industrial fatalities) reflect distinct reporting statutes rather than competing estimates of one quantity. Second, industrial accident counts fell by 40.40% over the decade while deaths rose by 22.22% and the fatality rate by 35.71%, with 21 of 22 industrial accident deaths in 2025 occurring in construction. Third, 80 of 80 industrial and industry-specific rate cells and 10 of 10 work-fatality rate cells were reproduced, but the ECO-based occupational injury rate series was not uniquely reproducible from public employment data, with a 0.60% implied denominator gap in 2025. Fourth, no revisions were detected in the 241 overlapping aggregate metric-year cells and six detailed 2024-2025 tables examined across 11 editions, while the occupational disease industry table, as printed, excludes five specified categories and covers 23 of 332 cases (6.93%).

### Comparison with Prior Work

The audit extends the Hong Kong literature in scope and method. Shafique and Rafiq analyzed construction occupational accidents from 2011 to 2017, reporting 25,182 injuries and 140 fatalities, and recommended prevention measures for the construction sector.{{shafique2019}} Their analysis did not examine the three death universes, employment denominators, cross-edition revisions, or occupational disease tables, and their construction injury series comes from a different reporting route (ECO) than industrial accidents. Rowlinson argued from an institutional analysis that the accident rate had plateaued and that underreporting was likely, drawing on the ratio of fatalities to accidents and informal industry discussions.{{rowlinson2019}} The present audit provides cell-level evidence on the published tables but does not estimate undocumented cases. Chu described construction OSH before 1999, a period outside the present series.{{chu1999}} Earlier Hong Kong studies addressed specific hazards and settings. Siu et al. compared safety attitudes and safety performance across age groups in construction workers, Wong et al. analyzed electrical and mechanical works accidents in public sector projects, Lai et al. described work-related crushing amputations, and Tse et al. projected mesothelioma trends from historical asbestos use.{{siu2003}}{{wong2018}}{{lai2007}}{{tse2009}} Economic analyses of high-risk industries use official fatal accident counts as inputs, making their definition and reproducibility consequential.{{cao2025}}

The denominator and coverage findings align with international surveillance research. Completeness studies of the US Bureau of Labor Statistics survey and workers' compensation data show that underreporting arises at multiple steps between work and record.{{wiatrowski2014}} In Sweden, capture-recapture analysis estimated substantial underreporting of non-fatal injuries and linked underreporting to organizational factors.{{orellana2021}} In Norway, two-source capture-recapture estimates exceeded the number of cases identified across four register systems for fatal occupational injuries.{{gjertsen2022}} A systematic review documented workers' underreporting and its contributing factors.{{kyung2023}} Emergency department and multi-source surveillance capture injuries outside employer records, and comparisons show gaps for respiratory disease, contact dermatitis, and occupational disease reporting.{{lundstrom2023}}{{marsh2026}}{{largo2014}}{{orriols2006}}{{scilli2026}}{{khoe2026}} The present audit differs in objective: it does not estimate the true burden, but determines whether the published tables reproduce their own components and rates. It follows the tradition of audit sampling for multisource official statistics and revision governance, which treat reproducibility and documentation as quality dimensions.{{zhang2023}}{{carson2004}}{{un2019}} Within this journal, Brown et al. documented injury inequalities among U.S. construction workers, illustrating how industry and demographic stratification changes the interpretation of construction injury statistics.{{brown2021}} Dang et al. combined multiple fatality sources and full-time-equivalent denominators and reported rates by industry.{{dang2024}} The present audit treats those two design choices, the numerator universe and the denominator, as central to the Hong Kong series. Yoon et al. evaluated how national survey data are used in policy and surveillance, and Shockey et al. showed that administrative data collection and storage practices constrain the use of workers' compensation data.{{yoon2022}}{{shockey2018}} These studies support documenting a statistical product's collection route, numerator, and denominator before external comparison.

### Implications for Reporting and Use

Three reporting rules follow from the results. For any citation of work-related deaths, the three counts should be reported together with their legal definition: industrial accident deaths under the FIUO, work fatalities under the FIUO and OSHO, and ECO-reported occupational injury deaths. A single count presented as work-related deaths in Hong Kong is ambiguous by a factor of up to 12.4 in 2025 (22 versus 273). For rate comparisons, the numerator and denominator should be stated together with the year and population. Industrial rates use an industrial workforce denominator under the FIUO, construction rates use manual workers on construction sites only, and occupational injury rates use an ECO reporting universe that includes cases outside OSHO jurisdiction. For occupational disease comparisons, researchers should report the total table and the industry table together, because the industry table excludes five specified categories (occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning) that together accounted for 93.07% of confirmed cases in 2025 and includes 23 of 332 cases (6.93%). These three rules reduce the risk that a decline in reported accidents is read as an equivalent decline in work-related mortality. The 21 construction deaths in 2025 and the concentration of occupational injury deaths in the others accident category (228 of 273) identify where case-level review and coding audits would add information beyond the published tables.{{zhang2023}}

For prevention priority setting, the three rules determine which published series can support exposure and risk analyses: industrial accident tables support sector-level targeting, the three death counts should be cited together, and the occupational disease industry table applies only to the five included categories. Surveillance practice can use the same procedure to verify numerators, denominators, and coverage before allocating inspection or prevention resources.

### External Comparison and Transferability

External comparison to Singapore and Korea illustrates the scale of definition effects rather than a safety ranking. Hong Kong's own three rates span 827-fold, and the two Hong Kong fatality rates (1.1 and 3.8 per 100,000) are of the same order of magnitude as the Singapore and Korean figures (0.96, 3.83, and 9.9), a proximity that reflects denominator and coverage choices rather than comparable safety levels. Global reviews of occupational disease reporting likewise document wide heterogeneity across national systems.{{khoe2026}} Accordingly, the audit's transferable contribution is a procedure: define the death universe, recompute rates with published denominators, verify cross-edition stability, and reconcile table coverage. The procedure applies to official OSH statistical yearbooks that publish the required numerators, denominators, and multi-edition tables, and requires only public documents.

### Limitations

This audit used aggregate published tables only and did not access individual case files, working hours, occupation, exposure, or severity data. The C&SD quarterly employment series could not uniquely reproduce the published occupational injury rates, and the official denominator rule has not been confirmed in writing by the Labour Department or C&SD. The 0.60% gap is consistent with an unreported denominator definition or inclusion rule and is not treated as evidence that the published rate is wrong. The C&SD series measures total persons engaged, including working proprietors and partners, and may differ from an employees-only denominator; no employees-only series was tested. The 2025 figures were recorded as at 31 March 2026 and may be revised in later editions. Only the 2024 and 2025 editions were compared cell by cell in stage 2, although stage 1 covered 11 editions. The disease codes in the industry table changed between the 2016 and 2025 editions, and residuals for 2016-2022 could not be checked against an industry table. External comparison was limited: Eurostat ESAW does not cover Hong Kong, ILOSTAT returned no usable series, and the Singapore and Korean figures differ in legal coverage and denominator. The literature search covered OpenAlex, Crossref, PubMed, Europe PMC, and arXiv. DBLP required a browser check and was not answered, and CNKI, Scopus, Web of Science, Semantic Scholar, and Embase were not searched, so regional OSH studies indexed only in those databases may have been missed. Only one of the three closest studies was read in full text. All findings are descriptive and do not support causal or true-incidence inference.

### Future Directions

Future work can address written confirmation of the occupational injury rate denominator from the Labour Department and C&SD, comparison of later editions, and harmonized extraction of fatal and non-fatal counts from additional jurisdictions that publish their definitions, numerators, and denominators. Case-level linkage to hospital or compensation records, where access is possible, would allow quantitative assessment of underreporting that the aggregate audit cannot provide. The three reporting rules above support using Hong Kong's official OSH statistics for prevention priority setting.

## CONCLUSIONS

The audited Hong Kong OSH statistics were internally closed at the subgroup level, and published industrial, industry-specific, and work-fatality rates were reproducible from published numerators and denominators. Three work-related death counts (22, 33, and 273 in 2025) are not interchangeable, the ECO-based occupational injury rate was not uniquely reproducible from public quarterly employment data, and the occupational disease industry table includes 23 of 332 cases (6.93%), with 309 cases (93.07%) in five excluded categories. Across 11 editions, no revisions were detected in the 241 overlapping aggregate metric-year cells and the six detailed 2024-2025 tables examined. Citations, comparisons, and prevention analyses should report the numerator universe, denominator, and table coverage alongside the number. The audit does not estimate underreporting or true incidence, and it does not replace the definitions published by the Labour Department. It provides a reproducible procedure that users can apply before citing a table. The statistics remain useful for OSH monitoring and prevention prioritization when these boundaries are stated explicitly.

## ACKNOWLEDGMENTS

The author thanks the Labour Department and the Census and Statistics Department of the Hong Kong Special Administrative Region for making the source tables publicly available.

## DECLARATION OF INTEREST STATEMENT

The author reports there are no competing interests to declare.

## FUNDING

No funding was obtained for this study.

## DECLARATION OF GENERATIVE AI USE

Generative artificial intelligence tools were used in the preparation of this manuscript. DeepSeek models in an automated research workflow assisted with literature searching, drafting analysis code, and drafting text. External large language models provided independent adversarial review in two rounds: the first round used DeepSeek (deepseek-v4-pro) as adversarial reviewer, Zhipu GLM-5.3 as verification reviewer, inclusionAI Ling-flash-2.0 as independent fast reviewer, and Alibaba Qwen3.6-35B-A3B as independent adversarial reviewer, while a Moonshot Kimi-K2.6 review did not return a response; the second round used DeepSeek (deepseek-v4-pro) as adversarial reviewer, Zhipu GLM-5.3 as verification reviewer, inclusionAI Ling-flash-2.0 as independent fast reviewer, and ByteDance Seed-OSS-36B-Instruct as independent adversarial reviewer. All numerical results were computed and verified against the frozen sources by reproducible scripts, and the author is responsible for the content and integrity of the manuscript.

## DATA AVAILABILITY STATEMENT

All 70 source files, with source URLs or derivation notes and SHA-256 checksums, are listed in Supplementary Table S1 and in the repository source manifest; the 68 source documents are publicly available from the Labour Department and the Census and Statistics Department of the Hong Kong Special Administrative Region, and key sources are cited as References 1, 2, 15, and 22-26. The 19 derived CSV panels, the data dictionary, figure source data, analysis and verification scripts, and gate outputs are openly available in a public repository; to preserve double-anonymous review, the repository link is given on the Title Page (Not to Review) and will be restored here in the accepted version. The Supplementary Material (Tables S1-S7) contains the panel inventory, source manifest, summary tables, and cross-edition checks. No individual-level or restricted data were used.

## REFERENCES

__REFERENCES__

## TABLES

### Table 1. Three official work-related death counts and occupational injuries, Hong Kong, 2016-2025

{TABLE1}

Note: Industrial accident deaths cover industrial undertakings under the Factories and Industrial Undertakings Ordinance. Work fatalities cover industrial undertakings under the Factories and Industrial Undertakings Ordinance and workplaces under the Occupational Safety and Health Ordinance. Occupational injury deaths cover cases reported under the Employees' Compensation Ordinance resulting in death or incapacity for work of over three days. The 2025 figures were recorded as at 31 March 2026. The difference column equals work fatalities minus industrial accident deaths.

### Table 2. Industrial accidents, deaths, employment, rates, and industry structure, Hong Kong

{TABLE2}

Note: Rates are per 1,000 workers. Construction employment covers manual workers on construction sites only, whereas manufacturing and food and beverage services employment cover the corresponding industry workforce. Percentages in Table 2B are shares of the 2025 total.

### Table 3. Occupational injury rate recomputation using annual average employment, Hong Kong, 2016-2025

{TABLE3}

Note: Annual average employment is the mean of four quarterly total persons engaged from Census and Statistics Department reports. Total-count recomputation = all occupational injuries / annual average employment x 1,000. Non-fatal recomputation = (occupational injuries minus occupational injury deaths) / annual average employment x 1,000. Values are rounded to one decimal place for comparison with the published rate. The published rates matched total-count recomputation in 4 of 10 years and non-fatal recomputation in 7 of 10 years. In 2025, the published rate of 9.1 implies an approximate total-count denominator of about 2,897,252.7 assuming the published rate is exactly 9.1, which is 17,302.0 (0.60%) above the annual average employment of 2,879,950.75; the non-fatal implied denominator was about 2,867,252.7. This table is a reproducibility check and is not presented as the official calculation method.

### Table 4. Occupational disease totals and industry-table coverage, Hong Kong

{TABLE4}

Note: The five excluded categories are occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning. The five-code industry table comparable to the 2025 edition is provided in the 2024 and 2025 editions for 2023-2025; for 2016-2022, only the residual after subtracting the five categories from the total is shown. The 2016 edition industry table listed eight disease codes (3, 8, 14, 16, 22, 40, 44, and 48) and later editions changed the code set, so early industry tables cannot be combined directly with the five-code table. In 2025, the five included codes were compressed air illness (4), tenosynovitis of the hand or forearm (13), tuberculosis (4), Streptococcus suis (S. suis) infection (1), and occupational dermatitis (1). Shares in Table 4B are of 332 total cases. Table 4B shows the 10 nonzero disease categories; the remaining 12 listed disease categories recorded zero.

## FIGURE CAPTIONS

Figure 1. Three official work-related death counts and their difference, Hong Kong, 2016-2025. Panel A shows industrial accident deaths and work fatalities (left axis) and occupational injury deaths (right axis). Panel B shows work fatalities minus industrial accident deaths (number of deaths). Data are from the Labour Department Occupational Safety and Health Statistics 2025 (annual report pages 39 to 41) and the occupational fatality series in the 2025 bulletin.

Figure 2. Industrial accident and death indices and occupational injury rate recomputation, Hong Kong, 2016-2025. Panel A shows industrial accidents, industrial accident deaths, and the industrial fatality rate indexed to 2016 = 100. Panel B compares the published occupational injury rate with recomputations using annual average employment as denominator and total injuries or non-fatal injuries as numerator. Published rate values are from the 2025 annual report page 40; employment values are from Census and Statistics Department quarterly reports.
"""

# fix typo risk "with 1,14, 0" -> "with 1, 14, 0"
body = body.replace("with 1,14, 0, and 7 deaths", "with 1, 14, 0, and 7 deaths")

# ---------------- citation processing ----------------
order = []
used = []


def repl(match):
    keys = [k.strip() for k in match.group(1).split(",")]
    nums = []
    for k in keys:
        if k not in REFS:
            raise KeyError(f"unknown citation key: {k}")
        if k not in order:
            order.append(k)
        nums.append(order.index(k) + 1)
    nums = sorted(set(nums))
    return "^" + ",".join(str(n) for n in nums) + "^"


body = re.sub(r"\{\{([a-zA-Z0-9_,\s]+)\}\}", repl, body)
# collapse adjacent superscripts like ^1^^2^ -> ^1,2^
def collapse(m):
    nums = []
    for part in m.group(0).split("^"):
        if part.strip():
            nums.extend(int(x) for x in part.split(","))
    nums = sorted(set(nums))
    return "^" + ",".join(str(n) for n in nums) + "^"


body = re.sub(r"\^[\d,]+\^(?:\^[\d,]+\^)+", collapse, body)

refs_md = "\n".join(f"{i}. {REFS[k]}" for i, k in enumerate(order, 1))

title = "Counting work-related deaths, recomputing injury rates, and reconciling occupational disease coverage: a measurement audit of Hong Kong's official occupational safety and health statistics, 2016-2025"
keywords = "Compensation claims data quality; Data revisions; Denominator verification; Pneumoconiosis; Surveillance completeness; Underreporting"

manuscript = (
    "# " + title + "\n\n## ABSTRACT\n\n" + abstract + "\n\n**Keywords:** " + keywords + "\n\n" +
    body.replace("__REFERENCES__", refs_md)
    .replace("{TABLE1}", table1)
    .replace("{TABLE2}", table2)
    .replace("{TABLE3}", table3)
    .replace("{TABLE4}", table4)
)

# word counts
abstract_words = len(abstract.split())
sec = manuscript.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
body_lines = [ln for ln in sec.splitlines() if not ln.startswith("#")]
body_words = len(" ".join(body_lines).split())
body_words_with_headings = len(sec.split())
body_from_intro = body_words
assert body_words <= 4950, body_words
assert 185 <= abstract_words <= 200, abstract_words
assert "https://github.com" not in manuscript
assert ("wang" + "cheng" + "xuan" + "junhui") not in manuscript
assert ("1626" + "3597@" + "cumt." + "edu.cn") not in manuscript
assert ("Cheng" + "xuan") not in manuscript and ("0009-0002-" + "9609-2968") not in manuscript
assert "China University of Mining" not in manuscript
assert "11.1462" not in manuscript and "90 of 90" not in manuscript
assert "designed exclusion" not in manuscript
assert "censtatd_quarterly_totals.json" in manuscript and "censtatd_annual_average.json" in manuscript
assert "repository link is given on the Title Page" in manuscript

# check for unresolved tokens and first person
assert "{{" not in manuscript and "}}" not in manuscript
assert len(re.findall(r"\b(I|we|our|us|my)\b", sec)) == 0, re.findall(r"\b(I|we|our|us|my)\b", sec)

(S3 / "Manuscript_draft_v0.3_HK.md").write_text(manuscript, encoding="utf-8")

title_page = f"""# Title Page - Not to Review

**Article type:** Research Article

**Title:** {title}

**Author:** {AUTHOR}

**Affiliation:** School of Safety Engineering, China University of Mining and Technology, No. 1 Daxue Road, Tongshan District, Xuzhou 221116, Jiangsu, China

**Corresponding author:** {AUTHOR}, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China. Email: {EMAIL}. ORCID: {ORCID}

**Keywords:** {keywords}

**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}

**Abstract word count:** {abstract_words}

**Number of tables:** 4

**Number of figures:** 2

**Number of supplementary tables:** 7

**Funding:** No funding was obtained for this study.

**Competing interests:** The author reports there are no competing interests to declare.

**Permanent public repository:** {REPO_URL}
"""
(S3 / "Title_Page_JOEH_v0.3_HK.md").write_text(title_page, encoding="utf-8")
assert REPO_URL in title_page
assert EMAIL in title_page
assert ("wang" + "cheng" + "xuan" + "junhui") not in manuscript

meta = {
    "generated_at": "2026-12-31",
    "title": title,
    "abstract_words": abstract_words,
    "body_words_intro_to_conclusion": body_words,
    "body_words_with_headings": body_words_with_headings,
    "keywords": keywords,
    "keyword_count": len([k for k in keywords.split(";") if k.strip()]),
    "reference_count": len(order),
    "reference_order": order,
    "manuscript_bytes": (S3 / "Manuscript_draft_v0.3_HK.md").stat().st_size,
    "manuscript_sha256": hashlib.sha256((S3 / "Manuscript_draft_v0.3_HK.md").read_bytes()).hexdigest(),
    "title_page_sha256": hashlib.sha256((S3 / "Title_Page_JOEH_v0.3_HK.md").read_bytes()).hexdigest(),
    "repository_url_on_title_page": REPO_URL,
    "main_text_repository_blinded": True,
}
(S3 / "manuscript_hk_v03_build_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("abstract words", abstract_words)
print("body words", body_words, "with headings", body_words_with_headings)
print("references", len(order), order)
print("bytes", meta["manuscript_bytes"], "sha256", meta["manuscript_sha256"])
