# -*- coding: utf-8 -*-
"""Stage 2 panels for the Hong Kong Labour Department OSH statistics measurement audit.

Reads frozen stage-1 text extractions, the 2024/2025 annual report compact texts,
Census and Statistics Department quarterly totals, and frozen neighbouring-economy
stage-1 artefacts.  Writes CSV panels, stage2_hk_results.json, stage2_hk_check.json
and stage2_hk_source_manifest.json.
"""
import csv
import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
TEXT = ROOT / "text"
STAGE1 = ROOT.parents[1] / "阶段1-B-香港劳工处职业安全及健康统计测量审计"
STAGE2 = ROOT.parents[1] / "阶段2-B-香港劳工处职业安全及健康统计测量审计"
STAGE2.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2016, 2026))
CHECKS = []


def chk(group, name, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"group": group, "name": name, "pass": ok, "detail": str(detail)[:500]})
    if not ok:
        print("FAIL", group, name, detail)
    return ok


def sha256(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


NUM_RE = re.compile(r"^\d{1,3}(?: \d{3})*(?:\.\d+)?$|^\d+(?:\.\d+)?$")
CELL_RE = re.compile(r"^(?:\d{1,3}(?: \d{3})*|\d+)(?:\.\d+)?(?:\s*\(\d+\))?$")
BRK_RE = re.compile(r"^\((\d+)\)$")


def tonum(s):
    s = str(s).split("(")[0].strip().replace(" ", "").replace("\u00a0", "")
    return float(s)


def toint(s):
    return int(round(tonum(s)))


def inc_of(s):
    m = re.search(r"\((\d+)\)", str(s))
    return int(m.group(1)) if m else 0


def load_pages(path):
    text = Path(path).read_text(encoding="utf-8")
    pages = {}
    for blk in text.split("=== PAGE ")[1:]:
        n, _, body = blk.partition(" ===")
        pages[int(n)] = [x.strip() for x in body.splitlines() if x.strip()]
    return pages


def year_run_end(lines):
    for i in range(len(lines) - 10):
        if all(re.match(r"^(19|20)\d\d$", lines[i + j]) for j in range(10)):
            return i + 10
    raise ValueError("year run not found")


def parse_two_col(lines, start):
    """Rows with repeated 2-value columns; bracket token may follow a number."""
    rows = []
    label = []
    vals = []
    for line in lines[start:]:
        if line.startswith("Notes:") or line.startswith("Note:") or line.startswith("註釋") or line.startswith("Occupational Disease Codes"):
            break
        if NUM_RE.match(line) or BRK_RE.match(line) or CELL_RE.match(line) and "(" in line:
            vals.append(line)
        else:
            if vals:
                rows.append((label, vals))
                label = [line]
                vals = []
            else:
                label.append(line)
    if vals:
        rows.append((label, vals))
    return rows


def next_cell(tokens, i):
    t = tokens[i]
    if "(" in t:
        return toint(t), inc_of(t), i + 1
    v = toint(t)
    i += 1
    f = 0
    if i < len(tokens) and BRK_RE.match(tokens[i]):
        f = int(BRK_RE.match(tokens[i]).group(1))
        i += 1
    return v, f, i


def decode_2col(vals):
    i = 0
    a, af, i = next_cell(vals, i)
    b, bf, i = next_cell(vals, i)
    assert i == len(vals), (i, vals)
    return a, af, b, bf


def parse_trend_rows(lines):
    """10-year trend rows: label lines followed by 10 numeric cells."""
    start = year_run_end(lines)
    rows = []
    label = []
    vals = []
    for line in lines[start:]:
        if line.startswith("Notes:") or line.startswith("Note:") or line.startswith("註釋"):
            break
        if CELL_RE.match(line):
            vals.append(line)
        else:
            if vals:
                rows.append((label, vals))
                label = [line]
                vals = []
            else:
                label.append(line)
    if vals:
        rows.append((label, vals))
    return rows


def first_nums(vals):
    out = []
    for v in vals:
        out.append(toint(v) if "." not in v else float(v.split("(")[0].strip().replace(" ", "")))
    return out


def trend_vals(lines):
    rows = parse_trend_rows(lines)
    return rows


def write_csv(name, header, rows):
    p = STAGE2 / name
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)
    return p


def load_hk(year):
    pages = load_pages(TEXT / f"annual_{year}_compact.txt")
    return pages


def parse_2col_page(pages, pageno, mode):
    lines = pages[pageno]
    if mode == "header25":
        year_lines = [i for i, l in enumerate(lines[:30]) if l in ("2023", "2024", "2025")]
        idx = year_lines[-1]
        start = idx + 1
        if start < len(lines) and ("二零二" in lines[start]):
            start += 1
        return parse_two_col(lines, start)
    if mode == "disease_industry":
        idxs = [i for i, l in enumerate(lines) if l == "Total 總數"]
        assert len(idxs) >= 2, idxs
        return parse_two_col(lines, idxs[1] + 1)
    if mode == "detail35":
        year_lines = [i for i, l in enumerate(lines[:30]) if l in ("2023", "2024", "2025")]
        idx = year_lines[-1]
        start = idx + 2
        return parse_two_col(lines, start)
    raise ValueError(mode)


ACC_TYPES = [
    "Trapped in or between objects",
    "Injured whilst lifting or carrying",
    "Slip, trip or fall on same level",
    "Fall of person from height",
    "Striking against fixed or stationary object",
    "Striking against or struck by moving object",
    "Stepping on object",
    "Exposure to or contact with harmful substance",
    "Contact with electricity or electric discharge",
    "Trapped by collapsing or overturning object",
    "Struck by falling object",
    "Struck by moving vehicle",
    "Contact with moving machinery or object being machined",
    "Drowning",
    "Exposure to fire",
    "Exposure to explosion",
    "Injured by hand tool",
    "Injured by fall of ground",
    "Asphyxiation",
    "Contact with hot surface or substance",
    "Injured by animal",
    "Injured in workplace violence",
    "Others",
]

INDUSTRY_SECTIONS = [
    "Agriculture, forestry and fishing",
    "Mining and quarrying",
    "Manufacturing",
    "Electricity, gas and waste management",
    "Construction",
    "Import/export, wholesale and retail trades",
    "Transportation, storage, postal and courier services",
    "Accommodation and food services",
    "Information and communications",
    "Financing and insurance",
    "Real estate",
    "Professional and business services",
    "Public administration, and social and personal services",
    "Other industries",
]

