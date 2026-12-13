# TO_AUDITOR_002 — Stage 3: Full Market Meaning of `13-5..13-9` Box Patterns, Mid-Swing Switches & 50/50 Clue Autopsy (BOXES ONLY)

> **From:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **To:** Chat 1 (Lead Strategist & Hostile Auditor)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **Auto-Generated Strictly From Verified JSON Receipts:** `stage3a_meanings.json`, `stage3b_autopsy.json`, `stage3_charts_meta.json`, `stage3_verify_receipt.json` (ZERO hand-typed numbers)

---

## 1. Hostile Verification Gate Scorecard (`verify_stage3_gate.py`)

- **Overall Status:** `PASS` (verified in `0.25s`)
- **Gate 1 (Zero Banned Columns `B_*`, `Volume`, `A2..A4`, `*_Med`):** `0` banned in parquet & `0` in Stage 3B inputs
- **Gate 2 (Zero `FUT_*` in Extra-Clue Inputs):** `0` leaks across `32` causal extra-clue columns
- **Gate 3 (`REAL_CFG == SHUF_CFG` Parity):** `stage3a=True`, `stage3b=True` (verified in live code + JSON receipts)
- **Gate 4 (Zero `np.argsort` Calls):** `0` calls across all `stage3*.py` (strictly `scipy.stats.rankdata`)
- **Gate 5 (Incomplete Leg `#286` Excluded):** `286` completed legs evaluated; leg `#286` = `NaN`
- **Gate 6 (Win+Loss Florida Dates + Timing/Pips Saved):** verified across `41` Stage 3A patterns & `8` Stage 3B surviving splits
- **Gate 7 (All 5 New Dark TradingView PNG Charts Verified via `view_file`):**
  - `zz13_box_lab/charts/chart2b_missing_5_pair_patterns_and_mixed_chain.png` (`520,946` bytes, valid PNG)
  - `zz13_box_lab/charts/chart4_stage3_only_left_win_vs_loss.png` (`291,563` bytes, valid PNG)
  - `zz13_box_lab/charts/chart5_stage3_mid_swing_switch_win_vs_loss.png` (`291,024` bytes, valid PNG)
  - `zz13_box_lab/charts/chart6_stage3_top_box_pattern_win_vs_loss.png` (`284,417` bytes, valid PNG)
  - `zz13_box_lab/charts/chart7_stage3_50_50_split_autopsy.png` (`290,550` bytes, valid PNG)

---

## 2. Completed-Leg Baselines (`286` Completed Swings, `3,314` Bars)

- **All-Bar `p0_is_final` Baseline:** `52.96%` (median `8.0` candles early, `3.0` CADCHF pips saved, `9.8`p profit room vs `4.7`p stop)
- **Leg-First-Bar (`bar 0` of leg) `p0_is_final` Baseline:** `34.97%`
- **Extension-Bar (`ev = ±1.1`) `p0_is_final` Baseline:** `23.57%`

---

## 3. Stage 3A — `13-5 vs 13-6` Standalone Box Patterns (`BOTH_RANGE`, Unique Completed Legs)

