#!/usr/bin/env python3
"""
Stage 1 — Exact Bar-by-Bar 4-Edge Box & Future Teacher Engine (Pure Zigzag 13, 13-5..13-9 ONLY).

Strictly separates:
  1) LIVE CAUSAL BLOCK (0.0 future leakage — verified by 8-cut future-scramble proof)
  2) FULL-CHART TEACHER BLOCK (FUT_* columns — strictly for Stage 3 learning)

Hard locks:
  - Target CSV: 02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv
  - ZERO Zigzag 3 (B_*), ZERO Volume, ZERO 13-2..13-4 (A2..A4), ZERO Arrows (*_Med)
  - Exact Pine math.round_to_mintick (half-away-from-zero to 0.00001 ticks)
  - Exact 0-gap integer tick & integer bar equality ONLY
"""

import json
import math
import os
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(
    REPO_ROOT,
    "02_DATA_CSV",
    "FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv",
)
OUT_CACHE = os.path.join(
    REPO_ROOT, "zz13_box_lab", "cache", "stage1_cadchf_3321_boxes_and_teacher.parquet"
)
OUT_RECEIPT = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage1_receipt.json")

TV_BAR_OFFSET = 8119
TICK_SCALE = 100000  # CADCHF mintick = 0.00001
PIPS_PER_TICK = 0.1  # 1 pip = 0.00010 = 10 ticks
SETTINGS = [5, 6, 7, 8, 9]
PAIRS = [(i, j) for idx_i, i in enumerate(SETTINGS) for j in SETTINGS[idx_i + 1 :]]

BANNED_SUBSTRINGS = (
    "B_Dir_EventCode",
    "B_StartPivotBar",
    "B_Swing_",
    "B_Candle_",
    "B_PrevLeg_",
    "Volume",
    "A2_",
    "A3_",
    "A4_",
    "_Med",
)

MANDATORY_COLS = [
    "time",
    "open",
    "high",
    "low",
    "close",
    "dt_edt",
    "A_Dir_EventCode",
    "A_StartPivotBar",
    "A_Swing_H",
    "A_Swing_W",
    "A_Candle_H",
    "A_Candle_W",
    "A_PrevLeg_H",
    "A_PrevLeg_W",
] + [
    f"A{k}_{bt}_{mm}"
    for k in SETTINGS
    for bt in ("C", "P")
    for mm in ("Max", "Min")
]


def pine_round_tick(raw_ticks: float) -> int:
    """Exact Pine math.round_to_mintick for positive prices: half-away-from-zero."""
    if raw_ticks >= 0:
        return int(math.floor(raw_ticks + 0.5))
    return -int(math.floor(-raw_ticks + 0.5))


def pine_bar_proj(curr_bar: int, last_bar: int, ratio: float) -> int:
    """Exact Pine: int(currentBar + ratio * (currentBar - lastBar)) + 1."""
    return int(curr_bar + ratio * (curr_bar - last_bar)) + 1


def popcount4(mask: int) -> int:
    return bin(mask).count("1") if mask >= 0 else -1


def classify_pair_transition(prev_mask: int, curr_mask: int, same_leg: bool) -> str:
    if not same_leg:
        return "NEW_LEG"
    if prev_mask < 0 and curr_mask < 0:
        return "STILL_INACTIVE"
    if prev_mask < 0 and curr_mask >= 0:
        return "PAIR_APPEARED"
    if prev_mask >= 0 and curr_mask < 0:
        return "PAIR_VANISHED"
    if prev_mask == curr_mask:
        return "SAME_LOCK_HOLD"
    if prev_mask == 0 and curr_mask > 0:
        return "MID_SWING_CONNECT"
    if prev_mask > 0 and curr_mask == 0:
        return "MID_SWING_DISCONNECT"
    p_cnt = popcount4(prev_mask)
    c_cnt = popcount4(curr_mask)
    if c_cnt > p_cnt:
        return "LOCK_UPGRADE"
    if c_cnt < p_cnt:
        return "LOCK_DOWNGRADE"
    return "LOCK_SWAP"


def load_and_sanitize_raw(csv_path: str = CSV_PATH) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    for col in MANDATORY_COLS:
        assert col in df.columns, f"Missing mandatory column: {col}"
    # Strictly drop all banned columns immediately
    keep_cols = [c for c in MANDATORY_COLS]
    clean_df = df[keep_cols].copy()
    for c in clean_df.columns:
        for b in BANNED_SUBSTRINGS:
            assert b not in c, f"Banned column leaked into sanitized frame: {c}"
    return clean_df


