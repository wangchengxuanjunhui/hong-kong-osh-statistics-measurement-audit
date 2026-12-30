# -*- coding: utf-8 -*-
"""Build the English STROBE checklist for the Hong Kong OSH statistics audit v0.3."""
import hashlib
import io
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-香港劳工处职业安全及健康统计测量审计"
MS = S3 / "Manuscript_draft_v0.3_HK.md"
lines = MS.read_text(encoding="utf-8").splitlines()
sha = hashlib.sha256(MS.read_bytes()).hexdigest()
abstract_words = len(lines[4].split())
assert lines[2] == "## ABSTRACT" and abstract_words <= 200


def line_of(needle):
    hits = [i + 1 for i, l in enumerate(lines) if needle in l]
    assert hits, needle
    return hits[0]


anchors = {
    "title": line_of("# Counting work-related deaths"),
    "abstract": line_of("## ABSTRACT"),
    "intro1": line_of("Occupational safety and health (OSH) statistics are used"),
    "intro2": line_of("Four measurement questions arise"),
    "intro3": line_of("Hong Kong-specific studies have described"),
    "intro4": line_of("Six research questions guided"),
    "intro5": line_of("In 2025, the official statistics reported"),
    "datasrc": line_of("The audit used publicly available official statistics"),
    "defs": line_of("Three death series were analyzed as published"),
    "panels": line_of("Nineteen comma-separated values (CSV) panels were constructed"),
    "crossed": line_of("Cross-edition consistency was assessed"),
    "external_m": line_of("External validation used the Eurostat"),
    "verify": line_of("Two independent scripts were used"),
    "res_death": line_of("In 2025, the annual report listed"),
    "res_ind1": line_of("From 2016 to 2025, industrial accidents fell"),
    "res_ind2": line_of("Deaths were concentrated in construction"),
    "res_occ1": line_of("Occupational injuries reported under the ECO declined"),
    "res_occ2": line_of("The published occupational injury rate was not uniquely reproducible"),
    "res_dis1": line_of("In 2025, the annual report confirmed 332"),
    "res_dis2": line_of("The ten-year disease totals were"),
    "res_cross": line_of("Across the 11 annual editions"),
    "res_ext": line_of("Eurostat ESAW dataset hsw_n2_01 returned"),
    "disc_main": line_of("Four findings summarize the audit"),
    "disc_prior": line_of("The audit extends the Hong Kong literature"),
    "disc_intl": line_of("The denominator and coverage findings align"),
    "disc_impl": line_of("Three reporting rules follow"),
    "disc_ext": line_of("External comparison to Singapore and Korea"),
    "disc_lim": line_of("This audit used aggregate published tables only"),
    "disc_future": line_of("Future work can address written confirmation"),
    "concl": line_of("The audited Hong Kong OSH statistics were internally closed"),
    "funding": line_of("No funding was obtained for this study."),
    "ai": line_of("Generative artificial intelligence tools were used"),
    "data": line_of("All 70 source files, with source URLs"),
    "refs": line_of("## REFERENCES"),
}

