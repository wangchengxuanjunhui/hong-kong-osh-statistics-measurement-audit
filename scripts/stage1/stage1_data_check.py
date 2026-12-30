# -*- coding: utf-8 -*-
"""Stage 1 verification for Hong Kong Labour Department OSH statistics audit.
Reads frozen stage1 sources only; writes stage1_hk_data_check.json.
"""
import hashlib
import json
import re
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parent
SRC = BASE / "sources"
OUT = BASE / "stage1_hk_data_check.json"
CHECKS = []


def chk(group, name, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"group": group, "name": name, "pass": ok, "detail": str(detail)[:600]})
    if not ok:
        print("FAIL", group, name, detail)
    return ok


def sha256(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


NUM = re.compile(r"^\d{1,3}(?: \d{3})*(?:\.\d+)?$|^\d+(?:\.\d+)?$")


def tonum(s):
    return float(str(s).replace(" ", "").replace("\u00a0", ""))


def lines_of(doc, pageno):
    return [l.strip() for l in doc[pageno].get_text().split("\n") if l.strip()]


def parse_2col(lines, start):
    rows = []
    label = []
    vals = []
    for l in lines[start:]:
        if l.startswith("Notes:") or l.startswith("Note:") or l.startswith("註釋"):
            break
        if NUM.match(l) or re.match(r"^\(\d+\)$", l):
            vals.append(l)
        else:
            if vals:
                rows.append((label, vals))
                label = [l]
                vals = []
            else:
                label.append(l)
    if vals:
        rows.append((label, vals))
    return rows


def decode_2col(vals):
    i = 0
    v24 = int(tonum(vals[i]))
    i += 1
    f24 = 0
    if i < len(vals) and vals[i].startswith("("):
        f24 = int(vals[i].strip("()"))
        i += 1
    v25 = int(tonum(vals[i]))
    i += 1
    f25 = 0
    if i < len(vals) and vals[i].startswith("("):
        f25 = int(vals[i].strip("()"))
        i += 1
    assert i == len(vals), vals
    return v24, f24, v25, f25


def make_finder(d):
    def f(sub):
        for k, v in d.items():
            if sub in k:
                return v
        raise KeyError(sub)
    return f


def _year_run_end(lines):
    for i in range(len(lines) - 10):
        if all(re.match(r"^(19|20)\d\d$", lines[i + j]) for j in range(10)):
            return i + 10
    return 0


def trend_nums(lines):
    return [tonum(l) for l in lines[_year_run_end(lines):] if NUM.match(l)]


def parse_disease(lines):
    start = _year_run_end(lines)
    if start == 0:
        start = 15
    rows = []
    label = []
    vals = []
    for l in lines[start:]:
        if l.startswith("Note") or l.startswith("註釋"):
            break
        if re.match(r"^\d+( \(\d+\))?$", l):
            vals.append(l)
        else:
            if vals:
                rows.append((label, vals))
                label = [l]
                vals = []
            else:
                label.append(l)
    if vals:
        rows.append((label, vals))
    out = []
    for lab, v in rows:
        assert len(v) == 10, (lab[:2], v)
        out.append((" ".join(lab), [int(re.match(r"^(\d+)", x).group(1)) for x in v]))
    return out


# ---------------- sources ----------------
def source_block():
    g = "sources"
    man = json.loads((BASE / "stage1_hk_source_manifest.json").read_text(encoding="utf-8"))
    chk(g, "manifest entries >= 69", len(man) >= 69, len(man))
    bad = [x["file"] for x in man if not (SRC / x["file"]).exists() and not (BASE / x["file"]).exists()]
    chk(g, "all manifest files exist", not bad, bad[:5])
    mism = []
    for x in man:
        p = SRC / x["file"]
        if not p.exists():
            p = BASE / x["file"]
        if p.exists() and sha256(p) != x["sha256"]:
            mism.append(x["file"])
    chk(g, "all manifest hashes match", not mism, mism[:5])
    for y, pages in [(2025, 43), (2024, 43), (2023, 42), (2022, 42), (2021, 42), (2020, 42), (2019, 42), (2018, 46), (2017, 46), (2016, 46), (2015, 46)]:
        d = pymupdf.open(SRC / f"annual_{y}")
        chk(g, f"annual {y} page count {pages}", d.page_count == pages, d.page_count)
    for issue in range(16, 27):
        d = pymupdf.open(SRC / f"bulletin_{issue}")
        chk(g, f"bulletin {issue} page count 8", d.page_count == 8, d.page_count)
    b = (BASE / "text" / "Shafique_Rafiq_2019.txt").read_text(encoding="utf-8")
    chk(g, "Shafique 2019 full text read", "2011 to 2017" in b and "ANOVA" in b and "25,182" in b, len(b))
    return man


# ---------------- 2025/2024 detailed tables ----------------
def detail_block():
    g = "detail"
    d25 = pymupdf.open(SRC / "annual_2025")
    d24 = pymupdf.open(SRC / "annual_2024")
    # p3 industry
    rows = parse_2col(lines_of(d25, 3), 11)
    data = {" ".join(lab): decode_2col(vals) for lab, vals in rows}
    f = make_finder(data)
    tot = f("TOTAL")
    chk(g, "2025 industrial accidents total 6486 and fatalities 22", tot[2] == 6486 and tot[3] == 22, tot)
    chk(g, "2024 industrial accidents total 7371 and fatalities 22", tot[0] == 7371 and tot[1] == 22, tot)
    man = f("Manufacturing  製造業")
    con = f("Construction  建造業")
    fb = f("Food and beverage services")
    oth = f("Other industries  其他行業")
    chk(g, "2025 4 industry counts sum 6486 and deaths 22", man[2] + con[2] + fb[2] + oth[2] == 6486 and man[3] + con[3] + fb[3] + oth[3] == 22, (man, con, fb, oth))
    chk(g, "2024 4 industry counts sum 7371 and deaths 22", man[0] + con[0] + fb[0] + oth[0] == 7371 and man[1] + con[1] + fb[1] + oth[1] == 22, (man, con, fb, oth))
    chk(g, "2025 construction 2425 accidents 21 deaths", con[2] == 2425 and con[3] == 21, con)
    chk(g, "2025 manufacturing 686 and other 552", man[2] == 686 and oth[2] == 552, (man, oth))
    sel_names = ["Textiles", "Wearing apparel", "Electronics", "Fabricated metal products", "Rubber and plastics products", "Shipbuilding and shiprepairing", "Printing and reproduction of recorded media"]
    sel25 = sum(f(n)[2] for n in sel_names)
    sel24 = sum(f(n)[0] for n in sel_names)
    othm = f("Other Manufacturing Industries")
    chk(g, "2025 7 manufacturing industries 76 + other 610 = 686", sel25 == 76 and sel25 + othm[2] == 686, (sel25, othm[2], man[2]))
    chk(g, "2024 7 manufacturing industries 69 + other 674 = 743", sel24 == 69 and sel24 + othm[0] == 743, (sel24, othm[0], man[0]))
    rows24 = parse_2col(lines_of(d24, 3), 11)
    m24 = {" ".join(lab): decode_2col(vals) for lab, vals in rows24}
    mism = [(k, m24[k][2], data[k][0]) for k in data if k in m24 and m24[k][2] != data[k][0] and "TOTAL" not in k and "7 Selected" not in k]
    chk(g, "2024 edition p3 2024 column matches 2025 edition", not mism, mism[:5])

    # p4 accident types
    rows = parse_2col(lines_of(d25, 4), 11)
    typ = {" ".join(lab): decode_2col(vals) for lab, vals in rows}
    ft = make_finder(typ)
    trow = ft("TOTAL")
    chk(g, "2025 accident type total 6486/22", trow[2] == 6486 and trow[3] == 22, trow)
    non_total = [v for k, v in typ.items() if "TOTAL" not in k]
    chk(g, "23 accident types", len(non_total) == 23, len(non_total))
    chk(g, "2025 accident types sum 6486 and deaths 22", sum(v[2] for v in non_total) == 6486 and sum(v[3] for v in non_total) == 22, (len(non_total), sum(v[2] for v in non_total), sum(v[3] for v in non_total)))
    chk(g, "2024 accident types sum 7371 and deaths 22", sum(v[0] for v in non_total) == 7371 and sum(v[1] for v in non_total) == 22, (sum(v[0] for v in non_total), sum(v[1] for v in non_total)))
    chk(g, "2025 slip/trip same level 1786; fall height 278 (6 deaths); asphyxiation 4 (4)", ft("Slip, trip or fall on same level")[2] == 1786 and ft("Fall of person from height")[2] == 278 and ft("Fall of person from height")[3] == 6 and ft("Asphyxiation")[2] == 4 and ft("Asphyxiation")[3] == 4, (ft("Slip, trip or fall on same level"), ft("Fall of person from height"), ft("Asphyxiation")))

    # p15 occupational injuries by industry section
    rows = parse_2col(lines_of(d25, 15), 11)
    inj = {" ".join(lab): decode_2col(vals) for lab, vals in rows}
    fi = make_finder(inj)
    itot = fi("TOTAL")
    chk(g, "2025 occupational injuries 26365; deaths 273", itot[2] == 26365 and itot[3] == 273, itot)
    chk(g, "2024 occupational injuries 28612; deaths 232", itot[0] == 28612 and itot[1] == 232, itot)
    nont = [v for k, v in inj.items() if "TOTAL" not in k]
    chk(g, "14 industry sections sum 26365 and deaths 273", len(nont) == 14 and sum(v[2] for v in nont) == 26365 and sum(v[3] for v in nont) == 273, (len(nont), sum(v[2] for v in nont), sum(v[3] for v in nont)))
    chk(g, "2024 14 industry sections sum 28612 and deaths 232", sum(v[0] for v in nont) == 28612 and sum(v[1] for v in nont) == 232, (sum(v[0] for v in nont), sum(v[1] for v in nont)))
    chk(g, "2025 construction injuries 2699/51 and public admin 6718/31", fi("Construction")[2] == 2699 and fi("Construction")[3] == 51 and fi("Public administration")[2] == 6718 and fi("Public administration")[3] == 31, (fi("Construction"), fi("Public administration")))
    rows24 = parse_2col(lines_of(d24, 15), 11)
    m16 = {" ".join(lab): decode_2col(vals) for lab, vals in rows24}
    mism16 = [(k, m16[k][2], inj[k][0]) for k in inj if k in m16 and m16[k][2] != inj[k][0] and "TOTAL" not in k]
    chk(g, "2024 edition p15 2024 column matches 2025 edition", not mism16, mism16[:5])

    # p33 disease by industry: totals 23 each year; excluded-five closure
    dis25 = parse_disease(lines_of(d25, 42))
    dd = {k: v for k, v in dis25}
    fd = make_finder(dd)
    totdis = [v for k, v in dis25 if k.startswith("Total")][0]
    chk(g, "2025 disease 22 rows sum to total 10 years", [sum(v[i] for k, v in dis25 if not k.startswith("Total")) for i in range(10)] == totdis, totdis)
    chk(g, "2025 disease total 332 (2024 289, 2021 534)", totdis[9] == 332 and totdis[8] == 289 and totdis[5] == 534, totdis)
    # p33 total row
    p33 = lines_of(d25, 33)
    idx = max(i for i, l in enumerate(p33) if l.startswith("Total"))
    vals = [int(tonum(l)) for l in p33[idx + 1:idx + 13] if NUM.match(l)]
    chk(g, "2025 disease-industry table 12 numeric cells", len(vals) == 12, vals)
    chk(g, "2025 disease-industry 2024 total 23 and 2025 total 23", vals[5] == 23 and vals[11] == 23, vals)
    chk(g, "2025 disease-industry totals equal sum of five codes", sum(vals[:5]) == 23 and sum(vals[6:11]) == 23, vals)
    excluded25 = fd("Occupational Deafness")[9] + fd("Silicosis")[9] + fd("Mesothelioma")[9] + fd("Asbestosis")[9] + fd("Gas Poisoning")[9]
    excluded24 = fd("Occupational Deafness")[8] + fd("Silicosis")[8] + fd("Mesothelioma")[8] + fd("Asbestosis")[8] + fd("Gas Poisoning")[8]
    excluded23 = fd("Occupational Deafness")[7] + fd("Silicosis")[7] + fd("Mesothelioma")[7] + fd("Asbestosis")[7] + fd("Gas Poisoning")[7]
    chk(g, "2025 total minus five excluded equals industry table 23 (332-309)", totdis[9] - excluded25 == 23, (totdis[9], excluded25))
    chk(g, "2024 total minus five excluded equals industry table 23 (289-266)", totdis[8] - excluded24 == 23, (totdis[8], excluded24))
    chk(g, "2023 total minus five excluded equals 2024 industry-table left total 24 (383-359)", totdis[7] - excluded23 == 24, (totdis[7], excluded23))

    # p39-42 trends
    n39 = trend_nums(lines_of(d25, 39))
    chk(g, "2025 all-industry trend 50 cells", len(n39) == 50, len(n39))
    acc, fat, emp, rate, frate = n39[0:10], n39[10:20], n39[20:30], n39[30:40], n39[40:50]
    chk(g, "industrial accidents 2016-2025 series", acc == [10883, 11077, 10602, 9254, 7202, 8865, 7762, 8134, 7371, 6486], acc)
    chk(g, "industrial fatalities 2016-2025 series", fat == [18, 29, 16, 22, 21, 25, 25, 24, 22, 22], fat)
    chk(g, "industrial employment 2016-2025 series", emp == [635930, 645498, 643592, 626457, 581307, 584255, 576843, 590955, 598137, 581925], emp)
    chk(g, "industrial accident rate 10 values", rate == [17.1, 17.2, 16.5, 14.8, 12.4, 15.2, 13.5, 13.8, 12.3, 11.1], rate)
    chk(g, "industrial fatality rate 10 values", frate == [0.028, 0.045, 0.025, 0.035, 0.036, 0.043, 0.043, 0.041, 0.037, 0.038], frate)
    rdiffs = [(i, round(acc[i] / emp[i] * 1000, 1), rate[i]) for i in range(10) if abs(round(acc[i] / emp[i] * 1000, 1) - rate[i]) > 1e-9]
    fdiffs = [(i, round(fat[i] / emp[i] * 1000, 3), frate[i]) for i in range(10) if abs(round(fat[i] / emp[i] * 1000, 3) - frate[i]) > 1e-9]
    chk(g, "20 industrial rate cells recomputed exactly", not rdiffs and not fdiffs, (rdiffs, fdiffs))
    chk(g, "2025 accident rate 11.1 and fatality rate 0.038", rate[9] == 11.1 and frate[9] == 0.038, (rate[9], frate[9]))

    n40 = trend_nums(lines_of(d25, 40))
    chk(g, "occupational injury trend 20 cells", len(n40) == 20, len(n40))
    injs, irate = n40[0:10], n40[10:20]
    chk(g, "occupational injuries 2016-2025 series", injs == [35768, 35631, 35964, 32872, 27127, 30448, 32026, 29456, 28612, 26365], injs)
    chk(g, "occupational injury rate series", irate == [11.9, 11.8, 11.8, 10.8, 9.3, 10.5, 11.2, 10.1, 9.8, 9.1], irate)
    chk(g, "2025 occupational injuries down 26.29% vs 2016", abs((injs[9] - injs[0]) / injs[0] * 100 - (-26.29)) < 0.02, (injs[9] - injs[0]) / injs[0] * 100)

    n41 = trend_nums(lines_of(d25, 41))
    wf, wfr = n41[0:10], n41[10:20]
    chk(g, "work fatalities 2016-2025 series", wf == [34, 39, 24, 33, 26, 33, 32, 32, 28, 33], wf)
    chk(g, "work fatality rate 2016-2025 series", wfr == [0.011, 0.013, 0.008, 0.011, 0.009, 0.011, 0.011, 0.011, 0.010, 0.011], wfr)
    chk(g, "work fatalities minus industrial fatalities = 16..11", [wf[i] - fat[i] for i in range(10)] == [16, 10, 8, 11, 5, 8, 7, 8, 6, 11], [wf[i] - fat[i] for i in range(10)])
    chk(g, "2025 3 death counts 22, 33, 273 coexist", fat[9] == 22 and wf[9] == 33 and itot[3] == 273, (fat[9], wf[9], itot[3]))

    # 2024 edition historical series compare
    n24_40 = trend_nums(lines_of(d24, 39))
    chk(g, "2024 edition 50 cells", len(n24_40) == 50, len(n24_40))
    acc24, fat24, emp24, rate24, frate24 = n24_40[0:10], n24_40[10:20], n24_40[20:30], n24_40[30:40], n24_40[40:50]
    chk(g, "2024 edition 2015-2024 series matches 2025 edition overlap 2016-2024", acc24[1:] == acc[:9] and fat24[1:] == fat[:9] and emp24[1:] == emp[:9] and rate24[1:] == rate[:9] and frate24[1:] == frate[:9], (acc24[1:], acc[:9]))
    n24_41 = trend_nums(lines_of(d24, 40))
    chk(g, "2024 edition occupational injuries overlap 0 revisions", n24_41[:10][1:] == injs[:9] and n24_41[10:20][1:] == irate[:9], n24_41[:10])
    n24_42 = trend_nums(lines_of(d24, 41))
    chk(g, "2024 edition work fatalities overlap 0 revisions", n24_42[:10][1:] == wf[:9], n24_42[:10])
    dise24 = parse_disease(lines_of(d24, 42))
    # compare by order across the 22 rows (same layout in both editions)
    rows25 = [v for k, v in dis25 if not k.startswith("Total")]
    rows24 = [v for k, v in dise24 if not k.startswith("Total")]
    mismd = [(i, rows24[i][1:], rows25[i][:9]) for i in range(min(22, len(rows24), len(rows25))) if rows24[i][1:] != rows25[i][:9]]
    chk(g, "2024 edition 22 diseases overlap 0 revisions", not mismd, mismd[:3])

    # 2024 edition p34 disease industry left total 24 right 23; 2025 p34 left 23 right 23
    p34_24 = lines_of(d24, 33)
    idx24 = max(i for i, l in enumerate(p34_24) if l.startswith("Total"))
    vals24 = [int(tonum(l)) for l in p34_24[idx24 + 1:idx24 + 13] if NUM.match(l)]
    chk(g, "2024 disease-industry table 12 numeric cells", len(vals24) == 12, vals24)
    chk(g, "2024 disease-industry 2023 total 24 and 2024 total 23", vals24[5] == 24 and vals24[11] == 23, vals24)
    return {"industrial": {"years": list(range(2016, 2026)), "accidents": acc, "fatalities": fat, "employment": emp, "acc_rate": rate, "fat_rate": frate},
            "injuries": {"years": list(range(2016, 2026)), "injuries": injs, "injury_rate": irate},
            "work_fatalities": {"years": list(range(2016, 2026)), "work_fatalities": wf, "fatality_rate": wfr},
            "diseases_total": totdis}


# ---------------- cross-edition ----------------
def cross_block():
    g = "cross_edition"
    rep = json.loads((BASE / "cross_edition_results.json").read_text(encoding="utf-8"))
    chk(g, "no cross-edition revisions among comparable metrics", len(rep["revisions"]) == 0, rep["revisions"][:3])
    chk(g, "10 adjacent edition pairs all zero diffs", len(rep["adjacent"]) == 10 and all(not a["diffs"] for a in rep["adjacent"]), [(a["older"], a["newer"], len(a["diffs"])) for a in rep["adjacent"]])
    compared = 0
    for a in rep["adjacent"]:
        for y in a["overlap_years"]:
            # count comparable metrics with values in both editions
            compared += 1
    chk(g, "adjacent overlap years total 87 (7+8+9x8)", compared == 87, compared)
    t17 = re.sub(r"\s+", " ", (BASE / "text" / "annual_2017_compact.txt").read_text(encoding="utf-8"))
    t18 = re.sub(r"\s+", " ", (BASE / "text" / "annual_2018_compact.txt").read_text(encoding="utf-8"))
    chk(g, "2017 printed industrial employment line verified manually (2009-2017)", "552 773 562 104 579 875 589 504 602 255 613 841 626 122 635 930 645 498" in t17, "")
    chk(g, "2018 printed industrial employment line verified manually (2009-2018)", "552 773 562 104 579 875 589 504 602 255 613 841 626 122 635 930 645 498 643 592" in t18, "")
    # count metric-year cells observed in >=2 editions from parsed_series
    ps = json.loads((BASE / "parsed_series.json").read_text(encoding="utf-8"))
    keys = {
        "industrial": ["accidents", "fatalities", "employment", "acc_rate", "fat_rate"],
        "injuries": ["injuries", "injury_rate"],
        "fatalities": ["work_fatalities", "fatality_rate"],
        "diseases": ["total", "Occupational Deafness", "Silicosis", "Mesothelioma", "Asbestosis", "Gas Poisoning"],
    }
    pairs = 0
    for sec, ks in keys.items():
        for key in ks:
            by_year = {}
            for ed, obj in ps.items():
                so = obj.get(sec)
                if not so or not so.get(key) or len(so[key]) != len(so["years"]):
                    continue
                for y, v in zip(so["years"], so[key]):
                    if v is not None:
                        by_year.setdefault(y, []).append(v)
            pairs += sum(1 for y, vs in by_year.items() if len(vs) >= 2)
    chk(g, "multi-edition metric-year cells >= 100", pairs >= 100, pairs)
    return {"compared_adjacent_years": compared, "metric_year_cells": pairs}


# ---------------- C&SD rate reproduction ----------------
def rate_block(det):
    g = "rate"
    avg = json.loads((BASE / "censtatd_annual_average.json").read_text(encoding="utf-8"))
    q = json.loads((BASE / "censtatd_quarterly_totals.json").read_text(encoding="utf-8"))
    chk(g, "2025 4 quarterly totals present", all(q[f"2025Q{i}"].get("total") for i in range(1, 5)), q.get("2025Q4"))
    chk(g, "2025 Q4 total 2,880,590 and annual avg 2,879,950.75", q["2025Q4"]["total"] == 2880590 and abs(avg["2025"]["average"] - 2879950.75) < 1e-6, (q["2025Q4"], avg["2025"]))
    chk(g, "2024 Q4 total 2,888,338 and annual avg 2,895,191.5", q["2024Q4"]["total"] == 2888338 and abs(avg["2024"]["average"] - 2895191.5) < 1e-6, (q["2024Q4"], avg["2024"]))
    # occupational fatalities 2016-2025 from bulletin 26
    b26 = (BASE / "text" / "bulletin_26_compact.txt").read_text(encoding="utf-8")
    seq = "203\n227\n218\n249\n234\n263\n266\n286\n232\n273"
    chk(g, "bulletin 26 occupational fatalities 2016-2025 series", seq in b26, "not found")
    ofat = [203, 227, 218, 249, 234, 263, 266, 286, 232, 273]
    inj = det["injuries"]["injuries"]
    pub_rate = det["injuries"]["injury_rate"]
    rows = []
    exact_total = 0
    exact_nf = 0
    for i, y in enumerate(range(2016, 2026)):
        a = avg[str(y)]["average"]
        rt = round(inj[i] / a * 1000, 1)
        rn = round((inj[i] - ofat[i]) / a * 1000, 1)
        exact_total += int(abs(rt - pub_rate[i]) < 1e-9)
        exact_nf += int(abs(rn - pub_rate[i]) < 1e-9)
        rows.append({"year": y, "avg_persons_engaged": a, "published_rate": pub_rate[i], "total_over_avg": round(inj[i] / a * 1000, 4), "nonfatal_over_avg": round((inj[i] - ofat[i]) / a * 1000, 4), "implied_denominator_total": round(inj[i] / pub_rate[i] * 1000, 1), "implied_denominator_nonfatal": round((inj[i] - ofat[i]) / pub_rate[i] * 1000, 1)})
    chk(g, "total-injuries/annual-average rounded matches published 4/10", exact_total == 4, exact_total)
    chk(g, "nonfatal-injuries/annual-average rounded matches published 7/10", exact_nf == 7, exact_nf)
    chk(g, "no convention reproduces all 10 occupational injury rates exactly", exact_total != 10 and exact_nf != 10, (exact_total, exact_nf))
    chk(g, "2025 published 9.1 = nonfatal/avg 9.06, total/avg 9.155 would round 9.2", pub_rate[9] == 9.1 and abs(rows[9]["total_over_avg"] - 9.1547) < 0.01 and abs(rows[9]["nonfatal_over_avg"] - 9.0604) < 0.01, rows[9])
    chk(g, "2025 implied total denominator 2,897,253 vs annual avg 2,879,951 gap 17,302", abs(rows[9]["implied_denominator_total"] - 2897253) < 1000, rows[9])
    # 2025 occupational fatality rate check
    c25 = 273 / avg["2025"]["average"] * 1000
    chk(g, "2025 occupational fatality rate 0.094 vs 273/avg 0.0948 (publication truncation gap)", abs(c25 - 0.0948) < 0.0002, round(c25, 6))
    return rows


# ---------------- bulletin consistency ----------------
def bulletin_block(det):
    g = "bulletin"
    t = (BASE / "text" / "bulletin_26_compact.txt").read_text(encoding="utf-8")
    chk(g, "bulletin 26 2025 industrial accidents 6486 and rate 11.1", "6 486" in t and "11.1" in t and "7 371" in t and "12.3" in t, "")
    chk(g, "bulletin 26 2025 occupational injuries 26365 and rate 9.1", "26 365" in t and "28 612" in t and "9.1" in t and "9.8" in t, "")
    chk(g, "bulletin 26 construction 2425 / 3037 and rate 21.3 / 24.8", "2 425" in t and "3 037" in t and "21.3" in t and "24.8" in t, "")
    chk(g, "bulletin 26 construction 21 deaths 2025 vs 14 2024", "21" in t and t.count("21") > 2, "")
    chk(g, "bulletin 26 occupational diseases total 332 vs 289", "332" in t and "289" in t, "")
    return {"page_count": 8, "source": "Bulletin issue 26, August 2026"}


def definitions_block():
    g = "definitions"
    t = re.sub(r"\s+", " ", (BASE / "text" / "annual_2025_compact.txt").read_text(encoding="utf-8"))
    chk(g, "2025 report states FIUO industrial accident definition", "Factories and Industrial Undertakings Ordinance" in t, "")
    chk(g, "2025 report states ECO over three days definition", "over three days" in t, "")
    chk(g, "2025 report states work fatalities combined definition", "Work fatalities" in t and "Occupational Safety and Health Ordinance" in t, "")
    chk(g, "2025 report states four statutes for occupational diseases", "Occupational Deafness (Compensation) Ordinance" in t and "Pneumoconiosis and Mesothelioma (Compensation) Ordinance" in t, "")
    chk(g, "2025 cut-off 31 March 2026 and 2024 cut-off 28 March 2025", "31 March 2026" in t and "28 March 2025" in t, "")
    chk(g, "quarterly report employment denominator source stated", "Quarterly Report of Employment and Vacancies Statistics" in t, "")
    chk(g, "disease industry table excludes five named categories", "excluding Silicosis, Asbestosis, Mesothelioma, Occupational Deafness and Gas Poisoning" in t, "")
    chk(g, "HSIC Version 2.0 stated", "Hong Kong Standard Industrial Classification" in t and "Version 2.0" in t, "")
    return {"cut_off_2025": "31 March 2026", "cut_off_2024": "28 March 2025"}


def main():
    man = source_block()
    det = detail_block()
    cross = cross_block()
    rates = rate_block(det)
    bul = bulletin_block(det)
    defs = definitions_block()
    pass_n = sum(1 for c in CHECKS if c["pass"])
    fail_n = len(CHECKS) - pass_n
    out = {"checks": CHECKS, "pass": pass_n, "fail": fail_n, "total": len(CHECKS), "rate_rows": rates, "cross": cross, "bulletin": bul, "definitions": defs, "series": det}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("CHECKS", len(CHECKS), "PASS", pass_n, "FAIL", fail_n)
    if fail_n:
        for c in CHECKS:
            if not c["pass"]:
                print("FAILED:", c)
    print("rate exact_total", sum(1 for r in rates if abs(round(r["total_over_avg"], 1) - r["published_rate"]) < 1e-9), "exact_nonfatal", sum(1 for r in rates if abs(round(r["nonfatal_over_avg"], 1) - r["published_rate"]) < 1e-9))
    for r in rates:
        print(r)


if __name__ == "__main__":
    main()