def compute_live_causal_block(raw_df: pd.DataFrame):
    """
    Purely causal bar-by-bar computation.
    Every value at row t depends ONLY on rows 0..t of raw_df.
    """
    n = len(raw_df)
    ny_tz = ZoneInfo("America/New_York")

    # Verify exact TradingView bar index offset
    row_idx = np.arange(n, dtype=np.int64)
    tv_bar = row_idx + TV_BAR_OFFSET
    sb = raw_df["A_StartPivotBar"].values.astype(np.int64)
    cw = raw_df["A_Candle_W"].values.astype(np.int64)
    assert np.all(sb + cw == tv_bar), "TV bar offset 8119 invariant violated!"

    # Exact integer ticks for OHLC and heights (using Pine half-away-from-zero)
    open_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["open"].values], dtype=np.int64)
    high_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["high"].values], dtype=np.int64)
    low_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["low"].values], dtype=np.int64)
    close_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["close"].values], dtype=np.int64)

    ch_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["A_Candle_H"].values], dtype=np.int64)
    sh_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["A_Swing_H"].values], dtype=np.int64)
    ph_t = np.array([pine_round_tick(v * TICK_SCALE) for v in raw_df["A_PrevLeg_H"].values], dtype=np.int64)

    sw = raw_df["A_Swing_W"].values.astype(np.int64)
    pw = raw_df["A_PrevLeg_W"].values.astype(np.int64)
    ev_raw = raw_df["A_Dir_EventCode"].values.astype(np.float64)
    leg_dir = np.where(ev_raw > 0, 1, -1).astype(np.int8)
    ev_sub = np.round(np.abs(ev_raw) - 1.0, 1)  # 0.0, 0.1, 0.2, 0.3, 0.4

    # Reconstruct exact p1, p0, p2 ticks & bars (handles warmup rows 0..14 cleanly)
    p1_bar = sb.copy()
    p0_bar = p1_bar + sw
    p2_bar = p1_bar - pw

    p1_t = np.where(leg_dir > 0, high_t - ch_t, low_t + ch_t).astype(np.int64)
    p0_t = (p1_t + leg_dir * sh_t).astype(np.int64)
    p2_t = (p1_t + leg_dir * ph_t).astype(np.int64)

    # Assert 0 pivot tick mismatches on rows 15..n-1
    p1_row = p1_bar - TV_BAR_OFFSET
    p0_row = p0_bar - TV_BAR_OFFSET
    p2_row = p2_bar - TV_BAR_OFFSET
    pivot_mismatches = {"p1": 0, "p0": 0, "p2": 0}
    for i in range(15, n):
        if p1_row[i] >= 0:
            exp = low_t[p1_row[i]] if leg_dir[i] > 0 else high_t[p1_row[i]]
            if p1_t[i] != exp:
                pivot_mismatches["p1"] += 1
        if p0_row[i] >= 0:
            exp = high_t[p0_row[i]] if leg_dir[i] > 0 else low_t[p0_row[i]]
            if p0_t[i] != exp:
                pivot_mismatches["p0"] += 1
        if p2_row[i] >= 0:
            exp = high_t[p2_row[i]] if leg_dir[i] > 0 else low_t[p2_row[i]]
            if p2_t[i] != exp:
                pivot_mismatches["p2"] += 1
    assert sum(pivot_mismatches.values()) == 0, f"Pivot tick mismatch: {pivot_mismatches}"

    # True leg_id: increments when A_StartPivotBar changes OR leg_dir flips (catches 4 double-pivot flips!)
    leg_id = np.zeros(n, dtype=np.int32)
    same_leg_as_prev = np.zeros(n, dtype=np.int8)
    double_pivot_same_sb_rows = []
    for i in range(1, n):
        if p1_bar[i] != p1_bar[i - 1] or leg_dir[i] != leg_dir[i - 1]:
            leg_id[i] = leg_id[i - 1] + 1
            same_leg_as_prev[i] = 0
            if p1_bar[i] == p1_bar[i - 1] and leg_dir[i] != leg_dir[i - 1]:
                double_pivot_same_sb_rows.append(int(i))
        else:
            leg_id[i] = leg_id[i - 1]
            same_leg_as_prev[i] = 1

    # Florida NY timestamp
    dt_ny = [
        datetime.fromtimestamp(int(ts), tz=timezone.utc)
        .astimezone(ny_tz)
        .strftime("%Y-%m-%d %I:%M %p %Z")
        for ts in raw_df["time"].values
    ]

    # Causal ATR(14) in pips (simple 14-bar moving average of True Range, causal)
    tr_t = np.zeros(n, dtype=np.float64)
    tr_t[0] = float(high_t[0] - low_t[0])
    for i in range(1, n):
        tr_t[i] = float(
            max(
                high_t[i] - low_t[i],
                abs(high_t[i] - close_t[i - 1]),
                abs(low_t[i] - close_t[i - 1]),
            )
        )
    atr14_pips = pd.Series(tr_t * PIPS_PER_TICK).rolling(14, min_periods=1).mean().values

    # Causal prior Zigzag 13 pivot stack p0..p10
    # At each bar, confirmed_pivots holds [p1, p2, p3, ...] where each entry is (bar, tick, pivot_dir)
    # pivot_dir = -1 for a Low pivot (start of an UP leg), +1 for a High pivot (start of a DOWN leg)
    max_p = 10
    piv_bar_arr = {m: np.full(n, -1, dtype=np.int64) for m in range(max_p + 1)}
    piv_tick_arr = {m: np.full(n, -1, dtype=np.int64) for m in range(max_p + 1)}
    piv_dir_arr = {m: np.full(n, 0, dtype=np.int8) for m in range(max_p + 1)}
    piv_type_arr = {m: np.full(n, "", dtype=object) for m in range(max_p + 1)}

    # Seed at t=0 with p1 and p2
    confirmed_stack = [
        (int(p1_bar[0]), int(p1_t[0]), int(-leg_dir[0])),
        (int(p2_bar[0]), int(p2_t[0]), int(leg_dir[0])),
    ]
    stack_p2_mismatches = 0
    for i in range(n):
        if i > 0 and leg_id[i] != leg_id[i - 1]:
            # New leg confirmed: push new p1 onto front of confirmed_stack
            confirmed_stack.insert(0, (int(p1_bar[i]), int(p1_t[i]), int(-leg_dir[i])))
            if len(confirmed_stack) > max_p + 2:
                confirmed_stack = confirmed_stack[: max_p + 2]
            # Verify p2 matches CSV A_PrevLeg_W / A_PrevLeg_H
            if confirmed_stack[1][0] != int(p2_bar[i]) or confirmed_stack[1][1] != int(p2_t[i]):
                stack_p2_mismatches += 1
        # p0 is live unconfirmed extreme
        full_stack = [(int(p0_bar[i]), int(p0_t[i]), int(leg_dir[i]))] + confirmed_stack
        for m in range(min(len(full_stack), max_p + 1)):
            b_m, t_m, d_m = full_stack[m]
            piv_bar_arr[m][i] = b_m
            piv_tick_arr[m][i] = t_m
            piv_dir_arr[m][i] = d_m
            # HH/HL/LH/LL compared to same-side pivot m+2
            if m + 2 < len(full_stack):
                prev_same_t = full_stack[m + 2][1]
                if d_m > 0:  # High pivot
                    piv_type_arr[m][i] = "HH" if t_m > prev_same_t else ("LH" if t_m < prev_same_t else "EH")
                else:  # Low pivot
                    piv_type_arr[m][i] = "HL" if t_m > prev_same_t else ("LL" if t_m < prev_same_t else "EL")
            else:
                piv_type_arr[m][i] = "NA"

    assert stack_p2_mismatches == 0, f"Causal pivot stack p2 mismatch: {stack_p2_mismatches}"

    # Build base columns dict
    cols = {
        "row_idx": row_idx,
        "tv_bar_index": tv_bar,
        "time": raw_df["time"].values.astype(np.int64),
        "dt_ny": dt_ny,
        "open_tick": open_t,
        "high_tick": high_t,
        "low_tick": low_t,
        "close_tick": close_t,
        "open": open_t / TICK_SCALE,
        "high": high_t / TICK_SCALE,
        "low": low_t / TICK_SCALE,
        "close": close_t / TICK_SCALE,
        "leg_id": leg_id,
        "same_leg_as_prev": same_leg_as_prev,
        "leg_dir": leg_dir,
        "A_Dir_EventCode": ev_raw,
        "ev_sub": ev_sub,
        "A_StartPivotBar": p1_bar,
        "p0_bar": p0_bar,
        "p0_tick": p0_t,
        "p0_price": p0_t / TICK_SCALE,
        "p1_bar": p1_bar,
        "p1_tick": p1_t,
        "p1_price": p1_t / TICK_SCALE,
        "p2_bar": p2_bar,
        "p2_tick": p2_t,
        "p2_price": p2_t / TICK_SCALE,
        "A_Swing_W": sw,
        "A_Swing_H_pips": sh_t * PIPS_PER_TICK,
        "A_PrevLeg_W": pw,
        "A_PrevLeg_H_pips": ph_t * PIPS_PER_TICK,
        "bars_since_p1": tv_bar - p1_bar,
        "bars_since_p0": tv_bar - p0_bar,
        "p0_extended": ((np.abs(ev_raw) == 1.1) & (same_leg_as_prev == 1)).astype(np.int8),
        # Current candle anatomy
        "body_pips": np.abs(close_t - open_t) * PIPS_PER_TICK,
        "upper_wick_pips": (high_t - np.maximum(open_t, close_t)) * PIPS_PER_TICK,
        "lower_wick_pips": (np.minimum(open_t, close_t) - low_t) * PIPS_PER_TICK,
        "range_pips": (high_t - low_t) * PIPS_PER_TICK,
        "is_bull_candle": (close_t > open_t).astype(np.int8),
        "is_bear_candle": (close_t < open_t).astype(np.int8),
        "atr14_pips": atr14_pips,
        "candle_range_over_atr14": np.where(atr14_pips > 0, ((high_t - low_t) * PIPS_PER_TICK) / atr14_pips, 0.0),
    }

    # Add prior pivots p3..p10 (p0..p2 already included above, plus add types for p0..p10)
    for m in range(max_p + 1):
        cols[f"piv_p{m}_type"] = piv_type_arr[m]
        if m >= 3:
            cols[f"piv_p{m}_bar"] = piv_bar_arr[m]
            cols[f"piv_p{m}_tick"] = piv_tick_arr[m]
            cols[f"piv_p{m}_dir"] = piv_dir_arr[m]

    # Compute exact 4-edge boxes for 3 families: P_ORIG, C_STAT, P_EBAR
    # Anchor definitions:
    #   P_ORIG: last=(p1_bar, p1_t), curr=(p0_bar, p0_t), ratio=A{k}_P
    #   C_STAT: last=(p2_bar, p2_t), curr=(p1_bar, p1_t), ratio=A{k}_C
    #   P_EBAR: last=(p1_bar, p1_t), curr=(tv_bar, high_t if leg_dir>0 else low_t), ratio=A{k}_P
    ebar_curr_t = np.where(leg_dir > 0, high_t, low_t).astype(np.int64)

    family_specs = {
        "P_ORIG": ("P", p1_bar, p1_t, p0_bar, p0_t),
        "C_STAT": ("C", p2_bar, p2_t, p1_bar, p1_t),
        "P_EBAR": ("P", p1_bar, p1_t, tv_bar, ebar_curr_t),
    }

    # Store arrays in memory for fast pair mask & transition computation
    box_cache = {}
    banker_vs_pine_diffs = {fam: 0 for fam in family_specs}

    for fam, (rtype, l_bar, l_tick, c_bar, c_tick) in family_specs.items():
        box_cache[fam] = {}
        for k in SETTINGS:
            r_min = raw_df[f"A{k}_{rtype}_Min"].values.astype(np.float64)
            r_max = raw_df[f"A{k}_{rtype}_Max"].values.astype(np.float64)

            is_act = (~np.isnan(r_min)) & (~np.isnan(r_max))
            left_b = np.full(n, -1, dtype=np.int64)
            right_b = np.full(n, -1, dtype=np.int64)
            near_t = np.full(n, -1, dtype=np.int64)
            far_t = np.full(n, -1, dtype=np.int64)
            top_t = np.full(n, -1, dtype=np.int64)
            bot_t = np.full(n, -1, dtype=np.int64)
            w_bars = np.full(n, -1, dtype=np.int64)
            h_ticks = np.full(n, -1, dtype=np.int64)
            is_pt = np.zeros(n, dtype=np.int8)
            is_zw = np.zeros(n, dtype=np.int8)

            # Candle-box interaction (for P_ORIG and C_STAT)
            time_pos = np.full(n, -9, dtype=np.int8)
            price_pos = np.full(n, -9, dtype=np.int8)
            pierce_near = np.zeros(n, dtype=np.int8)
            close_past_near = np.zeros(n, dtype=np.int8)
            pierce_far = np.zeros(n, dtype=np.int8)
            close_past_far = np.zeros(n, dtype=np.int8)

            # Mid-swing per-setting transition flags (same leg_id)
            rmin_chg = np.zeros(n, dtype=np.int8)
            rmax_chg = np.zeros(n, dtype=np.int8)
            box_app = np.zeros(n, dtype=np.int8)
            box_van = np.zeros(n, dtype=np.int8)

            for i in range(n):
                if is_act[i]:
                    rmn = r_min[i]
                    rmx = r_max[i]
                    lb = pine_bar_proj(int(c_bar[i]), int(l_bar[i]), rmn)
                    rb = pine_bar_proj(int(c_bar[i]), int(l_bar[i]), rmx)
                    raw_nt = float(c_tick[i]) - float(c_tick[i] - l_tick[i]) * rmn
                    raw_ft = float(c_tick[i]) - float(c_tick[i] - l_tick[i]) * rmx
                    nt = pine_round_tick(raw_nt)
                    ft = pine_round_tick(raw_ft)

                    # Track Python banker's rounding diffs for audit reporting
                    if int(round(raw_nt)) != nt:
                        banker_vs_pine_diffs[fam] += 1
                    if int(round(raw_ft)) != ft:
                        banker_vs_pine_diffs[fam] += 1

                    left_b[i] = lb
                    right_b[i] = rb
                    near_t[i] = nt
                    far_t[i] = ft
                    top_t[i] = max(nt, ft)
                    bot_t[i] = min(nt, ft)
                    w_bars[i] = rb - lb
                    h_ticks[i] = abs(nt - ft)
                    is_pt[i] = 1 if rmn == rmx else 0
                    is_zw[i] = 1 if lb == rb else 0

                    # Candle t vs box interaction
                    tb = int(tv_bar[i])
                    time_pos[i] = -1 if tb < lb else (1 if tb > rb else 0)
                    # Price position relative to [bot_t, top_t]
                    if low_t[i] > top_t[i]:
                        price_pos[i] = 1
                    elif high_t[i] < bot_t[i]:
                        price_pos[i] = -1
                    else:
                        price_pos[i] = 0

                    # Directional pierce/close past near/far wall
                    # Box projects from c_tick toward l_tick:
                    # If c_tick > l_tick (projects DOWN): near >= far; crossing means going <= near or <= far
                    # If c_tick < l_tick (projects UP): near <= far; crossing means going >= near or >= far
                    proj_down = (c_tick[i] > l_tick[i])
                    if proj_down:
                        pierce_near[i] = 1 if low_t[i] <= nt else 0
                        close_past_near[i] = 1 if close_t[i] <= nt else 0
                        pierce_far[i] = 1 if low_t[i] <= ft else 0
                        close_past_far[i] = 1 if close_t[i] <= ft else 0
                    else:
                        pierce_near[i] = 1 if high_t[i] >= nt else 0
                        close_past_near[i] = 1 if close_t[i] >= nt else 0
                        pierce_far[i] = 1 if high_t[i] >= ft else 0
                        close_past_far[i] = 1 if close_t[i] >= ft else 0

                if i > 0 and same_leg_as_prev[i] == 1:
                    if (not is_act[i - 1]) and is_act[i]:
                        box_app[i] = 1
                    elif is_act[i - 1] and (not is_act[i]):
                        box_van[i] = 1
                    elif is_act[i - 1] and is_act[i]:
                        if r_min[i] != r_min[i - 1]:
                            rmin_chg[i] = 1
                        if r_max[i] != r_max[i - 1]:
                            rmax_chg[i] = 1

            prefix = f"{fam}_A{k}"
            cols[f"{prefix}_rmin"] = r_min
            cols[f"{prefix}_rmax"] = r_max
            cols[f"{prefix}_active"] = is_act.astype(np.int8)
            cols[f"{prefix}_is_point"] = is_pt
            cols[f"{prefix}_is_zero_w"] = is_zw
            cols[f"{prefix}_left_bar"] = left_b
            cols[f"{prefix}_right_bar"] = right_b
            cols[f"{prefix}_near_tick"] = near_t
            cols[f"{prefix}_far_tick"] = far_t
            cols[f"{prefix}_top_tick"] = top_t
            cols[f"{prefix}_bottom_tick"] = bot_t
            cols[f"{prefix}_near_price"] = np.where(is_act, near_t / TICK_SCALE, np.nan)
            cols[f"{prefix}_far_price"] = np.where(is_act, far_t / TICK_SCALE, np.nan)
            cols[f"{prefix}_top_price"] = np.where(is_act, top_t / TICK_SCALE, np.nan)
            cols[f"{prefix}_bottom_price"] = np.where(is_act, bot_t / TICK_SCALE, np.nan)
            cols[f"{prefix}_width_bars"] = w_bars
            cols[f"{prefix}_height_ticks"] = h_ticks
            cols[f"{prefix}_height_pips"] = np.where(is_act, h_ticks * PIPS_PER_TICK, np.nan)

            if fam in ("P_ORIG", "C_STAT"):
                cols[f"{prefix}_candle_time_pos"] = time_pos
                cols[f"{prefix}_candle_price_pos"] = price_pos
                cols[f"{prefix}_pierce_near"] = pierce_near
                cols[f"{prefix}_close_past_near"] = close_past_near
                cols[f"{prefix}_pierce_far"] = pierce_far
                cols[f"{prefix}_close_past_far"] = close_past_far

            if fam in ("P_ORIG", "P_EBAR"):
                cols[f"{prefix}_rmin_changed"] = rmin_chg
                cols[f"{prefix}_rmax_changed"] = rmax_chg
                cols[f"{prefix}_ratio_changed"] = ((rmin_chg == 1) | (rmax_chg == 1)).astype(np.int8)
                cols[f"{prefix}_box_appeared"] = box_app
                cols[f"{prefix}_box_vanished"] = box_van

            box_cache[fam][k] = {
                "act": is_act,
                "lb": left_b,
                "rb": right_b,
                "nt": near_t,
                "ft": far_t,
                "tt": top_t,
                "bt": bot_t,
                "pt": is_pt,
            }

    # Exact 4-edge bitmasks + mid-swing pair transitions for all 10 pairs across all 3 families
    # Bitmask: bit3 (8)=Left, bit2 (4)=Right, bit1 (2)=NearPrice, bit0 (1)=FarPrice; -1 if either inactive
    for fam in family_specs:
        for i_s, j_s in PAIRS:
            bi = box_cache[fam][i_s]
            bj = box_cache[fam][j_s]
            both_act = bi["act"] & bj["act"]
            mask = np.full(n, -1, dtype=np.int8)
            eq_l = (bi["lb"] == bj["lb"]).astype(np.int8)
            eq_r = (bi["rb"] == bj["rb"]).astype(np.int8)
            eq_n = (bi["nt"] == bj["nt"]).astype(np.int8)
            eq_f = (bi["ft"] == bj["ft"]).astype(np.int8)
            mask[both_act] = (
                (eq_l[both_act] << 3)
                | (eq_r[both_act] << 2)
                | (eq_n[both_act] << 1)
                | eq_f[both_act]
            )
            prev_mask = np.full(n, -1, dtype=np.int8)
            trans = np.empty(n, dtype=object)
            trans[0] = "NEW_LEG"
            for t in range(1, n):
                if same_leg_as_prev[t] == 1:
                    prev_mask[t] = mask[t - 1]
                    trans[t] = classify_pair_transition(int(mask[t - 1]), int(mask[t]), True)
                else:
                    prev_mask[t] = -1
                    trans[t] = "NEW_LEG"
            cols[f"{fam}_pair_{i_s}_{j_s}_mask"] = mask
            cols[f"{fam}_pair_{i_s}_{j_s}_prev_mask"] = prev_mask
            cols[f"{fam}_pair_{i_s}_{j_s}_trans"] = trans

    live_df = pd.DataFrame(cols)
    meta = {
        "n_rows": int(n),
        "unique_start_pivot_bars": int(raw_df["A_StartPivotBar"].nunique()),
        "true_distinct_legs": int(leg_id[-1] + 1),
        "double_pivot_same_sb_rows": double_pivot_same_sb_rows,
        "pivot_tick_mismatches_rows_15_to_end": pivot_mismatches,
        "causal_pivot_stack_p2_mismatches": int(stack_p2_mismatches),
        "banker_vs_pine_round_1tick_diffs": banker_vs_pine_diffs,
        "live_causal_col_count": int(len(live_df.columns)),
    }
    return live_df, meta


