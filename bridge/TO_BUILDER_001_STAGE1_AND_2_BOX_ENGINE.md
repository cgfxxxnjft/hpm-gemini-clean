# TO_BUILDER_001 — Stage 1 (Exact Bar-by-Bar 4-Edge Box & Teacher Engine) + Stage 2 (Exhaustive Box Pattern Census: `13-5` through `13-9` ONLY)

> **From:** Chat 1 (Lead Strategist & Hostile Auditor)
> **To:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **Lean Quota Rule:** You ONLY need to read THIS brief (and spot-check `01_INDICATOR_AND_LIBRARIES/indicator.txt` or `library_fibratios.pine` only if you want to verify a formula). Do **NOT** read old files from `codespaces-blank`. Do **NOT** spawn subagents.

---

## 0. Open Invitation to Challenge & Audit Chat 1's Plan (UNLIMITED ENGINEERING VOICE)

You are **NOT** a blind code monkey. If you spot ANY flaw, math edge case, missing box-pattern dimension, hidden data anomaly, or better way to structure the engine or census, **flag it loudly in `bridge/TO_AUDITOR_001_BOX_CENSUS.md` under `## BUILDER AUDIT & PUSHBACK`** and propose your improvement! Chat 1 will independently audit every line of your code with a fresh-eyes subagent before reporting to the user.

---

## 1. Mission & Exact Scope (ONE Focused Step at a Time — Maximum Depth!)

We are doing an exhaustive, ground-up discovery of **Pure Zigzag 13** starting **STRICTLY** with settings **`13-5`, `13-6`, `13-7`, `13-8`, `13-9`** and **BOXES ONLY** (NO Arrows yet, NO `13-2..13-4` yet — those come in later stages after Boxes are 100% mastered!).

