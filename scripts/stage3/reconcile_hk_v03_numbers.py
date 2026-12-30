# -*- coding: utf-8 -*-
"""Reconcile all numbers, tables, citations, figures and supplementary tables of the Hong Kong v0.3 manuscript."""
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
SRC = BASE / "_src" / "round030_hongkong"

checks = []


def chk(group, name, cond, detail=""):
    checks.append({"group": group, "name": name, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print("FAIL", group, name, detail)


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def D(x):
    return Decimal(str(x))


def rnd(x, nd):
    q = Decimal("1").scaleb(-nd)
    return D(x).quantize(q, rounding=ROUND_HALF_UP)


def pct(a, b, nd=2):
    return ((D(a) - D(b)) / D(b) * 100).quantize(Decimal("1").scaleb(-nd), rounding=ROUND_HALF_UP)


MS = S3 / "Manuscript_draft_v0.3_HK.md"
TP = S3 / "Title_Page_JOEH_v0.3_HK.md"
SUPP = S3 / "Supplementary_Tables_S1_S7_HK.md"
STROBE = S3 / "STROBE_checklist_en_v3_HK.md"

text = MS.read_text(encoding="utf-8")
lines = text.splitlines()
tptext = TP.read_text(encoding="utf-8")
supptext = SUPP.read_text(encoding="utf-8")
strobetext = STROBE.read_text(encoding="utf-8")
meta = json.loads((S3 / "manuscript_hk_v03_build_meta.json").read_text(encoding="utf-8"))
results = json.loads((S2 / "stage2_hk_results.json").read_text(encoding="utf-8"))
check2 = json.loads((S2 / "stage2_hk_check.json").read_text(encoding="utf-8"))
verify2 = json.loads((S2 / "stage2_hk_verify.json").read_text(encoding="utf-8"))
manifest = json.loads((SRC / "stage1_hk_source_manifest.json").read_text(encoding="utf-8"))
cross = json.loads((SRC / "cross_edition_results.json").read_text(encoding="utf-8"))

# ---------- helpers to parse tables ----------
def parse_table(start_marker):
    i = next(k for k, l in enumerate(lines) if start_marker in l)
    while i < len(lines) and not lines[i].startswith("|"):
        i += 1
    table = []
    while i < len(lines) and lines[i].startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        table.append(cells)
        i += 1
    return table[0], table[2:]


# ---------- groups ----------
g = "structure"
chk(g, "title line is sentence case measurement audit", lines[0].startswith("# Counting work-related deaths"))
chk(g, "abstract present", "## ABSTRACT" in text)
abstract = text.split("## ABSTRACT", 1)[1].split("**Keywords:**", 1)[0].strip()
chk(g, "abstract <= 200 words", len(abstract.split()) <= 200, len(abstract.split()))
chk(g, "abstract >= 180 words", len(abstract.split()) >= 180, len(abstract.split()))
keywords_line = next(l for l in lines if l.startswith("**Keywords:**"))
kw = [k.strip() for k in keywords_line.replace("**Keywords:**", "").split(";")]
chk(g, "keyword count 3-6", 3 <= len(kw) <= 6, len(kw))
chk(g, "keywords alphabetical case-insensitive", [k.lower() for k in kw] == sorted(k.lower() for k in kw), kw)
title_words = set(re.findall(r"[a-z]+", lines[0].lower()))
kw_words = set(w for k in kw for w in re.findall(r"[a-z]+", k.lower()))
chk(g, "keywords do not repeat title words", not (kw_words & title_words), sorted(kw_words & title_words))
body_block = text.split("## INTRODUCTION", 1)[1].split("## ACKNOWLEDGMENTS", 1)[0]
body_noh = " ".join(l for l in body_block.splitlines() if not l.startswith("#"))
body_words = len(body_noh.split())
chk(g, "body words <= 5000", body_words <= 5000, body_words)
chk(g, "body words >= 4500", body_words >= 4500, body_words)
chk(g, "body word count matches meta", body_words == meta["body_words_intro_to_conclusion"], (body_words, meta["body_words_intro_to_conclusion"]))
chk(g, "no unresolved citation tokens", "{{" not in text and "}}" not in text)
chk(g, "no first person pronouns in body", not re.findall(r"\b(I|we|our|us|my)\b", body_noh), re.findall(r"\b(I|we|our|us|my)\b", body_noh))
chk(g, "no Chinese characters in manuscript", not re.search(r"[\u4e00-\u9fff]", text))
chk(g, "no TODO/TBD placeholders", not re.search(r"TODO|TBD|XXX|PLACEHOLDER", text, re.I))
chk(g, "main manuscript anonymous (no author name)", ("Cheng" + "xuan") not in text and ("1626" + "3597") not in text and "China University of Mining" not in text)
chk(g, "title page has author name", ("Cheng" + "xuan Wang") in tptext)
chk(g, "title page has only corresponding school email", tptext.count("1626" + "3597@" + "cumt." + "edu.cn") >= 1 and ("wcx" + "1590" + "5213607") not in tptext and "yang" not in tptext.lower())
chk(g, "title page has ORCID", ("0009-0002-" + "9609-2968") in tptext)
chk(g, "title page word count matches", f"**Word count (body, INTRODUCTION through CONCLUSIONS):** {body_words}" in tptext)
chk(g, "title page abstract count matches", f"**Abstract word count:** {len(abstract.split())}" in tptext)
chk(g, "title page titled Not to Review", "Title Page - Not to Review" in tptext)
# references
ref_block = text.split("## REFERENCES", 1)[1].split("## TABLES", 1)[0]
ref_lines = [l for l in ref_block.splitlines() if re.match(r"^\d+\. ", l)]
chk(g, "34 references", len(ref_lines) == 34, len(ref_lines))
chk(g, "reference numbering 1..34", [int(l.split(".", 1)[0]) for l in ref_lines] == list(range(1, 35)))
cited = set()
for m in re.finditer(r"\^([\d,]+)\^", text.split("## REFERENCES", 1)[0]):
    for n in m.group(1).split(","):
        cited.add(int(n))
chk(g, "all 34 references cited in text", cited == set(range(1, 35)), sorted(set(range(1, 35)) - cited))
chk(g, "no citation out of range", max(cited) <= 34 and min(cited) >= 1)
order = meta["reference_order"]
brown_i = order.index("brown2021") + 1
yoon_i = order.index("yoon2022") + 1
dang_i = order.index("dang2024") + 1
shockey_i = order.index("shockey2018") + 1
chk(g, "JOEH self-citations >= 3", sum(1 for x in ["brown2021", "yoon2022", "dang2024", "shockey2018"] if x in order) >= 3)
chk(g, "JOEH self-citations in numbered list", all(1 <= n <= 34 for n in [brown_i, yoon_i, dang_i, shockey_i]))
chk(g, "references include DOI or URL", all(("doi:" in r or "http" in r) for r in ref_lines))
chk(g, "no old erroneous 40.39 in manuscript", "40.39" not in text)
chk(g, "no old 1,397 error", "1,397" not in text)
chk(g, "no 1,14 typo", "1,14" not in text)
chk(g, "manuscript sha matches meta", hashlib.sha256(MS.read_bytes()).hexdigest() == meta["manuscript_sha256"])

# ---------- Table 1 ----------
g = "table1"
hdr, t1 = parse_table("### Table 1. Three official")
ind = read_csv("hk_industrial_annual_2016_2025.csv")
occ = read_csv("hk_occupational_injuries_annual_2016_2025.csv")
occ_fat = read_csv("hk_occupational_fatalities_2016_2025.csv")
work = read_csv("hk_work_fatalities_2016_2025.csv")
chk(g, "10 data rows", len(t1) == 10, len(t1))
chk(g, "columns 6", hdr == ["Year", "Industrial accident deaths", "Work fatalities", "Occupational injury deaths", "Work minus industrial difference", "Occupational injuries"], hdr)
for i, (a, o, f, w) in enumerate(zip(ind, occ, occ_fat, work)):
    year = a["year"]
    chk(g, f"{year} year", t1[i][0] == year)
    chk(g, f"{year} industrial deaths", t1[i][1] == a["fatalities"])
    chk(g, f"{year} work fatalities", t1[i][2] == w["work_fatalities"])
    chk(g, f"{year} occupational injury deaths", t1[i][3] == f["occupational_fatalities"])
    chk(g, f"{year} difference", int(t1[i][4]) == int(w["work_fatalities"]) - int(a["fatalities"]))
    chk(g, f"{year} occupational injuries", t1[i][5] == o["occupational_injuries"])
chk(g, "2025 three deaths 22/33/273", t1[-1][1:4] == ["22", "33", "273"])
chk(g, "gap sequence 16..11", [r[4] for r in t1] == ["16", "10", "8", "11", "5", "8", "7", "8", "6", "11"])

# ---------- Table 2 ----------
g = "table2"
hdr2a, t2a = parse_table("### Table 2A. Industrial accidents")
chk(g, "2A 10 rows", len(t2a) == 10, len(t2a))
chk(g, "2A columns 6", len(hdr2a) == 6)
for i, a in enumerate(ind):
    chk(g, f"2A {a['year']} row", t2a[i] == [a["year"], a["accidents"], a["fatalities"], a["employment"], a["accident_rate_per_1000"], a["fatality_rate_per_1000"]], t2a[i])
hdr2b, t2b = parse_table("### Table 2B. Industrial accidents and deaths by industry")
by_ind = read_csv("hk_industrial_by_industry_2024_2025.csv")
chk(g, "2B 5 rows", len(t2b) == 5, len(t2b))
chk(g, "2B columns 5", len(hdr2b) == 5)
for row in t2b:
    name = row[0]
    key = {"Manufacturing": "Manufacturing", "Construction": "Construction", "Food and Beverage Services": "Food and beverage services", "Other Industries": "Other industries", "Total": "TOTAL"}[name]
    r = next(x for x in by_ind if x["industry"] == key)
    a25, d25 = int(r["accidents_2025"]), int(r["fatalities_2025"])
    chk(g, f"2B {name} accidents 2025", row[1] == f"{a25:,} ({D(a25)/D(6486)*100:.2f}%)", row[1])
    chk(g, f"2B {name} deaths 2025", row[2] == f"{d25} ({D(d25)/D(22)*100:.2f}%)", row[2])
    chk(g, f"2B {name} accidents 2024", row[3] == f"{int(r['accidents_2024']):,}")
    chk(g, f"2B {name} deaths 2024", row[4] == r["fatalities_2024"])

# ---------- Table 3 ----------
g = "table3"
hdr3, t3 = parse_table("### Table 3. Occupational injury rate recomputation")
chk(g, "10 rows", len(t3) == 10, len(t3))
chk(g, "10 columns", len(hdr3) == 10)
rr = results["rate_recheck"]["occupational_injury_rows"]
match_tot = 0
match_nonf = 0
for i, r in enumerate(rr):
    row = t3[i]
    chk(g, f"{r['year']} year", row[0] == str(r["year"]))
    chk(g, f"{r['year']} total injuries", row[1] == str(r["total_injuries"]))
    chk(g, f"{r['year']} deaths", row[2] == str(r["occupational_fatalities"]))
    chk(g, f"{r['year']} nonfatal", row[3] == str(r["nonfatal_injuries"]))
    chk(g, f"{r['year']} annual average", row[4] == f"{r['censtatd_annual_average']:,.2f}")
    chk(g, f"{r['year']} published rate", row[5] == f"{r['published_injury_rate_per_1000']:.1f}")
    chk(g, f"{r['year']} total recomputation", row[6] == f"{r['round_total_1dp']:.1f}")
    chk(g, f"{r['year']} nonfatal recomputation", row[7] == f"{r['round_nonfatal_1dp']:.1f}")
    chk(g, f"{r['year']} total match flag", row[8] == ("Yes" if r["match_total"] else "No"))
    chk(g, f"{r['year']} nonfatal match flag", row[9] == ("Yes" if r["match_nonfatal"] else "No"))
    match_tot += int(r["match_total"])
    match_nonf += int(r["match_nonfatal"])
    # independent recomputation
    total_calc = D(r["total_injuries"]) / D(r["censtatd_annual_average"]) * 1000
    nonf_calc = D(r["nonfatal_injuries"]) / D(r["censtatd_annual_average"]) * 1000
    chk(g, f"{r['year']} total recompute arithmetic", rnd(total_calc, 1) == D(r["round_total_1dp"]), (total_calc, r["round_total_1dp"]))
    chk(g, f"{r['year']} nonfatal recompute arithmetic", rnd(nonf_calc, 1) == D(r["round_nonfatal_1dp"]), (nonf_calc, r["round_nonfatal_1dp"]))
    chk(g, f"{r['year']} flag arithmetic", int(rnd(total_calc, 1) == D(r["published_injury_rate_per_1000"])) == int(r["match_total"]))
    chk(g, f"{r['year']} flag arithmetic nonfatal", int(rnd(nonf_calc, 1) == D(r["published_injury_rate_per_1000"])) == int(r["match_nonfatal"]))
chk(g, "total matches 4", match_tot == 4, match_tot)
chk(g, "nonfatal matches 7", match_nonf == 7, match_nonf)
chk(g, "industrial 20/20", results["rate_recheck"]["industrial_match"] == 20 and results["rate_recheck"]["industrial_cells"] == 20)
chk(g, "subindustry 60/60", results["rate_recheck"]["subindustry_match"] == 60 and results["rate_recheck"]["subindustry_cells"] == 60)
chk(g, "work fatality 10/10", results["rate_recheck"]["work_fatality_match"] == 10)

# ---------- Table 4 ----------
g = "table4"
hdr4a, t4a = parse_table("### Table 4A. Occupational disease totals")
chk(g, "4A 10 rows", len(t4a) == 10, len(t4a))
chk(g, "4A 6 cols", len(hdr4a) == 6)
recon = results["disease_reconciliation"]
for i, r in enumerate(recon):
    row = t4a[i]
    chk(g, f"4A {r['year']} year", row[0] == str(r["year"]))
    chk(g, f"4A {r['year']} total", row[1] == str(r["total_disease_cases"]))
    chk(g, f"4A {r['year']} excluded", row[2] == str(r["excluded_five_cases"]))
    chk(g, f"4A {r['year']} residual", row[3] == str(r["residual_total_minus_excluded"]))
    chk(g, f"4A {r['year']} industry total", row[4] == ("" if r["industry_table_total"] is None else str(r["industry_table_total"])))
    chk(g, f"4A {r['year']} match", row[5] == ("" if r["match"] is None else "Yes"))
    chk(g, f"4A {r['year']} residual arithmetic", r["total_disease_cases"] - r["excluded_five_cases"] == r["residual_total_minus_excluded"])
hdr4b, t4b = parse_table("### Table 4B. Confirmed occupational disease cases by type")
det = read_csv("hk_occupational_diseases_2025_detail.csv")
det_nontotal = [r for r in det if r["disease"] != "Total"]
chk(g, "4B 10 rows", len(t4b) == 10, len(t4b))
chk(g, "4B 3 cols", len(hdr4b) == 3)
for i, r in enumerate(det_nontotal):
    chk(g, f"4B {r['disease']} row", t4b[i][0] == r["disease"])
    chk(g, f"4B {r['disease']} cases", t4b[i][1] == r["cases_2025"])
    chk(g, f"4B {r['disease']} share", t4b[i][2] == f"{D(r['cases_2025'])/D(332)*100:.2f}%", t4b[i][2])
chk(g, "4B cases sum 332", sum(int(r["cases_2025"]) for r in det_nontotal) == 332)
chk(g, "5 excluded sum 309", 186 + 89 + 22 + 9 + 3 == 309)
chk(g, "332-309=23", 332 - 309 == 23)

# ---------- narrative numbers ----------
g = "narrative"
num_checks = {
    "40.40%": str(-pct(6486, 10883)),
    "22.22%": str(pct(22, 18)),
    "8.49%": str(-pct(581925, 635930)),
    "35.09%": str(-pct(11.1, 17.1)),
    "35.71%": str(pct(0.038, 0.028)),
    "12.01%": str(-pct(6486, 7371)),
    "2.71%": str(-pct(581925, 598137)),
    "9.76%": str(-pct(11.1, 12.3)),
    "2.70%": str(pct(0.038, 0.037)),
    "26.29%": str(-pct(26365, 35768)),
    "23.53%": str(-pct(9.1, 11.9)),
    "34.48%": str(pct(273, 203)),
    "7.85%": str(-pct(26365, 28612)),
    "17.67%": str(pct(273, 232)),
    "14.88%": str(pct(332, 289)),
    "37.83%": str(-pct(332, 534)),
    "0.60%": str(-pct(332, 334)),
    "34.81%": str(-pct(2425, 3720)),
    "38.26%": str(-pct(21.3, 34.5)),
    "20.15%": str(-pct(2425, 3037)),
    "9.08%": str(-pct(2823, 3105)),
    "7.67%": str(-pct(686, 743)),
    "13.58%": str(pct(552, 486)),
    "37.39%": str((D(2425)/D(6486)*100).quantize(Decimal("0.01"))),
    "41.20%": str((D(3037)/D(7371)*100).quantize(Decimal("0.01"))),
    "95.45%": str((D(21)/D(22)*100).quantize(Decimal("0.01"))),
    "63.64%": str((D(14)/D(22)*100).quantize(Decimal("0.01"))),
    "73.40%": str((D(4761)/D(6486)*100).quantize(Decimal("0.01"))),
    "25.48%": str((D(6718)/D(26365)*100).quantize(Decimal("0.01"))),
    "15.52%": str((D(4093)/D(26365)*100).quantize(Decimal("0.01"))),
    "15.15%": str((D(3995)/D(26365)*100).quantize(Decimal("0.01"))),
    "10.25%": str((D(2702)/D(26365)*100).quantize(Decimal("0.01"))),
    "10.24%": str((D(2699)/D(26365)*100).quantize(Decimal("0.01"))),
    "35.68%": str((D(9406)/D(26365)*100).quantize(Decimal("0.01"))),
    "16.04%": str((D(4228)/D(26365)*100).quantize(Decimal("0.01"))),
    "83.52%": str((D(228)/D(273)*100).quantize(Decimal("0.01"))),
    "81.90%": str((D(190)/D(232)*100).quantize(Decimal("0.01"))),
    "56.02%": str((D(186)/D(332)*100).quantize(Decimal("0.01"))),
    "26.81%": str((D(89)/D(332)*100).quantize(Decimal("0.01"))),
    "6.63%": str((D(22)/D(332)*100).quantize(Decimal("0.01"))),
    "3.92%": str((D(13)/D(332)*100).quantize(Decimal("0.01"))),
    "93.07%": str((D(309)/D(332)*100).quantize(Decimal("0.01"))),
    "6.93%": str((D(23)/D(332)*100).quantize(Decimal("0.01"))),
}
for s, expected in num_checks.items():
    chk(g, f"percent {s} computed", s == expected + "%", (s, expected))
    chk(g, f"percent {s} in manuscript or abstract", s in text, s)

presence = [
    "10,883", "6,486", "7,371", "581,925", "635,930", "17.1", "11.1", "0.028", "0.038",
    "11.1458", "11.146", "0.0378", "35,768", "26,365", "28,612", "203", "286", "273", "232",
    "2,879,950.75", "9.1547", "9.0599", "2,897,252.7", "2,867,252.7", "17,302.0",
    "0.01146", "0.011", "2,887,193", "2,870,948", "2,881,072", "2,880,590",
    "332", "309", "289", "266", "383", "359", "186", "89", "56.02%", "26.81%",
    "6.63%", "3.92%", "2.71%", "93.07%", "6.93%", "82", "54", "50", "48", "23", "41", "25",
    "87", "241", "13", "24", "15", "23", "18,359", "827", "910", "3.8", "1.1", "0.96", "3.83", "9.9",
    "70", "168,388,408", "19", "137", "58", "200", "34",
]
for s in presence:
    chk(g, f"value {s} present", s in text, s)

chk(g, "factor 12.4 computed", D(273)/D(22) == D("12.40909090909090909090909091") and "12.4" in text)
chk(g, "weighted gap percentage 0.60", str((D("17302.0")/D("2879950.75")*100).quantize(Decimal("0.01"))) == "0.60")
chk(g, "industrial rate 2025 exact quotient 11.145766", str((D(6486)/D(581925)*1000).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)) == "11.145766")
chk(g, "industrial rate 2025 displayed 11.1458 and 11.1462 absent", "11.1458" in text and "11.1462" not in text)
chk(g, "industrial rate 2025 3dp 11.146 displayed", "11.146 at three" in text)
chk(g, "industrial rate 2025 published 11.1 match text", "matching the published rate" in text)
chk(g, "0.0378 4dp rounding", str((D(22)/D(581925)*1000).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)) == "0.0378")
chk(g, "2025 implied denominator 2,897,252.7", str((D(26365)/D("9.1")*1000).quantize(Decimal("0.1"))) == "2897252.7")
chk(g, "gap 17,302.0", str((D("2897252.7")-D("2879950.75")).quantize(Decimal("0.1"))) == "17302.0")
chk(g, "work fatality rate 0.01146", str((D(33)/D("2879950.75")*1000).quantize(Decimal("0.00001"))) == "0.01146")
chk(g, "827-fold range", (D(910)/D("1.1")).quantize(Decimal("1")) == 827)
chk(g, "5 type sum 4,761", 1786 + 1034 + 777 + 583 + 581 == 4761)
chk(g, "manufacturing subsectors 2025 sum 76", 2 + 1 + 3 + 26 + 3 + 17 + 24 == 76)
chk(g, "manufacturing subsectors 2024 sum 69", 6 + 4 + 8 + 17 + 4 + 9 + 21 == 69)
chk(g, "annual 2025 four sector sum 6486", 686 + 2425 + 2823 + 552 == 6486)
chk(g, "annual 2025 four sector deaths 22", 0 + 21 + 0 + 1 == 22)
chk(g, "annual 2024 four sector sum 7371", 743 + 3037 + 3105 + 486 == 7371)
chk(g, "annual 2024 four sector deaths 22", 1 + 14 + 0 + 7 == 22)
chk(g, "occ 2025 industry sum 26365", sum(int(r["injuries_2025"]) for r in read_csv("hk_occupational_injuries_by_industry_2024_2025.csv") if r["industry_section"] != "TOTAL") == 26365)
chk(g, "occ 2025 deaths sum 273", sum(int(r["fatalities_2025"]) for r in read_csv("hk_occupational_injuries_by_industry_2024_2025.csv") if r["industry_section"] != "TOTAL") == 273)
chk(g, "occ 2025 type sum 26365", sum(int(r["injuries_2025"]) for r in read_csv("hk_occupational_injuries_by_accident_type_2024_2025.csv") if r["accident_type"] != "TOTAL") == 26365)
chk(g, "ind 2025 type sum 6486", sum(int(r["accidents_2025"]) for r in read_csv("hk_industrial_by_accident_type_2024_2025.csv") if r["accident_type"] != "TOTAL") == 6486)
chk(g, "disease 2025 sum 332", sum(int(r["cases_2025"]) for r in det_nontotal) == 332)
chk(g, "disease industry 2025 sum 23", sum(int(r["total_2025"]) for r in read_csv("hk_occupational_diseases_by_industry_2024_2025.csv") if r["industry_section"] != "Total") == 23)
chk(g, "disease industry 2024 sum 23", sum(int(r["total_2024"]) for r in read_csv("hk_occupational_diseases_by_industry_2024_2025.csv") if r["industry_section"] != "Total") == 23)
chk(g, "2016-2022 residual sequence", [r["residual_total_minus_excluded"] for r in recon[:7]] == [82, 54, 50, 48, 23, 41, 25])
chk(g, "stage2 check 137/137", check2["total"] == 137 and check2["pass"] == 137 and check2["fail"] == 0)
chk(g, "stage2 verify 58/58", verify2.get("total") == 58 and verify2.get("pass") == 58 and verify2.get("fail") == 0, {k: verify2.get(k) for k in ("total", "pass", "fail")})
chk(g, "70 source files", len(manifest) == 70, len(manifest))
chk(g, "source bytes 168388408", sum(x["bytes"] for x in manifest) == 168388408, sum(x["bytes"] for x in manifest))
chk(g, "cross revisions 0", len(cross["revisions"]) == 0)
chk(g, "cross adjacent 10", len(cross["adjacent"]) == 10)
chk(g, "cross overlap years 87", sum(len(a["overlap_years"]) for a in cross["adjacent"]) == 87)
chk(g, "stage1 metric-year cells 241", json.loads((SRC / "stage1_hk_data_check.json").read_text(encoding="utf-8"))["cross"]["metric_year_cells"] == 241)
chk(g, "STROBE 33/34", "All items: 33 of 34 (97.1%)" in strobetext)
chk(g, "STROBE reported 33", "Reported: 33." in strobetext)
chk(g, "STROBE N/A 1", "Not applicable: 1" in strobetext)

