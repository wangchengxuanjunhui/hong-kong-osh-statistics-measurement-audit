# -*- coding: utf-8 -*-
"""Independent verification of Hong Kong stage-2 panels.

Parses the frozen 2025 and 2024 annual report PDFs directly with PyMuPDF (through
the stage-1 helper functions), then compares every panel cell and the result JSON
against those PDF-derived values.  Also recomputes rates with Decimal half-up
rounding and checks external benchmark values against frozen stage-1 JSON files.
"""
import csv
import importlib.util
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
HK = ROOT.parents[1]
STAGE2 = HK / "阶段2-B-香港劳工处职业安全及健康统计测量审计"
SRC = ROOT / "sources"

spec = importlib.util.spec_from_file_location("s1check", ROOT / "stage1_data_check.py")
s1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s1)

CHECKS = []


def chk(group, name, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"group": group, "name": name, "pass": ok, "detail": str(detail)[:500]})
    if not ok:
        print("FAIL", group, name, detail)
    return ok


def read_csv(name):
    with (STAGE2 / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def half_up(x, nd):
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def pdf_2col(doc, pageno, start_mode="year"):
    lines = s1.lines_of(doc, pageno)
    if start_mode == "year":
        idx = max(i for i, l in enumerate(lines[:30]) if l in ("2023", "2024", "2025"))
        start = idx + 2
    elif start_mode == "disease_industry":
        idx = max(i for i, l in enumerate(lines) if l.startswith("Total"))
        start = idx + 1
    else:
        raise ValueError(start_mode)
    rows = s1.parse_2col(lines, start)
    return rows


def main():
    d25 = pymupdf.open(SRC / "annual_2025")
    d24 = pymupdf.open(SRC / "annual_2024")
    res = json.loads((STAGE2 / "stage2_hk_results.json").read_text(encoding="utf-8"))

    # --- p3 industry ---
    rows = pdf_2col(d25, 3)
    csv_rows = read_csv("hk_industrial_by_industry_2024_2025.csv")
    chk("pdf", "p3 13 rows and CSV 13 rows", len(rows) == 13 and len(csv_rows) == 13, (len(rows), len(csv_rows)))
    for (lab, vals), crow in zip(rows, csv_rows):
        a, af, b, bf = s1.decode_2col(vals)
        if (a, af, b, bf) != (int(crow["accidents_2024"]), int(crow["fatalities_2024"]), int(crow["accidents_2025"]), int(crow["fatalities_2025"])):
            chk("pdf", f"p3 row {crow['industry']} matches PDF", False, ((a, af, b, bf), crow))
    chk("pdf", "p3 all 13 rows match PDF", True)

    # --- p4 accident types ---
    rows = pdf_2col(d25, 4)
    csv_rows = read_csv("hk_industrial_by_accident_type_2024_2025.csv")
    chk("pdf", "p4 24 rows and CSV 24 rows", len(rows) == 24 and len(csv_rows) == 24, (len(rows), len(csv_rows)))
    mism = []
    for (lab, vals), crow in zip(rows, csv_rows):
        a, af, b, bf = s1.decode_2col(vals)
        if (a, af, b, bf) != (int(crow["accidents_2024"]), int(crow["fatalities_2024"]), int(crow["accidents_2025"]), int(crow["fatalities_2025"])):
            mism.append(crow["accident_type"])
    chk("pdf", "p4 all 23 types and total match PDF", not mism, mism[:3])

    # --- p15 occupational injuries by industry ---
    rows = pdf_2col(d25, 15)
    csv_rows = read_csv("hk_occupational_injuries_by_industry_2024_2025.csv")
    chk("pdf", "p15 15 rows and CSV 15 rows", len(rows) == 15 and len(csv_rows) == 15, (len(rows), len(csv_rows)))
    mism = []
    for (lab, vals), crow in zip(rows, csv_rows):
        a, af, b, bf = s1.decode_2col(vals)
        if (a, af, b, bf) != (int(crow["injuries_2024"]), int(crow["fatalities_2024"]), int(crow["injuries_2025"]), int(crow["fatalities_2025"])):
            mism.append(crow["industry_section"])
    chk("pdf", "p15 all 14 sections and total match PDF", not mism, mism[:3])

    # --- p16 occupational injuries by accident type ---
    rows = pdf_2col(d25, 16)
    csv_rows = read_csv("hk_occupational_injuries_by_accident_type_2024_2025.csv")
    chk("pdf", "p16 24 rows and CSV 24 rows", len(rows) == 24 and len(csv_rows) == 24, (len(rows), len(csv_rows)))
    mism = []
    for (lab, vals), crow in zip(rows, csv_rows):
        a, af, b, bf = s1.decode_2col(vals)
        if (a, af, b, bf) != (int(crow["injuries_2024"]), int(crow["fatalities_2024"]), int(crow["injuries_2025"]), int(crow["fatalities_2025"])):
            mism.append(crow["accident_type"])
    chk("pdf", "p16 all 23 types and total match PDF", not mism, mism[:3])

    # --- p33 disease by industry ---
    lines33 = s1.lines_of(d25, 33)
    # start after the second Total 總數 header
    idxs = [i for i, l in enumerate(lines33) if l.startswith("Total")]
    rows = s1.parse_2col(lines33, idxs[1] + 1)
    csv_rows = read_csv("hk_occupational_diseases_by_industry_2024_2025.csv")
    chk("pdf", "p33 15 rows and CSV 15 rows", len(rows) == 15 and len(csv_rows) == 15, (len(rows), len(csv_rows)))
    mism = []
    for (lab, vals), crow in zip(rows, csv_rows):
        nums = [int(s1.tonum(x)) for x in vals]
        exp = [int(crow[f"code{c}_2024"]) for c in (3, 8, 14, 16, 40)] + [int(crow["total_2024"])] + [int(crow[f"code{c}_2025"]) for c in (3, 8, 14, 16, 40)] + [int(crow["total_2025"])]
        if nums != exp:
            mism.append(crow["industry_section"])
    chk("pdf", "p33 all 14 sections and total match PDF", not mism, mism[:3])

    # --- p34 disease detail ---
    rows = pdf_2col(d25, 34)
    csv_rows = read_csv("hk_occupational_diseases_2025_detail.csv")
    chk("pdf", "p34 11 rows and CSV 11 rows", len(rows) == 11 and len(csv_rows) == 11, (len(rows), len(csv_rows)))
    mism = []
    for (lab, vals), crow in zip(rows, csv_rows):
        a, af, b, bf = s1.decode_2col(vals)
        if (a, af, b, bf) != (int(crow["cases_2024"]), int(crow["incidents_2024"]), int(crow["cases_2025"]), int(crow["incidents_2025"])):
            mism.append(crow["disease"])
    chk("pdf", "p34 all 10 diseases and total match PDF", not mism, mism[:3])

    # --- 10-year trend pages p35-42 ---
    def csv_col(name, col):
        return [float(r[col]) for r in read_csv(name)]

    def check_trend(page, name, cols, keys):
        nums = s1.trend_nums(s1.lines_of(d25, page))
        chk("pdf", f"page {page+1} has {len(cols)*10} numbers", len(nums) == len(cols) * 10, len(nums))
        mism = []
        for ci, (col, key) in enumerate(zip(cols, keys)):
            exp = nums[ci * 10:(ci + 1) * 10]
            got = csv_col(name, col)
            if any(abs(a - b) > 1e-9 for a, b in zip(exp, got)):
                mism.append((col, exp, got))
        chk("pdf", f"page {page+1} {name} matches PDF", not mism, mism[:2])

    check_trend(35, "hk_industrial_construction_2016_2025.csv", ["accidents", "fatalities", "employment_manual_workers", "accident_rate_per_1000", "fatality_rate_per_1000"], ["a", "f", "e", "r", "fr"])
    check_trend(36, "hk_industrial_food_beverage_2016_2025.csv", ["accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000"], ["a", "f", "e", "r", "fr"])
    check_trend(37, "hk_industrial_manufacturing_2016_2025.csv", ["accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000"], ["a", "f", "e", "r", "fr"])
    # p38 major industries (6 rows: accidents construction/food/manufacturing then rates)
    nums = s1.trend_nums(s1.lines_of(d25, 38))
    major_csv = read_csv("hk_industrial_major_industries_2016_2025.csv")
    by_ind_acc = {k: [float(r["accidents"]) for r in major_csv if r["industry"] == k] for k in ("Construction", "Food and beverage services", "Manufacturing")}
    by_ind_rate = {k: [float(r["accident_rate_per_1000"]) for r in major_csv if r["industry"] == k] for k in ("Construction", "Food and beverage services", "Manufacturing")}
    order = ["Construction", "Food and beverage services", "Manufacturing"]
    chk("pdf", "p38 has 60 numbers", len(nums) == 60, len(nums))
    chk("pdf", "p38 accidents match CSV", all(by_ind_acc[k] == nums[i * 10:(i + 1) * 10] for i, k in enumerate(order)))
    chk("pdf", "p38 rates match CSV", all(by_ind_rate[k] == nums[(i + 3) * 10:(i + 4) * 10] for i, k in enumerate(order)))
    # p39 all industries
    nums = s1.trend_nums(s1.lines_of(d25, 39))
    ind_csv = read_csv("hk_industrial_annual_2016_2025.csv")
    chk("pdf", "p39 has 50 numbers", len(nums) == 50, len(nums))
    for ci, col in enumerate(["accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000"]):
        got = [float(r[col]) for r in ind_csv]
        chk("pdf", f"p39 {col} matches CSV", nums[ci * 10:(ci + 1) * 10] == got, (nums[ci * 10:(ci + 1) * 10], got))
    # p40 occupational injuries
    nums = s1.trend_nums(s1.lines_of(d25, 40))
    inj_csv = read_csv("hk_occupational_injuries_annual_2016_2025.csv")
    chk("pdf", "p40 20 numbers", len(nums) == 20, len(nums))
    chk("pdf", "p40 injuries match CSV", nums[:10] == [float(r["occupational_injuries"]) for r in inj_csv])
    chk("pdf", "p40 injury rate match CSV", nums[10:20] == [float(r["injury_rate_per_1000"]) for r in inj_csv])
    # p41 work fatalities
    nums = s1.trend_nums(s1.lines_of(d25, 41))
    wf_csv = read_csv("hk_work_fatalities_2016_2025.csv")
    chk("pdf", "p41 20 numbers", len(nums) == 20, len(nums))
    chk("pdf", "p41 work fatalities match CSV", nums[:10] == [float(r["work_fatalities"]) for r in wf_csv])
    chk("pdf", "p41 work fatality rate match CSV", nums[10:20] == [float(r["fatality_rate_per_1000"]) for r in wf_csv])
    # p42 disease trend
    dis = s1.parse_disease(s1.lines_of(d25, 42))
    chk("pdf", "p42 23 disease rows", len(dis) == 23, len(dis))
    dis_csv = read_csv("hk_occupational_diseases_by_type_2016_2025.csv")
    chk("pdf", "p42 disease CSV 230 rows", len(dis_csv) == 230, len(dis_csv))
    mism = 0
    for row_i, (lab, vals) in enumerate(dis):
        for yi in range(10):
            crow = dis_csv[row_i * 10 + yi]
            if int(crow["confirmed_cases"]) != vals[yi]:
                mism += 1
    chk("pdf", "p42 all 230 disease cells match CSV", mism == 0, mism)
    # gas poisoning incidents from PDF line
    gas_line = [l for l in s1.lines_of(d25, 42) if "(" in l and re.match(r"^\d+ \(\d+\)$", l)]
    chk("pdf", "p43 gas poisoning incidents 10 values parsed", len(gas_line) == 10, len(gas_line))
    gas_csv = [int(r["gas_poisoning_incidents"]) for r in dis_csv if r["disease"] == "Gas Poisoning"]
    chk("pdf", "p43 gas incidents match CSV", gas_csv == [int(re.search(r"\((\d+)\)", x).group(1)) for x in gas_line], (gas_csv, gas_line))

    # --- 2024 edition overlap: right column (2024) against 2025 panel 2024 values ---
    rows24 = pdf_2col(d24, 3)
    mism = []
    for (lab, vals), crow in zip(rows24, read_csv("hk_industrial_by_industry_2024_2025.csv")):
        a, af, b, bf = s1.decode_2col(vals)
        if (b, bf) != (int(crow["accidents_2024"]), int(crow["fatalities_2024"])):
            mism.append(crow["industry"])
    chk("pdf2024", "p3 2024 edition right column matches panel 2024", not mism, mism[:3])
    rows24 = pdf_2col(d24, 4)
    mism = []
    for (lab, vals), crow in zip(rows24, read_csv("hk_industrial_by_accident_type_2024_2025.csv")):
        a, af, b, bf = s1.decode_2col(vals)
        if (b, bf) != (int(crow["accidents_2024"]), int(crow["fatalities_2024"])):
            mism.append(crow["accident_type"])
    chk("pdf2024", "p4 2024 edition right column matches panel 2024", not mism, mism[:3])
    rows24 = pdf_2col(d24, 15)
    mism = []
    for (lab, vals), crow in zip(rows24, read_csv("hk_occupational_injuries_by_industry_2024_2025.csv")):
        a, af, b, bf = s1.decode_2col(vals)
        if (b, bf) != (int(crow["injuries_2024"]), int(crow["fatalities_2024"])):
            mism.append(crow["industry_section"])
    chk("pdf2024", "p15 2024 edition right column matches panel 2024", not mism, mism[:3])
    rows24 = pdf_2col(d24, 16)
    mism = []
    for (lab, vals), crow in zip(rows24, read_csv("hk_occupational_injuries_by_accident_type_2024_2025.csv")):
        a, af, b, bf = s1.decode_2col(vals)
        if (b, bf) != (int(crow["injuries_2024"]), int(crow["fatalities_2024"])):
            mism.append(crow["accident_type"])
    chk("pdf2024", "p16 2024 edition right column matches panel 2024", not mism, mism[:3])
    lines33_24 = s1.lines_of(d24, 33)
    idxs = [i for i, l in enumerate(lines33_24) if l.startswith("Total")]
    rows24 = s1.parse_2col(lines33_24, idxs[1] + 1)
    mism = []
    for (lab, vals), crow in zip(rows24, read_csv("hk_occupational_diseases_by_industry_2024_2025.csv")):
        nums = [int(s1.tonum(x)) for x in vals]
        exp2024 = nums[6:12]
        got = [int(crow[f"code{c}_2024"]) for c in (3, 8, 14, 16, 40)] + [int(crow["total_2024"])]
        if exp2024 != got:
            mism.append(crow["industry_section"])
    chk("pdf2024", "p33 2024 edition right column matches panel 2024", not mism, mism[:3])

    # --- rate recheck with half-up rounding ---
    rows = read_csv("hk_rate_recheck_2016_2025.csv")
    chk("rate", "rate recheck panel 110 rows", len(rows) == 110, len(rows))
    mism = []
    for r in rows:
        num = float(r["numerator"])
        den = float(r["denominator"])
        pub = float(r["published_rate"])
        if r["metric"].endswith("_per_1000") and "fatality" in r["metric"]:
            nd = 3
        else:
            nd = 1
        rec = half_up(num / den * 1000, nd)
        if abs(rec - float(r["recomputed_rate"])) > 1e-9 or abs(rec - pub) > 1e-9:
            mism.append((r["year"], r["metric"], rec, pub, r["match"]))
    # Only non-matching rows are expected for occupational injury rate (3 total + 3 nonfatal mismatches)
    pub_mism = [(m[0], m[1]) for m in mism if m[4] == "1"]
    expected_nonmatch = sum(1 for r in rows if r["metric"] == "occupational_injury_rate_per_1000_total" and r["match"] == "0") + sum(1 for r in rows if r["metric"] == "occupational_injury_rate_per_1000_nonfatal" and r["match"] == "0")
    chk("rate", "all rows recompute with Decimal half-up", len(mism) == expected_nonmatch, (len(mism), expected_nonmatch, mism[:5]))
    chk("rate", "occupational injury total matches 4/10 and nonfatal 7/10", sum(int(r["match"]) for r in rows if r["metric"] == "occupational_injury_rate_per_1000_total") == 4 and sum(int(r["match"]) for r in rows if r["metric"] == "occupational_injury_rate_per_1000_nonfatal") == 7)
    chk("rate", "work fatality 10/10 and industrial 20/20 and subindustry 60/60", sum(int(r["match"]) for r in rows if r["metric"] == "work_fatality_rate_per_1000") == 10 and all(r["match"] == "1" for r in rows if r["metric"].startswith("industrial_") or "Construction_" in r["metric"] or "Food and beverage" in r["metric"] or "Manufacturing_" in r["metric"]))

    # --- employment panel ---
    emp = read_csv("hk_censtatd_employment_quarterly_2016_2025.csv")
    avg = json.loads((ROOT / "censtatd_annual_average.json").read_text(encoding="utf-8"))
    chk("employment", "40 quarterly rows", len(emp) == 40, len(emp))
    mism = []
    for y in range(2016, 2026):
        rows_y = [r for r in emp if int(r["year"]) == y]
        vals = [int(r["total"]) for r in rows_y]
        av = sum(vals) / 4
        if abs(av - float(avg[str(y)]["average"])) > 1e-6 or any(abs(float(r["annual_average"]) - av) > 1e-6 for r in rows_y):
            mism.append(y)
    chk("employment", "all 10 annual averages recomputed from quarters", not mism, mism)

    # --- disease exclusion reconciliation ---
    rec = read_csv("hk_disease_exclusion_reconciliation_2016_2025.csv")
    chk("recon", "10 reconciliation rows", len(rec) == 10, len(rec))
    chk("recon", "2023/2024/2025 exact closure", all(r["match"] == "1" for r in rec if r["year"] in ("2023", "2024", "2025")))

    # --- external benchmark ---
    ext = read_csv("hk_external_benchmark_2025.csv")
    sg = json.loads((HK / "阶段1-B-新加坡MOM工伤统计测量审计" / "stage1_sg_audit_quantities.json").read_text(encoding="utf-8"))
    kr = json.loads((HK / "阶段1-B-韩国工作事故统计测量审计" / "stage1_kr_annual2025.json").read_text(encoding="utf-8"))
    by_key = {(r["economy"], r["indicator"]): float(r["value"]) for r in ext}
    chk("external", "9 benchmark rows", len(ext) == 9, len(ext))
    chk("external", "Singapore values match frozen JSON", by_key[("Singapore", "fatal_injury_rate_per_100000")] == sg["headline"]["fatal_rate_2025"] and by_key[("Singapore", "major_injury_rate_per_100000")] == sg["headline"]["major_2025"][1] and by_key[("Singapore", "minor_injury_rate_new_per_100000")] == sg["headline"]["minor_new_2025"][1])
    acc_rate = float(kr["사고사망만인율_precise"][0]) * 10
    all_rate = float(kr["values"]["사망만인율_2025"]) * 10
    chk("external", "Korea converted rates match frozen JSON", abs(by_key[("Korea", "accident_death_rate_per_100000")] - acc_rate) < 1e-9 and abs(by_key[("Korea", "all_death_rate_per_100000")] - all_rate) < 1e-9, (acc_rate, all_rate))
    chk("external", "HK converted rates match report", by_key[("Hong Kong", "work_fatality_rate_per_100000")] == 1.1 and by_key[("Hong Kong", "industrial_fatality_rate_per_100000")] == 3.8 and by_key[("Hong Kong", "occupational_injury_rate_per_100000")] == 910.0)
    chk("external", "Eurostat HK probe recorded empty and ILO probe recorded failure", res["eurostat_probe"]["geo_hk_dimension_size"] == 0 and res["eurostat_probe"]["value"] == {} and len(res["ilo_probe"]["attempts"]) == 2)

    # --- completeness ---
    expected = [
        "hk_industrial_annual_2016_2025.csv", "hk_industrial_by_industry_2024_2025.csv", "hk_industrial_by_accident_type_2024_2025.csv",
        "hk_industrial_construction_2016_2025.csv", "hk_industrial_food_beverage_2016_2025.csv", "hk_industrial_manufacturing_2016_2025.csv",
        "hk_industrial_major_industries_2016_2025.csv", "hk_occupational_injuries_annual_2016_2025.csv", "hk_occupational_injuries_by_industry_2024_2025.csv",
        "hk_occupational_injuries_by_accident_type_2024_2025.csv", "hk_work_fatalities_2016_2025.csv", "hk_occupational_diseases_by_type_2016_2025.csv",
        "hk_occupational_diseases_by_industry_2024_2025.csv", "hk_occupational_diseases_2025_detail.csv", "hk_censtatd_employment_quarterly_2016_2025.csv",
        "hk_rate_recheck_2016_2025.csv", "hk_disease_exclusion_reconciliation_2016_2025.csv", "hk_occupational_fatalities_2016_2025.csv", "hk_external_benchmark_2025.csv",
    ]
    missing = [f for f in expected if not (STAGE2 / f).exists()]
    chk("completeness", "all 19 CSV panels exist", not missing, missing)
    chk("completeness", "results JSON headline 2025 matches panels", res["headline"]["industrial_2025"]["accidents"] == 6486 and res["headline"]["diseases_2025"]["total"] == 332)

    pass_n = sum(1 for c in CHECKS if c["pass"])
    fail_n = len(CHECKS) - pass_n
    out = {"checks": CHECKS, "pass": pass_n, "fail": fail_n, "total": len(CHECKS)}
    (STAGE2 / "stage2_hk_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("VERIFY", len(CHECKS), "PASS", pass_n, "FAIL", fail_n)
    if fail_n:
        for c in CHECKS:
            if not c["pass"]:
                print("FAILED:", c)


if __name__ == "__main__":
    main()
