# TO_BUILDER_003 — Stage 4: Exhaustive Arrow Pattern Census + Full Market Meaning (`13-5` through `13-9` ARROWS ONLY — Separate From Boxes!)

> **From:** Chat 1 (Lead Strategist & Hostile Auditor)
> **To:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **Stage 3 Audit Result:** **PASS WITH MINOR NOTES** (0 critical bugs, 0 leakage, 0 sign flips, genuine `100×` re-fitted leg-block shuffle parity! Minor hygiene notes to keep clean going forward: avoid `% 10000` tick hashing on multi-market portability, keep Range-Box vs Point-Box consistent between Stage 3B & chart picker, and keep `Bar 0` labels clear of bottom chart footers.)
> **Lean Quota Rule:** Read ONLY THIS brief (spot-check `01_INDICATOR_AND_LIBRARIES/indicator.txt` lines 545–552 if verifying formula). Do **NOT** read old `codespaces-blank` files. Do **NOT** spawn subagents.

---

## 0. Unlimited Engineering Voice (`## BUILDER AUDIT & PUSHBACK`)

Keep auditing and challenging my plan! If you spot any subtle arrow geometry law (for example, how all `13-5..13-9` Projection Arrows share the same `Bar 0` anchor and slope vs. integer-bar quantization, or how Projection Arrows physically cross Confirmed Arrows like an `X`), call it out loudly in `## BUILDER AUDIT & PUSHBACK` inside `bridge/TO_AUDITOR_003_ARROWS_ONLY.md`.

---

## 1. Exact Scope & Non-Negotiable Anti-Bug Locks

1. **Dataset:** `02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv` (`3,321` candles, `287` true distinct Zigzag 13 legs; exclude incomplete final leg `#286` (`7` bars) via `NaN` on all swing-outcome metrics!).
2. **ARROWS ONLY (`13-5`, `13-6`, `13-7`, `13-8`, `13-9` ONLY — ZERO Boxes in Stage 4!):**
   - Use ONLY `A5_P_Med..A9_P_Med` and `A5_C_Med..A9_C_Med` (plus shared Zigzag 13 pivots & OHLC).
   - **ZERO** Box `*_Min` / `*_Max` columns in Stage 4 pattern discovery (Boxes and Arrows get combined in **Stage 5**!).
   - **ZERO** `13-2..13-4` (`A2..A4`), **ZERO** `Zigzag 3` (`B_*`), **ZERO** `Volume` (`0.0` tolerance — assert absent!).
   - **Exact 0-Gap Matching ONLY** (`pine_round_tick` half-away-from-zero to `0.00001` exact ticks + `int(currentBar + ratioMed * (currentBar - lastBar)) + 1` exact whole bars).
3. **Exact Pine Script Arrow Math (`indicator.txt` lines 545–552 & `library_fibratios.pine` line 37):**
   - **Projection Arrow (`P_ORIG` — Primary):**
     - Start point = `(p0_bar, p0_price)` (`Bar 0`),
     - Tip price = `pine_round_tick(p0_price - (p0_price - p1_price) * P_Med)`,
     - Tip bar = `int(p0_bar + P_Med * (p0_bar - p1_bar)) + 1`,
     - Arrow height (pips) = `|tip_price - p0_price| * 10000`, Arrow width (bars) = `tip_bar - p0_bar`,
     - Unit-free arrow length = `arrow_height_pips / atr14_pips`, arrow steepness = `arrow_height_pips / max(arrow_width, 1)` (also guard `arrow_width == 0` on double pivots!).
   - **Confirmed Arrow (`C_STAT` — Static Opposite-Direction Arrow):**
     - Start point = `(p1_bar, p1_price)`,
     - Tip price = `pine_round_tick(p1_price - (p1_price - p2_price) * C_Med)`,
     - Tip bar = `int(p1_bar + C_Med * (p1_bar - p2_bar)) + 1`.
   - **Projection Arrow (`P_EBAR` — Update Every Bar):** Build cleanly in its own separate columns for parity census, keeping `P_ORIG` primary for Stage 4B meaning so flat-candle bar flicker never muddies results.
4. **Hard Anti-Bug Laws:**
   - Assert every mandatory column exists (`assert col in df.columns`).
   - Use `scipy.stats.rankdata` (ZERO `np.argsort` calls!).
   - Exact `assert REAL_CFG == SHUF_CFG` parity for **`100×` intact leg-block re-fitted shuffles** (and extension-conditioned intact leg-block shuffles for mid-swing arrow flips!), parallelized via `joblib`.
   - Always report: unique completed legs, matched shuffle baseline, H1 vs H2 consistency, **candles earlier than Zigzag 13 confirmation**, **exact CADCHF pips saved vs. confirmation**, **remaining profit room vs. stop distance back to `Bar 0`**, **tip-hit rate (how often future price actually reaches the arrow tip before the leg ends!)**, AND **>= 2 WIN + >= 2 LOSS exact Florida Dates & Times (`America/New_York`)**!
   - Also flag any late-chasing trap (high win rate with `<= 0` pips saved or stop much larger than profit room)!

