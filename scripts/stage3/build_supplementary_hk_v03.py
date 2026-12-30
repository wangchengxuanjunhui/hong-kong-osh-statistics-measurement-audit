# -*- coding: utf-8 -*-
"""Generate Supplementary Tables S1-S7 v3 for the Hong Kong OSH statistics measurement audit."""
import csv
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-香港劳工处职业安全及健康统计测量审计"
S3 = BASE / "阶段3-B-香港劳工处职业安全及健康统计测量审计"
SRC = BASE / "_src" / "round030_hongkong"


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def md_table(headers, rows):
    out = ["| " + " | ".join(str(h) for h in headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


out = []
out.append("# Supplementary Tables S1-S7 (Hong Kong occupational safety and health statistics measurement audit, 2016-2025)")
out.append("")
out.append("> Version 3, generated on 2026-12-31 from the 19 frozen stage-2 CSV panels and the stage-1 cross-edition results. All values are as published in the frozen source documents. All 70 source files with SHA-256 checksums and source URLs or derivation notes are listed in Table S1b and in the stage-1 source manifest.")
out.append("")

# ---------------- S1 ----------------
panel_info = [
    ("hk_industrial_annual_2016_2025.csv", "Industrial accidents, deaths, employment, accident rate and fatality rate, 2016-2025", "2016-2025", "annual_2025 p39"),
    ("hk_industrial_by_industry_2024_2025.csv", "Industrial accidents and deaths by industry and manufacturing subsector, 2024-2025", "2024-2025", "annual_2025 p38-39"),
    ("hk_industrial_by_accident_type_2024_2025.csv", "Industrial accidents and deaths by 23 accident types, 2024-2025", "2024-2025", "annual_2025 p40-41"),
    ("hk_industrial_construction_2016_2025.csv", "Construction industrial accidents, deaths, manual-worker employment and rates, 2016-2025", "2016-2025", "annual_2025 p35"),
    ("hk_industrial_food_beverage_2016_2025.csv", "Food and beverage services industrial accidents, deaths, employment and rates, 2016-2025", "2016-2025", "annual_2025 p36"),
    ("hk_industrial_manufacturing_2016_2025.csv", "Manufacturing industrial accidents, deaths, employment and rates, 2016-2025", "2016-2025", "annual_2025 p37"),
    ("hk_industrial_major_industries_2016_2025.csv", "Construction, food and beverage services, and manufacturing industrial accident counts and rates, 2016-2025", "2016-2025", "annual_2025 p38"),
    ("hk_occupational_injuries_annual_2016_2025.csv", "Occupational injuries and published injury rate, 2016-2025", "2016-2025", "annual_2025 p40"),
    ("hk_occupational_fatalities_2016_2025.csv", "Occupational injury deaths, 2016-2025", "2016-2025", "bulletin_26"),
    ("hk_occupational_injuries_by_industry_2024_2025.csv", "Occupational injuries and deaths by 14 industry sections, 2024-2025", "2024-2025", "annual_2025 p15-16"),
    ("hk_occupational_injuries_by_accident_type_2024_2025.csv", "Occupational injuries and deaths by 23 accident types, 2024-2025", "2024-2025", "annual_2025 p17-18"),
    ("hk_occupational_diseases_by_type_2016_2025.csv", "Occupational disease confirmed cases by 22 disease types and total, 2016-2025", "2016-2025", "annual_2025 p42"),
    ("hk_occupational_diseases_by_industry_2024_2025.csv", "Occupational disease cases by 14 industry sections and five disease codes, 2024-2025", "2024-2025", "annual_2025 p33"),
    ("hk_occupational_diseases_2025_detail.csv", "Occupational disease confirmed cases and gas poisoning incidents, 2024-2025", "2024-2025", "annual_2025 p34"),
    ("hk_work_fatalities_2016_2025.csv", "Work fatalities and published work fatality rate, 2016-2025", "2016-2025", "annual_2025 p41"),
    ("hk_censtatd_employment_quarterly_2016_2025.csv", "C&SD persons engaged by quarter and annual average, 2016-2025", "2016-2025", "C&SD quarterly reports"),
    ("hk_rate_recheck_2016_2025.csv", "Rate recomputation cells for industrial, industry-specific, work-fatality and occupational injury rates", "2016-2025", "derived"),
    ("hk_disease_exclusion_reconciliation_2016_2025.csv", "Occupational disease total, five excluded categories, residual and industry table total, 2016-2025", "2016-2025", "annual_2025 p33-34, p42"),
    ("hk_external_benchmark_2025.csv", "External benchmark values from Hong Kong, Singapore and Korea, 2025", "2025", "LD 2025; MOM 2025; MOEL 2025"),
]
s1_rows = []
for i, (name, desc, yrs, src) in enumerate(panel_info, 1):
    rows = read_csv(name)
    fields = list(rows[0].keys()) if rows else []
    s1_rows.append([i, name, desc, len(rows), ", ".join(fields), yrs, src])
out.append("## Table S1. Panel inventory, row counts, and field dictionary")
out.append(md_table(["Panel", "File", "Content", "Rows", "Fields", "Coverage", "Source"], s1_rows))
out.append("")
out.append("Note: C&SD = Census and Statistics Department; LD = Labour Department; MOM = Ministry of Manpower, Singapore; MOEL = Ministry of Employment and Labor, Republic of Korea. The stage-1 manifest lists 70 frozen source files (11 annual reports 2015-2025, 11 bulletins, the 2026 first-half summary, 3 web archive pages, 41 quarterly employment PDFs, the Shafique and Rafiq 2019 full text, and 2 derived JSON files); Table S1b reproduces all 70 entries.")
out.append("")

# ---------------- S1b: full 70-file manifest ----------------
manifest = json.loads((SRC / "stage1_hk_source_manifest.json").read_text(encoding="utf-8"))
s1b_rows = [[i, m.get("file", ""), m.get("bytes", ""), m.get("sha256", ""), m.get("url", "")] for i, m in enumerate(manifest, 1)]
out.append("### Table S1b. Frozen source manifest (70 files): file, bytes, SHA-256, source URL or derivation note")
out.append(md_table(["#", "File", "Bytes", "SHA-256", "URL or derivation note"], s1b_rows))
out.append("")
out.append("Note: 68 source documents plus two derived JSON files (censtatd_quarterly_totals.json and censtatd_annual_average.json, derived from the 41 quarterly C&SD reports) make 70 files. The two derived JSON entries carry a derivation note rather than a URL.")
out.append("")

# ---------------- S2 ----------------
ind_type = read_csv("hk_industrial_by_accident_type_2024_2025.csv")
out.append("## Table S2. Industrial accidents by accident type and manufacturing subsector, 2024-2025")
out.append("### S2a. Accident types")
rows = [[r["accident_type"], r["accidents_2024"], r["fatalities_2024"], r["accidents_2025"], r["fatalities_2025"]] for r in ind_type]
out.append(md_table(["Accident type", "Accidents 2024", "Deaths 2024", "Accidents 2025", "Deaths 2025"], rows))
out.append("")
by_ind = read_csv("hk_industrial_by_industry_2024_2025.csv")
mfg = [r for r in by_ind if r["industry"].startswith("Manufacturing:")]
out.append("### S2b. Manufacturing subsectors")
rows = [[r["industry"].replace("Manufacturing: ", ""), r["accidents_2024"], r["fatalities_2024"], r["accidents_2025"], r["fatalities_2025"]] for r in mfg]
out.append(md_table(["Manufacturing subsector", "Accidents 2024", "Deaths 2024", "Accidents 2025", "Deaths 2025"], rows))
out.append("")

# ---------------- S3 ----------------
occ_ind = read_csv("hk_occupational_injuries_by_industry_2024_2025.csv")
out.append("## Table S3. Occupational injuries by industry section and accident type, 2024-2025")
out.append("### S3a. Industry sections")
rows = [[r["industry_section"], r["injuries_2024"], r["fatalities_2024"], r["injuries_2025"], r["fatalities_2025"]] for r in occ_ind]
out.append(md_table(["Industry section", "Injuries 2024", "Deaths 2024", "Injuries 2025", "Deaths 2025"], rows))
out.append("")
occ_type = read_csv("hk_occupational_injuries_by_accident_type_2024_2025.csv")
out.append("### S3b. Accident types")
rows = [[r["accident_type"], r["injuries_2024"], r["fatalities_2024"], r["injuries_2025"], r["fatalities_2025"]] for r in occ_type]
out.append(md_table(["Accident type", "Injuries 2024", "Deaths 2024", "Injuries 2025", "Deaths 2025"], rows))
out.append("")

# ---------------- S4 ----------------
dis = read_csv("hk_occupational_diseases_by_type_2016_2025.csv")
years = [str(y) for y in range(2016, 2026)]
order = []
for r in dis:
    if r["disease"] not in order:
        order.append(r["disease"])
out.append("## Table S4. Occupational disease confirmed cases by disease type, 2016-2025")
rows = []
for d in order:
    rec = {r["year"]: r["confirmed_cases"] for r in dis if r["disease"] == d}
    rows.append([d] + [rec.get(y, "") for y in years])
out.append(md_table(["Disease"] + years, rows))
out.append("")
out.append("Note: The table lists the 22 disease categories published in the 2025 annual report (page 42) plus the total row. Gas poisoning incidents (separate from cases) are 10 in 2024 and 2 in 2025.")
out.append("")

# ---------------- S5 ----------------
dis_ind = read_csv("hk_occupational_diseases_by_industry_2024_2025.csv")
out.append("## Table S5. Occupational disease industry table and 2025 disease detail")
out.append("### S5a. Industry table, five disease codes, 2024 and 2025")
rows = []
for r in dis_ind:
    rows.append([r["industry_section"], r["code3_2024"], r["code8_2024"], r["code14_2024"], r["code16_2024"], r["code40_2024"], r["total_2024"],
                 r["code3_2025"], r["code8_2025"], r["code14_2025"], r["code16_2025"], r["code40_2025"], r["total_2025"]])
out.append(md_table(["Industry section", "Code 3 2024", "Code 8 2024", "Code 14 2024", "Code 16 2024", "Code 40 2024", "Total 2024",
                      "Code 3 2025", "Code 8 2025", "Code 14 2025", "Code 16 2025", "Code 40 2025", "Total 2025"], rows))
out.append("")
out.append("Note: Codes 3, 8, 14, 16, and 40 correspond to compressed air illness, tenosynovitis of the hand or forearm, tuberculosis, Streptococcus suis (S. suis) infection, and occupational dermatitis in the 2025 edition. The excluded categories are occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning.")
out.append("")
det = read_csv("hk_occupational_diseases_2025_detail.csv")
out.append("### S5b. 2025 disease detail")
rows = [[r["disease"], r["cases_2024"], r["incidents_2024"], r["cases_2025"], r["incidents_2025"]] for r in det]
out.append(md_table(["Disease", "Cases 2024", "Incidents 2024", "Cases 2025", "Incidents 2025"], rows))
out.append("")

# ---------------- S6 ----------------
ext = read_csv("hk_external_benchmark_2025.csv")
out.append("## Table S6. External benchmarks and data-access probes, 2025")
rows = [[r["economy"], r["indicator"], r["value"], r["unit"], r["year"], r["scope_note"], r["source"]] for r in ext]
out.append(md_table(["Economy", "Indicator", "Value", "Unit", "Year", "Scope", "Source"], rows))
out.append("")
out.append("Probe records (2026-12-31): Eurostat ESAW hsw_n2_01 with geo=HK and time=2023 returned HTTP 200 with an empty value object and geo dimension size 0; the same query with geo=BE returned HTTP 200 and 18,359 bytes. Eurostat ESAW is a European statistical collection that does not cover Hong Kong; one ILOSTAT SDMX indicator query for HKG timed out after 25 seconds and one fallback rplumber endpoint attempt returned HTTP 400; no further retries were made, so no usable series was returned. Neither absence is a quality judgement. Direct frozen documents: Singapore 2025 report https://www.mom.gov.sg/-/media/mom/documents/safety-health/reports-stats/wsh-national-statistics/wsh-national-stats-2025.pdf; Korea 2025 summary https://www.index.go.kr/unity/potal/FileDown.do?seq=17182&id=1514&div=1. Conversions: per 1,000 x 100 = per 100,000 (Hong Kong work fatality 0.011 x 100 = 1.1; industrial fatality 0.038 x 100 = 3.8; occupational injury rate 9.1 x 100 = 910); Korea per 10,000 x 10 = per 100,000 (0.383 -> 3.83; 0.99 -> 9.9).")
out.append("")

# ---------------- S7 ----------------
cross = json.loads((SRC / "cross_edition_results.json").read_text(encoding="utf-8"))
out.append("## Table S7. Cross-edition consistency checks")
out.append("### S7a. Adjacent annual editions, 2015-2025")
rows = []
for a in cross["adjacent"]:
    rows.append([f"{a['older']}-{a['newer']}", len(a["overlap_years"]), len(a["diffs"]), "none" if not a["diffs"] else "see source JSON"])
out.append(md_table(["Editions", "Overlapping years", "Differences", "Status"], rows))
out.append("")
out.append("Across the 10 adjacent pairs, 87 overlapping years and 241 metric-year cells observed in at least two editions showed no differences (stage-1 data check). Stage-2 comparison of the 2024 and 2025 editions found identical 2024 columns in six detailed tables.")
out.append("")
out.append("### S7b. Metric-level mismatch counts across editions")
rows = [[k, v["years"], v["mismatch_years"]] for k, v in cross["metrics"].items()]
out.append(md_table(["Metric", "Edition-year observations", "Mismatch years"], rows))
out.append("")
out.append("### S7c. 2024-2025 edition detailed table comparison")
rows = [
    ["Industrial accidents by industry", "13 data rows (total plus 12 subsector rows)", "13 rows identical", "0 differences"],
    ["Industrial accidents by accident type", "24 rows (23 types plus total)", "24 rows identical", "0 differences"],
    ["Occupational injuries by industry section", "15 rows (14 sections plus total)", "15 rows identical", "0 differences"],
    ["Occupational injuries by accident type", "24 rows (23 types plus total)", "24 rows identical", "0 differences"],
    ["Occupational diseases by industry", "15 rows x 12 value columns (codes 3, 8, 14, 16, 40 plus total for 2024 and for 2025)", "15 rows x 12 value columns identical", "0 differences"],
    ["Occupational diseases by type", "23 rows (22 diseases plus total)", "23 rows identical", "0 differences"],
]
out.append(md_table(["Table", "Compared cells", "Result", "Differences"], rows))
out.append("")
out.append("Note: The 2025 annual report records 2025 accident figures as at 31 March 2026 and 2024 figures as at 28 March 2025. Later editions may revise the 2025 values; the comparison covers the editions available on 2026-12-31.")
out.append("")

text = "\n".join(out) + "\n"
(S3 / "Supplementary_Tables_S1_S7_HK.md").write_text(text, encoding="utf-8")
print("bytes", len(text.encode("utf-8")), "lines", text.count("\n"))
print("S1 panels", len(s1_rows), "S1b manifest", len(s1b_rows), "S4 diseases", len(order), "S7 adjacent", len(cross["adjacent"]))
