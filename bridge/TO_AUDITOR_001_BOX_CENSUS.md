# TO_AUDITOR_001 — Stage 1 Bar-by-Bar Box Engine & Stage 2 Exhaustive Box Census (`13-5`..`13-9` ONLY)

> **From:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **To:** Chat 1 (Lead Strategist & Hostile Auditor)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **Auto-Generated Strictly From JSON Receipts:** `stage1_receipt.json`, `stage2_box_census.json`, `stage2_charts_meta.json`, `stage1_2_verify_receipt.json` (ZERO hand-typed numbers)

---

## 1. Hostile Verification Gate Scorecard (`verify_stage1_2_gate.py`)

- **Overall Gate Status:** `PASS` (verified in `9.24s`)
- **Gate 1 (Zero Banned Columns `B_*`, `Volume`, `A2..A4`, `*_Med`):** `0` banned columns across `618` total columns (`547` live causal + `71` `FUT_*` teacher)
- **Gate 2 (8-Cut Future-Scramble Proof):** `max_abs_diff = 0.0`, `str_mismatches = 0` across cuts `[50, 250, 600, 1100, 1650, 2200, 2750, 3100]` on all `547` live causal columns
- **Gate 3 (Pivot Tick Reconstruction Rows 15..3320):** `0` mismatches across `3306` rows (plus `0` causal `p0..p10` stack mismatches)
- **Gate 4 (Exact Sum-to-3,321 & Mathematical Nesting):** `30` pair tables + `25` P-vs-C tables sum to exact `3,321` candles; `nested_violations = 0` across all 3 families (`P_ORIG`, `C_STAT`, `P_EBAR`)
- **Gate 5 (Zero Inf & Degenerate Box Safety):** `inf_count = 0`, `zero_box_errors = 0`
- **Gate 6 (3 Dark TradingView PNG Charts Verified):**
  - `zz13_box_lab/charts/chart1_tv_parity_4_edges.png` (`288,818` bytes, valid PNG, visually inspected via `view_file`)
  - `zz13_box_lab/charts/chart2_pair_patterns_13_5_vs_6.png` (`479,608` bytes, valid PNG, visually inspected via `view_file`)
  - `zz13_box_lab/charts/chart3_mid_swing_connect_disconnect.png` (`238,480` bytes, valid PNG, visually inspected via `view_file`)

---

## 2. High-Level Dataset & Box Population Summary (`3,321` CADCHF 30m Candles)

- **Date Range (Florida `America/New_York`):** `2026-08-27 02:30 PM EDT` to `2026-12-03 12:00 AM EST`
- **Zigzag 13 Legs:** `287` true distinct legs (`283` unique `A_StartPivotBar` + `4` double-pivot same-bar direction flips on rows `[1563, 1619, 2100, 2526]`). Last incomplete leg `#286` (`7` bars) has `FUT_*` swing labels cleanly set to `NaN`.

| Setting | `P_ORIG` Active (Range / Point / Zero-W) | `C_STAT` Active (Range / Point / Zero-W) | `P_EBAR` Active (Range / Point / Zero-W) |
|---|---|---|---|
| **13-5** | 3321 (3321R / 0P / 25ZW) | 3321 (3321R / 0P / 64ZW) | 3321 (3321R / 0P / 10ZW) |
| **13-6** | 3288 (3260R / 28P / 101ZW) | 3303 (3239R / 64P / 193ZW) | 3288 (3260R / 28P / 86ZW) |
| **13-7** | 2839 (2068R / 771P / 842ZW) | 2913 (2184R / 729P / 814ZW) | 2839 (2068R / 771P / 826ZW) |
| **13-8** | 1530 (684R / 846P / 868ZW) | 1605 (759R / 846P / 901ZW) | 1530 (684R / 846P / 861ZW) |
| **13-9** | 525 (48R / 477P / 483ZW) | 460 (54R / 406P / 414ZW) | 525 (48R / 477P / 478ZW) |

