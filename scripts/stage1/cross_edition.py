from pathlib import Path
import json

BASE = Path(__file__).resolve().parent
d = json.loads((BASE / "parsed_series.json").read_text(encoding="utf-8"))

series = {
    "industrial": ["accidents", "fatalities", "employment", "acc_rate", "fat_rate"],
    "injuries": ["injuries", "injury_rate"],
    "fatalities": ["work_fatalities", "fatality_rate"],
    "diseases": ["total", "Occupational Deafness", "Silicosis", "Mesothelioma", "Asbestosis", "Gas Poisoning"],
}

# Build map metric -> year -> [(edition, value)]
vals = {}
for ed, obj in d.items():
    for sec, keys in series.items():
        if not obj.get(sec):
            continue
        years = obj[sec]["years"]
        for key in keys:
            arr = obj[sec].get(key)
            if not arr or len(arr) != len(years):
                continue
            for y, v in zip(years, arr):
                vals.setdefault(f"{sec}.{key}", {}).setdefault(str(y), []).append([int(ed), v])

report = {"metrics": {}, "revisions": []}
for metric, ym in sorted(vals.items()):
    mism = []
    for y, lst in sorted(ym.items()):
        nonnull = [(ed, v) for ed, v in lst if v is not None]
        uniq = sorted(set(round(v, 6) for _, v in nonnull))
        if len(uniq) > 1:
            mism.append({"year": int(y), "values": lst})
            report["revisions"].append({"metric": metric, "year": int(y), "values": lst})
    report["metrics"][metric] = {"years": len(ym), "mismatch_years": len(mism), "mismatches": mism}

# Adjacent edition overlap comparison for canonical 2024 vs 2025 and all adjacent
adj = []
for newer in range(2016, 2026):
    older = newer - 1
    diffs = []
    for sec, keys in series.items():
        o = d.get(str(older), {}).get(sec)
        n = d.get(str(newer), {}).get(sec)
        if not o or not n:
            continue
        omap = {y: i for i, y in enumerate(o["years"])}
        nmap = {y: i for i, y in enumerate(n["years"])}
        common = sorted(set(omap) & set(nmap))
        for key in keys:
            if not o.get(key) or not n.get(key):
                continue
            if len(o[key]) != len(o["years"]) or len(n[key]) != len(n["years"]):
                continue
            for y in common:
                ov, nv = o[key][omap[y]], n[key][nmap[y]]
                if ov is None or nv is None:
                    continue
                if round(ov, 6) != round(nv, 6):
                    diffs.append({"metric": f"{sec}.{key}", "year": y, "older": o[key][omap[y]], "newer": n[key][nmap[y]]})
    adj.append({"older": older, "newer": newer, "overlap_years": sorted(set(d[str(older)]["industrial"]["years"]) & set(d[str(newer)]["industrial"]["years"])) if d[str(older)].get("industrial") and d[str(newer)].get("industrial") else [], "diffs": diffs})
report["adjacent"] = adj
(BASE / "cross_edition_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("metrics with mismatches:")
for m, o in report["metrics"].items():
    if o["mismatch_years"]:
        print(m, o["mismatch_years"], o["mismatches"])
print("revision events:", len(report["revisions"]))
print("adjacent:")
for a in adj:
    print(a["older"], "->", a["newer"], "overlap", a["overlap_years"], "diffs", len(a["diffs"]), a["diffs"][:4])
