# TO_BUILDER_002 — Stage 3: Full Market Meaning of Every `13-5..13-9` Box Pattern, Mid-Swing Switches & 50/50 Win-vs-Loss Autopsy (BOXES ONLY — Still Zero Arrows!)

> **From:** Chat 1 (Lead Strategist & Hostile Auditor)
> **To:** Chat 2 (Heavy-Lifting Python Builder & TradingView Chart Engineer)
> **Repo:** `cgfxxxnjft/hpm-gemini-clean` (branch `main`)
> **Stage 1 & 2 Audit Result:** **PASS** (0 critical bugs, 0 leakage, 100% exact CSV recomputation parity! Great catches on Pine half-away-from-zero rounding `291` ticks and `4` double-pivot legs = `287` true legs!)
> **Lean Quota Rule:** Read ONLY THIS brief. Reuse your verified Stage 1 engine (`zz13_box_lab/stage1_build_bar_by_bar_engine.py`) and Stage 2 census (`zz13_box_lab/runs/stage2_box_census.json`). Do **NOT** spawn subagents.

---

## 0. Unlimited Engineering Voice (`## BUILDER AUDIT & PUSHBACK`)

Keep challenging my plan! If you discover any structural trap, stronger framing of box-pattern meaning, sample-size illusion, or better extra-clue split in Stage 3, report it loudly in `## BUILDER AUDIT & PUSHBACK` inside `bridge/TO_AUDITOR_002_BOX_MEANINGS.md`.

---

## 1. Strict Scope & Non-Negotiable Anti-Bug Locks

1. **Dataset:** `02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv` (`3,321` candles, `287` true distinct Zigzag 13 legs; exclude incomplete final leg `#286` (`7` bars) cleanly via `NaN` on swing-outcome stats!).
   - If `zz13_box_lab/cache/stage1_cadchf_3321_boxes_and_teacher.parquet` is missing locally (gitignored), run `stage1_build_bar_by_bar_engine.py` first (`~1.7s`).
2. **BOXES ONLY (`13-5`, `13-6`, `13-7`, `13-8`, `13-9` ONLY):**
   - **ZERO** Arrows (`*_Med`) — Arrows come in Stage 4!
   - **ZERO** `13-2..13-4` (`A2..A4`) — faster settings come in Stage 6!
   - **ZERO** `Zigzag 3` (`B_*`) and **ZERO** `Volume` (`0.0` tolerance — assert absent!).
   - **Exact 0-Gap Wall Matches ONLY** (Pine `pine_round_tick` exact ticks + exact whole bars).
3. **Honor Chat 2's Smart Stage 2 Guardrails:**
   - **Primary Anchor Mode:** Analyze **`P_ORIG` (Pivot Original)** cleanly FIRST (avoiding `P_EBAR` flat-candle bar quantization flicker), PLUS separately analyze **`C_STAT` (Confirmed Boxes)** and **`P_ORIG vs. C_STAT` (Projection vs. Confirmed)**!
   - **Range-Box vs. Point-Box Split:** Keep **Range-Box vs. Range-Box (`max > min`)** cleanly separated from **Point-Box (`min == max`)** locks (especially on `13-7`, `13-8`, `13-9`) so single-occurrence dot overlaps never distort multi-occurrence Range-Box meanings!
   - **Count Unique Swings / Episodes (NEVER Inflate by Repeated Candles on 1 Leg!):** For EVERY pattern, report:
     - Unique completed Zigzag 13 legs where it occurred (out of `286` completed legs),
     - Unique episode triggers (first bar of each distinct episode on a leg — AND all-bar stats clearly labeled separately!), so 15 candles sitting on 1 swing never pretend to be 15 independent wins!