def compute_future_teacher_block(live_df: pd.DataFrame) -> pd.DataFrame:
    """
    Strictly separated Future Teacher Block (FUT_* prefix ONLY).
    Never used as causal input; built for Stage 3 learning.
    """
    n = len(live_df)
    close_t = live_df["close_tick"].values
    high_t = live_df["high_tick"].values
    low_t = live_df["low_tick"].values
    leg_id = live_df["leg_id"].values
    leg_dir = live_df["leg_dir"].values
    p0_bar = live_df["p0_bar"].values
    p0_t = live_df["p0_tick"].values
    tv_bar = live_df["tv_bar_index"].values
    atr14 = live_df["atr14_pips"].values

    fut = {}

    # 1) Future candle moves at horizons 1, 2, 3, 5, 10, 20 (in reversal direction = -leg_dir)
    for h in (1, 2, 3, 5, 10, 20):
        move_pips = np.full(n, np.nan, dtype=np.float64)
        move_atr = np.full(n, np.nan, dtype=np.float64)
        mfe_pips = np.full(n, np.nan, dtype=np.float64)
        mae_pips = np.full(n, np.nan, dtype=np.float64)
        for i in range(n - h):
            rev_dir = -int(leg_dir[i])
            diff = rev_dir * (close_t[i + h] - close_t[i]) * PIPS_PER_TICK
            move_pips[i] = diff
            move_atr[i] = diff / atr14[i] if atr14[i] > 0 else np.nan
            win_hi = high_t[i + 1 : i + h + 1]
            win_lo = low_t[i + 1 : i + h + 1]
            if rev_dir > 0:
                mfe_pips[i] = max(0.0, float(np.max(win_hi) - close_t[i]) * PIPS_PER_TICK)
                mae_pips[i] = max(0.0, float(close_t[i] - np.min(win_lo)) * PIPS_PER_TICK)
            else:
                mfe_pips[i] = max(0.0, float(close_t[i] - np.min(win_lo)) * PIPS_PER_TICK)
                mae_pips[i] = max(0.0, float(np.max(win_hi) - close_t[i]) * PIPS_PER_TICK)
        fut[f"FUT_rev_move_pips_{h}"] = move_pips
        fut[f"FUT_rev_move_atr14_{h}"] = move_atr
        fut[f"FUT_rev_mfe_pips_{h}"] = mfe_pips
        fut[f"FUT_rev_mae_pips_{h}"] = mae_pips

    # 2) Future Zigzag 13 Swing Outcome (last incomplete leg cleanly NaN)
    max_leg = int(leg_id[-1])
    leg_start_row = {}
    leg_end_row = {}
    for lid in range(max_leg + 1):
        idxs = np.where(leg_id == lid)[0]
        leg_start_row[lid] = int(idxs[0])
        leg_end_row[lid] = int(idxs[-1])

    p0_is_final = np.full(n, np.nan, dtype=np.float64)
    conf_row_arr = np.full(n, np.nan, dtype=np.float64)
    conf_tv_bar = np.full(n, np.nan, dtype=np.float64)
    candles_earlier = np.full(n, np.nan, dtype=np.float64)
    pips_saved = np.full(n, np.nan, dtype=np.float64)
    stop_dist_p0 = np.abs(p0_t - close_t) * PIPS_PER_TICK
    rem_profit_room = np.full(n, np.nan, dtype=np.float64)

    for lid in range(max_leg):  # exclude last incomplete leg (max_leg)
        s_r = leg_start_row[lid]
        e_r = leg_end_row[lid]
        c_r = leg_start_row[lid + 1]  # confirmation bar of the reversal (start of next leg)
        final_p0_b = p0_bar[e_r]
        final_p0_t = p0_t[e_r]
        # Next completed leg's final pivot (only if lid + 1 < max_leg)
        has_next_completed = (lid + 1) < max_leg
        next_final_t = p0_t[leg_end_row[lid + 1]] if has_next_completed else None

        for i in range(s_r, e_r + 1):
            p0_is_final[i] = 1.0 if (p0_bar[i] == final_p0_b and p0_t[i] == final_p0_t) else 0.0
            conf_row_arr[i] = float(c_r)
            conf_tv_bar[i] = float(tv_bar[c_r])
            candles_earlier[i] = float(c_r - i)
            rev_dir = -int(leg_dir[i])
            pips_saved[i] = rev_dir * (close_t[c_r] - close_t[i]) * PIPS_PER_TICK
            if has_next_completed:
                rem_profit_room[i] = rev_dir * (next_final_t - close_t[i]) * PIPS_PER_TICK

    fut["FUT_p0_is_final_pivot"] = p0_is_final
    fut["FUT_conf_row"] = conf_row_arr
    fut["FUT_conf_tv_bar"] = conf_tv_bar
    fut["FUT_candles_earlier"] = candles_earlier
    fut["FUT_pips_saved_vs_conf"] = pips_saved
    fut["FUT_stop_dist_p0_pips"] = stop_dist_p0
    fut["FUT_rem_profit_room_pips"] = rem_profit_room

    # 3) Future P_ORIG box-wall hits before the next leg completes (or end of current + next leg)
    # Specifically check from t+1 through the end of the NEXT leg (or end of current leg if it extends)
    # Wait: a P_ORIG box projects the NEXT leg (the reversal after p0), so checking from t+1 through
    # leg_end_row[lid + 1] (if lid + 1 <= max_leg) captures whether price hits the projected reversal box!
    for k in SETTINGS:
        act = live_df[f"P_ORIG_A{k}_active"].values
        lb = live_df[f"P_ORIG_A{k}_left_bar"].values
        rb = live_df[f"P_ORIG_A{k}_right_bar"].values
        nt = live_df[f"P_ORIG_A{k}_near_tick"].values
        ft = live_df[f"P_ORIG_A{k}_far_tick"].values

        hit_n = np.full(n, np.nan, dtype=np.float64)
        bars_n = np.full(n, np.nan, dtype=np.float64)
        cp_n = np.full(n, np.nan, dtype=np.float64)
        hit_f = np.full(n, np.nan, dtype=np.float64)
        bars_f = np.full(n, np.nan, dtype=np.float64)
        cp_f = np.full(n, np.nan, dtype=np.float64)
        reach_l = np.full(n, np.nan, dtype=np.float64)
        reach_r = np.full(n, np.nan, dtype=np.float64)

        for i in range(n):
            lid = int(leg_id[i])
            if act[i] == 0 or lid >= max_leg:
                continue
            # Scan future candles until end of next leg (the projected reversal leg)
            end_scan = leg_end_row[lid + 1] if (lid + 1) < max_leg else (n - 1)
            if i >= end_scan:
                continue
            proj_down = leg_dir[i] > 0  # UP leg projects DOWN
            w_hi = high_t[i + 1 : end_scan + 1]
            w_lo = low_t[i + 1 : end_scan + 1]
            w_cl = close_t[i + 1 : end_scan + 1]
            w_tb = tv_bar[i + 1 : end_scan + 1]

            if proj_down:
                hn_idx = np.where(w_lo <= nt[i])[0]
                cn_idx = np.where(w_cl <= nt[i])[0]
                hf_idx = np.where(w_lo <= ft[i])[0]
                cf_idx = np.where(w_cl <= ft[i])[0]
            else:
                hn_idx = np.where(w_hi >= nt[i])[0]
                cn_idx = np.where(w_cl >= nt[i])[0]
                hf_idx = np.where(w_hi >= ft[i])[0]
                cf_idx = np.where(w_cl >= ft[i])[0]

            hit_n[i] = 1.0 if len(hn_idx) > 0 else 0.0
            bars_n[i] = float(hn_idx[0] + 1) if len(hn_idx) > 0 else np.nan
            cp_n[i] = 1.0 if len(cn_idx) > 0 else 0.0
            hit_f[i] = 1.0 if len(hf_idx) > 0 else 0.0
            bars_f[i] = float(hf_idx[0] + 1) if len(hf_idx) > 0 else np.nan
            cp_f[i] = 1.0 if len(cf_idx) > 0 else 0.0
            reach_l[i] = 1.0 if (len(w_tb) > 0 and w_tb[-1] >= lb[i]) else 0.0
            reach_r[i] = 1.0 if (len(w_tb) > 0 and w_tb[-1] >= rb[i]) else 0.0

        fut[f"FUT_P_ORIG_A{k}_hit_near"] = hit_n
        fut[f"FUT_P_ORIG_A{k}_bars_to_near"] = bars_n
        fut[f"FUT_P_ORIG_A{k}_close_past_near"] = cp_n
        fut[f"FUT_P_ORIG_A{k}_hit_far"] = hit_f
        fut[f"FUT_P_ORIG_A{k}_bars_to_far"] = bars_f
        fut[f"FUT_P_ORIG_A{k}_close_past_far"] = cp_f
        fut[f"FUT_P_ORIG_A{k}_reached_left_bar"] = reach_l
        fut[f"FUT_P_ORIG_A{k}_reached_right_bar"] = reach_r

    fut_df = pd.DataFrame(fut)
    for c in fut_df.columns:
        assert c.startswith("FUT_"), f"Future column missing FUT_ prefix: {c}"
    return fut_df