---

## 2. Bite-Sized Scripts to Build Under `zz13_box_lab/`

### Script 1 — `zz13_box_lab/stage4a_arrow_engine_and_census.py`
Builds the 100% causal bar-by-bar Arrow table (`zz13_box_lab/cache/stage4_cadchf_3321_arrows_and_teacher.parquet`) + exhaustive Arrow-Only Census (`zz13_box_lab/runs/stage4a_arrow_census.json`), proving **8-Cut Future-Scramble `max_abs_diff == 0.0`**:

1. **Per-Setting Arrow Census (`13-5`, `13-6`, `13-7`, `13-8`, `13-9`):**
   - Active bars/legs, median arrow length (pips & normal candles), median arrow width (bars), short vs. medium vs. long arrow buckets (unit-free `P_Med` ratio & `arrow_height / atr14`), steep vs. flat arrow angle buckets.
2. **All 10 Arrow Pairs (`13-5 vs 13-6`, ..., `13-8 vs 13-9` — Exact 0-Gap Matching!):**
   - Count EVERY exact tip-matching & ordering state (summing to `3,321` candles per pair):
     - `EXACT_SAME_TIP` (exact same tip bar AND exact same tip price tick!),
     - `SAME_TIP_BAR_ONLY` (same candle column, different tip prices),
     - `SAME_TIP_PRICE_ONLY` (same exact price tick, different candle columns),
     - `INNER_LONGER` (higher setting arrow reaches **farther** than lower setting, e.g., `13-6 > 13-5`),
     - `INNER_SHORTER` (higher setting arrow is **shorter** than lower setting, e.g., `13-6 < 13-5`),
     - `ONE_INACTIVE` / `BOTH_INACTIVE`.
   - Also measure **tip separation** (tight cluster vs. wide spread) in unit-free terms.
3. **Groups of 3, 4, and 5 Arrows Together (`13-5..13-9`):**
   - Total distinct 5-arrow ordering & tip-lock configurations seen across `3,321` candles!
   - Exact counts of **Clean Monotonic Stacking**:
     - `Ascending Stack` (`13-5 < 13-6 < 13-7` [and `..13-8/9`]: higher settings project progressively FARTHER!),
     - `Descending Stack` (`13-5 > 13-6 > 13-7` [and `..13-8/9`]: higher settings project progressively SHORTER!),
     - `Mixed / Zigzag Ordering` (e.g., `13-6` sticks out longer or shorter than BOTH `13-5` and `13-7`!),
     - `3+ / 4+ / 5 Arrows Sharing Exact Same Tip Price`, `Same Tip Bar`, or `Exact Same Tip Point`!
4. **Projection Arrow (`P_ORIG`) vs. Confirmed Arrow (`C_STAT`):**
   - Exact 2D line-segment geometry between the opposite-direction Projection Arrow (`p0 → P_tip`) and Confirmed Arrow (`p1 → C_tip`) for same-setting pairs (`13-5..13-9`):
     - `PHYSICALLY_CROSS_X` (segments intersect!),
     - `TIP_MEETS_TIP_OR_LINE` (exact tip/segment touch),
     - `PRICE_OVERLAP_NO_CROSS`,
     - `COMPLETELY_APART` (disjoint price & time ranges).
5. **Mid-Swing Arrow Dynamic Changes (`t-1 → t` Within the EXACT Same Completed Leg!):**
   - Count per-setting mid-swing `P_Med` ratio flips (`Jumped Longer` vs. `Jumped Shorter`),
   - Count pair mid-swing **Arrow Order Flips / Crossovers** (`13-6` overtook `13-5` from shorter → longer, OR dropped from longer → shorter mid-swing!),
   - Count mid-swing **Tip Lock / Tip Unlock** (`Same Tip → Split Apart` vs. `Split Apart → Snapped Together`)!

---

### Script 2 — `zz13_box_lab/stage4b_arrow_meanings_and_autopsy.py`
Runs the complete **2-Way Backward Discovery + Strict Forward Truth Test + Extra-Clue 50/50 Autopsy** for ARROWS ONLY (`zz13_box_lab/runs/stage4b_arrow_meanings.json`):