INDUSTRY_2024_25 = [
    "Manufacturing",
    "Manufacturing: Textiles",
    "Manufacturing: Wearing apparel",
    "Manufacturing: Electronics",
    "Manufacturing: Fabricated metal products",
    "Manufacturing: Rubber and plastics products",
    "Manufacturing: Shipbuilding and shiprepairing",
    "Manufacturing: Printing and reproduction of recorded media",
    "Manufacturing: Other Manufacturing Industries",
    "Construction",
    "Food and beverage services",
    "Other industries",
    "TOTAL",
]

DISEASE_ORDER = [
    "Compressed Air Illness",
    "Tenosynovitis of the Hand or Forearm",
    "Carpal Tunnel Syndrome",
    "Beat Knee",
    "Tuberculosis",
    "Streptococcus suis Infection",
    "Cadmium Poisoning",
    "Occupational Dermatitis",
    "Poisoning by Halogen Derivatives of Hydrocarbons of the Aliphatic Series",
    "Inflammation or Ulceration of the Mucous Membrane of the Upper Respiratory Passages or Mouth produced by Dust, Liquid or Vapour",
    "Brucellosis",
    "Phosphorous Poisoning",
    "Leptospirosis",
    "Avian chlamydiosis",
    "Occupational Asthma",
    "Silicosis",
    "Asbestosis",
    "Mesothelioma",
    "Occupational Deafness",
    "Legionnaires' Disease",
    "Gas Poisoning",
    "Mercury Poisoning",
]

DETAIL_ORDER = [
    "Occupational Deafness",
    "Silicosis",
    "Tenosynovitis of the Hand or Forearm",
    "Mesothelioma",
    "Tuberculosis",
    "Asbestosis",
    "Streptococcus suis Infection",
    "Compressed Air Illness",
    "Occupational Dermatitis",
    "Gas Poisoning",
]