### Hard Data & Anti-Bug Locks (ZERO Tolerance)
1. **Target Dataset (Verified by Chat 1's Fresh-Eyes Audit):**
   - Path: `02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv`
   - Shape: `3,321` rows × `71` columns (`mintick = 0.00001`, 5 decimal places, CADCHF 30m, `Aug 27, 2026 2:30 PM EDT` to `Dec 3, 2026 12:00 AM EST`).
   - Exact TradingView bar offset (verified 100% across all `3,321` rows):
     `tv_bar_index = csv_row_index + 8119` (`A_StartPivotBar + A_Candle_W == row_idx + 8119` identically!).
2. **BANNED Columns (`0.0` tolerance — MUST drop & assert absent from all feature/model tables):**
   - **ZERO `Zigzag 3`** (`B_Dir_EventCode`, `B_StartPivotBar`, `B_Swing_H`, `B_Swing_W`, `B_Candle_H`, `B_Candle_W`, `B_PrevLeg_H`, `B_PrevLeg_W`).
   - **ZERO `Volume`** (`Volume` is non-zero in this CSV — MUST be strictly excluded from all rules/features!).
   - **ZERO `13-2..13-4` (`A2_*`, `A3_*`, `A4_*`)** in this stage (we are strictly isolating `13-5..13-9` first!).
   - **ZERO Arrows (`*_Med`)** in Stage 2 box counting (store exact `*_Med` columns untouched in raw table only if needed for later Stage 4, or leave Arrows completely out of Stage 2 box census!).
3. **Mandatory Assertions (NO Silent Column Skipping!):**
   - Assert every required column exists in `df.columns`:
     `['time','open','high','low','close','dt_edt','A_Dir_EventCode','A_StartPivotBar','A_Swing_H','A_Swing_W','A_Candle_H','A_Candle_W','A_PrevLeg_H','A_PrevLeg_W']` plus `A{k}_{C|P}_{Max|Min}` for `k in [5,6,7,8,9]`.
4. **All 7 Pre-Audited Data Traps You MUST Handle Cleanly:**
   - **Trap 1 (IEEE-754 float noise in raw CSV):** Round OHLC (`open/high/low/close`) and ALL computed box prices (`priceMin`, `priceMax`) to exact CADCHF `mintick = 0.00001` via `round(x, 5)` (or integer ticks `int(round(x * 100000))` for 100% exact zero-float-error price wall comparisons!).
   - **Trap 2 (`priceMin` vs `priceMax` Inversion on UP vs DOWN Legs):**
     Per `indicator.txt` lines 420–429 & `library_fibratios.pine` line 37:
     `retracement(lastPrice, currentPrice, ratio) = round_to_mintick(currentPrice - (currentPrice - lastPrice) * ratio)`
     - On an **UP leg (`leg_dir > 0`, `currentPrice > lastPrice`)**, the Projection Box projects **DOWN**: `priceMin > priceMax`, so **`box_top = priceMin` (nearest wall)** and **`box_bottom = priceMax` (farthest wall)**!
     - On a **DOWN leg (`leg_dir < 0`, `currentPrice < lastPrice`)**, the Projection Box projects **UP**: `priceMin < priceMax`, so **`box_bottom = priceMin` (nearest wall)** and **`box_top = priceMax` (farthest wall)**!
     - For the **Confirmed Box** (`p2 → p1`), its direction is the **OPPOSITE** of the current leg (`conf_dir = -leg_dir` for the leg `p2 → p1`, so a Confirmed Box after a Low pivot `p1` projects UP while the live UP leg's Projection Box projects DOWN)!
     - Always store BOTH directional walls (`near_price = priceMin`, `far_price = priceMax`) AND visual walls (`box_top = max(priceMin, priceMax)`, `box_bottom = min(priceMin, priceMax)`), plus `left_bar = barMin` and `right_bar = barMax`!
   - **Trap 3 (Pre-CSV Warmup Rows `0..14`):**
     On rows `0..14`, `p1_row = int(A_StartPivotBar) - 8119` is `< 0` (`-11` or `-1`). Reconstruct `p1_price = (high[t] - A_Candle_H) if leg_dir > 0 else (low[t] + A_Candle_H)`, `p0_price = p1_price + leg_dir * A_Swing_H`, `p2_price = p1_price + leg_dir * A_PrevLeg_H` (and assert `0` mismatch vs `low[p1_row]`/`high[p1_row]`/`high[p0_row]`/`low[p0_row]`/`high[p2_row]`/`low[p2_row]` on ALL rows `15..3320`!).
   - **Trap 4 (Zero-Width Double Pivots & Single-Match Point Boxes):**
     - `A_Swing_W == 0` occurs on `25` rows (`ev = ±1.3`), and `A_PrevLeg_W == 0` occurs on `64` rows → `barMin == barMax == currentBar + 1` (`width_bars == 0`).
     - Single historical occurrences (`ratioMin == ratioMax`) occur frequently on `A7` (`771` rows), `A8` (`846` rows), and `A9` (`477/525` rows!) → `width_bars == 0` AND `height_ticks == 0` (**Point Box**).
     - Explicitly tag EVERY active box with `is_point_box` (`min == max`) and `is_zero_width` (`barMin == barMax`) and guard ALL divisions! Never confuse a single-match Point Box with a multi-match Range Box (`max > min`).
   - **Trap 5 (Forced Overflow `ev = ±1.4`, `55` rows):**
     On `.4` events, `p0_bar < tv_bar_index` even on the confirmation bar (`A_Swing_W < A_Candle_W == 13`). Always compute `p0_bar = p1_bar + int(A_Swing_W)` directly.
   - **Trap 6 (Heavy `NaN`s in `A7..A9`):**
     `A5`: 0 NaN | `A6`: 33 P / 18 C NaN | `A7`: 482 P / 408 C NaN | `A8`: 1791 P / 1716 C NaN | `A9`: 2796 P / 2861 C NaN. NEVER drop rows globally for `A7..A9` NaNs; explicitly classify missing boxes as `INACTIVE`.
   - **Trap 7 (EXACT 0-Gap Wall Matching ONLY — User Lock!):**
     The user explicitly ruled: **NO "almost touching" / 1-candle-gap fuzziness!** If two boxes have even a **1-candle gap** on Left/Right OR even a **1-tick (`0.00001`) gap** on Price Top/Bottom, that is a **DIFFERENT** box pattern, NOT a shared wall! Compare Left/Right by exact integer bar equality (`==`) and Top/Bottom/Near/Far by exact integer price-tick equality (`int(round(p * 100000)) == int(round(q * 100000))`).

---

## 2. Exact Deliverables for This Turn (Bite-Sized & Checkpointed — 45–90s Max Per Script)

Install any needed Python packages (`numpy`, `pandas`, `scipy`, `matplotlib`, `networkx`, `scikit-learn`, `statsmodels`, `lightgbm`, `joblib` — check what's quick via pip/apt) and build everything cleanly under `zz13_box_lab/` inside `cgfxxxnjft/hpm-gemini-clean`:

### Script 1 — `zz13_box_lab/stage1_build_bar_by_bar_engine.py`
Builds and saves (`zz13_box_lab/cache/stage1_cadchf_3321_boxes_and_teacher.parquet` or `.pkl` + `zz13_box_lab/runs/stage1_receipt.json`) a **100% bar-by-bar** dataset covering ALL `3,321` candles (`t = 0..3320`) with TWO strictly separated blocks:

1. **LIVE CAUSAL BLOCK (Strictly what is visible on TradingView at candle `t` — 0.0 future leakage!):**
   - Exact **4 Box Edges** (`left_bar`, `right_bar`, `near_price`, `far_price`, `top_price`, `bottom_price`, `near_tick`, `far_tick`, `top_tick`, `bottom_tick`, `width_bars`, `height_pips`, `is_active`, `is_point_box`, `is_zero_width`) for **`13-5`, `13-6`, `13-7`, `13-8`, `13-9`** across 3 strictly separated box families:
     - `P_ORIG`: **Projection Box — Classic `Pivot (Original)` static anchor** (`last = p1`, `current = p0`; `bar = int(p0_bar + r * (p0_bar - p1_bar)) + 1`, `price = round_mintick(p0_price - (p0_price - p1_price) * r)`).
     - `C_STAT`: **Confirmed Box — Static Finished Box** (`last = p2`, `current = p1`; `bar = int(p1_bar + r * (p1_bar - p2_bar)) + 1`, `price = round_mintick(p1_price - (p1_price - p2_price) * r)`).
     - `P_EBAR`: **Projection Box — `Update Every Bar` (`Candle` anchor)** (`last = p1`, `current = (tv_bar_t, high[t] if leg_dir > 0 else low[t])`).
   - Exact **Prior Colored Zigzag 13 Legs (`p0..p10`)** reconstructed causally at every candle `t` (pivot bar, price, direction, HH/HL/LH/LL type, leg height in pips, leg width in bars, event code `.0/.1/.2/.3/.4`, bars since `p1`, bars since `p0`/`Bar 0`).
   - Exact **Current Candle `t` Anatomy & Box-Wall Interaction** (OHLC, body pips, upper/lower wick pips, bull/bear candle, normal candle size `14-bar avg true range` in pips for unit-free scaling, and for each active `13-5..13-9` box: is candle `t` before/inside/after `[left_bar, right_bar]`, above/inside/below `[bottom_price, top_price]`, piercing/closing past `near_price` or `far_price`).
   - Exact **Mid-Swing Bar-by-Bar Transition Flags (`t-1 → t` within the SAME `A_StartPivotBar` leg!)**:
     - For each setting `k in 5..9`: did `P_Min` or `P_Max` ratio change mid-swing? Did box appear (`INACTIVE → ACTIVE`) or vanish (`ACTIVE → INACTIVE`)? Did `p0` extend (`ev == ±1.1`)?
     - For every pair `(i, j)` in `13-5..13-9` (10 pairs): exact previous-bar 4-edge lock state vs. current-bar 4-edge lock state, tagging every **Mid-Swing Connect**, **Mid-Swing Disconnect**, **Lock Upgrade** (more walls shared), **Lock Downgrade** (fewer walls shared), and **Same-Lock Hold**!

2. **FULL-CHART TEACHER BLOCK (`FUT_*` columns — Strictly for Learning Phase Stage 3, NEVER used as causal inputs!):**
   - For every candle `t`, attach the complete future story:
     - Future candle moves at `t+1, t+2, t+3, t+5, t+10, t+20`: directional move (in CADCHF pips and normal candles), max favorable move, max adverse move.
     - Future box-wall hits: for each active `13-5..13-9` `P_ORIG` box on bar `t`, did future candles touch/close past `near_price`, `far_price`, `left_bar`, `right_bar` before the leg ended (and how many candles later)?
     - Future Zigzag 13 Swing Outcome: did `p0` on bar `t` turn out to be the **TRUE FINAL PIVOT** of the current leg (meaning price reversed without ever making a further extreme on this leg), OR did price **extend to a new extreme** (fake pullback / continuation)?
     - Exact future Zigzag 13 confirmation bar (`conf_bar`), exact candles earlier (`conf_bar - t`), exact CADCHF pips saved vs. waiting for Zigzag 13 confirmation, exact stop distance back to `p0` (`Bar 0`), and exact remaining profit room to the next completed Zigzag 13 pivot (setting last incomplete leg at end of CSV cleanly to `NaN`!).

---

### Script 2 — `zz13_box_lab/stage2_exhaustive_box_census.py`
Runs the **100% exhaustive BOXES-ONLY census** for **`13-5` through `13-9`** (ZERO arrows!), saving `zz13_box_lab/runs/stage2_box_census.json` (and raw text summary):

1. **All 10 Setting Pairs** (`13-5 vs 13-6`, `13-5 vs 13-7`, `13-5 vs 13-8`, `13-5 vs 13-9`, `13-6 vs 13-7`, `13-6 vs 13-8`, `13-6 vs 13-9`, `13-7 vs 13-8`, `13-7 vs 13-9`, `13-8 vs 13-9`):
   - Classify EVERY active pair into its exact **4-Edge Lock Bitmask** `(Left, Right, NearPrice, FarPrice)` — all **16 exact combinations** (0000 = `Completely Inside / 0 Walls Shared`, 1000 = `ONLY Left Side Shared`, 0100 = `ONLY Right Side Shared`, 0010 = `ONLY Near Price Wall Shared`, 0001 = `ONLY Far Price Wall Shared`, 1010 = `Locked Near Corner (Left + Near Price)`, 0101 = `Locked Far Corner (Right + Far Price)`, ..., 1111 = `All 4 Sides Exact Match`), PLUS explicitly check whether the smaller-pivot box (`j`) EVER protrudes outside the larger-pivot box (`i`) (`nested_violations` count — verify mathematically!), AND break down **Range-Box vs. Range-Box** separately from **Point-Box (`min == max`)** involvements!
   - Also report `One Inactive` and `Both Inactive` counts so every single pair sums cleanly to `3,321` candles (`100%` accounted for!).
   - Report BOTH **Total Candle Count** AND **Unique Zigzag-13 Leg Count** (out of `283` leg segments) AND **Unique Lock-Episode Count** (consecutive runs of the same pattern) for EVERY pattern!
   - Run this exact full pair census for:
     - **(A) Projection vs. Projection (`P_ORIG` — Pivot Original)**
     - **(B) Confirmed vs. Confirmed (`C_STAT` — Static Finished Boxes)**
     - **(C) Projection vs. Projection (`P_EBAR` — Update Every Bar)**
2. **Projection Box vs. Confirmed Box Census (`P_ORIG` vs. `C_STAT`, all `5 × 5 = 25` combinations, especially same-setting `13-5 P vs 13-5 C`, ..., `13-9 P vs 13-9 C`):**
   - Exact spatial relationship (all mutually exclusive, summing to `100%` of active pairs):
     - `Disjoint (Completely Apart — Zero Touch/Overlap)`
     - `Boundary Touch Only (Touching on an Edge or Corner, Zero Interior Overlap)`
     - `Partial Overlap (Crossing / Straddling Each Other)`
     - `Projection Box Completely Inside Confirmed Box`
     - `Confirmed Box Completely Inside Projection Box`
     - `All 4 Sides Exact Match`
   - Plus exact shared wall counts (`Left==Left`, `Right==Right`, `Left==Right`, `Top==Top`, `Bottom==Bottom`, `Top==Bottom`, etc.)!
3. **Groups of 3, 4, and 5 Boxes Together (`13-5..13-9` Simultaneous Multi-Box Webs via `NetworkX` / Exact State Fingerprints):**
   - Answer clearly:
     - How many **distinct 5-box (`13-5..13-9`) full-chart configurations** actually show up across all `3,321` candles (in `P_ORIG`, `C_STAT`, and `P_EBAR`)?
     - How often do **3, 4, or all 5 boxes** share the exact same Left wall, Near Price wall, Locked Near Corner, Right wall, Far Price wall, Locked Far Corner, or All 4 Sides?
     - Show the complete list of multi-box stack patterns with exact candle counts + unique swing counts!
4. **Mid-Swing Dynamic Change Census (User's Key Real-World Observation!):**
   - Exact count of mid-swing ratio flips per setting (`13-5..13-9`), AND exact transition matrix for every pair (`13-5 vs 13-6`, ..., `13-8 vs 13-9`) within the SAME live swing (`A_StartPivotBar` unchanged):
     - `Connected → Disconnected` (and exact before→after wall masks, e.g., `Only Left Shared → 0 Sides Shared` or `Locked Near Corner → Only Left Shared`!)
     - `Disconnected → Connected`
     - `Lock Upgraded` / `Lock Downgraded`
     - `Box Appeared Mid-Swing` / `Box Vanished Mid-Swing`
   - Save at least **3 exact Florida Date & Time (`America/New_York`)** examples for EVERY major pattern and EVERY major mid-swing transition so we can inspect them on TradingView!

---

### Script 3 — `zz13_box_lab/stage2_render_tv_charts.py`
Generate **3 crisp dark TradingView-style PNG charts** saved to `zz13_box_lab/charts/` (ZERO workspace HTML files — Chat 1 wraps PNGs into Base64 Artifact Cards!):
- **Mandatory Chart Standards (ALL 3 charts):**
  - Authentic dark TradingView theme (`#131722`), green/red real candlesticks from the CSV, **colored Zigzag 13 legs** across the entire visible window (including live unconfirmed leg), exact **Projection Box(es)** and **Confirmed Box(es)** drawn at exact `barMin/barMax/priceMin/priceMax` coordinates with crystal-clear setting labels (`13-5`, `13-6`, `13-7`, `13-8`, `13-9`), a clear **`Bar 0` gold star marker**, **exact Florida Date & Time (`America/New_York`)** on every panel, and plain-English callouts (ZERO arrows in these Stage 2 box-only charts; ZERO jargon!).
- **Chart 1 (`chart1_tv_parity_4_edges.png`):** 2 real panels (1 UP-leg Downward Box + 1 DOWN-leg Upward Box) showing active `13-5..13-9` Projection + Confirmed Boxes with exact price ticks and candle counts so the user can visually verify 100% TradingView parity.
- **Chart 2 (`chart2_pair_patterns_13_5_vs_6.png`):** 4 real panels from the CSV showing `13-5` vs `13-6` Projection Boxes doing: (a) ONLY Left Side Shared, (b) Locked Near Corner (Left + Near Price), (c) All 4 Sides Identical, (d) Completely Inside (0 Sides Touching) — each with exact Florida Date & Time!
- **Chart 3 (`chart3_mid_swing_connect_disconnect.png`):** Side-by-side real Before vs. After panels from the **EXACT SAME Zigzag 13 swing** showing `13-5` and `13-6` literally switching from **Connected → Disconnected** (or vice versa) mid-swing before Zigzag 13 confirms, with exact Florida Dates & Times!
- **Visually inspect EVERY PNG using `view_file`** to guarantee zero overlapping unreadable text, zero cut-off boxes, and crisp legibility!

---

### Script 4 — `zz13_box_lab/verify_stage1_2_gate.py` + Auto-Generated `bridge/TO_AUDITOR_001_BOX_CENSUS.md`
1. Write a REAL hostile verification script `verify_stage1_2_gate.py` that inspects the actual built cache & code and asserts:
   - `0` banned columns (`B_*`, `Volume`, `A2..A4`) in any feature/census output.
   - **8-Cut Future-Scramble Proof:** Scramble OHLC/ratios after 8 cut bars `t_cut` and assert `max_abs_diff == 0.0` on ALL live causal box coordinates at `t <= t_cut`.
   - `0` pivot price reconstruction mismatches on rows `15..3320`.
   - Exact sum-to-`3,321` accounting on EVERY pair census table (0 missing/dropped candles).
   - `0` NaN/Inf explosions from `width == 0` or `height == 0` boxes.
   - All 3 PNG charts exist and are non-empty.
2. Auto-generate **`bridge/TO_AUDITOR_001_BOX_CENSUS.md`** directly from `stage1_receipt.json` + `stage2_box_census.json` (zero hand-typed numbers!), including:
   - Exact total count of unique box combinations (pairs, 3-to-5 box stacks, Projection vs. Confirmed, mid-swing transitions),
   - Exact Florida dates (`America/New_York`) for real examples of every top pattern and mid-swing switch,
   - `## BUILDER AUDIT & PUSHBACK` section with any flaws, surprises, or edge cases you discovered!
3. Do NOT commit `__pycache__/` or huge raw cache files if unnecessary (add `zz13_box_lab/cache/` to `.gitignore` if large, OR keep receipts/scripts/charts/bridge clean in git). Run `git pull --rebase origin main && git push origin main` when verified!
