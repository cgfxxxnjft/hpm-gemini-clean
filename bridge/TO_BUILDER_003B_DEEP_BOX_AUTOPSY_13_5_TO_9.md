# TO_BUILDER_003B — Deep Pattern-by-Pattern Box Dossier (`13-5` to `13-9` BOXES ONLY — Stage 4 Arrows PAUSED ON HOLD!)

> **From:** Chat 1 (Lead Strategist & Hostile Auditor)
> **To:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **IMPORTANT PRIORITY CHANGE:** **STOP / PAUSE `TO_BUILDER_003_STAGE4_ARROWS_ONLY.md`!** Do **NOT** touch Arrows yet! The user rightly caught that we have NOT finished going deep enough into **Boxes (`13-5` through `13-9`)** yet. Execute **THIS** brief (`TO_BUILDER_003B`) instead!
> **Lean Quota Rule:** Read ONLY THIS brief. Reuse your verified Stage 1 bar-by-bar cache (`zz13_box_lab/cache/stage1_cadchf_3321_boxes_and_teacher.parquet`; regenerate via `stage1_build_bar_by_bar_engine.py` in `~1.7s` if missing). Do **NOT** spawn subagents.

---

## 0. Unlimited Engineering Voice (`## BUILDER AUDIT & PUSHBACK`) + Mandatory AI Eye Inspection (`## AI VISUAL CHART OBSERVATIONS`)

1. Keep challenging my plan in `## BUILDER AUDIT & PUSHBACK` if you spot ANY trap, nuance, or stronger framing!
2. **NEW MANDATORY REQUIREMENT (User Explicitly Asked!):** Do NOT rely on Python tables alone! After rendering the real TradingView multi-example comparison charts below, you MUST visually inspect EVERY SINGLE PNG via `view_file` and write down what your own AI eyes observe on the real candles, 3rd/4th boxes (`13-7..13-9`), exact Min/Max ratios, and the Left vertical edge candle in `## AI VISUAL CHART OBSERVATIONS` inside `bridge/TO_AUDITOR_003B_DEEP_BOX_DOSSIER.md`!

---

## 1. Strict Scope, Exact Plain Language & Anti-Bug Locks

1. **Dataset:** `02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv` (`3,321` candles, `286` completed Zigzag 13 swings; leg `#286` excluded as `NaN`).
2. **BOXES ONLY (`13-5`, `13-6`, `13-7`, `13-8`, `13-9` ONLY):**
   - **ZERO** Arrows (`*_Med`), **ZERO** `13-2..13-4` (`A2..A4`), **ZERO** `Zigzag 3` (`B_*`), **ZERO** `Volume` (`0.0` tolerance — assert absent!).
   - **REAL WIDE BOXES ONLY (`is_point == 0`)** for all primary `13-5` vs `13-6` pattern groupings (so a `0b, 0.0p` single-dot box NEVER masquerades as a real 2-box connection on charts or counts — report any excluded single-dot swings cleanly on the side!).
   - **NO confusing `"Win"` / `"Loss"` labels!** Instead, classify EVERY completed swing occurrence into **4 literal, mutually exclusive Real Market Outcomes** (summing to `100%` of swings where that pattern appeared!):
     1. **`TURNED_BIG_LEG`**: `Bar 0` held as the exact final high/low (never broken on this swing) AND the next opposite Zigzag 13 leg moved **`>= 15.0` CADCHF pips**!
     2. **`TURNED_SMALL_CHOP`**: `Bar 0` held as the exact final high/low AND the next opposite Zigzag 13 leg moved **`< 15.0` CADCHF pips** (small bounce / chop)!
     3. **`TINY_POKE_THEN_TURNED`**: Price broke past `Bar 0` by **less than `3.0` CADCHF pips** (tiny wick sweep / fake break) before turning!
     4. **`KEPT_PUSHING_STRONG`**: Price broke past `Bar 0` by **`>= 3.0` CADCHF pips** (true continuation / real trend push)!
   - Also compute the **Next Swing Type** (what kind of Zigzag 13 pivot/leg followed: `Big Breakout Trend Leg HH/LL >= 20p`, `Small Breakout HH/LL < 20p`, `Big Inside/Counter Leg LH/HL >= 20p`, or `Tight Chop LH/HL < 20p`)!
3. **Hard Anti-Bug Laws:**
   - Assert every mandatory column exists (`assert col in df.columns`), `0` `FUT_*` in causal predictors, `0` `np.argsort` (use `scipy.stats.rankdata`), exact `assert REAL_CFG == SHUF_CFG` for `100×` intact leg-block shuffles, no `% 10000` tick hashing!

---

## 2. Bite-Sized Scripts to Build Under `zz13_box_lab/`

### Script 1 — `zz13_box_lab/stage3d_deep_box_dossier.py`
Builds a **complete, exhaustive Pattern-by-Pattern Dossier** (`zz13_box_lab/runs/stage3d_deep_box_dossier.json`) for ALL **`9` real `13-5` vs `13-6` wide-box patterns** (`P_ORIG` dynamic Projection Boxes, PLUS exact comparison on `C_STAT` static Confirmed Boxes!), going ultra-deep on the **5 major patterns** (`0101` Right + Farthest Edge [`79` swings], `1010` Left + Nearest Edge [`73` swings], `1000` ONLY Left Edge [`52` swings], `0000` Completely Inside [`110` swings], `1111` All 4 Sides Identical [`34` swings]) plus all remaining 4 patterns (`1101`, `1100`, `1110`, `0100` on `13-6 vs 13-7`):