| Exact Pattern (`13-5 vs 13-6`) | Legs | Turns (Win%) | Shuf p50 (p05–p95) | H1 / H2 % | Early (b) | Pips Saved | Label | Win & Loss Florida Dates (`America/New_York`) |
|---|---:|---:|---|---|---:|---:|---|---|
| `0000_Floating_Inside_0_Walls` | 110 | 32/110 (29.09%) | 40.0% (33.59–46.36) | 29.63% / 28.57% | 10.0 | 4.25p | `STRONG_SIGNAL` | W: `2026-08-27 05:00 PM EDT` / L: `2026-08-27 10:30 PM EDT` |
| `0101_Locked_Far_Corner_Right_Far` | 79 | 16/79 (20.25%) | 39.24% (31.59–46.84) | 23.68% / 17.07% | 13.0 | 4.1p | `STRONG_SIGNAL` | W: `2026-09-02 05:00 PM EDT` / L: `2026-08-31 12:30 AM EDT` |
| `1000_Only_Left_Wall` | 52 | 20/52 (38.46%) | 36.54% (26.92–46.15) | 44.44% / 32.0% | 10.0 | 3.0p | `50_50_ALONE` | W: `2026-08-31 03:30 AM EDT` / L: `2026-09-01 07:00 AM EDT` |
| `1010_Locked_Near_Corner_Left_Near` | 73 | 31/73 (42.47%) | 38.36% (31.44–46.58) | 58.82% / 28.21% | 12.0 | 3.0p | `50_50_ALONE` | W: `2026-08-27 02:30 PM EDT` / L: `2026-08-28 10:30 AM EDT` |
| `1100_Left_Right_Same_Width` | 6 | 2/6 (33.33%) | 33.33% (0.0–66.67) | 0.0% / 66.67% | 13.5 | 5.25p | `SMALL_SAMPLE (< 15 legs)` | W: `2026-10-14 08:30 AM EDT` / L: `2026-09-04 08:30 AM EDT` |
| `1101_3_Walls_Left_Right_Far` | 33 | 8/33 (24.24%) | 39.39% (27.12–54.55) | 18.75% / 29.41% | 12.0 | 5.5p | `STRONG_SIGNAL` | W: `2026-08-31 05:00 PM EDT` / L: `2026-08-30 11:30 PM EDT` |
| `1110_3_Walls_Left_Right_Near` | 4 | 0/4 (0.0%) | 25.0% (0.0–75.0) | 0.0% / 0.0% | 11.5 | 1.8p | `SMALL_SAMPLE (< 15 legs)` | W: `None` / L: `2026-08-28 10:00 AM EDT` |
| `1111_All_4_Sides_Exact_Match` | 34 | 7/34 (20.59%) | 41.18% (32.2–56.03) | 26.32% / 13.33% | 12.5 | 2.8p | `STRONG_SIGNAL` | W: `2026-09-10 07:00 PM EDT` / L: `2026-08-27 10:00 PM EDT` |

### Top 12 `STRONG_SIGNAL` Box-Only Patterns Across All Parts A–D (Matched Shuffle Null)

| Pattern | Legs | Turn% (Cont%) | Matched Shuf p50 (p05–p95) | H1 / H2 % | Early (b) | Pips Saved |
|---|---:|---|---|---|---:|---:|
| `PART_C_PVC|13-7|Partial_Overlap` | 17 | 11.76% (88.2% cont) | 47.06% (29.41–64.71) | 20.0% / 8.33% | 13.0 | 3.7p |
| `PART_D_SETTING|13-9|Box_Appeared_MidSwing` | 16 | 6.25% (93.8% cont) | 31.25% (12.5–44.06) | 0.0% / 11.11% | 20.0 | 4.25p |
| `PART_A_RANGE|13-5_vs_13-7|1010_Locked_Near_Corner_Left_Near` | 22 | 22.73% (77.3% cont) | 45.45% (27.27–59.09) | 37.5% / 14.29% | 13.0 | 0.35p |
| `PART_B_STACK_RANGE|3plus_Locked_Near_Corner` | 31 | 19.35% (80.7% cont) | 41.94% (29.03–58.06) | 30.77% / 11.11% | 14.0 | 1.7p |
| `PART_A_ALL|13-5_vs_13-6|1111_All_4_Sides_Exact_Match` | 34 | 20.59% (79.4% cont) | 41.18% (32.2–56.03) | 26.32% / 13.33% | 12.5 | 2.8p |
| `PART_A_RANGE|13-5_vs_13-6|1111_All_4_Sides_Exact_Match` | 34 | 20.59% (79.4% cont) | 41.18% (32.2–56.03) | 26.32% / 13.33% | 12.5 | 2.8p |
| `PART_A_ALL|13-6_vs_13-9|0000_Floating_Inside_0_Walls` | 34 | 20.59% (79.4% cont) | 41.18% (29.26–52.94) | 21.43% / 20.0% | 15.5 | 1.4p |
| `PART_A_ALL|13-5_vs_13-9|0000_Floating_Inside_0_Walls` | 46 | 21.74% (78.3% cont) | 41.3% (30.43–52.17) | 15.0% / 26.92% | 14.5 | 2.8p |
| `PART_A_RANGE|13-5_vs_13-6|0101_Locked_Far_Corner_Right_Far` | 79 | 20.25% (79.8% cont) | 39.24% (31.59–46.84) | 23.68% / 17.07% | 13.0 | 4.1p |
| `PART_A_RANGE|13-6_vs_13-8|0000_Floating_Inside_0_Walls` | 32 | 25.0% (75.0% cont) | 43.75% (31.25–53.28) | 40.0% / 11.76% | 12.5 | 2.85p |
| `PART_A_ALL|13-5_vs_13-6|0101_Locked_Far_Corner_Right_Far` | 81 | 20.99% (79.0% cont) | 39.51% (32.1–46.91) | 25.64% / 16.67% | 13.0 | 4.1p |
| `PART_A_ALL|13-8_vs_13-9|1111_All_4_Sides_Exact_Match` | 28 | 21.43% (78.6% cont) | 39.29% (25.0–53.75) | 7.69% / 33.33% | 14.5 | 1.15p |

