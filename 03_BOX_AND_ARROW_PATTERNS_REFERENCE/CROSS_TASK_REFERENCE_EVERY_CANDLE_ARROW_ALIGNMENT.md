# CROSS-TASK REFERENCE NOTE — Every-Candle Arrow & Left-Side Alignment Lab

> **IMPORTANT — DO NOT CONFUSE THIS WITH YOUR CURRENT TASK!**
> This note comes from a **separate research project** stored in `HPM_ARROW_ALIGNMENT_MASTER/` (`Every-Candle Mode`: detecting when the Dynamic Projection Arrow tip or Dynamic Box Left Side aligns within `0–2` candles of the leg's final candle).
> It is shared here purely because **two verified assets and four verified chart-physics observations** may also be useful to your task if you choose to test them independently!

---

## 1. New Verified FIXED CADCHF CSV Available (Old `7,499`-Bar CSV Untouched!)

- **Location:** `HPM_MASTER/02_DATA_CSVS/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv`
- **Specs:** `3,321` candles (`Aug 27, 2026 2:30 PM EDT` → `Dec 3, 2026 12:00 AM EST`, `~286` completed Zigzag 13 legs).
- **Verified Integrity:**
  - `100%` identical OHLC and **`0.00000000` maximum difference** on `13-2` through `13-8` across all `3,276` overlapping candles with the older `7,499`-bar CSV.
  - **`13-9` is now 100% working** (`460` confirmed / `525` dynamic bars populated).
  - **Real non-zero Volume is populated on all `3,321 / 3,321` bars** (`min = 1`, `median = 1,595`, `max = 22,913`).
- **Caution:** The older `7,499`-bar CSV (`FX_CADCHF_30m_merged_16settings_7499bars.csv`) was left `100%` untouched. Note that this `3,321`-bar file overlaps the newest half of CADCHF (which is the `SEALED_BLIND_EXAM` for `zz13_reversal_lab`—do **not** break `zz13_reversal_lab`'s blind lock if you are working on that task!).

---

## 2. Verified Physics Observations From Single-Pivot Deep Microscope (CADCHF 30m, Mon Nov 30, 2026 — `7:00 AM` Low → `11:00 AM` High)

*Reminder: These come from ONE benchmark pivot so far (hypothesis generation only, NOT multi-pivot proof yet!).*

1. **Volume Brick-Wall Density (`Pips Moved per 1,000 Volume`) & Volume Effort-to-Result (`New Leg Height per 1,000 Volume`):**
   - At `9:00 AM` (clean trend glide, peak pace `8.65` pips/bar): Volume `3,791` produced `3.35` pips per `1,000` volume and `+2.45` new leg pips per `1,000` volume.
   - At `9:30 AM` (first slowdown + `55.4%` upper rejection wick + peak `6.19×` 13-bar ATR stretch): Volume jumped `+58%` to the **leg's highest spike (`5,977`, `1.94×` 13-bar average)** while the candle shrank in half to `7.4` pips (`1.24` pips per `1,000` volume — lowest of the entire leg!), signaling heavy absorption into a hidden wall.
2. **Every-Candle "Box Shrinks in Height While Growing Wider" Divergence:**
   - Only visible when `Update Projection Every Bar = ON` (`Candle (Same as Price Source)`). On `10:00 AM` (first non-extreme red candle), all `7/7` non-singleton dynamic boxes (`13-2..13-8`) shrank in height (`-5.9%` to `-6.5%`) while growing wider (`+1` to `+9` candles) at the exact moment `6/8` left sides (`13-2..13-7`) locked dead-on `11:00 AM` and `13-6` overtook its own confirmed box in width (`10` vs `9` bars).
3. **Straight-Line Efficiency (`Net Leg Height ÷ Sum of All Candle Ranges Since Pivot Start`):**
   - Decayed cleanly step-by-step straight into the final top: `86.3%` (`8:30 AM`) → `82.4%` (`9:00 AM`) → `78.7%` (`9:30 AM`) → `58.7%` (`10:00 AM`) → `49.9%` (`10:30 AM`, crosses below `50%`) → `45.0%` (`11:00 AM` final high) → `33.6%` (`11:30 AM`).
4. **Full `64`-Pair Cross-Setting Spatial Sizing (`P_i` vs DIFFERENT `C_j`):**
   - On `9:00 AM`, `P(13-6)`'s Right Side sat inside `C(13-7)` and `C(13-8)` and matched their width (`7` vs `7` bars) for the first time.
   - On `9:30 AM`, cross-setting "Dynamic Left Side inside a DIFFERENT Confirmed Box AND wider" jumped from `1` pair to `17` pairs in a single candle (`P(13-2..13-6)` entering `C(13-6..13-8)`), at the exact same moment `13-9` (singleton `0.494`) landed dead-on `11:00 AM`.

For complete scripts, ledgers, and audit guides, see `HPM_ARROW_ALIGNMENT_MASTER/00_MASTER_HANDOFF_AND_AUDIT_GUIDE.md`.