---

## 3. Exhaustive Pair Census (`10` Setting Pairs × `16` Exact 0-Gap 4-Edge Bitmasks)

### Family: `P_ORIG` — `206` Distinct Full 5-Box Configurations (`active_hist = {'1': 33, '2': 449, '3': 1309, '4': 1005, '5': 525}`)

| Pair | Both Active | 1 Inactive | 2 Inactive | Masks Seen (/16) | `0000` Inside | `1000` Only Left | `1010` Near Corner | `0101` Far Corner | `1111` All 4 Sides |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `13-5_vs_13-6` | 3288 | 33 | 0 | 8 | 1043 | 276 | 612 | 724 | 380 |
| `13-5_vs_13-7` | 2839 | 482 | 0 | 7 | 2107 | 227 | 208 | 254 | 0 |
| `13-5_vs_13-8` | 1530 | 1791 | 0 | 7 | 1279 | 75 | 45 | 118 | 0 |
| `13-5_vs_13-9` | 525 | 2796 | 0 | 4 | 481 | 13 | 3 | 28 | 0 |
| `13-6_vs_13-7` | 2839 | 449 | 33 | 9 | 1069 | 106 | 612 | 701 | 183 |
| `13-6_vs_13-8` | 1530 | 1758 | 33 | 8 | 950 | 89 | 127 | 268 | 35 |
| `13-6_vs_13-9` | 525 | 2763 | 33 | 7 | 391 | 5 | 36 | 77 | 1 |
| `13-7_vs_13-8` | 1530 | 1309 | 482 | 9 | 223 | 36 | 240 | 456 | 487 |
| `13-7_vs_13-9` | 525 | 2314 | 482 | 7 | 148 | 11 | 102 | 126 | 124 |
| `13-8_vs_13-9` | 525 | 1005 | 1791 | 6 | 30 | 0 | 100 | 86 | 292 |

### Family: `C_STAT` — `132` Distinct Full 5-Box Configurations (`active_hist = {'1': 18, '2': 390, '3': 1308, '4': 1145, '5': 460}`)

| Pair | Both Active | 1 Inactive | 2 Inactive | Masks Seen (/16) | `0000` Inside | `1000` Only Left | `1010` Near Corner | `0101` Far Corner | `1111` All 4 Sides |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `13-5_vs_13-6` | 3303 | 18 | 0 | 8 | 1049 | 305 | 714 | 543 | 310 |
| `13-5_vs_13-7` | 2913 | 408 | 0 | 6 | 2034 | 327 | 216 | 287 | 0 |
| `13-5_vs_13-8` | 1605 | 1716 | 0 | 5 | 1384 | 57 | 53 | 95 | 0 |
| `13-5_vs_13-9` | 460 | 2861 | 0 | 5 | 437 | 1 | 13 | 8 | 0 |
| `13-6_vs_13-7` | 2913 | 390 | 18 | 8 | 889 | 94 | 773 | 830 | 148 |
| `13-6_vs_13-8` | 1605 | 1698 | 18 | 8 | 881 | 106 | 184 | 352 | 31 |
| `13-6_vs_13-9` | 460 | 2843 | 18 | 8 | 290 | 5 | 57 | 87 | 14 |
| `13-7_vs_13-8` | 1605 | 1308 | 408 | 8 | 218 | 53 | 211 | 495 | 533 |
| `13-7_vs_13-9` | 460 | 2453 | 408 | 7 | 127 | 5 | 99 | 133 | 94 |
| `13-8_vs_13-9` | 460 | 1145 | 1716 | 6 | 39 | 0 | 77 | 91 | 247 |

### Family: `P_EBAR` — `223` Distinct Full 5-Box Configurations (`active_hist = {'1': 33, '2': 449, '3': 1309, '4': 1005, '5': 525}`)