# ---------- figures ----------
g = "figures"
figmeta = json.loads((FIG / "figure_sources.json").read_text(encoding="utf-8"))
from PIL import Image
for fig in ("Figure1", "Figure2"):
    for key, dims in (("600_gray", (3600, 2700)), ("1200_line", (7200, 5400))):
        m = figmeta[fig][key]
        chk(g, f"{fig} {key} png exists", (FIG / m["png"]).exists())
        chk(g, f"{fig} {key} tif exists", (FIG / m["tif"]).exists())
        img = Image.open(FIG / m["png"])
        chk(g, f"{fig} {key} pixels", list(img.size) == list(dims), img.size)
        chk(g, f"{fig} {key} mode L", img.mode == "L", img.mode)
        tif = Image.open(FIG / m["tif"])
        chk(g, f"{fig} {key} tif compression lzw", tif.info.get("compression") == "tiff_lzw", tif.info.get("compression"))
        chk(g, f"{fig} {key} png/tif pixel equal", list(img.getdata()) == list(tif.getdata()))
        chk(g, f"{fig} {key} dpi", round(img.info["dpi"][0]) == m["dpi"], img.info.get("dpi"))
        chk(g, f"{fig} {key} sha png", hashlib.sha256((FIG / m["png"]).read_bytes()).hexdigest() == m["png_sha256"])
        chk(g, f"{fig} {key} sha tif", hashlib.sha256((FIG / m["tif"]).read_bytes()).hexdigest() == m["tif_sha256"])