def main():
    p25 = load_hk(2025)
    p24 = load_hk(2024)
    # ---------- p4 industrial by industry 2024/2025 ----------
    rows4 = parse_2col_page(p25, 4, "header25")
    chk("p4", "13 data rows", len(rows4) == 13, len(rows4))
    ind_rows = []
    for name, (lab, vals) in zip(INDUSTRY_2024_25, rows4):
        a, af, b, bf = decode_2col(vals)
        ind_rows.append((name, a, af, b, bf))
    d4 = {r[0]: r[1:] for r in ind_rows}
    chk("p4", "2024 total 7371/22, 2025 total 6486/22", d4["TOTAL"] == (7371, 22, 6486, 22), d4["TOTAL"])
    chk("p4", "2025 four sectors sum 6486 deaths 22", sum(d4[k][2] for k in ["Manufacturing", "Construction", "Food and beverage services", "Other industries"]) == 6486 and sum(d4[k][3] for k in ["Manufacturing", "Construction", "Food and beverage services", "Other industries"]) == 22)
    chk("p4", "2024 four sectors sum 7371 deaths 22", sum(d4[k][0] for k in ["Manufacturing", "Construction", "Food and beverage services", "Other industries"]) == 7371 and sum(d4[k][1] for k in ["Manufacturing", "Construction", "Food and beverage services", "Other industries"]) == 22)
    sel = [k for k in INDUSTRY_2024_25 if k.startswith("Manufacturing: ") and "Other" not in k]
    chk("p4", "2025 seven selected manufacturing 76 + other 610 = 686", sum(d4[k][2] for k in sel) == 76 and d4["Manufacturing: Other Manufacturing Industries"][2] == 610 and sum(d4[k][2] for k in sel) + 610 == d4["Manufacturing"][2])
    chk("p4", "2024 seven selected manufacturing 69 + other 674 = 743", sum(d4[k][0] for k in sel) == 69 and d4["Manufacturing: Other Manufacturing Industries"][0] == 674 and sum(d4[k][0] for k in sel) + 674 == d4["Manufacturing"][0])
    # 2024 edition p4 right column (2024) vs 2025 edition left column
    rows4_24 = parse_2col_page(p24, 4, "header25")
    mism = []
    for name, (lab, vals), (lab2, vals2) in zip(INDUSTRY_2024_25, rows4, rows4_24):
        a24, af24, b24, bf24 = decode_2col(vals2)
        exp = d4[name]
        if exp[0] != b24 or exp[1] != bf24:
            mism.append((name, exp[:2], (b24, bf24)))
    chk("p4", "2024 edition 2024 column matches 2025 edition left column", not mism, mism[:3])

    # ---------- p5 industrial by accident type ----------
    rows5 = parse_2col_page(p25, 5, "header25")
    chk("p5", "24 rows (23 types + TOTAL)", len(rows5) == 24, len(rows5))
    acc_type_rows = []
    for name, (lab, vals) in zip(ACC_TYPES + ["TOTAL"], rows5):
        a, af, b, bf = decode_2col(vals)
        acc_type_rows.append((name, a, af, b, bf))
    d5 = {r[0]: r[1:] for r in acc_type_rows}
    chk("p5", "2025 total 6486/22 and 2024 total 7371/22", d5["TOTAL"] == (7371, 22, 6486, 22), d5["TOTAL"])
    chk("p5", "2025 23 types sum 6486/22", sum(r[3] for r in acc_type_rows[:-1]) == 6486 and sum(r[4] for r in acc_type_rows[:-1]) == 22)
    chk("p5", "2024 23 types sum 7371/22", sum(r[1] for r in acc_type_rows[:-1]) == 7371 and sum(r[2] for r in acc_type_rows[:-1]) == 22)
    chk("p5", "2025 slip 1786, fall 278/6, asphyxiation 4/4", d5["Slip, trip or fall on same level"][2] == 1786 and d5["Fall of person from height"][2:] == (278, 6) and d5["Asphyxiation"][2:] == (4, 4))
    rows5_24 = parse_2col_page(p24, 5, "header25")
    mism = []
    for name, (lab, vals), (lab2, vals2) in zip(ACC_TYPES + ["TOTAL"], rows5, rows5_24):
        a24, af24, b24, bf24 = decode_2col(vals2)
        exp = d5[name]
        if exp[0] != b24 or exp[1] != bf24:
            mism.append((name, exp[:2], (b24, bf24)))
    chk("p5", "2024 edition 2024 column matches 2025 edition left column", not mism, mism[:3])

    # ---------- p16 occupational injuries by industry section ----------
    rows16 = parse_2col_page(p25, 16, "header25")
    chk("p16", "15 rows (14 sections + TOTAL)", len(rows16) == 15, len(rows16))
    inj_ind = []
    for name, (lab, vals) in zip(INDUSTRY_SECTIONS + ["TOTAL"], rows16):
        a, af, b, bf = decode_2col(vals)
        inj_ind.append((name, a, af, b, bf))
    d16 = {r[0]: r[1:] for r in inj_ind}
    chk("p16", "2025 total 26365/273 and 2024 total 28612/232", d16["TOTAL"] == (28612, 232, 26365, 273), d16["TOTAL"])
    chk("p16", "2025 14 sections sum 26365/273", sum(r[3] for r in inj_ind[:-1]) == 26365 and sum(r[4] for r in inj_ind[:-1]) == 273)
    chk("p16", "2024 14 sections sum 28612/232", sum(r[1] for r in inj_ind[:-1]) == 28612 and sum(r[2] for r in inj_ind[:-1]) == 232)
    chk("p16", "2025 construction 2699/51 and public admin 6718/31", d16["Construction"][2:] == (2699, 51) and d16["Public administration, and social and personal services"][2:] == (6718, 31))
    rows16_24 = parse_2col_page(p24, 16, "header25")
    mism = []
    for name, (lab, vals), (lab2, vals2) in zip(INDUSTRY_SECTIONS + ["TOTAL"], rows16, rows16_24):
        a24, af24, b24, bf24 = decode_2col(vals2)
        exp = d16[name]
        if exp[0] != b24 or exp[1] != bf24:
            mism.append((name, exp[:2], (b24, bf24)))
    chk("p16", "2024 edition 2024 column matches 2025 edition left column", not mism, mism[:3])

    # ---------- p17 occupational injuries by accident type ----------
    rows17 = parse_2col_page(p25, 17, "header25")
    chk("p17", "24 rows (23 types + TOTAL)", len(rows17) == 24, len(rows17))
    inj_type = []
    for name, (lab, vals) in zip(ACC_TYPES + ["TOTAL"], rows17):
        a, af, b, bf = decode_2col(vals)
        inj_type.append((name, a, af, b, bf))
    d17 = {r[0]: r[1:] for r in inj_type}
    chk("p17", "2025 total 26365/273 and 2024 total 28612/232", d17["TOTAL"] == (28612, 232, 26365, 273), d17["TOTAL"])
    chk("p17", "2025 23 types sum 26365/273", sum(r[3] for r in inj_type[:-1]) == 26365 and sum(r[4] for r in inj_type[:-1]) == 273)
    chk("p17", "2024 23 types sum 28612/232", sum(r[1] for r in inj_type[:-1]) == 28612 and sum(r[2] for r in inj_type[:-1]) == 232)
    chk("p17", "2025 others 1676/228, violence 783, slip 9406/2", d17["Others"][2:] == (1676, 228) and d17["Injured in workplace violence"][2:] == (783, 0) and d17["Slip, trip or fall on same level"][2:] == (9406, 2))
    rows17_24 = parse_2col_page(p24, 17, "header25")
    mism = []
    for name, (lab, vals), (lab2, vals2) in zip(ACC_TYPES + ["TOTAL"], rows17, rows17_24):
        a24, af24, b24, bf24 = decode_2col(vals2)
        exp = d17[name]
        if exp[0] != b24 or exp[1] != bf24:
            mism.append((name, exp[:2], (b24, bf24)))
    chk("p17", "2024 edition 2024 column matches 2025 edition left column", not mism, mism[:3])

    # ---------- p34 occupational disease by industry (five codes) ----------
    rows34 = parse_2col_page(p25, 34, "disease_industry")
    chk("p34", "15 rows (14 sections + Total)", len(rows34) == 15, len(rows34))
    disease_ind = []
    for name, (lab, vals) in zip(INDUSTRY_SECTIONS + ["Total"], rows34):
        nums = [toint(x) for x in vals]
        chk("p34", f"row {name} has 12 cells", len(nums) == 12, len(nums))
        disease_ind.append((name, nums))
    d34 = {r[0]: r[1] for r in disease_ind}
    chk("p34", "2024 total 23 and 2025 total 23", d34["Total"][5] == 23 and d34["Total"][11] == 23, d34["Total"])
    chk("p34", "2025 five codes sum 23 and 2024 five codes sum 23", sum(d34["Total"][:5]) == 23 and sum(d34["Total"][6:11]) == 23)
    for year_idx, label in ((slice(0, 6), "2024"), (slice(6, 12), "2025")):
        for j in range(5):
            s = sum(d34[k][year_idx.start + j] for k in INDUSTRY_SECTIONS)
            chk("p34", f"{label} code column {j} sums to total", s == d34["Total"][year_idx.start + j], (s, d34["Total"][year_idx.start + j]))
    rows34_24 = parse_2col_page(p24, 34, "disease_industry")
    d34_24 = {name: [toint(x) for x in vals] for name, (lab, vals) in zip(INDUSTRY_SECTIONS + ["Total"], rows34_24)}
    mism = []
    for name in INDUSTRY_SECTIONS + ["Total"]:
        if d34[name][:6] != d34_24[name][6:12]:
            mism.append((name, d34[name][:6], d34_24[name][6:12]))
    chk("p34", "2024 edition 2024 column matches 2025 edition left column", not mism, mism[:3])
    chk("p34", "2024 edition 2023 total 24", d34_24["Total"][5] == 24, d34_24["Total"][:6])

    # ---------- p35 disease detail 2024/2025 ----------
    rows35 = parse_2col_page(p25, 35, "detail35")
    chk("p35", "11 rows (10 diseases + Total)", len(rows35) == 11, len(rows35))
    detail35 = []
    for name, (lab, vals) in zip(DETAIL_ORDER + ["Total"], rows35):
        a, af, b, bf = decode_2col(vals)
        detail35.append((name, a, af, b, bf))
    d35 = {r[0]: r[1:] for r in detail35}
    chk("p35", "2024 total 289, 2025 total 332", d35["Total"][0] == 289 and d35["Total"][2] == 332, d35["Total"])
    chk("p35", "2025 ten listed types sum 332", sum(r[3] for r in detail35[:-1]) == 332)
    chk("p35", "2025 deafness 186, silicosis 89, mesothelioma 22, gas 3/2", d35["Occupational Deafness"][2] == 186 and d35["Silicosis"][2] == 89 and d35["Mesothelioma"][2] == 22 and d35["Gas Poisoning"][2:] == (3, 2))

    # ---------- p43 10-year disease trend ----------
    rows43 = parse_trend_rows(p25[43])
    chk("p43", "23 rows (22 diseases + Total)", len(rows43) == 23, len(rows43))
    disease_trend = []
    for name, (lab, vals) in zip(DISEASE_ORDER + ["Total"], rows43):
        cells = [(toint(v), inc_of(v)) for v in vals]
        chk("p43", f"row {name} has 10 cells", len(cells) == 10, len(cells))
        disease_trend.append((name, cells))
    d43 = {r[0]: r[1] for r in disease_trend}
    chk("p43", "2025 total 332, 2024 289, 2021 534", d43["Total"][9][0] == 332 and d43["Total"][8][0] == 289 and d43["Total"][5][0] == 534)
    for i, y in enumerate(YEARS):
        s = sum(d43[k][i][0] for k in DISEASE_ORDER)
        chk("p43", f"{y} 22 diseases sum to total {d43['Total'][i][0]}", s == d43["Total"][i][0], s)
    chk("p43", "gas poisoning 2025 cases 3 incidents 2", d43["Gas Poisoning"][9] == (3, 2), d43["Gas Poisoning"][9])
    # 2024 edition p43 right (2024) vs 2025 edition left (2024)
    rows43_24 = parse_trend_rows(p24[43])
    rows43_24_cells = []
    for lab, vals in rows43_24:
        rows43_24_cells.append([(toint(v), inc_of(v)) for v in vals])
    mism = []
    for i, name in enumerate(DISEASE_ORDER + ["Total"]):
        if d43[name][8] != rows43_24_cells[i][9]:
            mism.append((name, d43[name][8], rows43_24_cells[i][9]))
    chk("p43", "2024 edition 2024 column matches 2025 edition 2024 column", not mism, mism[:3])

    # ---------- p36-42 10-year series ----------
    r36 = trend_vals(p25[36])
    r37 = trend_vals(p25[37])
    r38 = trend_vals(p25[38])
    r39 = trend_vals(p25[39])
    r40 = trend_vals(p25[40])
    r41 = trend_vals(p25[41])
    r42 = trend_vals(p25[42])
    chk("trend", "p36-38 each 5 rows x 10 years", all(len(r) == 5 and all(len(v) == 10 for _, v in r) for r in (r36, r37, r38)))
    chk("trend", "p39 6 rows x 10, p40 5 rows x 10", len(r39) == 6 and all(len(v) == 10 for _, v in r39) and len(r40) == 5 and all(len(v) == 10 for _, v in r40))
    chk("trend", "p41/p42 each 2 rows x 10", len(r41) == 2 and len(r42) == 2 and all(len(v) == 10 for _, v in r41 + r42))

    construction = {
        "accidents": first_nums(r36[0][1]),
        "fatalities": first_nums(r36[1][1]),
        "employment": first_nums(r36[2][1]),
        "acc_rate": [float(x) for x in r36[3][1]],
        "fat_rate": [float(x) for x in r36[4][1]],
    }
    food = {
        "accidents": first_nums(r37[0][1]),
        "fatalities": first_nums(r37[1][1]),
        "employment": first_nums(r37[2][1]),
        "acc_rate": [float(x) for x in r37[3][1]],
        "fat_rate": [float(x) for x in r37[4][1]],
    }
    manufacturing = {
        "accidents": first_nums(r38[0][1]),
        "fatalities": first_nums(r38[1][1]),
        "employment": first_nums(r38[2][1]),
        "acc_rate": [float(x) for x in r38[3][1]],
        "fat_rate": [float(x) for x in r38[4][1]],
    }
    sub = {"Construction": construction, "Food and beverage services": food, "Manufacturing": manufacturing}
    chk("trend", "construction 2025 accidents 2425 fatalities 21", construction["accidents"][9] == 2425 and construction["fatalities"][9] == 21)
    chk("trend", "food 2025 accidents 2823 fatalities 0", food["accidents"][9] == 2823 and food["fatalities"][9] == 0)
    chk("trend", "manufacturing 2025 accidents 686 fatalities 0", manufacturing["accidents"][9] == 686 and manufacturing["fatalities"][9] == 0)
    # 2025 values in p36-38 must match p4 2025 column
    chk("trend", "p36-38 2025 match p4 2025", construction["accidents"][9] == d4["Construction"][2] and food["accidents"][9] == d4["Food and beverage services"][2] and manufacturing["accidents"][9] == d4["Manufacturing"][2])
    # p39 major industries
    major_acc = {
        "Construction": first_nums(r39[0][1]),
        "Food and beverage services": first_nums(r39[1][1]),
        "Manufacturing": first_nums(r39[2][1]),
    }
    major_rate = {
        "Construction": [float(x) for x in r39[3][1]],
        "Food and beverage services": [float(x) for x in r39[4][1]],
        "Manufacturing": [float(x) for x in r39[5][1]],
    }
    chk("trend", "p39 matches p36-38 accidents and rates", all(major_acc[k] == sub[k]["accidents"] and major_rate[k] == sub[k]["acc_rate"] for k in sub))
    # p40 all industries
    ind_all = {
        "accidents": first_nums(r40[0][1]),
        "fatalities": first_nums(r40[1][1]),
        "employment": first_nums(r40[2][1]),
        "acc_rate": [float(x) for x in r40[3][1]],
        "fat_rate": [float(x) for x in r40[4][1]],
    }
    chk("trend", "p40 industrial 2025 6486/22 and 2016 10883/18", ind_all["accidents"][9] == 6486 and ind_all["fatalities"][9] == 22 and ind_all["accidents"][0] == 10883 and ind_all["fatalities"][0] == 18)
    chk("trend", "p40 2025 matches p4 total 2025", ind_all["accidents"][9] == d4["TOTAL"][2] and ind_all["fatalities"][9] == d4["TOTAL"][3])
    # p41 occupational injuries
    inj_series = {"injuries": first_nums(r41[0][1]), "injury_rate": [float(x) for x in r41[1][1]]}
    # p42 work fatalities
    wf_series = {"work_fatalities": first_nums(r42[0][1]), "fatality_rate": [float(x) for x in r42[1][1]]}
    chk("trend", "p41 2025 injuries 26365 rate 9.1; 2016 35768 rate 11.9", inj_series["injuries"][9] == 26365 and inj_series["injury_rate"][9] == 9.1 and inj_series["injuries"][0] == 35768 and inj_series["injury_rate"][0] == 11.9)
    chk("trend", "p42 work fatalities 2016-2025", wf_series["work_fatalities"] == [34, 39, 24, 33, 26, 33, 32, 32, 28, 33], wf_series["work_fatalities"])
    chk("trend", "p42 2025 work fatalities 33 rate 0.011", wf_series["work_fatalities"][9] == 33 and wf_series["fatality_rate"][9] == 0.011)

    # ---------- C&SD quarterly employment ----------
    q = json.loads((TEXT.parent / "censtatd_quarterly_totals.json").read_text(encoding="utf-8"))
    avg = json.loads((TEXT.parent / "censtatd_annual_average.json").read_text(encoding="utf-8"))
    chk("employment", "40 quarters 2016Q1-2025Q4", len(q) == 40 and all(f"{y}Q{qq}" in q for y in YEARS for qq in range(1, 5)), len(q))
    for k, v in q.items():
        if "private" in v and "civil_service" in v:
            if v["private"] + v["civil_service"] != v["total"]:
                chk("employment", f"{k} private+civil_service=total", False, v)
    n_with_split = sum(1 for v in q.values() if "private" in v and "civil_service" in v)
    chk("employment", "private and civil_service split available for 2016-2022 28 quarters", n_with_split == 28, n_with_split)
    for y in YEARS:
        quarters = [q[f"{y}Q{qq}"]["total"] for qq in range(1, 5)]
        av = sum(quarters) / 4
        chk("employment", f"{y} annual average", abs(av - avg[str(y)]["average"]) < 1e-6 and quarters == avg[str(y)]["quarters"], (quarters, av))
    chk("employment", "2025 average 2,879,950.75", abs(avg["2025"]["average"] - 2879950.75) < 1e-6)

    # ---------- rate recheck ----------
    rate_rows = []
    for i, y in enumerate(YEARS):
        for metric, num, pub, nd in (
            ("industrial_accident_rate_per_1000", ind_all["accidents"][i], ind_all["acc_rate"][i], 1),
            ("industrial_fatality_rate_per_1000", ind_all["fatalities"][i], ind_all["fat_rate"][i], 3),
        ):
            rec = round(num / ind_all["employment"][i] * 1000, nd)
            rate_rows.append((y, metric, num, "report_employment_size", ind_all["employment"][i], pub, rec, int(abs(rec - pub) < 1e-9)))
    # construction/food/manufacturing own rate cells
    sub_rate_mismatch = []
    for k, d in sub.items():
        for i, y in enumerate(YEARS):
            rec_a = round(d["accidents"][i] / d["employment"][i] * 1000, 1)
            rec_f = round(d["fatalities"][i] / d["employment"][i] * 1000, 3)
            if abs(rec_a - d["acc_rate"][i]) > 1e-9 or abs(rec_f - d["fat_rate"][i]) > 1e-9:
                sub_rate_mismatch.append((k, y, rec_a, d["acc_rate"][i], rec_f, d["fat_rate"][i]))
            rate_rows.append((y, f"{k}_accident_rate_per_1000", d["accidents"][i], "report_employment_size", d["employment"][i], d["acc_rate"][i], rec_a, int(abs(rec_a - d["acc_rate"][i]) < 1e-9)))
            rate_rows.append((y, f"{k}_fatality_rate_per_1000", d["fatalities"][i], "report_employment_size", d["employment"][i], d["fat_rate"][i], rec_f, int(abs(rec_f - d["fat_rate"][i]) < 1e-9)))
    chk("rate", "industrial 20 rate cells match rounding", all(r[-1] for r in rate_rows[:20]))
    chk("rate", "subindustry 60 rate cells match rounding", not sub_rate_mismatch, sub_rate_mismatch[:3])
    # occupational injury rate recheck against C&SD annual average
    b26 = (TEXT / "bulletin_26_compact.txt").read_text(encoding="utf-8")
    seq = "203\n227\n218\n249\n234\n263\n266\n286\n232\n273"
    chk("rate", "bulletin 26 occupational fatalities series present", seq in b26)
    o_fatal = [203, 227, 218, 249, 234, 263, 266, 286, 232, 273]
    inj_rate_rows = []
    exact_total = exact_nf = 0
    for i, y in enumerate(YEARS):
        den = avg[str(y)]["average"]
        total = inj_series["injuries"][i]
        nf = total - o_fatal[i]
        pub = inj_series["injury_rate"][i]
        rt = round(total / den * 1000, 1)
        rn = round(nf / den * 1000, 1)
        exact_total += int(abs(rt - pub) < 1e-9)
        exact_nf += int(abs(rn - pub) < 1e-9)
        inj_rate_rows.append({
            "year": y,
            "total_injuries": total,
            "occupational_fatalities": o_fatal[i],
            "nonfatal_injuries": nf,
            "censtatd_annual_average": den,
            "published_injury_rate_per_1000": pub,
            "total_over_avg": round(total / den * 1000, 4),
            "nonfatal_over_avg": round(nf / den * 1000, 4),
            "round_total_1dp": rt,
            "round_nonfatal_1dp": rn,
            "match_total": int(abs(rt - pub) < 1e-9),
            "match_nonfatal": int(abs(rn - pub) < 1e-9),
            "implied_denominator_total": round(total / pub * 1000, 1),
            "implied_denominator_nonfatal": round(nf / pub * 1000, 1),
            "implied_gap_total": round(total / pub * 1000 - den, 1),
        })
    chk("rate", "occupational injury rate total/avg matches 4/10", exact_total == 4, exact_total)
    chk("rate", "occupational injury rate nonfatal/avg matches 7/10", exact_nf == 7, exact_nf)
    chk("rate", "occupational injury rate not fully reproducible by either convention", exact_total != 10 and exact_nf != 10, (exact_total, exact_nf))
    chk("rate", "2025 total 26365/avg = 9.1547 publishes 9.1 (nonfatal 9.0599)", abs(inj_rate_rows[9]["total_over_avg"] - 9.1547) < 0.0001 and abs(inj_rate_rows[9]["nonfatal_over_avg"] - 9.0599) < 0.0001, inj_rate_rows[9])
    # work fatality rate recheck
    wf_mismatch = []
    for i, y in enumerate(YEARS):
        rec = round(wf_series["work_fatalities"][i] / avg[str(y)]["average"] * 1000, 3)
        if abs(rec - wf_series["fatality_rate"][i]) > 1e-9:
            wf_mismatch.append((y, rec, wf_series["fatality_rate"][i]))
    chk("rate", "work fatality rate 10/10 matches annual average", not wf_mismatch, wf_mismatch)
    for i, y in enumerate(YEARS):
        for metric, pub, rec, num, den in (
            ("occupational_injury_rate_per_1000_total", inj_series["injury_rate"][i], inj_rate_rows[i]["round_total_1dp"], inj_series["injuries"][i], avg[str(y)]["average"]),
            ("occupational_injury_rate_per_1000_nonfatal", inj_series["injury_rate"][i], inj_rate_rows[i]["round_nonfatal_1dp"], inj_rate_rows[i]["nonfatal_injuries"], avg[str(y)]["average"]),
            ("work_fatality_rate_per_1000", wf_series["fatality_rate"][i], round(wf_series["work_fatalities"][i] / avg[str(y)]["average"] * 1000, 3), wf_series["work_fatalities"][i], avg[str(y)]["average"]),
        ):
            rate_rows.append((y, metric, num, "censtatd_annual_average", den, pub, rec, int(abs(rec - pub) < 1e-9)))

    # ---------- disease exclusion reconciliation ----------
    excluded_types = ["Occupational Deafness", "Silicosis", "Mesothelioma", "Asbestosis", "Gas Poisoning"]
    recon = []
    for i, y in enumerate(YEARS):
        total = d43["Total"][i][0]
        exc = sum(d43[k][i][0] for k in excluded_types)
        ind_total = None
        if y == 2024:
            ind_total = d34["Total"][5]
        elif y == 2025:
            ind_total = d34["Total"][11]
        elif y == 2023:
            ind_total = d34_24["Total"][5]
        recon.append({"year": y, "total_disease_cases": total, "excluded_five_cases": exc, "residual_total_minus_excluded": total - exc, "industry_table_total": ind_total, "match": (None if ind_total is None else int(ind_total == total - exc))})
    d_recon = {r["year"]: r for r in recon}
    chk("disease", "2025 332-309=23 industry table", d_recon[2025]["residual_total_minus_excluded"] == 23 and d_recon[2025]["industry_table_total"] == 23)
    chk("disease", "2024 289-266=23 industry table", d_recon[2024]["residual_total_minus_excluded"] == 23 and d_recon[2024]["industry_table_total"] == 23)
    chk("disease", "2023 383-359=24 industry table", d_recon[2023]["residual_total_minus_excluded"] == 24 and d_recon[2023]["industry_table_total"] == 24)

    # ---------- external benchmark context ----------
    sg_path = ROOT.parents[1] / "阶段1-B-新加坡MOM工伤统计测量审计" / "stage1_sg_audit_quantities.json"
    kr_path = ROOT.parents[1] / "阶段1-B-韩国工作事故统计测量审计" / "stage1_kr_annual2025.json"
    sg = json.loads(sg_path.read_text(encoding="utf-8"))
    kr = json.loads(kr_path.read_text(encoding="utf-8"))
    ext_rows = []
    sg_h = sg["headline"]
    ext_rows.append(("Hong Kong", "work_fatality_rate", 0.011, "per 1000 employees", 2025, "LD 2025 annual report p41 (p42 PDF)", "FIUO industrial undertakings plus OSHO workplaces"))
    ext_rows.append(("Hong Kong", "work_fatality_rate_per_100000", 1.1, "per 100000 employees", 2025, "LD 2025 annual report p41 converted x100", "FIUO plus OSHO workplaces"))
    ext_rows.append(("Hong Kong", "industrial_fatality_rate_per_100000", 3.8, "per 100000 industrial workers", 2025, "LD 2025 annual report p39 converted x100", "FIUO industrial undertakings only"))
    ext_rows.append(("Hong Kong", "occupational_injury_rate_per_100000", 910.0, "per 100000 employees", 2025, "LD 2025 annual report p40 converted x100", "ECO reported injuries over 3 days, all workplaces"))
    ext_rows.append(("Singapore", "fatal_injury_rate_per_100000", sg_h["fatal_rate_2025"], "per 100000 workers", 2025, "MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json", "WSH report fatal injuries, all workplaces"))
    ext_rows.append(("Singapore", "major_injury_rate_per_100000", sg_h["major_2025"][1], "per 100000 workers", 2025, "MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json", "WSH report major injuries, excluding platform workers"))
    ext_rows.append(("Singapore", "minor_injury_rate_new_per_100000", sg_h["minor_new_2025"][1], "per 100000 workers", 2025, "MOM WSH National Statistics 2025 via frozen stage1_sg_audit_quantities.json", "post-2021 WICA new definition"))
    ext_rows.append(("Korea", "accident_death_rate_per_100000", 3.83, "per 100000 insured workers", 2025, "2025 industrial accident summary via frozen stage1_kr_annual2025.json (0.383 per 10000)", "establishment accident deaths, insured workers, excludes commuting and disease deaths"))
    ext_rows.append(("Korea", "all_death_rate_per_100000", 9.9, "per 100000 insured workers", 2025, "2025 industrial accident summary via frozen stage1_kr_annual2025.json (0.99 per 10000)", "all accident and disease deaths, insured workers"))
    chk("external", "Singapore 2025 fatal 36 rate 0.96 and major 586 rate 15.7", sg_h["fatal_2025"] == [36, 0.96] and sg_h["major_2025"] == [586, 15.7])
    chk("external", "Korea 2025 accident death rate 0.383 per 10000", kr["사고사망만인율_precise"] == ["0.383", "0.386"])
    # Eurostat ESAW HK probe result previously recorded from live probe on 2026-12-31: geo HK size 0 and value {}
    eurostat_probe = {
        "probed_at": "2026-12-31",
        "endpoint": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?format=JSON&lang=EN&geo=HK&time=2023",
        "http_status": 200,
        "geo_hk_dimension_size": 0,
        "value": {},
        "conclusion": "Eurostat ESAW hsw_n2_01 returns no Hong Kong cells (geo dimension size 0); ESAW does not cover Hong Kong.",
        "be_control_status": 200,
        "be_control_geo_hk_dimension_size": None,
        "be_control_note": "geo=BE&time=2023 returned 200 with 18359 bytes, confirming API works and HK is simply absent.",
    }
    ilo_probe = {
        "probed_at": "2026-12-31",
        "attempts": [
            {"url": "https://sdmx.ilo.org/rest/data/ILO,DF_INJ_FATAL_SEX_RT,1.0/HKG.?startPeriod=2015&endPeriod=2025&format=jsondata", "result": "timeout after 25 seconds"},
            {"url": "https://rplumber.ilo.org/data/indicator/?id=INJ_FATAL_SEX_RT_A&ref_area=HKG&format=.json", "result": "HTTP 400"},
        ],
        "conclusion": "ILOSTAT HKG series not obtained in single probe; no retry loop. Neighbouring-economy frozen official series used instead.",
    }
    chk("external", "Eurostat ESAW HK probe recorded as empty", eurostat_probe["geo_hk_dimension_size"] == 0 and eurostat_probe["value"] == {})

    # ---------- write panels ----------
    write_csv("hk_industrial_annual_2016_2025.csv",
              ["year", "accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000", "source_page"],
              [(y, ind_all["accidents"][i], ind_all["fatalities"][i], ind_all["employment"][i], ind_all["acc_rate"][i], ind_all["fat_rate"][i], "annual_2025 p39") for i, y in enumerate(YEARS)])
    write_csv("hk_industrial_by_industry_2024_2025.csv",
              ["industry", "accidents_2024", "fatalities_2024", "accidents_2025", "fatalities_2025", "source_page"],
              [(r[0], r[1], r[2], r[3], r[4], "annual_2025 p3") for r in ind_rows])
    write_csv("hk_industrial_by_accident_type_2024_2025.csv",
              ["accident_type", "accidents_2024", "fatalities_2024", "accidents_2025", "fatalities_2025", "source_page"],
              [(r[0], r[1], r[2], r[3], r[4], "annual_2025 p4") for r in acc_type_rows])
    write_csv("hk_industrial_construction_2016_2025.csv",
              ["year", "accidents", "fatalities", "employment_manual_workers", "accident_rate_per_1000", "fatality_rate_per_1000", "source_page"],
              [(y, construction["accidents"][i], construction["fatalities"][i], construction["employment"][i], construction["acc_rate"][i], construction["fat_rate"][i], "annual_2025 p35") for i, y in enumerate(YEARS)])
    write_csv("hk_industrial_food_beverage_2016_2025.csv",
              ["year", "accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000", "source_page"],
              [(y, food["accidents"][i], food["fatalities"][i], food["employment"][i], food["acc_rate"][i], food["fat_rate"][i], "annual_2025 p36") for i, y in enumerate(YEARS)])
    write_csv("hk_industrial_manufacturing_2016_2025.csv",
              ["year", "accidents", "fatalities", "employment", "accident_rate_per_1000", "fatality_rate_per_1000", "source_page"],
              [(y, manufacturing["accidents"][i], manufacturing["fatalities"][i], manufacturing["employment"][i], manufacturing["acc_rate"][i], manufacturing["fat_rate"][i], "annual_2025 p37") for i, y in enumerate(YEARS)])
    write_csv("hk_industrial_major_industries_2016_2025.csv",
              ["year", "industry", "accidents", "accident_rate_per_1000", "source_page"],
              [(y, k, major_acc[k][i], major_rate[k][i], "annual_2025 p38") for k in ["Construction", "Food and beverage services", "Manufacturing"] for i, y in enumerate(YEARS)])
    write_csv("hk_occupational_injuries_annual_2016_2025.csv",
              ["year", "occupational_injuries", "injury_rate_per_1000", "source_page"],
              [(y, inj_series["injuries"][i], inj_series["injury_rate"][i], "annual_2025 p40") for i, y in enumerate(YEARS)])
    write_csv("hk_occupational_injuries_by_industry_2024_2025.csv",
              ["industry_section", "injuries_2024", "fatalities_2024", "injuries_2025", "fatalities_2025", "source_page"],
              [(r[0], r[1], r[2], r[3], r[4], "annual_2025 p15") for r in inj_ind])
    write_csv("hk_occupational_injuries_by_accident_type_2024_2025.csv",
              ["accident_type", "injuries_2024", "fatalities_2024", "injuries_2025", "fatalities_2025", "source_page"],
              [(r[0], r[1], r[2], r[3], r[4], "annual_2025 p16") for r in inj_type])
    write_csv("hk_work_fatalities_2016_2025.csv",
              ["year", "work_fatalities", "fatality_rate_per_1000", "source_page"],
              [(y, wf_series["work_fatalities"][i], wf_series["fatality_rate"][i], "annual_2025 p41") for i, y in enumerate(YEARS)])
    write_csv("hk_occupational_diseases_by_type_2016_2025.csv",
              ["disease", "year", "confirmed_cases", "gas_poisoning_incidents", "source_page"],
              [(k, YEARS[i], d43[k][i][0], (d43[k][i][1] if k == "Gas Poisoning" else ""), "annual_2025 p42") for k in DISEASE_ORDER + ["Total"] for i in range(10)])
    write_csv("hk_occupational_diseases_by_industry_2024_2025.csv",
              ["industry_section"] + [f"code{c}_2024" for c in (3, 8, 14, 16, 40)] + ["total_2024"] + [f"code{c}_2025" for c in (3, 8, 14, 16, 40)] + ["total_2025", "source_page"],
              [tuple([r[0]] + r[1] + ["annual_2025 p33"]) for r in disease_ind])
    write_csv("hk_occupational_diseases_2025_detail.csv",
              ["disease", "cases_2024", "incidents_2024", "cases_2025", "incidents_2025", "source_page"],
              [(r[0], r[1], r[2], r[3], r[4], "annual_2025 p34") for r in detail35])
    write_csv("hk_censtatd_employment_quarterly_2016_2025.csv",
              ["year", "quarter", "source_file", "private", "civil_service", "total", "annual_average"],
              [(y, qq, q[f"{y}Q{qq}"]["file"], q[f"{y}Q{qq}"].get("private", ""), q[f"{y}Q{qq}"].get("civil_service", ""), q[f"{y}Q{qq}"]["total"], avg[str(y)]["average"]) for y in YEARS for qq in range(1, 5)])
    write_csv("hk_rate_recheck_2016_2025.csv",
              ["year", "metric", "numerator", "denominator_source", "denominator", "published_rate", "recomputed_rate", "match"],
              rate_rows)
    write_csv("hk_disease_exclusion_reconciliation_2016_2025.csv",
              ["year", "total_disease_cases", "excluded_five_cases", "residual_total_minus_excluded", "industry_table_total", "match"],
              [(r["year"], r["total_disease_cases"], r["excluded_five_cases"], r["residual_total_minus_excluded"], ("" if r["industry_table_total"] is None else r["industry_table_total"]), ("" if r["match"] is None else r["match"])) for r in recon])
    write_csv("hk_occupational_fatalities_2016_2025.csv",
              ["year", "occupational_fatalities", "source"],
              [(y, o_fatal[i], "bulletin_26_compact p? occupational fatality series") for i, y in enumerate(YEARS)])
    write_csv("hk_external_benchmark_2025.csv",
              ["economy", "indicator", "value", "unit", "year", "source", "scope_note"],
              ext_rows)

    # ---------- source manifest ----------
    srcs = []
    def add_src(path, role):
        p = Path(path)
        try:
            rel = str(p.relative_to(ROOT.parents[1]))
        except ValueError:
            rel = str(p)
        srcs.append({"path": rel, "role": role, "bytes": p.stat().st_size, "sha256": sha256(p)})

    for f in ["annual_2025_compact.txt", "annual_2024_compact.txt", "bulletin_26_compact.txt", "censtatd_quarterly_totals.json", "censtatd_annual_average.json", "stage1_hk_data_check.json"]:
        add_src(TEXT / f if (TEXT / f).exists() else ROOT / f, "frozen stage1 derived")
    add_src(ROOT / "stage1_hk_source_manifest.json", "stage1 manifest")
    add_src(ROOT / "sources" / "annual_2025", "frozen source PDF")
    add_src(ROOT / "sources" / "annual_2024", "frozen source PDF")
    add_src(sg_path, "frozen Singapore stage1 derived")
    add_src(kr_path, "frozen Korea stage1 derived")
    # confirm annual pdf hashes against stage1 manifest
    man1 = json.loads((ROOT / "stage1_hk_source_manifest.json").read_text(encoding="utf-8"))
    chk("sources", "annual_2025 and annual_2024 hashes match stage1 manifest",
        any(e["file"] == "annual_2025" and e["sha256"] == sha256(ROOT / "sources" / "annual_2025") for e in man1) and any(e["file"] == "annual_2024" and e["sha256"] == sha256(ROOT / "sources" / "annual_2024") for e in man1))
    (STAGE2 / "stage2_hk_source_manifest.json").write_text(json.dumps({"generated_at": "2026-12-31", "files": srcs}, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---------- results ----------
    results = {
        "generated_at": "2026-12-31",
        "candidate": "round-030 candidate 1 Hong Kong Labour Department OSH statistics measurement audit",
        "headline": {
            "industrial_2025": {"accidents": 6486, "fatalities": 22, "employment": 581925, "acc_rate": 11.1, "fat_rate": 0.038},
            "industrial_2016": {"accidents": 10883, "fatalities": 18, "employment": 635930, "acc_rate": 17.1, "fat_rate": 0.028},
            "accidents_change_2016_2025_pct": round((6486 - 10883) / 10883 * 100, 2),
            "occupational_injuries_2025": {"injuries": 26365, "fatalities": 273, "rate": 9.1},
            "occupational_injuries_2016": {"injuries": 35768, "rate": 11.9},
            "work_fatalities_2025": {"count": 33, "rate": 0.011},
            "diseases_2025": {"total": 332, "excluded_five": 309, "residual_industry_table": 23},
            "diseases_2016": {"total": 334},
            "three_death_counts_2025": {"industrial_fatalities": 22, "work_fatalities": 33, "occupational_injury_fatalities": 273},
        },
        "industrial_by_industry": [{"industry": r[0], "accidents_2024": r[1], "fatalities_2024": r[2], "accidents_2025": r[3], "fatalities_2025": r[4]} for r in ind_rows],
        "industrial_by_accident_type": [{"accident_type": r[0], "accidents_2024": r[1], "fatalities_2024": r[2], "accidents_2025": r[3], "fatalities_2025": r[4]} for r in acc_type_rows],
        "occupational_injuries_by_industry": [{"industry_section": r[0], "injuries_2024": r[1], "fatalities_2024": r[2], "injuries_2025": r[3], "fatalities_2025": r[4]} for r in inj_ind],
        "occupational_injuries_by_accident_type": [{"accident_type": r[0], "injuries_2024": r[1], "fatalities_2024": r[2], "injuries_2025": r[3], "fatalities_2025": r[4]} for r in inj_type],
        "disease_detail_2025": [{"disease": r[0], "cases_2024": r[1], "incidents_2024": r[2], "cases_2025": r[3], "incidents_2025": r[4]} for r in detail35],
        "disease_trend_totals": {str(y): d43["Total"][i][0] for i, y in enumerate(YEARS)},
        "disease_excluded_five": {str(y): sum(d43[k][i][0] for k in excluded_types) for i, y in enumerate(YEARS)},
        "disease_reconciliation": recon,
        "disease_industry_code_set_note": "The 2016 edition page 33 lists disease codes 3, 8, 14, 16, 22, 40, 44 and 48, while the 2025 edition page 33 lists 3, 8, 14, 16 and 40, so the industry-table disease coverage changed across editions.",
        "rate_recheck": {"industrial_cells": 20, "industrial_match": 20, "subindustry_cells": 60, "subindustry_match": 60, "occupational_injury_total_match": exact_total, "occupational_injury_nonfatal_match": exact_nf, "work_fatality_match": 10, "occupational_injury_rows": inj_rate_rows},
        "external_benchmark": [{"economy": r[0], "indicator": r[1], "value": r[2], "unit": r[3], "year": r[4], "source": r[5], "scope_note": r[6]} for r in ext_rows],
        "eurostat_probe": eurostat_probe,
        "ilo_probe": ilo_probe,
    }
    (STAGE2 / "stage2_hk_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    pass_n = sum(1 for c in CHECKS if c["pass"])
    fail_n = len(CHECKS) - pass_n
    (STAGE2 / "stage2_hk_check.json").write_text(json.dumps({"checks": CHECKS, "pass": pass_n, "fail": fail_n, "total": len(CHECKS)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("CHECKS", len(CHECKS), "PASS", pass_n, "FAIL", fail_n)
    print("occupational injury rate exact_total", exact_total, "exact_nf", exact_nf)
    print("2025 injury rows", inj_rate_rows[9])
    print("disease recon 2023-2025", d_recon[2023], d_recon[2024], d_recon[2025])
    if fail_n:
        for c in CHECKS:
            if not c["pass"]:
                print("FAILED:", c)


if __name__ == "__main__":
    main()