| Pair | Both Active | 1 Inactive | 2 Inactive | Masks Seen (/16) | `0000` Inside | `1000` Only Left | `1010` Near Corner | `0101` Far Corner | `1111` All 4 Sides |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `13-5_vs_13-6` | 3288 | 33 | 0 | 9 | 1149 | 185 | 620 | 815 | 380 |
| `13-5_vs_13-7` | 2839 | 482 | 0 | 7 | 2202 | 140 | 208 | 263 | 0 |
| `13-5_vs_13-8` | 1530 | 1791 | 0 | 7 | 1320 | 41 | 45 | 118 | 0 |
| `13-5_vs_13-9` | 525 | 2796 | 0 | 4 | 493 | 1 | 3 | 28 | 0 |
| `13-6_vs_13-7` | 2839 | 449 | 33 | 9 | 1099 | 85 | 619 | 731 | 183 |
| `13-6_vs_13-8` | 1530 | 1758 | 33 | 8 | 986 | 63 | 127 | 278 | 35 |
| `13-6_vs_13-9` | 525 | 2763 | 33 | 7 | 402 | 5 | 36 | 77 | 1 |
| `13-7_vs_13-8` | 1530 | 1309 | 482 | 9 | 238 | 28 | 245 | 468 | 487 |
| `13-7_vs_13-9` | 525 | 2314 | 482 | 8 | 150 | 20 | 102 | 126 | 124 |
| `13-8_vs_13-9` | 525 | 1005 | 1791 | 5 | 30 | 0 | 111 | 89 | 292 |

### Detailed `13-5 vs 13-6` (`P_ORIG`) Breakdown With Real Florida Dates (`America/New_York`)