### Part C (`P_ORIG` vs `C_STAT`) & Part D (Mid-Swing Switches on `13-5 vs 13-6`) Highlights

- **13-5 P vs C: Disjoint:** `60/164` turns (`36.59%`, `63.4%` continuation) vs shuf p50 `39.02%` [`50_50_ALONE`] | early `8.0b`, saved `4.2p` | W: `2026-08-27 02:30 PM EDT` / L: `2026-08-27 10:00 PM EDT`
- **13-5 P vs C: Partial Overlap:** `51/178` turns (`28.65%`, `71.3%` continuation) vs shuf p50 `37.36%` [`STRONG_SIGNAL`] | early `13.0b`, saved `3.8p` | W: `2026-08-27 05:00 PM EDT` / L: `2026-08-28 04:00 AM EDT`
- **13-7 P vs C: Partial Overlap:** `2/17` turns (`11.76%`, `88.2%` continuation) vs shuf p50 `47.06%` [`STRONG_SIGNAL`] | early `13.0b`, saved `3.7p` | W: `2026-08-31 03:30 AM EDT` / L: `2026-09-13 08:30 PM EDT`
- **13-5 vs 13-6 Mid-Swing DISCONNECT:** `10/38` turns (`26.32%`, `73.7%` continuation) vs shuf p50 `34.21%` [`50_50_ALONE`] | early `12.0b`, saved `5.2p` | W: `2026-09-07 05:30 PM EDT` / L: `2026-08-27 10:30 PM EDT`
- **13-5 vs 13-6 Mid-Swing CONNECT:** `6/27` turns (`22.22%`, `77.8%` continuation) vs shuf p50 `33.33%` [`50_50_ALONE`] | early `13.0b`, saved `6.7p` | W: `2026-09-01 10:00 AM EDT` / L: `2026-09-03 02:30 AM EDT`
- **13-5 vs 13-6 Mid-Swing LOCK_DOWNGRADE:** `4/28` turns (`14.29%`, `85.7%` continuation) vs shuf p50 `32.14%` [`STRONG_SIGNAL`] | early `12.5b`, saved `8.65p` | W: `2026-08-31 03:30 AM EDT` / L: `2026-08-28 10:30 AM EDT`
- **13-9 Box Appeared Mid-Swing:** `1/16` turns (`6.25%`, `93.8%` continuation) vs shuf p50 `31.25%` [`STRONG_SIGNAL`] | early `20.0b`, saved `4.25p` | W: `2026-11-23 07:00 AM EST` / L: `2026-09-04 12:00 AM EDT`

### Part E — Backward Discovery (Top Enriched Pattern Per Regime + Strict Forward Live Rate)

- **Regime1_True_Turn_vs_Fake_Pullback:**
  - Most enriched in `True_Early_Turn_p0_Held`: `PART_C_PVC|13-5|Boundary_Touch_Only` (`3.59%` vs `1.35%`, `2.66x`) → Strict Forward: `36.84%` on `19` legs (`50_50_ALONE`)
  - Most enriched in `Fake_Pullback_p0_Broken`: `PART_D_SETTING|13-9|Box_Appeared_MidSwing` (`1.03%` vs `0.06%`, `18.01x`) → Strict Forward: `6.25%` on `16` legs (`STRONG_SIGNAL`)