4. **Hard Anti-Bug Laws:**
   - Use `scipy.stats.rankdata` for any rank correlations (NEVER `np.argsort` on sparse `0/1` flags).
   - **Exact 1-to-1 Luck-Test Parity:** Real rule/split discovery and **`100×` intact leg-block re-fitted shuffles** MUST use identical `max_conds`, candidate pools, and search logic (`assert REAL_CFG == SHUF_CFG`), parallelized across CPU cores via `joblib` (keep each script `45–90s` max, checkpointed to disk!).
   - **Always Measure Timing & Real CADCHF Pips Saved:** On EVERY pattern and split, compute and report:
     - **Candles earlier than Zigzag 13 confirmation** (median & IQR/range),
     - **Exact CADCHF pips saved** vs. waiting for Zigzag 13 confirmation (AND in unit-free normal candles `ATR(14)`),
     - **Remaining profit room** (to the next completed Zigzag 13 pivot) vs. **stop distance back to `Bar 0` (`p0`)**!
   - **Mandatory Win + Loss Florida Dates (`America/New_York`):** For EVERY major pattern, mid-swing switch, and extra-clue split, save at least **2 exact WIN Florida Dates & Times** AND **2 exact LOSS Florida Dates & Times**!

---

## 2. Bite-Sized Scripts to Build Under `zz13_box_lab/`

### Script 1 — `zz13_box_lab/stage3a_box_pattern_meanings.py`
Computes the complete **Before + Middle + After** real market story for every real box pattern found in Stage 2 (checkpointed to `zz13_box_lab/runs/stage3a_meanings.json`):

1. **Part A — All 9 Real Pair Patterns (`P_ORIG`, Range-Box & All-Active cleanly separated):**
   - Analyze EVERY pair (`13-5 vs 13-6`, `13-6 vs 13-7`, `13-7 vs 13-8`, `13-8 vs 13-9`, `13-5 vs 13-7`, plus all other pairs with `>= 10` legs) across all 9 real 4-edge patterns (`0000` Floating Inside, `1000` ONLY Left Wall, `0100` ONLY Right Wall, `1010` Locked Near Corner, `0101` Locked Far Corner, `1100` Same Width, `1101` 3-Walls Far, `1110` 3-Walls Near, `1111` All 4 Sides Exact Match) — AND explicitly compare against the overall baseline of all `286` completed legs!
   - For EVERY pattern (evaluated on **1st bar of each episode per leg**, AND also on **bar-of-entry when price touches/enters** cleanly separated):
     - **BEFORE (Past Colored Zigzag 13 Legs):** median prior leg height (pips & normal candles), prior leg width (candles), how often current leg broke past prior swing (`HH`/`LL` vs `LH`/`HL`), current leg age (`bars since p1`, `bars since p0`).
     - **AFTER (Future Candles & Future Zigzag 13 Legs from `FUT_*`):**
       - Next **1, 3, 5, and 10 candles:** median CADCHF pip move in the **reversal direction** (toward the Projection Box) vs. **continuation direction** (extending `Bar 0`),
       - **Box Wall Hit Rates:** how often price hits `13-5` Near Price wall, `13-6` Near Price wall, `13-5` Far Price wall, `13-6` Far Price wall before the leg ends (and median candles until first touch),
       - **True Reversal (`p0` holds as final pivot!) vs. Fakeout / Continuation (`p0` gets broken by a further extreme on the SAME leg!):** exact counts (`Wins / Total Legs` and `Losses / Total Legs`),
       - **Timing & Pips Saved:** median candles earlier than Zigzag 13 confirmation, median exact CADCHF pips saved vs. waiting for confirmation, remaining profit room (pips) vs. stop distance back to `Bar 0` (pips),
       - **Honest Label:** Automatically tag each standalone pattern as `STRONG_SIGNAL` (beats 95% of 100 leg-block shuffles + `>= 15` legs), `MILD_LEAN`, `50_50_ALONE`, or `SMALL_SAMPLE (< 15 legs)`,
       - Save **>= 2 WIN** and **>= 2 LOSS** exact Florida Dates & Times (`America/New_York`)!