L = anchors
items = [
    ("1a", "Study design in title or abstract", "Reported", f"{L['title']}; {L['abstract']}", "Title and Abstract name the study as a measurement audit"),
    ("1b", "Informative and balanced abstract", "Reported", f"{L['abstract']}", f"Unstructured abstract of {abstract_words} words (limit 200): purpose, methods, key results, conclusion"),
    ("2", "Scientific background and rationale", "Reported", f"{L['intro1']}; {L['intro2']}; {L['intro3']}", "Official OSH statistical product, four measurement risks, Hong Kong literature and gap"),
    ("3", "Objectives and prespecified questions", "Reported", f"{L['intro4']}", "Six research questions RQ1-RQ6 and five stated contributions"),
    ("4", "Study design", "Reported", f"{L['datasrc']}; {L['panels']}; {L['verify']}", "Descriptive measurement audit of aggregate official statistics"),
    ("5", "Setting, locations, relevant dates", "Reported", f"{L['datasrc']}; {L['defs']}", "Hong Kong, 2016-2025 analysis years, 11 annual editions 2015-2025, sources frozen 31 December 2026"),
    ("6a", "Eligibility criteria and sources of data", "Reported", f"{L['datasrc']}; {L['panels']}", "70 frozen source files including 11 annual reports, 11 bulletins, 41 quarterly employment reports; all published cells in scope"),
    ("6b", "Numbers at each stage of participant flow", "Not applicable", f"{L['panels']}", "No individual participants; the unit of analysis is the published table cell or year"),
    ("7", "Clearly defined outcomes and other variables", "Reported", f"{L['defs']}; {L['panels']}", "Industrial accident deaths, work fatalities, occupational injury deaths, occupational injuries, rates, 22 diseases and five disease codes"),
    ("8", "Data sources and details of assessment", "Reported", f"{L['datasrc']}; {L['defs']}; {L['crossed']}; {L['external_m']}", "Labour Department annual reports and bulletins, C&SD quarterly employment reports, Eurostat ESAW, Singapore and Korea 2025 publications"),
    ("9", "Efforts to address potential sources of bias", "Reported", f"{L['panels']}; {L['crossed']}; {L['verify']}; {L['disc_lim']}", "Cell-level closure, Decimal rate recomputation, implied denominator analysis, cross-edition comparison, independent PDF verification and limitations"),
    ("10", "How study size was arrived at", "Reported", f"{L['datasrc']}", "All 70 frozen public files and all published cells; exhaustive rather than sampled"),
    ("11", "Handling of quantitative variables and groupings", "Reported", f"{L['panels']}; {L['res_ind1']}; {L['res_occ1']}; {L['res_dis1']}", "Counts, published rates, recomputed rates, percentages, changes, implied denominators, industry sections, accident types and disease categories"),
    ("12a", "Statistical methods including confounding control", "Reported", f"{L['panels']}; {L['verify']}", "Descriptive procedures; no confounding adjustment because no individual data were used"),
    ("12b", "Subgroup and interaction analyses", "Reported", f"{L['panels']}; {L['res_ind2']}; {L['res_occ1']}; {L['res_dis1']}", "Four industrial industries, three named industries, 23 accident types, 14 occupational injury sections, 22 diseases and five disease codes"),
    ("12c", "Loss to follow-up", "Reported", f"{L['datasrc']}", "No follow-up; completeness of all frozen source files checked by byte count and SHA-256"),
    ("12d", "Missing data", "Reported", f"{L['panels']}; {L['crossed']}; {L['res_dis1']}", "No value imputed; not-applicable cells (five-code industry table covers 2023-2025; 2016-2022 residual only) left blank in Table 4A and described in text"),
    ("12e", "Sensitivity analyses", "Reported", f"{L['res_occ2']}; {L['res_ext']}; {L['disc_lim']}", "Total-count versus non-fatal denominator specifications, Eurostat positive control, ILOSTAT failure recorded, external definition sensitivity"),
    ("13a", "Numbers at each stage (participants or equivalent)", "Reported", f"{L['datasrc']}; {L['res_death']}; {L['res_occ1']}; {L['res_dis1']}", "70 source files (68 documents plus 2 derived JSON files), 19 panels, 10-year series, 90 rate cells (80 industrial and industry-specific, 10 work-fatality), 34 references, 332 disease cases in 2025"),
    ("13b", "Reasons for non-participation or non-response", "Reported", f"{L['res_dis1']}", "No participation; scope exclusions described (five disease categories, five-code industry table only for 2023-2025, earlier eight-code edition not comparable, external sources without Hong Kong coverage)"),
    ("13c", "Flow diagram", "Reported", f"{L['panels']}; {L['verify']}", "No flow design; the source-to-panel path is described in text and Supplementary Tables S1-S7"),
    ("14a", "Descriptive characteristics", "Reported", f"{L['res_death']}; {L['res_ind1']}; {L['res_ind2']}; {L['res_occ1']}; {L['res_dis1']}", "Series levels, rates, industry composition, accident types, disease categories and coverage residuals described"),
    ("14b", "Number of outcome events or summary measures", "Reported", f"{L['res_death']}; {L['res_occ2']}; {L['res_dis2']}", "All counts, differences, shares, ratios and rates reported with their denominator or base"),
    ("14c", "Missing data for each variable", "Reported", f"{L['crossed']}; {L['res_dis1']}; {L['disc_lim']}", "Not-applicable cells identified (industry table 2016-2022; 2025 values subject to revision); no other missing data"),
    ("15", "Numbers of outcome events or summary measures", "Reported", f"{L['res_death']}; {L['res_ind1']}; {L['res_occ1']}; {L['res_dis1']}; {L['res_ext']}", "All series, industry, accident-type, disease and external counts with denominators or legal scope"),
    ("16a", "Unadjusted and adjusted estimates with precision", "Reported", f"{L['res_death']}; {L['res_occ2']}; {L['res_dis1']}", "Descriptive counts, percentages and rates rounded as published; no adjusted estimates because no individual data"),
    ("16b", "Category boundaries", "Reported", f"{L['defs']}; {L['crossed']}; {L['res_dis1']}", "FIUO, OSHO and ECO universes, three-day threshold, four disease ordinances, HSIC 2.0, five disease codes, 2016-2025 windows"),
    ("16c", "Translate relative risk into absolute risk", "Reported", f"{L['res_ind1']}; {L['res_occ2']}; {L['res_dis1']}", "Absolute counts, shares and implied denominator gaps reported directly; no relative risk computed"),
    ("17", "Other analyses: subgroups and sensitivity", "Reported", f"{L['crossed']}; {L['res_ext']}; {L['res_dis2']}", "Cross-edition comparison, denominator specifications, disease exclusion closure, external benchmarks and probes"),
    ("18", "Key results with reference to objectives", "Reported", f"{L['disc_main']}; {L['disc_prior']}", "Four principal findings answer RQ1-RQ6 and are compared with prior work"),
    ("19", "Limitations", "Reported", f"{L['disc_lim']}", "Aggregate tables only, unconfirmed denominator rule, later editions may revise 2025, disease code changes, external coverage, search limits"),
    ("20", "Cautious overall interpretation", "Reported", f"{L['disc_main']}; {L['disc_impl']}; {L['disc_ext']}; {L['concl']}", "Interpretation bounded by published aggregates; no causal or true-incidence claims"),
    ("21", "Generalisability", "Reported", f"{L['disc_ext']}; {L['disc_lim']}", "Transferable procedure described; no generalisation to other jurisdictions without same-definition data"),
    ("22", "Funding", "Reported", f"{L['funding']}; {L['data']}; {L['ai']}", "No funding; data availability and generative AI use stated; the permanent repository link is on the Title Page (Not to Review) to preserve double anonymity, with a blinded statement in the main text"),
]