1. **Part A — Forward Market Meaning of Every Arrow Pattern (Pairs, 3-to-5 Stacks, Arrow Length/Angle, P-vs-C Crossing, and Mid-Swing Arrow Flips):**
   - Evaluate on 1st bar per unique completed leg (out of `286`), strictly graded against matched `100×` intact leg-block shuffles (and extension-conditioned shuffles for mid-swing arrow flips!).
   - Measure:
     - **True Reversal (`Bar 0` held) vs. Continuation (`Bar 0` broken)**,
     - **Arrow Tip Hit Rate:** how often future price actually hits the `13-5`, `13-6`, `13-7` arrow tip price before the next leg completes (and median candles to reach the tip!),
     - Next `1, 3, 5, 10`-candle reversal move (pips),
     - **Candles earlier**, **exact CADCHF pips saved vs. confirmation**, **remaining profit room vs. stop distance back to `Bar 0`**, H1/H2 consistency, and **>= 2 WIN + >= 2 LOSS exact Florida Dates & Times**!
2. **Part B — Backward Discovery Paired With Strict Forward Truth Check:**
   - Same 4 clean market regimes as Stage 3 (**True Turn vs. Fake Pullback**, **Big Trend vs. Tight Chop**, **Fast V-Turn vs. Slow Turn**, **Breakout HH/LL vs. Inside LH/HL**) — find which exact Arrow patterns/stacks/crossings/flips enrich each regime AND immediately pair every hit with its strict Forward live rate!
3. **Part C — 50/50 Extra-Clue Autopsy (Causal Candle + Arrow Interaction Clues ONLY — ZERO Boxes!):**
   - Test causal candle + arrow clues (e.g., candle closing past `13-5` or `13-6` arrow tip price or halfway to arrow tip, candle body/wick size, bars holding after `Bar 0`, prior colored Zigzag 13 leg size/breakout, session, quiet vs. fast candles) using LightGBM 5-fold chronological leg-block spotlight + 1-clue & 2-clue search with **`100×` re-fitted intact leg-block shuffles (`assert REAL_CFG == SHUF_CFG`)** and `+3%` delete-one-piece ablation!

---

### Script 3 — `zz13_box_lab/stage4c_render_arrow_charts.py`
Render **4 crisp dark TradingView-style PNG charts** under `zz13_box_lab/charts/` (**ARROWS + COLORED ZIGZAG 13 LEGS + BAR 0 ONLY — ZERO BOXES!** Visually inspect EVERY PNG via `view_file`, keeping all labels clean with ZERO overlap on footers!):
1. `chart8_stage4_arrow_dictionary.png` — 4-panel visual dictionary of real CADCHF Arrow patterns: (A) Exact Same Tip, (B) Clean Stack (`13-5 → 13-6 → 13-7`), (C) Opposite Order / Flipped Arrows (`13-6` longer than `13-5` or `13-7` shorter), (D) Projection Arrow physically crossing Confirmed Arrow (`X`).
2. `chart9_stage4_top_arrow_pattern_win_vs_loss.png` — Side-by-side **REAL WIN vs. REAL LOSS** of the **#1 strongest standalone Arrow pattern** (with shaded `AFTER SIGNAL ->` candles, `ZZ13 Confirm`, exact Florida dates, candles earlier, and exact CADCHF pips saved).
3. `chart10_stage4_mid_swing_arrow_flip_win_vs_loss.png` — Side-by-side **REAL WIN vs. REAL LOSS** of the strongest **Mid-Swing Arrow Flip / Crossover** finding!
4. `chart11_stage4_arrow_clue_split_win_vs_loss.png` — Side-by-side **REAL WIN vs. REAL LOSS** of the **cleanest surviving Arrow + Extra-Clue split** (must save `> 0` CADCHF pips with healthy profit room vs. stop distance, NOT a late-chasing trap!).

---

### Script 4 — `zz13_box_lab/verify_stage4_gate.py` + Auto-Generated `bridge/TO_AUDITOR_003_ARROWS_ONLY.md`
1. Hostile live verification gate asserting:
   - `0` banned columns (`B_*`, `Volume`, `A2..A4`) AND `0` Box `*_Min`/`*_Max` columns in Stage 4 inputs,
   - `0` `FUT_*` leakage + **8-cut future scramble `max_abs_diff == 0.0`** on Stage 4A live arrow table,
   - `assert REAL_CFG == SHUF_CFG` verified, `0` `np.argsort` calls, leg `#286` excluded (`NaN`),
   - All `10` pair tables sum to exact `3,321` candles,
   - All 4 new PNG charts valid & visually verified,
   - Auto-generate **`bridge/TO_AUDITOR_003_ARROWS_ONLY.md`** strictly from JSON receipts (zero hand-typed numbers anywhere — even in pushback bullets, pull numbers from JSON!) + push cleanly to `origin main`.