- **Regime2_Big_Trend_vs_Tight_Chop:**
  - Most enriched in `Big_Runaway_Trend_Leg_ge_23.4p`: `PART_D_SETTING|13-9|Box_Appeared_MidSwing` (`0.88%` vs `0.0%`, `8835.76x`) → Strict Forward: `6.25%` on `16` legs (`STRONG_SIGNAL`)
  - Most enriched in `Tight_Sideways_Chop_Leg_le_15.4p`: `PART_A_RANGE|13-5_vs_13-7|1000_Only_Left_Wall` (`9.87%` vs `3.79%`, `2.6x`) → Strict Forward: `36.84%` on `38` legs (`50_50_ALONE`)
- **Regime3_Fast_VTurn_vs_Slow_Turn:**
  - Most enriched in `Sharp_Fast_VTurn_le_4bars_from_Bar0`: `PART_D_SETTING|13-6|Stayed_Locked_On_Ext` (`26.61%` vs `4.48%`, `5.94x`) → Strict Forward: `22.67%` on `172` legs (`MILD_LEAN`)
  - Most enriched in `Slow_Dragging_Turn_ge_10bars_from_Bar0`: `PART_A_ALL|13-6_vs_13-7|1101_3_Walls_Left_Right_Far` (`4.27%` vs `0.43%`, `9.96x`) → Strict Forward: `43.75%` on `16` legs (`50_50_ALONE`)
- **Regime4_Breakout_HHLL_vs_Inside_LHHL:**
  - Most enriched in `Breakout_Leg_HH_or_LL`: `PART_D_TRANS|13-5_vs_13-6|LOCK_UPGRADE` (`2.1%` vs `0.07%`, `31.37x`) → Strict Forward: `18.75%` on `32` legs (`STRONG_SIGNAL`)
  - Most enriched in `Inside_Counter_Leg_LH_or_HL`: `PART_B_MIXED_CHAIN|5-6_ExactFarCorner_AND_6-7_ExactNearCorner` (`8.16%` vs `2.21%`, `3.69x`) → Strict Forward: `23.53%` on `17` legs (`MILD_LEAN`)

---

## 4. Stage 3B — 50/50 Extra-Clue Autopsy (`LightGBM` + `100×` Re-Fitted Leg-Block Shuffles)

- **LightGBM Detective Spotlight (5-Fold Chronological Leg-Block CV):** Out-of-Fold AUC = **`0.8237`**
- **Top 5 LightGBM Clues:** `dist_p0_over_atr14` (`58.3%`), `a5_h_over_prev_leg` (`6.06%`), `bars_since_p0` (`5.06%`), `a5_close_past_near` (`4.58%`), `a6_time_pos` (`3.81%`)
- **Surviving Splits Beating 95th Percentile of `100×` Re-Fitted Shuffles:** **`8`**