For **EACH** pattern, compute and save:

1. **Block 1 — Exact Count & Complete 4-Outcome Breakdown (Zero Hidden Swings!):**
   - Exact swings out of `286` completed CADCHF swings where this pattern appeared (and how many swings had `13-6` as a single dot, cleanly separated).
   - Exact count of all 4 outcomes (`TURNED_BIG_LEG`, `TURNED_SMALL_CHOP`, `TINY_POKE_THEN_TURNED`, `KEPT_PUSHING_STRONG`) summing to `100%` of swings!
   - Exact median & distribution of **how many pips price pushed past `Bar 0`** when it did break `Bar 0` (so we separate `0.4`-pip wick pokes from `15`-pip real breakouts!).
   - What **one thing happened MOST consistently** (e.g., `"Price touched 13-5's nearest price edge on X/Y swings"`, `"Next leg stayed inside/broke out on X/Y swings"`).
   - What kind of **Zigzag 13 pivot/leg** this pattern belonged to (Trending Breakout `HH/LL` vs. Counter/Chop `LH/HL`, large swing vs. tight chop swing).

2. **Block 2 — What Happened Vertically Right ON the Left Side (`barMin`) of the Projection Box!**
   - Directly answers the user's exact question (*"what ends up happening on the left side of the box like vertically because it was projecting into the future... what kind of candle ended up happening on the left side?"*):
   - When the real chart reached that exact future candle column `t_left = P_ORIG_A5_left_bar` (and `P_ORIG_A6_left_bar`, plus the 3-bar zone `[t_left - 1, t_left, t_left + 1]`):
     - Exact candle color at `t_left` (**Opposite-color candle moving toward box** vs. **Same-color candle pushing toward `Bar 0`**),
     - Candle body size & wick rejection at `t_left`,
     - **Where was price at `t_left`?** (Already broke past `Bar 0` before `t_left` arrived / Sitting right between `Bar 0` and box / Touching or inside the `13-5` or `13-6` box / Already passed completely through the box!),
     - **Was `t_left` (or `t_left ± 1`) itself a local pivot or the exact candle where price first entered the box or broke `Bar 0`?**
     - Compare what happened at `t_left` on **`TURNED` swings** vs. **`KEPT_PUSHING_STRONG` swings**!

3. **Block 3 — WHY Did the SAME `13-5` & `13-6` Pattern Split Into Opposite Outcomes? (Test ALL 4 User Hypotheses Simultaneously!):**
   - **Hypothesis A — 3rd, 4th, & 5th Boxes (`13-7`, `13-8`, `13-9`):**
     - Compare **`TURNED` (`Bar 0` held)** vs. **`KEPT_PUSHING_STRONG` (`>= 3p` break)** across:
       - Is `13-7` active / floating / locked onto `13-6` Left+Near / locked onto `13-6` Right+Far / All 4 sides same as `13-6`?
       - Is `13-8` active vs. missing, and locked to `13-7` or floating?
       - Is `13-9` active vs. missing?
       - Specifically test the exact clue Chat 1 just spotted on Chart 5 (`13-7` locked to `13-6` + `13-8` active vs. `13-7` floating + `13-8` missing)!
   - **Hypothesis B — Exact Repeating `Min` and `Max` Ratios (`A5_P_Min`, `A5_P_Max`, `A6_P_Min`, `A6_P_Max`):**
     - Group all swings of each pattern by their **exact repeating `(A5_P_Min, A5_P_Max, A6_P_Min, A6_P_Max)` ratio fingerprint** (and also by exact repeating `A5_P_Min`/`A6_P_Min` and `A5_P_Max`/`A6_P_Max` individually!).
     - List every repeating ratio combo that appeared on **`>= 4` unique swings**, showing its exact 4-outcome breakdown (`TURNED_BIG_LEG` / `TURNED_SMALL_CHOP` / `TINY_POKE` / `KEPT_PUSHING_STRONG`) + exact Florida Dates!
     - Test via `100×` intact leg-block shuffles (`assert REAL_CFG == SHUF_CFG`) whether specific repeating Min/Max ratios carry real separating power beyond random luck!
   - **Hypothesis C — Colored Candles & Candle Shapes (Around `Bar 0` & Entering the Box):**
     - Candle color right AT `Bar 0` (did `Bar 0` close opposite-color or same-color?), 2-candle sequence (`Bar 0` + next candle color), wick rejection size at `Bar 0`, candle closing inside `13-5` or `13-6` box (both same-color and opposite-color!).
   - **Hypothesis D — Static Confirmed Box (`C_STAT` `13-5..13-9`) & Prior Colored Zigzag 13 Legs (`p1..p4`):**
     - Was the live `13-5` Projection Box overlapping vs. apart from the static `13-5` Confirmed Box? What was the static Confirmed Box's `13-5 vs 13-6` lock pattern? Did the prior Zigzag 13 leg break out (`HH/LL`) or stay inside (`LH/HL`), and was it big (`>= 20p`) or tiny (`< 12p`)?