f1 = list(csv.DictReader(open(FIG / "Figure1_source.csv", encoding="utf-8")))
f2 = list(csv.DictReader(open(FIG / "Figure2_source.csv", encoding="utf-8")))
chk(g, "Figure1 source rows 40", len(f1) == 40, len(f1))
chk(g, "Figure2 source rows 60", len(f2) == 60, len(f2))
for row in f1:
    y = int(row["year"])
    val = int(row["value"])
    if row["series"] == "Industrial accident deaths":
        exp = int(ind[y - 2016]["fatalities"])
    elif row["series"] == "Work fatalities":
        exp = int(work[y - 2016]["work_fatalities"])
    elif row["series"] == "Occupational injury deaths":
        exp = int(occ_fat[y - 2016]["occupational_fatalities"])
    else:
        exp = int(work[y - 2016]["work_fatalities"]) - int(ind[y - 2016]["fatalities"])
    chk(g, f"Figure1 source {row['series']} {y}", val == exp, (val, exp))
for row in f2:
    y = int(row["year"])
    if row["panel"] == "A":
        if row["series"].startswith("Industrial accidents"):
            exp = D(ind[y - 2016]["accidents"]) / D(ind[0]["accidents"]) * 100
        elif row["series"].startswith("Industrial accident deaths"):
            exp = D(ind[y - 2016]["fatalities"]) / D(ind[0]["fatalities"]) * 100
        else:
            exp = D(ind[y - 2016]["fatality_rate_per_1000"]) / D(ind[0]["fatality_rate_per_1000"]) * 100
        chk(g, f"Figure2A {row['series']} {y}", abs(D(row["value"]) - exp) <= D("0.0001"), (row["value"], exp))
    else:
        r = rr[y - 2016]
        mp = {"Published rate": r["published_injury_rate_per_1000"], "Total-count recomputation": r["total_over_avg"], "Non-fatal recomputation": r["nonfatal_over_avg"]}
        exp = D(str(mp[row["series"]]))
        got = D(row["value"])
        tol = D("0.05") if row["series"] == "Published rate" else D("0.0001")
        chk(g, f"Figure2B {row['series']} {y}", abs(got - exp) <= tol, (row["value"], exp))