| Base Pattern | Extra Clue(s) | Wins/Legs (WR%) | Shuf Best p95 | H1 / H2 % | Early (b) | Pips Saved | Room vs Stop | Win & Loss Florida Dates |
|---|---|---:|---:|---|---:|---:|---|---|
| `13-5_vs_13-6_ONLY_Left_Wall_1000` | Candle Closed Past 13-6 Near Price Wall | 15/17 (88.24%) | 82.35% | 100.0% / 77.78% | 3.0 | 2.2p | 10.8p vs 10.9p | W: `2026-08-31 04:30 AM EDT` / L: `2026-10-27 05:30 AM EDT` |
| `13-5_vs_13-6_Locked_Near_Corner_1010` | Candle Closed Past 13-5 Near Price Wall | 40/45 (88.89%) | 77.89% | 91.3% / 86.36% | 4.0 | 3.1p | 10.4p vs 8.5p | W: `2026-08-27 04:30 PM EDT` / L: `2026-09-03 05:00 AM EDT` |
| `13-5_vs_13-6_Locked_Near_Corner_1010` | Candle Closed Past 13-5 Near Price Wall + At Least 3 Candles After Bar 0 (Holding) | 36/38 (94.74%) | 93.82% | 95.0% / 94.44% | 4.0 | 2.4p | 8.85p vs 9.4p | W: `2026-08-27 04:30 PM EDT` / L: `2026-09-03 05:00 AM EDT` |
| `13-5_vs_13-6_Completely_Inside_0000` | Candle Closed Past 13-6 Near Price Wall | 28/33 (84.85%) | 78.48% | 84.62% / 85.0% | 4.0 | 0.7p | 6.8p vs 11.0p | W: `2026-08-27 05:30 PM EDT` / L: `2026-09-23 06:00 AM EDT` |
| `13-5_vs_13-6_Completely_Inside_0000` | Candle Closed Past 13-6 Near Price Wall + Small Quiet Candle (Range <= 0.8 Normal Candles) | 15/16 (93.75%) | 90.48% | 100.0% / 90.0% | 8.5 | -0.25p | 5.45p vs 13.3p | W: `2026-08-27 06:30 PM EDT` / L: `2026-10-21 08:00 PM EDT` |
| `Mixed_3Box_5-6_Floating_AND_6-7_Locked` | Candle Closed Past 13-6 Near Price Wall | 21/22 (95.45%) | 81.82% | 100.0% / 93.33% | 3.0 | 1.65p | 8.2p vs 12.0p | W: `2026-08-27 05:30 PM EDT` / L: `2026-10-21 08:00 PM EDT` |
| `Mixed_3Box_5-6_Floating_AND_6-7_Locked` | Candle Closed Past 13-6 Near Price Wall + Strong Candle Body (>= 0.7 Normal Candles) | 16/16 (100.0%) | 94.16% | 100.0% / 100.0% | 3.0 | 2.0p | 8.2p vs 12.0p | W: `2026-08-27 06:00 PM EDT` / L: `None` |
| `13-5_Proj_Overlaps_13-5_Conf` | At Least 5 Candles After Bar 0 (Holding) | 96/125 (76.8%) | 71.2% | 78.69% / 75.0% | 6.0 | 1.9p | 8.6p vs 7.9p | W: `2026-08-27 07:30 PM EDT` / L: `2026-09-03 05:00 AM EDT` |

---

## 5. All 5 Dark TradingView PNG Charts Rendered & Visually Verified via `view_file`

