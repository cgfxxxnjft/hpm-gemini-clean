# HPM Pure Zigzag 13 — Clean Gemini Backtesting Repo

This is a clean, lightweight repository (~2.0 MB, 15 files) containing only the indicator, libraries, documentation, 3,321-bar CADCHF CSV, and communication rules — with zero prior findings so all discovery is done fresh from the data.

## Folder Structure

- `01_INDICATOR_AND_LIBRARIES/` — TradingView Pine Script v6 indicator (`indicator.txt`, `indicator_modified.txt`, `original_historical_pattern_matcher.pine`, `hpm_ratio_exporter.pine`), all 3 helper libraries (`library_drawing.pine`, `library_fibratios.pine`, `library_zigzaglite.pine`), and all 4 official documentation files (`docs_*.txt`).
- `02_DATA_CSV/` — `FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv` (3,321 bars, 30-minute CADCHF with Volume and Zigzag `13-2` through `13-9`).
- `GEMINI_RULES_AND_COMMUNICATION_LAW.md` — Mandatory plain-English communication rules and Layer 1/2/3 + AI Brain Case Studies workflow.