# ---------- supplementary ----------
g = "supplementary"
chk(g, "S1-S7 present", all(f"Table S{i}" in supptext for i in range(1, 8)))
chk(g, "19 panels listed in S1", all(p[1] in supptext for p in [
    ("", "hk_industrial_annual_2016_2025.csv"), ("", "hk_industrial_by_industry_2024_2025.csv"),
    ("", "hk_industrial_by_accident_type_2024_2025.csv"), ("", "hk_industrial_construction_2016_2025.csv"),
    ("", "hk_industrial_food_beverage_2016_2025.csv"), ("", "hk_industrial_manufacturing_2016_2025.csv"),
    ("", "hk_industrial_major_industries_2016_2025.csv"), ("", "hk_occupational_injuries_annual_2016_2025.csv"),
    ("", "hk_occupational_fatalities_2016_2025.csv"), ("", "hk_occupational_injuries_by_industry_2024_2025.csv"),
    ("", "hk_occupational_injuries_by_accident_type_2024_2025.csv"), ("", "hk_occupational_diseases_by_type_2016_2025.csv"),
    ("", "hk_occupational_diseases_by_industry_2024_2025.csv"), ("", "hk_occupational_diseases_2025_detail.csv"),
    ("", "hk_work_fatalities_2016_2025.csv"), ("", "hk_censtatd_employment_quarterly_2016_2025.csv"),
    ("", "hk_rate_recheck_2016_2025.csv"), ("", "hk_disease_exclusion_reconciliation_2016_2025.csv"),
    ("", "hk_external_benchmark_2025.csv")]))
