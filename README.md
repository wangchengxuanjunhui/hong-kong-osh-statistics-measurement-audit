# Hong Kong occupational safety and health statistics measurement audit, 2016-2025

Reproducible measurement audit of the annual Occupational Safety and Health Statistics published by the Labour Department of the Hong Kong Special Administrative Region and the quarterly employment reports of the Census and Statistics Department (C&SD), covering 2016-2025 analysis years and 11 annual editions (2015-2025).

## What the study does

- Reconstructs the three coexisting official death counts (2025: 22 industrial accident deaths, 34 work fatalities and 273 occupational injury deaths) and the work-minus-industrial difference (5 to 16 over 2016-2025).
- Recomputes all 90 published rate cells (20 industrial rates, 60 industry-specific rates and 10 work-fatality rates) from published numerators and denominators.
- Shows that the ECO-based occupational injury rate is not uniquely reproducible from public quarterly employment data (total-count matches 4 of 10 years, non-fatal matches 7 of 10 years, 2025 recomputations 9.1547 and 9.0599 against published 9.1, implied total-count denominator 2,897,252.7 and gap 17,302.0 equal to 0.60 percent).
- Compares 11 annual editions across 10 adjacent pairs (87 overlapping years, 241 metric-year cells, zero differences) and six detailed 2024-2025 tables cell by cell.
- Reconciles occupational disease totals (332 in 2025) with the five-code industry table (23 cases, 6.93 percent) and documents 309 excluded cases (93.07 percent).
- Documents external comparison boundaries: Eurostat ESAW does not cover Hong Kong, ILOSTAT returned no usable series, and Singapore and Korea figures are scale and definition sensitivity references only.

## Contents (88 files excluding the manifest)

- `data/panels/` 19 derived CSV panels with the stage 2 panels.
- `data/derived/` stage 1 and stage 2 results, verification outputs and source manifests.
- `data/docs/` analysis plan, data dictionary, stage 2 results and reconciliation notes.
- `figures/` Figure 1 and Figure 2 at 600 dpi grayscale and 1200 dpi line versions in PNG and LZW TIFF, with source CSVs, captions and source metadata.
- `scripts/stage1/`, `scripts/stage2/`, `scripts/stage3/` data check, panel construction, PDF verification, figure, checklist, manuscript builder and numeric reconciliation scripts (v0.2 and v0.3).
- `docs/` STROBE checklist v2 and v3, supplementary tables S1-S7 (v2 and v3), numeric traceability v0.2 and v0.3, innovation and journal selection notes, argument-chain self-check, AI-use record, Gate B v1 and v2 adversarial reviews.
- `gates/` numeric reconciliation v0.2 and v0.3, document gates v0.2 and v0.3, Gate A/C document gates, quality gate report, Gate B v1 and v2 metadata.

## Reproduce

1. Read `data/derived/stage1_hk_source_manifest.json` for the 70 frozen source files and their SHA-256 hashes. The source documents are official publications available from the URLs recorded there.
2. Run `python scripts/stage1/stage1_data_check.py` and `python scripts/stage1/cross_edition.py` with the frozen source texts available.
3. Run `python scripts/stage2/build_hk_stage2_panel.py` and `python scripts/stage2/verify_hk_stage2.py` to rebuild and independently verify the 19 CSV panels and all rate cells.
4. Run `python scripts/stage3/make_figures_hk.py`, `python scripts/stage3/build_strobe_hk_v03.py`, `python scripts/stage3/build_supplementary_hk_v03.py` and `python scripts/stage3/reconcile_hk_v03_numbers.py` to regenerate the figures, checklist, supplementary tables and 816 numeric checks.

## Notes

- No individual-level or restricted data were used. All values are aggregate tables as printed in the frozen official documents.
- Source documents are not redistributed in this repository. Their official URLs and SHA-256 hashes are recorded in the stage 1 source manifest.
- No manuscript copy, title page, cover letter or submission record is included here.