2. **Part B — Same-Wall Stacks AND Mixed Opposite-Wall Multi-Box Chains (`3`, `4`, and `5` Boxes on `P_ORIG`):**
   - **Same-Wall Stacks:** Full Before + After meaning for `3+` and `4+` boxes sharing Left Wall, Right Wall, Locked Near Corner, Locked Far Corner, and All 4 Sides (separating Range-Box stacks from Point-Box stacks!), plus `1..5` active box count comparison (`13-8`/`13-9` ACTIVE vs. INACTIVE).
   - **Mixed Multi-Box Chains (User's Key Insight!):** Explicitly classify and measure **opposite-wall & mixed chains** across `13-5`, `13-6`, `13-7` (and `13-8`/`13-9`), such as:
     - `5-6` Locked Left/Near (`1000`/`1010`) + `6-7` Locked Right/Far (`0100`/`0101`),
     - `5-6` Locked Right/Far (`0100`/`0101`) + `6-7` Locked Left/Near (`1000`/`1010`),
     - `5-6` Floating (`0000`) + `6-7` Locked (Left/Near/Right/Far),
     - `5-6` Locked + `6-7` Floating (`0000`),
     - PLUS every distinct full multi-box chain from Stage 2's `206` layouts occurring on `>= 8` completed legs!
3. **Part C — Projection Box vs. Confirmed Box (`P_ORIG` vs. `C_STAT`):**
   - Full Before + After meaning for `13-5 P vs 13-5 C`, `13-6 P vs 13-6 C`, `13-7 P vs 13-7 C`: compare **`Disjoint (Completely Apart)`** vs. **`Boundary Touch`** vs. **`Partial Overlap`** vs. **`P Inside C`**! Does an overlapping Confirmed Box mean sideways chop / trap, or a stronger reversal zone?
4. **Part D — Mid-Swing Dynamic Changes (`t-1 → t` Within the EXACT Same Zigzag 13 Leg!):**
   - Directly answers the user's biggest real-chart insight! Compare legs/bars where `13-5` & `13-6` (and `13-6` & `13-7`, `13-7` & `13-8`):
     - **Connected → Disconnected** (`DISC`, especially `1000 Only Left → 0000 Inside` and `1010 Near Corner → 0000 Inside`),
     - **Disconnected → Connected** (`CONN`),
     - **Lock Upgraded** (`UP`) vs. **Lock Downgraded** (`DOWN`),
     - **Ratio Flipped Mid-Swing** vs. **Stayed Locked Without Flipping**,
     - **Box Appeared (`13-7`/`13-8`/`13-9`) Mid-Swing** vs. **Box Vanished Mid-Swing**!
   - Measure exact Reversal vs. Continuation counts, next 1/3/5/10-candle moves, candles earlier, CADCHF pips saved, AND exact WIN + LOSS Florida dates!
5. **Part E — BACKWARD DISCOVERY (`Market Regime / Pivot Type → What Box Patterns & Mixed Chains Were There?` — Paired With Strict Forward Verification!):**
   - Group all `286` completed swings (and causal live bars) cleanly into plain-English market regimes & pivot shapes:
     1. **True Early Turns (`Bar 0` held as final pivot)** vs. **Fake Mid-Leg Pullbacks (`Bar 0` broken by further extreme)**,
     2. **Big Runaway Trend Legs (top 33% swing height)** vs. **Tight Sideways Chop Legs (bottom 33% swing height)**,
     3. **Sharp Fast V-Turns (next confirmation in `<= 4` candles from `Bar 0`)** vs. **Slow Dragging Turns (`>= 10` candles)**,
     4. **Breakout Legs (`HH`/`LL` breaking prior pivot)** vs. **Inside / Counter-Swing Legs (`LH`/`HL`)**!
   - For EVERY market bucket, rank which exact 2-box patterns, mixed 3-to-5 box chains, P-vs-C overlaps, and mid-swing switches appear **most enriched** inside that bucket vs. the opposite bucket — AND **immediately print the matching strict FORWARD live win rate alongside every Backward hit** so any Backward-only false-alarm illusion is exposed immediately!

---

### Script 2 — `zz13_box_lab/stage3b_50_50_clue_autopsy.py`
When a box pattern (like `13-5 vs 13-6 ONLY Left Wall`, `Locked Near Corner`, `Locked Far Corner`, `All 4 Sides`, `Completely Inside`, `Mixed 3-Box Chain`, `P vs C Overlap`, or `Mid-Swing Disconnect`) is near 50/50 alone, find **WHAT EXTRA VISUAL CLUE** cleanly splits Wins from Losses (saving to `zz13_box_lab/runs/stage3b_autopsy.json`):

1. **Strictly Causal Extra Clues Tested (ZERO `FUT_*`, ZERO `B_*`, ZERO `Volume`, ZERO `A2..A4`, ZERO Arrows):**
   - **Candle Anatomy & Box-Wall Interaction:** Candle closing past `13-5` or `13-6` Near Price wall (both same-color AND opposite-color!), body size in normal candles, wick rejection, where candle sits relative to `[left_bar, right_bar]` time walls (before Left wall / inside box time / past Right wall).
   - **Box Geometry (Unit-Free):** `13-5` & `13-6` box height/width ratio vs. prior leg, inner-to-outer box size ratio (`13-6 height / 13-5 height`, `13-6 width / 13-5 width`), whether `13-5` Projection Box overlaps `13-5` Confirmed Box.
   - **Past Colored Zigzag 13 Legs (`p1..p6`):** Prior leg height vs. current leg height, whether current leg broke previous pivot (`HH/LL` vs `LH/HL`), consecutive swing expansion/contraction, double-pivot or forced-overflow origin.
   - **Mid-Swing State:** Number of `p0` extensions so far on this leg, whether a mid-swing box connect/disconnect already happened on this leg, bars since `Bar 0`.
   - **Market Context (100% Causal):** Session in Florida Time (Asia / London / NY), quiet vs. fast recent candles (5-bar vs. 50-bar normal candle size), giant spike candle flag.
2. **Two-Step Discovery With Exact Luck-Test Parity:**
   - **Step 1 (Detective Spotlight):** Run a shallow `LightGBM` + feature-importance / clue-credit screen (cross-validated strictly by chronological leg blocks!) strictly as a detective spotlight to identify which extra clues carry genuine signal.
   - **Step 2 (Human-Readable 1-Clue & 2-Clue Visual Split Search + `100×` Intact Leg-Block Re-Fitted Shuffle Parity):**
     - Search clean human-readable 1-clue and 2-clue splits on top of each core box pattern & top Backward-discovered chain (requiring `>= 15` unique legs AND delete-one-piece check so a 2-clue rule genuinely beats each single clue alone!).
     - Run **`100×` intact leg-block re-fitted shuffles** in parallel (`joblib`) using the **EXACT same search config (`assert REAL_CFG == SHUF_CFG`)**!
     - Report exact Wins/Losses, candles earlier, exact CADCHF pips saved, remaining profit room vs. stop distance back to `Bar 0`, chronological 1st-half vs. 2nd-half consistency (`Aug–Oct` vs. `Oct–Dec`), and **>= 2 WIN + >= 2 LOSS exact Florida Dates & Times**!

---

### Script 3 — `zz13_box_lab/stage3c_render_meaning_charts.py`
Render **5 crisp dark TradingView-style PNG charts** under `zz13_box_lab/charts/` (ZERO workspace HTMLs; visually inspect EVERY PNG via `view_file`!):
- **Mandatory Visual Standard on ALL Charts:**
  - Draw the **colored Zigzag 13 legs**, the **exact `Projection Box(es)` and `Confirmed Box(es)`** that existed at Signal Bar `t`, a crisp vertical **`SIGNAL BAR`** line, a gold star **`Bar 0` marker**, and exact **Florida Date & Time (`America/New_York`)** on every panel!
  - On Charts 4–7 (the 4 Win vs. Loss Learning Meaning charts), show side-by-side **REAL WIN (Left Panel)** vs. **REAL LOSS (Right Panel)** of the **EXACT SAME rule/pattern**, including the **next 10–15 future candles** to the right (lightly shaded `"AFTER SIGNAL"` zone with final Zigzag 13 confirmation marker), plain-English step-by-step rule bullets (using ONLY `Projection Box` / `Confirmed Box` + exact settings `13-5..13-9`), real Win/Loss counts, candles earlier, and exact CADCHF pips saved printed right on the chart!
- **The 5 Charts:**
  1. `chart2b_missing_5_pair_patterns_and_mixed_chain.png` — **6-Panel Visual Dictionary Completing ALL 9/9 Pair Patterns + Mixed 3-Box Chain:**
     - Panel (E): **ONLY Right Side Shared** (e.g. `13-6` vs `13-7` on `2026-09-03 10:30 AM EDT`),
     - Panel (F): **Locked Far Corner** (Right + Far Price, e.g. `13-5` vs `13-6`),
     - Panel (G): **Left + Right Shared Only** (Same Width, Different Prices, e.g. `13-5` vs `13-6`),
     - Panel (H): **3 Sides Shared — Left + Right + Nearest Price** (e.g. `13-6` vs `13-7` or `13-5` vs `13-6`),
     - Panel (I): **3 Sides Shared — Left + Right + Farthest Price** (e.g. `13-5` vs `13-6`),
     - Panel (J): **Mixed 3-Box Opposite-Wall Chain** (`13-5` & `13-6` locked on Near Corner while `13-6` & `13-7` locked on opposite Far Corner, e.g. `2026-09-03 02:30 AM EDT` or `2026-08-31 08:30 AM EDT`)!
  2. `chart4_stage3_only_left_win_vs_loss.png` — Real WIN vs. Real LOSS for **`13-5` & `13-6` Sharing ONLY Left Side** (the user's concrete example!).
  3. `chart5_stage3_mid_swing_switch_win_vs_loss.png` — Real WIN vs. Real LOSS for the strongest **Mid-Swing Box Connect / Disconnect** finding!
  4. `chart6_stage3_top_box_pattern_win_vs_loss.png` — Real WIN vs. Real LOSS for the **#1 strongest Box-Only pattern** found in Stage 3A (pair, mixed 3-box chain, same-wall stack, or Projection vs. Confirmed)!
  5. `chart7_stage3_50_50_split_autopsy.png` — Real WIN vs. Real LOSS showing the **cleanest Extra-Clue Split** that survived the `100×` leg-block shuffle test!

---

### Script 4 — `zz13_box_lab/verify_stage3_gate.py` + Auto-Generated `bridge/TO_AUDITOR_002_BOX_MEANINGS.md`
1. Hostile verification gate (`verify_stage3_gate.py`) inspecting live scripts, JSONs, and charts to assert:
   - `0` banned columns (`B_*`, `Volume`, `A2..A4`, `*_Med`),
   - `0` `FUT_*` columns inside any extra-clue input matrix,
   - `assert REAL_CFG == SHUF_CFG` verified in code & receipt,
   - `0` `np.argsort` calls (AST/regex check on `stage3*.py`),
   - Last incomplete leg `#286` excluded (`NaN`) from all swing-outcome metrics,
   - Every reported pattern/chain/split includes BOTH Win & Loss Florida dates, candles earlier, and CADCHF pips saved,
   - All **5** new PNG charts (`chart2b`, `chart4`, `chart5`, `chart6`, `chart7`) exist, non-empty, and visually verified!
2. Auto-generate **`bridge/TO_AUDITOR_002_BOX_MEANINGS.md`** strictly from `stage3a_meanings.json`, `stage3b_autopsy.json`, `stage3_charts_meta.json`, and `stage3_verify_receipt.json` (zero hand-typed numbers!), including `## BUILDER AUDIT & PUSHBACK`.
3. `git pull --rebase origin main && git push origin main` (never commit `__pycache__/` or huge parquet caches).