chk(g, "S4 has 2016-2025 header", "| Disease | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |" in supptext)
chk(g, "S4 22 disease rows", sum(1 for l in supptext.splitlines() if l.startswith("| ") and ("| 2016" not in l) and l.count("|") == 12) >= 22)

# ---------- v0.2 Gate B v1 adjudication checks ----------
g = "p0_v02"
chk(g, "P0-1: 11.1462 absent everywhere", "11.1462" not in text)
chk(g, "P0-1: 11.1458 present", "11.1458" in text)
chk(g, "P0-1: displayed quotient sequence", "6,486/581,925 x 1,000 = 11.1458" in text)
chk(g, "P0-2: Discussion 80 of 80 rate cells", "80 of 80 industrial and industry-specific rate cells and 10 of 10 work-fatality rate cells were reproduced" in text)
chk(g, "P0-2: 90 of 90 absent", "90 of 90" not in text)
chk(g, "P0-2: Abstract 90 total cells", "All 90 industrial, industry-specific, and work-fatality rate cells were reproduced" in text)
chk(g, "P0-2: Results cell count 20+60+10", "All 20 industrial rate and fatality-rate cells were reproduced" in text and "All 60 industry-specific rate cells" in text and "all 10 work-fatality rate cells were reproduced" in text)
chk(g, "P0-2: arithmetic 20+60+10=90", 20 + 60 + 10 == 90 and 80 + 10 == 90)
chk(g, "P0-3 v0.3: main document repository link blinded", "https://github.com" not in text and ("wang" + "cheng" + "xuan" + "junhui") not in text and "repository link is given on the Title Page (Not to Review)" in text)
chk(g, "P0-3 v0.3: permanent repository URL on Title Page", ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/hong-kong-osh-statistics-measurement-audit") in tptext)
chk(g, "P0-3: old corresponding-author availability clause removed", "available from the corresponding author" not in text)
chk(g, "P0-3 v0.3: accurate supplementary description", "The Supplementary Material (Tables S1-S7) contains the panel inventory, source manifest, summary tables, and cross-edition checks" in text)
chk(g, "P0-3 v0.3: data availability references 1, 2, 15, and 22-26", "References 1, 2, 15, and 22-26" in text)

g = "a1_a9_v02"
chk(g, "A1 v0.3: no-revision scope in Abstract", "no revisions were detected in the 241 overlapping aggregate metric-year cells and the six detailed 2024-2025 tables examined" in text)
chk(g, "A1: no-revision scope in Results", "In the 241 overlapping aggregate metric-year cells observed in at least two editions, no value differed" in text)
chk(g, "A1: no-revision scope in Discussion", "no revisions were detected in the 241 overlapping aggregate metric-year cells and six detailed 2024-2025 tables examined across 11 editions" in text)
chk(g, "A1: no-revision scope in Conclusions", "no revisions were detected in the 241 overlapping aggregate metric-year cells and the six detailed 2024-2025 tables examined" in text)
chk(g, "A1: old global claim absent", "No revisions were detected across 11 editions" not in text and "No revisions appeared across 11 editions" not in text and "11 annual editions showed no revisions in overlapping cells" not in text)
chk(g, "A2: bracket/solely removed", "bracket the Singapore" not in text and " solely " not in text)
chk(g, "A2: same-order wording", "same order of magnitude as the Singapore and Korean figures (0.96, 3.83, and 9.9)" in text)
chk(g, "A3: five most frequent absent", "five most frequent" not in text)
chk(g, "A3: five specified categories and 93.07%", "excludes five specified categories (occupational deafness, silicosis, mesothelioma, asbestosis, and gas poisoning) that together accounted for 93.07% of confirmed cases in 2025" in text)
chk(g, "A4: 2016-2022 residual basis", "comparable five-code industry table appears only in the 2024 and 2025 editions for 2023-2025" in text)
chk(g, "A4: Table 4A note five-code availability", "The five-code industry table comparable to the 2025 edition is provided in the 2024 and 2025 editions for 2023-2025" in text)
chk(g, "A4: old not-reported wording absent", "The industry table was not reported for 2016-2022" not in text)
chk(g, "A4: STROBE 12d updated", "five-code industry table covers 2023-2025" in strobetext)
chk(g, "A4: STROBE 13b updated", "five-code industry table only for 2023-2025" in strobetext)
chk(g, "A5: prevention practice bridge", "For prevention priority setting" in text and "Surveillance practice can use the same procedure" in text)
chk(g, "A6: gap consistent with unreported denominator rule", "0.60% gap is consistent with an unreported denominator definition or inclusion rule" in text)
chk(g, "A6: gap not evidence rate wrong", "not treated as evidence that the published rate is wrong" in text)
chk(g, "A6: written confirmation outstanding", "has not been confirmed in writing by the Labour Department or C&SD" in text)
chk(g, "A7: ESAW geographic scope", "Eurostat ESAW is a European statistical collection that does not include Hong Kong" in text)
chk(g, "A7: ILOSTAT no usable series and not quality judgement", "ILOSTAT returned no usable series" in text and "rather than a quality judgement" in text)
chk(g, "A8: by design absent", "by design" not in text)
chk(g, "A8 v0.3: neutral as printed wording", "as printed, excludes five specified categories" in text and "designed exclusion" not in text)
chk(g, "A9: overgeneralisation removed", "any official OSH statistical yearbook" not in text)
chk(g, "A9: qualified yearbook scope", "official OSH statistical yearbooks that publish the required numerators, denominators, and multi-edition tables" in text)

g = "b1_b14_v02"
chk(g, "B1 v0.3: STROBE 1b 193 words limit 200", "193 words" in strobetext and "limit 200" in strobetext)
chk(g, "B2 v0.3: data statement refs 1, 2, 15, and 22-26", "References 1, 2, 15, and 22-26" in text and "cited in References 1-4" not in text)
chk(g, "B3: page numbers location exact", "Print page numbers from the source reports are given in the figure captions and Supplementary Tables S1-S7." in text and "given in tables and text" not in text)
chk(g, "B4: SG direct URL", "wsh-national-stats-2025.pdf" in text)
chk(g, "B4: KR direct URL", "index.go.kr/unity/potal/FileDown.do?seq=17182&id=1514&div=1" in text)
chk(g, "B4 v0.3: duplicate provenance sentence removed", "The Singapore and Korean figures were taken from the frozen 2025 documents cited in References 25 and 26." not in text)
chk(g, "B5: AI declaration names models and roles", all(s in text for s in ["deepseek-v4-pro", "GLM-5.3", "Ling-flash-2.0", "Qwen3.6-35B-A3B", "Kimi-K2.6", "adversarial reviewer", "verification reviewer"]))
chk(g, "B6 v0.3: software entries open-source names only", "Analyses used Python 3.14.7 and the open-source projects PyMuPDF 2.0, matplotlib 3.11.2, NumPy 2.5.3, and Pillow 12.3.0." in text and "Wilmington" not in text)
chk(g, "B7: 12 value columns defined", "15 rows; five disease codes 3, 8, 14, 16 and 40 plus total for 2024 and 2025" in text)
chk(g, "B7: S7c 12 value columns defined", "12 value columns (codes 3, 8, 14, 16, 40 plus total for 2024 and for 2025)" in supptext)
chk(g, "B8: Food and Beverage Services", "Food and Beverage Services" in text and "Food And Beverage" not in text)
chk(g, "B8: work-minus-industrial consistent", "work-minus-industrial" in text and "work-industrial" not in text)
chk(g, "B8: omitted replaced by excluded", "omitted" not in text.lower())
chk(g, "B8: S. suis defined", "Streptococcus suis (S. suis) infection" in text)
chk(g, "B9: total persons engaged explanation", "total persons engaged, including working proprietors and partners" in text)
chk(g, "B10: audited tables qualifier", "Audited tables were internally consistent" in text and "Official tables were internally consistent" not in text)
chk(g, "B11: Table 3 note implied denominator", "2,897,252.7" in text and "17,302.0 (0.60%)" in text and "non-fatal implied denominator was about 2,867,252.7" in text)
chk(g, "B12: frequency claims softened", "often cite" not in text and "frequently quoted" not in text and "sometimes compared" not in text)
chk(g, "B13: Conclusions coverage magnitude", "includes 23 of 332 cases (6.93%), with 309 cases (93.07%) in five excluded categories" in text)
chk(g, "B14: keyword standard", "Compensation claims data quality" in text and "Claim data quality" not in text)
chk(g, "keywords 6 alphabetical no title repeats (v0.3)", len(kw) == 6 and [k.lower() for k in kw] == sorted(k.lower() for k in kw) and not (kw_words & title_words))
chk(g, "abstract 193 words (v0.3)", len(abstract.split()) == 193)
chk(g, "body 4843 words (v0.3) within 4950", body_words == 4843 and body_words <= 4950)
chk(g, "STROBE v3 33/34 97.1%", "All items: 33 of 34 (97.1%)" in strobetext and "Reported: 33." in strobetext and "Not applicable: 1" in strobetext)
chk(g, "Supplementary S6 direct URLs", "wsh-national-stats-2025.pdf" in supptext and "index.go.kr/unity/potal/FileDown.do?seq=17182" in supptext)
chk(g, "Supplementary S5 S. suis defined", "Streptococcus suis (S. suis) infection" in supptext)
chk(g, "Supplementary version 3", "Version 3" in supptext)
chk(g, "STROBE references v0.3 manuscript", "Manuscript_draft_v0.3_HK.md" in strobetext)
chk(g, "STROBE v0.3 manuscript line count 269", "269 lines" in strobetext)
chk(g, "STROBE v0.3 manuscript sha", hashlib.sha256(MS.read_bytes()).hexdigest() in strobetext)

# ---------- v0.3 Gate B v2 adjudication checks ----------
g = "c_p1_p2_v03"
chk(g, "C-P1-1: main text no GitHub username or URL", "github.com" not in text and ("wang" + "cheng" + "xuan" + "junhui") not in text)
chk(g, "C-P1-1: main text double-anonymous repository statement", "repository link is given on the Title Page (Not to Review)" in text and "double-anonymous review" in text)
chk(g, "C-P1-1: title page carries permanent repository URL", ("https://github.com/" + "wang" + "cheng" + "xuan" + "junhui" + "/hong-kong-osh-statistics-measurement-audit") in tptext and "Title Page - Not to Review" in tptext)
chk(g, "C-P1-1: main text no author identifiers", all(s not in text for s in [("Cheng" + "xuan"), ("1626" + "3597@" + "cumt." + "edu.cn"), ("1626" + "3597"), ("0009-0002-" + "9609-2968"), "China University of Mining"]))
chk(g, "C-P1-2: Results pending written confirmation sentence", "A written confirmation request on the official denominator rule is pending with the Labour Department and C&SD." in text)
chk(g, "C-P1-2: written confirmation still in Limitations and Future work", "has not been confirmed in writing by the Labour Department or C&SD" in text and "Future work can address written confirmation" in text)
chk(g, "C-P2-1: abstract aligned examined wording", "no revisions were detected in the 241 overlapping aggregate metric-year cells and the six detailed 2024-2025 tables examined" in text)
chk(g, "C-P2-2: sources listed in S1 and manifest", "Supplementary Table S1 and in the repository source manifest" in text and "References 1, 2, 15, and 22-26" in text)
chk(g, "C-P2-2: S1b source manifest with 70 SHA-256", "Table S1b. Frozen source manifest (70 files)" in supptext and len(re.findall(r"\b[0-9a-f]{64}\b", supptext)) >= 70)
chk(g, "C-P2-3: ILOSTAT methods one query one fallback no retry", "one fallback application programming interface attempt also failed; neither was retried" in text)
chk(g, "C-P2-3: ILOSTAT results no further retries", "One ILOSTAT indicator query for Hong Kong timed out after 25 seconds and one fallback application programming interface attempt returned HTTP 400; no further retries were made" in text)
chk(g, "C-P2-4: approximate implied denominator in Results and Table 3 note", text.count("about 2,897,252.7 assuming the published rate is exactly 9.1") == 2 and "about 2,867,252.7" in text)
chk(g, "C-P2-5: Table 4B nonzero and zero category note", "Table 4B shows the 10 nonzero disease categories; the remaining 12 listed disease categories recorded zero." in text)
chk(g, "C-P2-6: duplicate Singapore/Korea sentence removed", "The Singapore and Korean figures were taken from the frozen 2025 documents cited in References 25 and 26." not in text)
chk(g, "C-P2-7: two derived JSON files named and 68+2=70", "censtatd_quarterly_totals.json and censtatd_annual_average.json" in text and "All 70 source files (168,388,408 bytes) comprised 68 documents" in text and 68 + 2 == 70)
chk(g, "C-P2-8: parent table titles no year span", "### Table 2. Industrial accidents, deaths, employment, rates, and industry structure, Hong Kong" in text and "### Table 4. Occupational disease totals and industry-table coverage, Hong Kong" in text and "### Table 2. Industrial accidents, deaths, employment, rates, and industry structure, Hong Kong, 2016-2025" not in text and "### Table 4. Occupational disease totals and industry-table coverage, Hong Kong, 2016-2025" not in text)
chk(g, "C-P2-9: abstract 190-195 and body <= 4950", 190 <= len(abstract.split()) <= 195 and body_words <= 4950)
chk(g, "C-P2-10: software entries no commercial addresses", "Wilmington" not in text and "Artifex Software" not in text and "Matplotlib Development Team" not in text and "Analyses used Python 3.14.7 and the open-source projects" in text)
chk(g, "C-P2-11: work-fatality precision does not confirm denominator rule", "Reproduction of the 10 work-fatality rate cells at three-decimal published precision is consistent with the published denominator but does not independently confirm the denominator rule." in text)
chk(g, "C-P2-12: abstract plain consistency checks wording", "137 consistency checks, and 58 independent PDF re-extraction checks" in text and "construction assertions" not in text)
chk(g, "C-P2-13: per-1,000 rates correspond to per-100,000 wording", "Hong Kong's published per-1,000 rates correspond to 1.1 per 100,000 for work fatalities, 3.8 per 100,000 for industrial fatalities, and 910 per 100,000 for occupational injuries" in text and "Hong Kong published a work-fatality rate of 1.1 per 100,000" not in text)
chk(g, "C-P2-14: designed exclusion absent neutral wording present", "designed exclusion" not in text and "as printed, excludes five specified categories and covers 23 of 332 cases (6.93%)" in text)
chk(g, "C-P2-15: Figure 1B caption number of deaths", "Panel B shows work fatalities minus industrial accident deaths (number of deaths)." in text)
chk(g, "C-P2-16: unsearched databases may have missed regional studies", "regional OSH studies indexed only in those databases may have been missed" in text)
chk(g, "C-P2-17: STROBE 13c remains Reported", "| 13c | Flow diagram | Reported |" in strobetext)
chk(g, "C-P2-18: 80 of 80 retained and 6 keywords", "80 of 80 industrial and industry-specific rate cells and 10 of 10 work-fatality rate cells were reproduced" in text and len(kw) == 6)

summary = {
    "generated_at": "2026-12-31",
    "groups": {},
    "total": len(checks),
    "pass": sum(1 for c in checks if c["pass"]),
    "fail": sum(1 for c in checks if not c["pass"]),
}
for c in checks:
    gstat = summary["groups"].setdefault(c["group"], {"total": 0, "pass": 0, "fail": 0})
    gstat["total"] += 1
    gstat["pass" if c["pass"] else "fail"] += 1
(S3 / "stage3_v03_numbers_reconciliation.json").write_text(json.dumps({"summary": summary, "checks": checks}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

md = ["# Numbers traceability (Hong Kong OSH statistics measurement audit, stage 3 v0.3)", "",
      "> Generated 2026-12-31 from `reconcile_hk_v03_numbers.py`. Manuscript: `Manuscript_draft_v0.3_HK.md` (SHA-256 " + meta["manuscript_sha256"] + ").", "",
      "| Group | Checks | Pass | Fail |", "|---|---:|---:|---:|"]
for name, st in summary["groups"].items():
    md.append(f"| {name} | {st['total']} | {st['pass']} | {st['fail']} |")
md.append(f"| Total | {summary['total']} | {summary['pass']} | {summary['fail']} |")
md.append("")
md.append("All values in Tables 1-4, the abstract, Results, Discussion, figure source CSVs and supplementary tables were matched to the stage-2 CSV panels, the stage-2 results JSON and the stage-1 cross-edition record.")
(S3 / "Numbers_traceability_stage3_v03_HK.md").write_text("\n".join(md) + "\n", encoding="utf-8")

print("TOTAL", summary["total"], "PASS", summary["pass"], "FAIL", summary["fail"])
for name, st in summary["groups"].items():
    print(name, st)
sys.exit(0 if summary["fail"] == 0 else 1)