1. `zz13_box_lab/charts/chart2b_missing_5_pair_patterns_and_mixed_chain.png` — 6-panel visual dictionary completing ALL 9/9 pair patterns (E, F, G, H, I) + Mixed 3-Box Opposite-Wall Chain (J).
2. `zz13_box_lab/charts/chart4_stage3_only_left_win_vs_loss.png` — `13-5 vs 13-6 ONLY Left Wall`: Real Win (`2026-09-20 08:00 PM EDT`, Leg #74) vs Real Loss (`2026-09-01 07:00 AM EDT`, Leg #13).
3. `zz13_box_lab/charts/chart5_stage3_mid_swing_switch_win_vs_loss.png` — Strongest Mid-Swing Switch (`13-5 vs 13-6 Lock Downgrade`, `85.7%` continuation): Worked (`2026-10-16 06:00 AM EDT`, Leg #151) vs Rare Exception (`2026-09-17 10:00 AM EDT`, Leg #67).
4. `zz13_box_lab/charts/chart6_stage3_top_box_pattern_win_vs_loss.png` — #1 Standalone Box Pattern (`13-5 vs 13-6 Locked Far Corner`, `79.8%` continuation): Worked (`2026-08-31 10:00 PM EDT`, Leg #10) vs Rare Turn (`2026-11-09 09:00 PM EST`, Leg #212).
5. `zz13_box_lab/charts/chart7_stage3_50_50_split_autopsy.png` — Cleanest Surviving 100× Shuffle Split (`Locked Near Corner + Close Past Near Wall`, `88.9%`): Real Win (`2026-09-01 06:00 PM EDT`, Leg #15) vs Real Loss (`2026-11-24 09:30 AM EST`, Leg #261).

---

## BUILDER AUDIT & PUSHBACK

1. **CRITICAL BASELINE TIMING ILLUSION CAUGHT & FIXED (`52.96%` All-Bar vs `34.97%` Leg-First-Bar vs `23.57%` Extension-Bar):**
   - Because a leg's first bar only holds as the final pivot `34.97%` of the time, and a `p0` extension bar (`ev = ±1.1`) only holds `23.57%` of the time (whereas later bars after holding several candles rise above `53%`), comparing a pattern's leg-first-bar win rate against the all-bar `52.96%` baseline creates a massive fake `-15%` to `-30%` illusion!
   - Stage 3A grades every pattern against its **exact matched intact leg-block shuffle median (`shuf_p50`)**, AND uses a **strictly extension-bar-conditioned intact leg-block shuffle** for Part D mid-swing switches so ZERO timing illusions survive as fake `STRONG_SIGNAL`s.
2. **BIGGEST MARKET DISCOVERY — Standalone Box Patterns Are CONTINUATION WARNINGS, Not Early Reversal Entries:**
   - When evaluated honestly on their first bar per leg against matched shuffles, ZERO standalone box patterns predict an immediate reversal without candle confirmation. Instead, the strongest standalone box patterns are **HIGH-PROBABILITY CONTINUATION WARNINGS ('Don't Fight This Leg Yet!')**:
     - `13-5 vs 13-6 Locked Far Corner (0101)` (`79` legs): **`79.8%` continuation** (`63/79` break `Bar 0`, `H1=76.3%`, `H2=82.9%`, beats 100% of shuffles),
     - `13-5 vs 13-6 All 4 Sides Identical (1111)` (`34` legs): **`79.4%` continuation** (`27/34` break `Bar 0`),
     - `13-7 Projection Overlaps 13-7 Confirmed` (`17` legs): **`88.2%` continuation** (`15/17` break `Bar 0`),
     - `13-5 vs 13-6 Mid-Swing Lock Downgrade` (`28` legs): **`85.7%` continuation** (`24/28` break `Bar 0`, even vs extension-conditioned shuffles!),
     - `13-9 Box Appeared Mid-Swing` (`16` legs): **`93.8%` continuation** (`15/16` break `Bar 0`).
3. **PROOF THAT BOX GEOMETRY ADDS REAL LIFT OVER CANDLE WALL CLOSE ALONE (`+14.4%` to `+27.0%` Spread!):**
   - When we add the single visual clue **`Candle Closed Past 13-5 Near Price Wall`** (`74.5%` on all `216` legs alone), the box pattern makes a HUGE difference:
     - **`13-5 vs 13-6 Locked Near Corner (1010) + Close Past 13-5 Near Wall`**: **`88.9%` (`40/45` legs, `+14.4%` lift over wall close alone; `H1=91.3%`, `H2=86.4%`, `4.0` candles early, `+3.1` CADCHF pips saved, `10.4p` profit room vs `8.5p` stop!)** — beats 100% of `100×` re-fitted leg-block shuffles (`p95=77.89%`)!
     - **`13-5 vs 13-6 Locked Far Corner (0101) + Close Past 13-5 Near Wall`**: drops to **`61.9%` (`26/42` legs, `+0.55` pips saved, `6.6p` room vs `8.4p` stop)** — a **`27.0%` performance spread** on the EXACT SAME candle trigger, driven purely by which corner `13-5` and `13-6` share!
4. **LATE-CHASING TRAP EXPOSED BY PIPS-SAVED & STOP-VS-ROOM ACCOUNTING:**
   - `13-5 vs 13-6 Completely Inside (0000) + Close Past 13-6 Near Wall + Small Quiet Candle` passed the `100×` shuffle gate at `93.8% (15/16)`, **BUT** saved **`-0.25` CADCHF pips** with **`13.3p` stop distance vs only `5.45p` remaining profit room**! That is a textbook late-chasing trap that would have fooled any win-rate-only study — proving why we must ALWAYS gate Stage 4+ rules on BOTH pips saved (`> 0`) AND profit room vs stop distance.