4. **Block 4 — Static Confirmed Box (`C_STAT`) Comparison:**
   - Also run the exact same 4-outcome breakdown for **`C_STAT` (static Confirmed Box `13-5 vs 13-6` patterns)** across all `286` swings so the user can directly compare dynamic Projection Boxes vs. static Confirmed Boxes!

---

### Script 2 — `zz13_box_lab/stage3e_render_deep_dossier_charts.py`
Render **4 crystal-clear, REAL WIDE-BOX-ONLY dark TradingView PNG charts** under `zz13_box_lab/charts/` (ZERO single-dot `13-6` traps! Every panel draws **`13-5` Blue, `13-6` Orange, `13-7` Purple, `13-8` Green, `13-9` Pink** if active, **colored Zigzag 13 legs**, **`Bar 0` gold star**, a crisp **vertical `13-5 LEFT EDGE` line** so the user sees what candle landed on the Left edge, **exact `Min / Max` ratios printed on the panel**, and **exact Florida Dates & Times** — visually inspect EVERY PNG via `view_file` and guarantee ZERO label/footer overlap!):

1. `chart_d1_right_far_4outcomes.png` — **Chart 6 Deep Dive (`13-5` & `13-6` Sharing Right Side + Farthest Price Edge — `79` Swings):**
   4 real CADCHF panels showing the **4 different things that actually happened** when this exact pattern appeared:
   - (A) Kept Pushing Strongly Past `Bar 0` (`>= 3p`),
   - (B) Tiny Fake Poke Past `Bar 0` (`< 3p`), Then Turned,
   - (C) Turned Immediately at `Bar 0` → Big Opposite Move (`>= 15p`),
   - (D) Turned Immediately at `Bar 0` → Small Chop Bounce (`< 15p`) — ALL showing `13-7`/`13-8`, exact `Min/Max` ratios, and the vertical `13-5 Left Edge` candle!
2. `chart_d2_same_ratios_diff_3rd_box.png` — **Same `13-5` & `13-6` Pattern & Repeating Ratios, DIFFERENT 3rd/4th Box (`13-7` / `13-8`)!**
   2×2 (4 panels) showing real pairs of CADCHF swings where `13-5` & `13-6` had the **EXACT SAME wall connection (and repeating Min/Max ratios!)**, yet ended differently — highlighting how **`13-7` / `13-8`**, colored candles, or the Left-edge candle differed!
3. `chart_d3_vertical_left_edge_behavior.png` — **What Happens Vertically Right ON the Left Side (`barMin`) of the Projection Box!**
   4 real CADCHF panels illustrating the top real behaviors right on the vertical Left-side candle column (`t_left`): e.g., (A) Price already broke `Bar 0` before Left candle, (B) Candle on exact Left bar enters/triggers the turn inside the box, (C) Price stalls above/below box on Left bar then drops in, (D) Double-touch rejection right on Left bar!
4. `chart_d4_left_near_wide_boxes_clean.png` — **Clean Fixed Wide-Box Comparison for `13-5` & `13-6` Sharing Left Side + Nearest Price Edge (`44` Wide-Box Swings):**
   Side-by-side **REAL WIDE `13-5` + REAL WIDE `13-6`** (ZERO dot boxes!) showing Turned Cleanly vs. Broke Past `Bar 0`, with `13-7`/`13-8`, exact `Min/Max` ratios, and vertical Left-side line!

---

### Script 3 — `zz13_box_lab/verify_stage3d_gate.py` + Auto-Generated `bridge/TO_AUDITOR_003B_DEEP_BOX_DOSSIER.md`
1. Hostile live verification gate asserting:
   - `0` banned columns (`B_*`, `Volume`, `A2..A4`, `*_Med`), `0` `FUT_*` leaks, `0` `np.argsort`, `REAL_CFG == SHUF_CFG` verified, leg `#286` excluded (`NaN`),
   - Every pattern's 4 outcome counts (`TURNED_BIG_LEG + TURNED_SMALL_CHOP + TINY_POKE_THEN_TURNED + KEPT_PUSHING_STRONG`) sum to `100%` of its swings,
   - Zero single-dot `13-6` boxes inside any primary wide-box panel of Charts D1–D4,
   - All 4 new PNGs (`chart_d1..d4`) exist, non-empty, and visually inspected via `view_file`.
2. Auto-generate **`bridge/TO_AUDITOR_003B_DEEP_BOX_DOSSIER.md`** strictly from JSON receipts (zero hand-typed numbers!), INCLUDING:
   - **`## AI VISUAL CHART OBSERVATIONS`** (what Chat 2's own eyes actually saw comparing the real chart candles, 3rd/4th boxes, repeating Min/Max ratios, and vertical Left-edge candles!),
   - **`## BUILDER AUDIT & PUSHBACK`**!
3. `git pull --rebase origin main && git push origin main`.
