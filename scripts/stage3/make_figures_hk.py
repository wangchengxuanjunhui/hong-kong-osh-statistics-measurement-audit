# -*- coding: utf-8 -*-
"""Build Figure 1 and Figure 2 for the Hong Kong OSH statistics measurement audit.

Outputs 600 dpi grayscale PNG/TIFF and 1200 dpi line-art PNG/TIFF (LZW TIFF),
figure source CSV files, captions and a source manifest into the stage-3 figures folder.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S2 = BASE / "阶段2-B-香港劳工处职业安全及健康统计测量审计"
S3 = BASE / "阶段3-B-香港劳工处职业安全及健康统计测量审计"
FIG = S3 / "figures"
FIG.mkdir(parents=True, exist_ok=True)


def read_csv(name):
    with open(S2 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_gray(fig, stem, dpi, is_line):
    """Save grayscale PNG and LZW TIFF at the requested dpi, then verify pixels match."""
    raw = FIG / f"_{stem}_{dpi}dpi_raw.png"
    fig.savefig(raw, dpi=dpi, facecolor="white", edgecolor="none")
    img = Image.open(raw).convert("L")
    png = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.png"
    tif = FIG / f"{stem}_{dpi}dpi_{'line' if is_line else 'gray'}.tif"
    img.save(png, format="PNG", dpi=(dpi, dpi))
    img.save(tif, format="TIFF", compression="tiff_lzw", dpi=(dpi, dpi))
    raw.unlink()
    a = Image.open(png)
    b = Image.open(tif)
    assert a.mode == "L" and b.mode == "L", (a.mode, b.mode)
    assert a.size == b.size, (a.size, b.size)
    assert list(a.getdata()) == list(b.getdata()), "PNG/TIFF pixel mismatch"
    return {
        "png": png.name, "tif": tif.name, "pixels": list(a.size), "dpi": dpi,
        "mode": a.mode, "png_bytes": png.stat().st_size, "tif_bytes": tif.stat().st_size,
        "png_sha256": sha256(png), "tif_sha256": sha256(tif),
    }


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 7.5,
    "axes.titlesize": 8,
    "axes.labelsize": 7.5,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.5,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.4,
    "lines.markersize": 4.5,
    "savefig.facecolor": "white",
})

# ---------------- data ----------------
ind = read_csv("hk_industrial_annual_2016_2025.csv")
occ = read_csv("hk_occupational_injuries_annual_2016_2025.csv")
occ_fat = read_csv("hk_occupational_fatalities_2016_2025.csv")
work = read_csv("hk_work_fatalities_2016_2025.csv")
results = json.loads((S2 / "stage2_hk_results.json").read_text(encoding="utf-8"))
rate_rows = [
    {
        "year": str(r["year"]),
        "published_injury_rate_per_1000": str(r["published_injury_rate_per_1000"]),
        "total_over_avg": str(r["total_over_avg"]),
        "nonfatal_over_avg": str(r["nonfatal_over_avg"]),
    }
    for r in results["rate_recheck"]["occupational_injury_rows"]
]

years = [int(r["year"]) for r in ind]
ind_acc = [int(r["accidents"]) for r in ind]
ind_death = [int(r["fatalities"]) for r in ind]
ind_fat_rate = [float(r["fatality_rate_per_1000"]) for r in ind]
work_fat = [int(r["work_fatalities"]) for r in work]
occ_death = [int(r["occupational_fatalities"]) for r in occ_fat]
occ_inj = [int(r["occupational_injuries"]) for r in occ]
gap = [w - d for w, d in zip(work_fat, ind_death)]

assert years == list(range(2016, 2026))
assert len(work_fat) == 10 and len(occ_death) == 10 and len(rate_rows) == 10

# Figure 1 source rows
f1_rows = []
for y, a, d, w, od in zip(years, ind_acc, ind_death, work_fat, occ_death):
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Industrial accident deaths", "year": y, "value": d})
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Work fatalities", "year": y, "value": w})
    f1_rows.append({"figure": "Figure1", "panel": "A", "series": "Occupational injury deaths", "year": y, "value": od})
for y, g in zip(years, gap):
    f1_rows.append({"figure": "Figure1", "panel": "B", "series": "Work minus industrial fatalities", "year": y, "value": g})
with open(FIG / "Figure1_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "year", "value"])
    w.writeheader()
    w.writerows(f1_rows)

# Figure 2 source rows
acc_idx = [a / ind_acc[0] * 100 for a in ind_acc]
death_idx = [d / ind_death[0] * 100 for d in ind_death]
fat_idx = [f / ind_fat_rate[0] * 100 for f in ind_fat_rate]
f2_rows = []
for y, ai, di, fi in zip(years, acc_idx, death_idx, fat_idx):
    f2_rows.append({"figure": "Figure2", "panel": "A", "series": "Industrial accidents (index)", "year": y, "value": f"{ai:.4f}"})
    f2_rows.append({"figure": "Figure2", "panel": "A", "series": "Industrial accident deaths (index)", "year": y, "value": f"{di:.4f}"})
    f2_rows.append({"figure": "Figure2", "panel": "A", "series": "Industrial fatality rate (index)", "year": y, "value": f"{fi:.4f}"})
for r in rate_rows:
    y = int(r["year"])
    f2_rows.append({"figure": "Figure2", "panel": "B", "series": "Published rate", "year": y, "value": r["published_injury_rate_per_1000"]})
    f2_rows.append({"figure": "Figure2", "panel": "B", "series": "Total-count recomputation", "year": y, "value": f"{float(r['total_over_avg']):.4f}"})
    f2_rows.append({"figure": "Figure2", "panel": "B", "series": "Non-fatal recomputation", "year": y, "value": f"{float(r['nonfatal_over_avg']):.4f}"})
with open(FIG / "Figure2_source.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "panel", "series", "year", "value"])
    w.writeheader()
    w.writerows(f2_rows)

# ---------------- Figure 1 ----------------
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(6.0, 4.5), gridspec_kw={"height_ratios": [1.55, 1.0], "hspace": 0.55}
)

ax1.plot(years, ind_death, color="black", marker="o", linestyle="-", label="Industrial accident deaths (left)")
ax1.plot(years, work_fat, color="0.35", marker="s", linestyle="--", label="Work fatalities (left)")
ax1.set_ylabel("Deaths (industrial/work)")
ax1.set_xlabel("Year")
ax1.set_ylim(0, 58)
ax1.yaxis.set_major_locator(MultipleLocator(10))
ax1.set_xticks(years)
ax1.tick_params(axis="x", labelrotation=0)
ax1.grid(axis="y", color="0.85", linewidth=0.5)
ax1.spines["top"].set_visible(False)

ax1r = ax1.twinx()
ax1r.plot(years, occ_death, color="0.55", marker="^", linestyle="-.", label="Occupational injury deaths (right)")
ax1r.set_ylabel("Occupational injury deaths")
ax1r.set_ylim(180, 330)
ax1r.spines["top"].set_visible(False)
ax1r.tick_params(axis="y", colors="0.2")

h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax1r.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, ncol=1)

bars = ax2.bar(years, gap, color="0.6", edgecolor="black", linewidth=0.6)
for b, v in zip(bars, gap):
    ax2.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center", va="bottom", fontsize=6.5)
ax2.set_ylabel("Work minus industrial fatalities")
ax2.set_xlabel("Year")
ax2.set_ylim(0, 19)
ax2.yaxis.set_major_locator(MultipleLocator(5))
ax2.set_xticks(years)
ax2.grid(axis="y", color="0.85", linewidth=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.13, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.11, right=0.89, top=0.95, bottom=0.11)
fig1_meta = {
    "600_gray": save_gray(fig, "Figure1", 600, False),
    "1200_line": save_gray(fig, "Figure1", 1200, True),
}
plt.close(fig)

# ---------------- Figure 2 ----------------
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(6.0, 4.5), gridspec_kw={"height_ratios": [1.05, 1.15], "hspace": 0.6}
)

ax1.plot(years, acc_idx, color="black", marker="o", linestyle="-", label="Industrial accidents")
ax1.plot(years, death_idx, color="0.35", marker="s", linestyle="--", label="Industrial accident deaths")
ax1.plot(years, fat_idx, color="0.55", marker="^", linestyle="-.", label="Industrial fatality rate")
ax1.axhline(100, color="0.75", linewidth=0.7, linestyle=":")
for series, lab in ((acc_idx, "59.6"), (death_idx, "122.2"), (fat_idx, "135.7")):
    ax1.annotate(lab, xy=(years[-1], series[-1]), xytext=(4, 0), textcoords="offset points",
                 va="center", fontsize=6.5)
ax1.set_ylabel("Index (2016 = 100)")
ax1.set_xlabel("Year")
ax1.set_ylim(50, 215)
ax1.yaxis.set_major_locator(MultipleLocator(25))
ax1.set_xticks(years)
ax1.grid(axis="y", color="0.85", linewidth=0.5)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(loc="upper left", frameon=False, ncol=3, columnspacing=0.8, handlelength=2.0)

pub = [float(r["published_injury_rate_per_1000"]) for r in rate_rows]
tot = [float(r["total_over_avg"]) for r in rate_rows]
nonf = [float(r["nonfatal_over_avg"]) for r in rate_rows]
ax2.plot(years, pub, color="black", marker="o", linestyle="-", label="Published rate")
ax2.plot(years, tot, color="0.45", marker="s", linestyle="--", label="Total-count recomputation")
ax2.plot(years, nonf, color="0.65", marker="^", linestyle=":", label="Non-fatal recomputation")
ax2.text(2015.9, 13.22,
         "Matches with published rate: total-count 4/10 years; non-fatal 7/10 years\n"
         "2025: published 9.1; total-count 9.2; non-fatal 9.1",
         fontsize=6.3, ha="left", va="top")
ax2.set_ylabel("Occupational injury rate per 1,000 employees")
ax2.set_xlabel("Year")
ax2.set_ylim(8.2, 13.35)
ax2.yaxis.set_major_locator(MultipleLocator(1))
ax2.set_xticks(years)
ax2.grid(axis="y", color="0.85", linewidth=0.5)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="lower left", frameon=False, ncol=3, columnspacing=0.8, handlelength=2.0, fontsize=6.0)

for ax, letter in ((ax1, "A"), (ax2, "B")):
    ax.text(-0.13, 1.08, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top")

fig.subplots_adjust(left=0.12, right=0.93, top=0.95, bottom=0.11)
fig2_meta = {
    "600_gray": save_gray(fig, "Figure2", 600, False),
    "1200_line": save_gray(fig, "Figure2", 1200, True),
}
plt.close(fig)

captions = """# Figure captions