def main():
    t0 = time.time()
    os.makedirs(os.path.dirname(OUT_CACHE), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_RECEIPT), exist_ok=True)

    raw_df = load_and_sanitize_raw(CSV_PATH)
    live_df, meta = compute_live_causal_block(raw_df)
    fut_df = compute_future_teacher_block(live_df)

    full_df = pd.concat([live_df, fut_df], axis=1)

    # Final anti-banned assertion
    for c in full_df.columns:
        for b in BANNED_SUBSTRINGS:
            assert b not in c, f"Banned column found in output: {c}"

    # Verify no inf values anywhere in numeric columns
    num_df = full_df.select_dtypes(include=[np.number])
    inf_cnt = int(np.isinf(num_df.values).sum())
    assert inf_cnt == 0, f"Found {inf_cnt} Inf values in Stage 1 dataset!"

    full_df.to_parquet(OUT_CACHE, index=False)

    # Active / Point / Zero-width summary per setting and family
    box_stats = {}
    for fam in ("P_ORIG", "C_STAT", "P_EBAR"):
        box_stats[fam] = {}
        for k in SETTINGS:
            act = int(live_df[f"{fam}_A{k}_active"].sum())
            pt = int(live_df[f"{fam}_A{k}_is_point"].sum())
            zw = int(live_df[f"{fam}_A{k}_is_zero_w"].sum())
            box_stats[fam][f"13-{k}"] = {
                "active_bars": act,
                "inactive_bars": int(len(live_df) - act),
                "point_box_bars": pt,
                "range_box_bars": int(act - pt),
                "zero_width_bars": zw,
            }

    receipt = {
        "script": "zz13_box_lab/stage1_build_bar_by_bar_engine.py",
        "csv_path": "02_DATA_CSV/FX_CADCHF_30m_FIXED_ZZ13_2to9_WITH_VOLUME_3321bars.csv",
        "cache_path": "zz13_box_lab/cache/stage1_cadchf_3321_boxes_and_teacher.parquet",
        "elapsed_sec": round(time.time() - t0, 2),
        "meta": meta,
        "future_teacher_col_count": int(len(fut_df.columns)),
        "total_col_count": int(len(full_df.columns)),
        "inf_count": inf_cnt,
        "first_bar_dt_ny": live_df["dt_ny"].iloc[0],
        "last_bar_dt_ny": live_df["dt_ny"].iloc[-1],
        "last_incomplete_leg_id": int(live_df["leg_id"].iloc[-1]),
        "last_incomplete_leg_bars": int((live_df["leg_id"] == live_df["leg_id"].iloc[-1]).sum()),
        "box_stats": box_stats,
    }
    with open(OUT_RECEIPT, "w") as f:
        json.dump(receipt, f, indent=2)

    print(
        f"[Stage 1 OK] {len(full_df)} rows x {len(full_df.columns)} cols "
        f"(live={meta['live_causal_col_count']}, fut={len(fut_df.columns)}) "
        f"in {receipt['elapsed_sec']}s | legs={meta['true_distinct_legs']} "
        f"(unique_sb={meta['unique_start_pivot_bars']}, double_piv_same_sb={meta['double_pivot_same_sb_rows']}) "
        f"| banker_vs_pine_1tick_diffs={meta['banker_vs_pine_round_1tick_diffs']}"
    )


if __name__ == "__main__":
    main()