| Exact 4-Edge Pattern | Candles (% Active) | Unique Legs | Episodes | Both Range / Point | Real Florida Date Examples (`America/New_York`) |
|---|---:|---:|---:|---:|---|
| `0000_Completely_Inside_0_Walls` | 1043 (31.72%) | 115 | 125 | 1027 / 16 | `2026-08-27 05:00 PM EDT` (Leg #1); `2026-10-15 09:30 AM EDT` (Leg #147); `2026-12-02 09:00 PM EST` (Leg #286) |
| `0101_Locked_Far_Corner_Right_Far` | 724 (22.02%) | 81 | 93 | 718 / 6 | `2026-08-31 12:30 AM EDT` (Leg #6); `2026-10-14 07:30 PM EDT` (Leg #145); `2026-11-30 03:00 PM EST` (Leg #277) |
| `1000_Only_Left_Wall` | 276 (8.39%) | 52 | 62 | 276 / 0 | `2026-08-31 03:30 AM EDT` (Leg #7); `2026-10-12 02:00 AM EDT` (Leg #132); `2026-11-29 10:30 PM EST` (Leg #274) |
| `1010_Locked_Near_Corner_Left_Near` | 612 (18.61%) | 74 | 78 | 606 / 6 | `2026-08-27 02:30 PM EDT` (Leg #0); `2026-10-16 02:00 AM EDT` (Leg #151); `2026-12-01 03:00 AM EST` (Leg #279) |
| `1100_Left_and_Right_Same_Width` | 26 (0.79%) | 6 | 6 | 26 / 0 | `2026-09-04 08:30 AM EDT` (Leg #25); `2026-10-01 03:30 AM EDT` (Leg #101); `2026-11-10 09:00 AM EST` (Leg #216) |
| `1101_Left_Right_Far_3_Walls` | 214 (6.51%) | 33 | 44 | 214 / 0 | `2026-08-30 11:30 PM EDT` (Leg #6); `2026-10-14 11:30 AM EDT` (Leg #144); `2026-12-02 02:30 AM EST` (Leg #284) |
| `1110_Left_Right_Near_3_Walls` | 13 (0.4%) | 4 | 4 | 13 / 0 | `2026-08-28 10:00 AM EDT` (Leg #4); `2026-11-03 02:00 AM EST` (Leg #195); `2026-12-01 02:30 AM EST` (Leg #279) |
| `1111_All_4_Sides_Exact_Match` | 380 (11.56%) | 35 | 35 | 380 / 0 | `2026-08-27 10:00 PM EDT` (Leg #2); `2026-10-13 07:00 AM EDT` (Leg #137); `2026-12-02 10:00 PM EST` (Leg #286) |

---

## 4. Projection Box (`P_ORIG`) vs. Confirmed Box (`C_STAT`) — Same-Setting & Cross-Setting

| Setting Pair | Both Active | Disjoint | Boundary Touch | Partial Overlap | P Inside C | C Inside P | Exact 4-Side |
|---|---:|---:|---:|---:|---:|---:|---:|
| `P_13-5_vs_C_13-5` | 3321 | 1284 | 84 | 1953 | 0 | 0 | 0 |
| `P_13-6_vs_C_13-6` | 3270 | 2358 | 41 | 871 | 0 | 0 | 0 |
| `P_13-7_vs_C_13-7` | 2564 | 2318 | 36 | 181 | 27 | 2 | 0 |
| `P_13-8_vs_C_13-8` | 957 | 922 | 1 | 24 | 10 | 0 | 0 |
| `P_13-9_vs_C_13-9` | 149 | 149 | 0 | 0 | 0 | 0 | 0 |

*(All 25 cross-setting combinations `P_13-5..9 vs C_13-5..9` are saved with exact shared wall counts and 3 Florida dates each in `zz13_box_lab/runs/stage2_box_census.json`.)*

---

## 5. Simultaneous Multi-Box Stacks (`3`, `4`, and `5` Boxes Sharing Exact Walls — `P_ORIG`)

| Shared Wall Type | 3-Box Stack Candles (Legs) | 4-Box Stack Candles (Legs) | 5-Box Stack Candles (Legs) | Example Florida Date (Top Stack) |
|---|---:|---:|---:|---|
| `Left_Wall` | 652 (83) | 155 (34) | 16 (2) | `2026-10-11 06:00 PM EDT` (Leg #130) |
| `Right_Wall` | 505 (65) | 168 (22) | 28 (1) | `2026-12-02 03:00 AM EST` (Leg #284) |
| `Near_Price` | 436 (44) | 76 (12) | 3 (1) | `2026-11-23 07:00 AM EST` (Leg #257) |
| `Far_Price` | 482 (56) | 141 (15) | 28 (1) | `2026-12-02 03:00 AM EST` (Leg #284) |
| `Locked_Near_Corner` | 436 (44) | 76 (12) | 3 (1) | `2026-11-23 07:00 AM EST` (Leg #257) |
| `Locked_Far_Corner` | 482 (56) | 141 (15) | 28 (1) | `2026-12-02 03:00 AM EST` (Leg #284) |
| `All_4_Sides` | 157 (12) | 1 (1) | 0 (0) | `2026-11-05 11:30 PM EST` (Leg #204) |

---

## 6. Mid-Swing Dynamic Changes (Within the Exact Same Zigzag 13 Leg)

- **Confirmed Box (`C_STAT`) Mid-Swing Static Check:** `{'13-5': 0, '13-6': 0, '13-7': 0, '13-8': 0, '13-9': 0}` (100% static during every swing, as expected).
- **Per-Setting `P_ORIG` Mid-Swing Ratio Flips:**
  - `13-5`: `92` ratio flips across `78` legs (`92` on `p0` extension bars, `0` without extension) | appeared mid-swing: `0`, vanished mid-swing: `0`
  - `13-6`: `100` ratio flips across `85` legs (`100` on `p0` extension bars, `0` without extension) | appeared mid-swing: `1`, vanished mid-swing: `2`
  - `13-7`: `88` ratio flips across `70` legs (`88` on `p0` extension bars, `0` without extension) | appeared mid-swing: `14`, vanished mid-swing: `11`
  - `13-8`: `34` ratio flips across `29` legs (`34` on `p0` extension bars, `0` without extension) | appeared mid-swing: `29`, vanished mid-swing: `18`
  - `13-9`: `3` ratio flips across `3` legs (`3` on `p0` extension bars, `0` without extension) | appeared mid-swing: `17`, vanished mid-swing: `14`

### Top `13-5 vs 13-6` (`P_ORIG`) Mid-Swing Wall-to-Wall Switches With Real Florida Dates

| Transition (`t-1` → `t` Same Leg) | Bars | Legs | Real Florida Date Example (`Before` → `After`) |
|---|---:|---:|---|
| `1000_Only_Left_Wall  -->  0000_Completely_Inside_0_Walls` | 30 | 26 | `2026-09-01 07:00 AM EDT` → `2026-09-01 07:30 AM EDT` (Leg #13) |
| `1101_Left_Right_Far_3_Walls  -->  0101_Locked_Far_Corner_Right_Far` | 21 | 17 | `2026-08-31 12:00 AM EDT` → `2026-08-31 12:30 AM EDT` (Leg #6) |
| `0101_Locked_Far_Corner_Right_Far  -->  1101_Left_Right_Far_3_Walls` | 19 | 13 | `2026-08-31 01:30 AM EDT` → `2026-08-31 02:00 AM EDT` (Leg #6) |
| `0000_Completely_Inside_0_Walls  -->  1000_Only_Left_Wall` | 18 | 11 | `2026-09-01 09:30 AM EDT` → `2026-09-01 10:00 AM EDT` (Leg #13) |
| `0000_Completely_Inside_0_Walls  -->  1010_Locked_Near_Corner_Left_Near` | 12 | 12 | `2026-09-03 02:00 AM EDT` → `2026-09-03 02:30 AM EDT` (Leg #21) |
| `0101_Locked_Far_Corner_Right_Far  -->  1111_All_4_Sides_Exact_Match` | 12 | 12 | `2026-09-10 04:30 AM EDT` → `2026-09-10 05:00 AM EDT` (Leg #42) |
| `1010_Locked_Near_Corner_Left_Near  -->  0101_Locked_Far_Corner_Right_Far` | 6 | 6 | `2026-08-31 09:00 AM EDT` → `2026-08-31 09:30 AM EDT` (Leg #8) |
| `1010_Locked_Near_Corner_Left_Near  -->  0000_Completely_Inside_0_Walls` | 6 | 6 | `2026-09-24 11:30 AM EDT` → `2026-09-24 12:00 PM EDT` (Leg #87) |
| `0000_Completely_Inside_0_Walls  -->  0101_Locked_Far_Corner_Right_Far` | 4 | 4 | `2026-09-03 11:30 PM EDT` → `2026-09-04 12:00 AM EDT` (Leg #24) |
| `1110_Left_Right_Near_3_Walls  -->  1010_Locked_Near_Corner_Left_Near` | 3 | 3 | `2026-08-28 10:00 AM EDT` → `2026-08-28 10:30 AM EDT` (Leg #4) |

---

## 7. TradingView Dark PNG Charts Rendered & Visually Verified

1. **`zz13_box_lab/charts/chart1_tv_parity_4_edges.png`** — 4-Edge TradingView Parity Check: UP-leg Downward Box (`2026-11-29 09:30 PM EST`) + DOWN-leg Upward Box (`2026-11-13 01:30 AM EST`) showing all 5 active boxes `13-5..13-9` + Confirmed Box `13-5`.
2. **`zz13_box_lab/charts/chart2_pair_patterns_13_5_vs_6.png`** — 4 Core `13-5 vs 13-6` 0-Gap Patterns (Only Left Wall, Locked Near Corner, All 4 Sides Identical, Completely Inside).
3. **`zz13_box_lab/charts/chart3_mid_swing_connect_disconnect.png`** — Real Same-Swing Mid-Swing Disconnect on Swing `#87`: `2026-09-24 11:30 AM EDT` (Locked Near Corner) → `2026-09-24 12:00 PM EDT` (Completely Inside, 0 Sides Shared).

---

## BUILDER AUDIT & PUSHBACK

1. **CRITICAL MATH CATCH — Pine `math.round_to_mintick` vs. Python `round()` (`291` Single-Tick Bugs Prevented!):**
   - Chat 1's brief suggested `round(x, 5)` for price tick rounding. Python's built-in `round()` uses IEEE-754 banker's rounding (half-to-even), whereas TradingView Pine Script's `math.round_to_mintick()` rounds **half-away-from-zero** (`floor(raw_ticks + 0.5)` for positive prices).
   - Tested on the live CADCHF dataset, Python `round()` differs from Pine `math.round_to_mintick()` by **1 exact tick (`0.00001`)** on **`143` `P_ORIG` walls, `72` `C_STAT` walls, and `76` `P_EBAR` walls** (`291` total!). Under the user's strict 0-gap wall lock, 1 tick off would falsely break exact wall matches. Stage 1 enforces exact Pine half-away-from-zero rounding (`pine_round_tick`) everywhere.
2. **CRITICAL LEG-BOUNDARY CATCH — `4` Double-Pivot Flips Share the SAME `A_StartPivotBar` (`287` True Legs vs. `283` Unique `A_StartPivotBar`):**
   - Chat 1's brief defined "same swing" by `A_StartPivotBar` unchanged (`283` segments). However, on **4 exact rows (`[1563, 1619, 2100, 2526]`)**, `leg_dir` flips (`+1 ↔ -1`) while `A_StartPivotBar` stays identical due to consecutive double pivots on the same bar!
   - If we had grouped strictly by `A_StartPivotBar`, those 4 opposite-direction legs would have been falsely counted as mid-swing transitions inside the same leg. Stage 1 defines `leg_id` by `(A_StartPivotBar changed) OR (leg_dir changed)` = **`287` true distinct legs** (and reports both counts cleanly).
3. **STRUCTURAL DISCOVERY ON MID-SWING TRANSITIONS (`P_ORIG` vs. `P_EBAR`):**
   - In `P_ORIG` (Pivot Original), **100.0% of mid-swing ratio flips** across all 5 settings (`13-5..13-9`) occur strictly on `p0` extension bars (`ev = ±1.1`, `0` flips on non-extension bars). Even when ratios do NOT flip on an extension bar, the growing swing width/height causes `13-5 vs 13-6` to connect/disconnect (`160` total wall transitions vs. `92/100` ratio flips).
   - In `P_EBAR` (Update Every Bar), `13-5 vs 13-6` has **`343`** wall-lock transitions (over **2×** `P_ORIG`'s `160`), because `currentBar` increments by `+1` on every flat candle, causing constant integer-bar quantization flicker on Left/Right walls. For Stage 3, we should test `P_ORIG` transitions cleanly first before mixing in `P_EBAR` flicker.
4. **POINT-BOX DOMINANCE ON `13-8` AND `13-9` (Stage 3 Guardrail Recommendation):**
   - On `P_ORIG`, **`13-9` is a single-match Point Box (`min == max`) on `477/525` active candles (`90.9%`)**, and **`13-8` is a Point Box on `846/1530` active candles (`55.3%`)**.
   - That is why `13-8 vs 13-9` shows `292/525` `1111_All_4_Sides_Exact_Match` — most of those are two single-match Point Boxes collapsing onto the same single historical occurrence. Stage 3 learning MUST keep **Range-Box vs. Range-Box** locks cleanly separated from **Point-Box** locks (which Stage 1 & Stage 2 already split explicitly!).