Figure 1. Three official work-related death counts and their difference, Hong Kong, 2016-2025. Panel A shows industrial accident deaths and work fatalities (left axis) and occupational injury deaths (right axis). Panel B shows work fatalities minus industrial accident deaths. Data are from the Labour Department Occupational Safety and Health Statistics 2025 (annual report pages 39 to 41) and the occupational fatality series in the 2025 bulletin.

Figure 2. Industrial accident and death indices and occupational injury rate recomputation, Hong Kong, 2016-2025. Panel A shows industrial accidents, industrial accident deaths, and the industrial fatality rate indexed to 2016 = 100. Panel B compares the published occupational injury rate with recomputations using annual average employment as denominator and total injuries or non-fatal injuries as numerator. Published rate values are from the 2025 annual report page 40; employment values are from Census and Statistics Department quarterly reports.
"""
(FIG / "figure_captions.md").write_text(captions, encoding="utf-8")

sources = {
    "generated_at": "2026-12-31",
    "script": str(Path(__file__).resolve().relative_to(BASE)),
    "script_sha256": sha256(Path(__file__)),
    "input_panels": {
        n: {"bytes": (S2 / n).stat().st_size, "sha256": sha256(S2 / n)}
        for n in [
            "hk_industrial_annual_2016_2025.csv",
            "hk_occupational_injuries_annual_2016_2025.csv",
            "hk_occupational_fatalities_2016_2025.csv",
            "hk_work_fatalities_2016_2025.csv",
            "stage2_hk_results.json",
        ]
    },
    "source_csv": {
        n: {"rows": (FIG / n).read_text(encoding="utf-8").count("\n"),
            "bytes": (FIG / n).stat().st_size, "sha256": sha256(FIG / n)}
        for n in ["Figure1_source.csv", "Figure2_source.csv"]
    },
    "captions": {"bytes": (FIG / "figure_captions.md").stat().st_size,
                 "sha256": sha256(FIG / "figure_captions.md")},
    "Figure1": fig1_meta,
    "Figure2": fig2_meta,
}
(FIG / "figure_sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# summary print
for figname, meta in (("Figure1", fig1_meta), ("Figure2", fig2_meta)):
    for key, m in meta.items():
        print(figname, key, m["pixels"], m["mode"], m["png_bytes"], m["tif_bytes"])
print("captions bytes", sources["captions"]["bytes"])
print("done")