reported = sum(1 for x in items if x[2] == "Reported")
na = sum(1 for x in items if x[2] == "Not applicable")
partial = sum(1 for x in items if x[2] == "Partial")
assert len(items) == 34

out = []
out.append("# STROBE Statement Checklist (adapted to aggregate official statistics): Hong Kong occupational safety and health statistics measurement audit, 2016-2025")
out.append("")
out.append(f"> Manuscript: Manuscript_draft_v0.3_HK.md ({len(lines)} lines, SHA-256 {sha}). Line numbers refer to that file. Date: 31 December 2026.")
out.append("> Reporting framework: STROBE statement adapted to aggregate official statistics. Target journal format: JOURNAL OF OCCUPATIONAL AND ENVIRONMENTAL HYGIENE Research Article.")
out.append("")
out.append("| Item | STROBE recommendation (short) | Status | Manuscript location (line) | Note |")
out.append("|---|---|---|---|---|")
for code, rec, status, loc, note in items:
    out.append(f"| {code} | {rec} | {status} | {loc} | {note} |")
out.append("")
out.append("## Summary")
out.append("")
out.append("- Items assessed: 34 subitems of the 22-item STROBE statement.")
out.append(f"- Reported: {reported}.")
out.append(f"- Not applicable: {na} (item 6b, no individual participants).")
out.append(f"- Partial: {partial}.")
out.append(f"- Applicable items reported: {reported} of {reported + partial} (100%).")
out.append(f"- All items: {reported} of {len(items)} ({reported / len(items) * 100:.1f}%).")
out.append("")

text = "\n".join(out)
(S3 / "STROBE_checklist_en_v3_HK.md").write_text(text, encoding="utf-8")
(S3 / "strobe_hk_v03_meta.json").write_text(json.dumps({
    "manuscript": MS.name, "manuscript_lines": len(lines), "manuscript_sha256": sha,
    "items_total": len(items), "reported": reported, "not_applicable": na, "partial": partial,
    "strobe_all_pct": round(reported / len(items) * 100, 1),
    "anchors": anchors,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("lines", len(lines), "reported", reported, "na", na, "pct", reported / len(items) * 100)
