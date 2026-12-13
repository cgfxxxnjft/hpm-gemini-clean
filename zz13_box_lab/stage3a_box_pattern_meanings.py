#!/usr/bin/env python3
"""
Stage 3A — Complete Market Meaning (Before + Middle + After) of Every 13-5..13-9 Box Pattern.
BOXES ONLY — ZERO Arrows (*_Med), ZERO 13-2..13-4, ZERO Zigzag 3 (B_*), ZERO Volume.

Parts:
  A) All 9 real 4-edge pair patterns (P_ORIG, ALL_ACTIVE vs BOTH_RANGE_ONLY) across all 10 pairs
  B) Same-wall stacks (3..5 boxes) + Mixed opposite-wall 3-box chains + Top Stage-2 5-box layouts
  C) Projection Box (P_ORIG) vs Confirmed Box (C_STAT) spatial relations (13-5, 13-6, 13-7)
  D) Mid-swing dynamic transitions within the exact same leg_id (DISC, CONN, UP, DOWN, ratio flip, appear/vanish)
  E) Backward Discovery (4 Market Regimes -> Enriched Box Patterns) paired with strict Forward live win rates

Includes 100x intact leg-block shuffles with exact 1-to-1 parity (assert REAL_CFG == SHUF_CFG).
"""

import json
import os
import time
from collections import defaultdict

from joblib import Parallel, delayed
import numpy as np
import pandas as pd
from scipy.stats import rankdata  # mandatory rankdata, ZERO np.argsort

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE1_CACHE = os.path.join(
    REPO_ROOT, "zz13_box_lab", "cache", "stage1_cadchf_3321_boxes_and_teacher.parquet"
)
OUT_JSON = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage3a_meanings.json")

SETTINGS = [5, 6, 7, 8, 9]
PAIRS = [(i, j) for idx_i, i in enumerate(SETTINGS) for j in SETTINGS[idx_i + 1 :]]
BANNED_SUBSTRINGS = (
    "B_Dir_EventCode", "B_StartPivotBar", "B_Swing_", "B_Candle_", "B_PrevLeg_",
    "Volume", "A2_", "A3_", "A4_", "_Med",
)

REAL_MASK_NAMES = {
    0: "0000_Floating_Inside_0_Walls",
    4: "0100_Only_Right_Wall",
    5: "0101_Locked_Far_Corner_Right_Far",
    8: "1000_Only_Left_Wall",
    10: "1010_Locked_Near_Corner_Left_Near",
    12: "1100_Left_Right_Same_Width",
    13: "1101_3_Walls_Left_Right_Far",
    14: "1110_3_Walls_Left_Right_Near",
    15: "1111_All_4_Sides_Exact_Match",
}

REAL_CFG = {
    "n_shuffles": 100,
    "shuffle_seed": 20261213,
    "min_legs_for_signal": 15,
    "strong_delta_pct": 8.0,
    "mild_delta_pct": 5.0,
    "unit": "first_bar_per_unique_completed_leg",
}
SHUF_CFG = dict(REAL_CFG)
assert REAL_CFG == SHUF_CFG, "REAL_CFG != SHUF_CFG parity violation!"


def safe_med(arr):
    arr = np.asarray(arr, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    return round(float(np.median(arr)), 2) if len(arr) > 0 else None


def safe_iqr(arr):
    arr = np.asarray(arr, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return [None, None]
    return [round(float(np.percentile(arr, 25)), 2), round(float(np.percentile(arr, 75)), 2)]


def safe_mean_pct(arr):
    arr = np.asarray(arr, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    return round(float(np.mean(arr) * 100.0), 2) if len(arr) > 0 else None


def get_episode_and_leg_first_indices(mask: np.ndarray, leg_ids: np.ndarray):
    """Return (leg_first_idxs, ep_first_idxs, all_idxs) for a boolean mask."""
    all_idxs = np.where(mask)[0]
    if len(all_idxs) == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.int64), all_idxs
    ep_first = [int(all_idxs[0])]
    leg_first = [int(all_idxs[0])]
    seen_legs = {int(leg_ids[all_idxs[0]])}
    for k in range(1, len(all_idxs)):
        idx = int(all_idxs[k])
        prev_idx = int(all_idxs[k - 1])
        lid = int(leg_ids[idx])
        if idx != prev_idx + 1 or lid != int(leg_ids[prev_idx]):
            ep_first.append(idx)
        if lid not in seen_legs:
            seen_legs.add(lid)
            leg_first.append(idx)
    return (
        np.array(leg_first, dtype=np.int64),
        np.array(ep_first, dtype=np.int64),
        all_idxs,
    )


def build_leg_block_shuffle_outcomes(comp_df: pd.DataFrame, cfg: dict):
    """
    Pre-build 100 intact leg-block shuffled outcome vectors of length len(comp_df).
    Each shuffle randomly permutes the 286 completed legs intact: leg L's bars receive
    the FUT_p0_is_final_pivot outcome from leg pi(L) aligned by relative bar position.
    """
    leg_ids = comp_df["leg_id"].values
    y_real = comp_df["FUT_p0_is_final_pivot"].values.astype(np.float64)
    unique_legs = np.unique(leg_ids)
    leg_to_rows = {int(lid): np.where(leg_ids == lid)[0] for lid in unique_legs}
    leg_y_blocks = {int(lid): y_real[leg_to_rows[int(lid)]] for lid in unique_legs}

    rng = np.random.default_rng(cfg["shuffle_seed"])
    shuf_y_list = []
    for _ in range(cfg["n_shuffles"]):
        perm = rng.permutation(unique_legs)
        y_shuf = np.empty_like(y_real)
        for src_lid, dst_lid in zip(unique_legs, perm):
            dst_rows = leg_to_rows[int(src_lid)]
            src_block = leg_y_blocks[int(dst_lid)]
            m_dst = len(dst_rows)
            m_src = len(src_block)
            if m_dst == m_src:
                y_shuf[dst_rows] = src_block
            else:
                pos = np.floor(np.linspace(0, m_src - 1, m_dst)).astype(np.int64)
                y_shuf[dst_rows] = src_block[pos]
        shuf_y_list.append(y_shuf)
    return shuf_y_list


def build_ext_conditioned_leg_block_shuffles(comp_df: pd.DataFrame, cfg: dict):
    """
    For Part D (mid-swing transitions, which fire on p0_extended == 1 bars where baseline is 23.57%),
    permute intact leg-level extension-bar outcome blocks across legs that have extension bars!
    """
    ext_mask = comp_df["p0_extended"].values == 1
    leg_ids = comp_df["leg_id"].values
    y_real = comp_df["FUT_p0_is_final_pivot"].values.astype(np.float64)
    ext_legs = np.unique(leg_ids[ext_mask])
    leg_to_ext_rows = {int(lid): np.where(ext_mask & (leg_ids == lid))[0] for lid in ext_legs}
    leg_ext_y = {int(lid): y_real[leg_to_ext_rows[int(lid)]] for lid in ext_legs}

    rng = np.random.default_rng(cfg["shuffle_seed"] + 777)
    shuf_y_list = []
    for _ in range(cfg["n_shuffles"]):
        perm = rng.permutation(ext_legs)
        y_shuf = y_real.copy()
        for src_lid, dst_lid in zip(ext_legs, perm):
            dst_rows = leg_to_ext_rows[int(src_lid)]
            src_block = leg_ext_y[int(dst_lid)]
            m_dst, m_src = len(dst_rows), len(src_block)
            if m_dst == m_src:
                y_shuf[dst_rows] = src_block
            else:
                pos = np.floor(np.linspace(0, m_src - 1, m_dst)).astype(np.int64)
                y_shuf[dst_rows] = src_block[pos]
        shuf_y_list.append(y_shuf)
    return shuf_y_list


def pick_win_loss_examples(idxs: np.ndarray, comp_df: pd.DataFrame, max_each: int = 3):
    y = comp_df["FUT_p0_is_final_pivot"].values
    win_idxs = idxs[y[idxs] == 1.0]
    loss_idxs = idxs[y[idxs] == 0.0]

    def fmt(pool):
        if len(pool) == 0:
            return []
        if len(pool) <= max_each:
            chosen = pool
        else:
            pos = np.linspace(0, len(pool) - 1, max_each, dtype=int)
            chosen = pool[pos]
        res = []
        for i in chosen:
            r = comp_df.iloc[int(i)]
            res.append({
                "row_idx": int(r["row_idx"]),
                "tv_bar_index": int(r["tv_bar_index"]),
                "leg_id": int(r["leg_id"]),
                "leg_dir": int(r["leg_dir"]),
                "dt_ny": str(r["dt_ny"]),
                "candles_earlier": int(r["FUT_candles_earlier"]),
                "pips_saved": round(float(r["FUT_pips_saved_vs_conf"]), 2),
                "stop_dist_p0_pips": round(float(r["FUT_stop_dist_p0_pips"]), 2),
                "rem_profit_room_pips": round(float(r["FUT_rem_profit_room_pips"]), 2) if pd.notna(r["FUT_rem_profit_room_pips"]) else None,
                "rev_move_5bars_pips": round(float(r["FUT_rev_move_pips_5"]), 2) if pd.notna(r["FUT_rev_move_pips_5"]) else None,
            })
        return res

    return fmt(win_idxs), fmt(loss_idxs)


def evaluate_pattern(
    name: str,
    mask: np.ndarray,
    comp_df: pd.DataFrame,
    shuf_y_list: list,
    baseline_wr: float,
    cfg: dict,
):
    """Full Before + Middle + After evaluation on unique completed legs, episodes, touch-entry, and all bars."""
    leg_ids = comp_df["leg_id"].values
    leg_idxs, ep_idxs, all_idxs = get_episode_and_leg_first_indices(mask, leg_ids)

    n_legs = int(len(leg_idxs))
    n_eps = int(len(ep_idxs))
    n_bars = int(len(all_idxs))

    if n_legs == 0:
        return {
            "name": name,
            "unique_legs": 0,
            "episodes": 0,
            "all_bars": 0,
            "honest_label": "ZERO_OCCURRENCES",
        }

    y = comp_df["FUT_p0_is_final_pivot"].values
    wins_leg = int(np.sum(y[leg_idxs] == 1.0))
    losses_leg = int(np.sum(y[leg_idxs] == 0.0))
    wr_leg = round(100.0 * wins_leg / n_legs, 2)

    wins_ep = int(np.sum(y[ep_idxs] == 1.0))
    wr_ep = round(100.0 * wins_ep / n_eps, 2)
    wr_all = round(100.0 * float(np.mean(y[all_idxs])), 2)

    # Bar-of-entry when price pierces 13-5 Near Price wall while pattern is active
    touch_mask = mask & (comp_df["P_ORIG_A5_pierce_near"].values == 1)
    touch_leg_idxs, _, _ = get_episode_and_leg_first_indices(touch_mask, leg_ids)
    n_touch_legs = int(len(touch_leg_idxs))
    wr_touch_leg = round(100.0 * float(np.mean(y[touch_leg_idxs])), 2) if n_touch_legs > 0 else None

    # 100x intact leg-block shuffle test (exact 1-to-1 parity: same leg_idxs, shuffled intact leg outcomes)
    shuf_wrs = [round(100.0 * float(np.mean(sy[leg_idxs])), 2) for sy in shuf_y_list]
    shuf_p05 = round(float(np.percentile(shuf_wrs, 5)), 2)
    shuf_p10 = round(float(np.percentile(shuf_wrs, 10)), 2)
    shuf_p50 = round(float(np.percentile(shuf_wrs, 50)), 2)
    shuf_p90 = round(float(np.percentile(shuf_wrs, 90)), 2)
    shuf_p95 = round(float(np.percentile(shuf_wrs, 95)), 2)
    # Percentile rank of real WR among 100 shuffles
    shuf_pct_beat = round(100.0 * float(np.mean(np.array(shuf_wrs) < wr_leg)), 1)

    # Grade honestly against MATCHED shuffle median (eliminates bar-timing baseline illusions!)
    delta_vs_shuf = round(wr_leg - shuf_p50, 2)
    delta_vs_base = round(wr_leg - baseline_wr, 2)
    if n_legs < cfg["min_legs_for_signal"]:
        label = "SMALL_SAMPLE (< 15 legs)"
    elif (wr_leg > shuf_p95 or wr_leg < shuf_p05) and abs(delta_vs_shuf) >= cfg["strong_delta_pct"]:
        label = "STRONG_SIGNAL"
    elif (wr_leg > shuf_p90 or wr_leg < shuf_p10) and abs(delta_vs_shuf) >= cfg["mild_delta_pct"]:
        label = "MILD_LEAN"
    else:
        label = "50_50_ALONE"

    # Chronological 1st-half (leg_id < 143) vs 2nd-half (leg_id >= 143)
    h1_idxs = leg_idxs[leg_ids[leg_idxs] < 143]
    h2_idxs = leg_idxs[leg_ids[leg_idxs] >= 143]
    wr_h1 = round(100.0 * float(np.mean(y[h1_idxs])), 2) if len(h1_idxs) > 0 else None
    wr_h2 = round(100.0 * float(np.mean(y[h2_idxs])), 2) if len(h2_idxs) > 0 else None

    # BEFORE stats (on leg_idxs)
    prev_h_pips = comp_df["A_PrevLeg_H_pips"].values[leg_idxs]
    atr14 = comp_df["atr14_pips"].values[leg_idxs]
    prev_h_atr = np.where(atr14 > 0, prev_h_pips / atr14, np.nan)
    p0_types = comp_df["piv_p0_type"].values[leg_idxs]
    breakout_pct = round(100.0 * float(np.mean(np.isin(p0_types, ["HH", "LL"]))), 2)

    # AFTER stats (on leg_idxs)
    pips_saved = comp_df["FUT_pips_saved_vs_conf"].values[leg_idxs]
    pips_saved_atr = np.where(atr14 > 0, pips_saved / atr14, np.nan)
    candles_earl = comp_df["FUT_candles_earlier"].values[leg_idxs]
    stop_p0 = comp_df["FUT_stop_dist_p0_pips"].values[leg_idxs]
    rem_room = comp_df["FUT_rem_profit_room_pips"].values[leg_idxs]

    win_exs, loss_exs = pick_win_loss_examples(leg_idxs, comp_df, max_each=3)

    return {
        "name": name,
        "honest_label": label,
        "unique_legs": n_legs,
        "wins_legs": wins_leg,
        "losses_legs": losses_leg,
        "win_rate_legs_pct": wr_leg,
        "delta_vs_shuf_p50_pct": delta_vs_shuf,
        "delta_vs_baseline_pct": delta_vs_base,
        "episodes": n_eps,
        "win_rate_episodes_pct": wr_ep,
        "all_bars": n_bars,
        "win_rate_all_bars_pct": wr_all,
        "touch_entry_legs": n_touch_legs,
        "touch_entry_win_rate_pct": wr_touch_leg,
        "chrono_split": {
            "h1_legs": int(len(h1_idxs)),
            "h1_wr_pct": wr_h1,
            "h2_legs": int(len(h2_idxs)),
            "h2_wr_pct": wr_h2,
        },
        "shuffle_100x": {
            "shuf_p05": shuf_p05,
            "shuf_p50": shuf_p50,
            "shuf_p95": shuf_p95,
            "pct_shuffles_below_real": shuf_pct_beat,
        },
        "before": {
            "med_prev_leg_h_pips": safe_med(prev_h_pips),
            "med_prev_leg_h_atr14": safe_med(prev_h_atr),
            "med_prev_leg_w_bars": safe_med(comp_df["A_PrevLeg_W"].values[leg_idxs]),
            "breakout_hh_ll_pct": breakout_pct,
            "med_bars_since_p1": safe_med(comp_df["bars_since_p1"].values[leg_idxs]),
            "med_bars_since_p0": safe_med(comp_df["bars_since_p0"].values[leg_idxs]),
        },
        "after": {
            "med_rev_move_1b_pips": safe_med(comp_df["FUT_rev_move_pips_1"].values[leg_idxs]),
            "med_rev_move_3b_pips": safe_med(comp_df["FUT_rev_move_pips_3"].values[leg_idxs]),
            "med_rev_move_5b_pips": safe_med(comp_df["FUT_rev_move_pips_5"].values[leg_idxs]),
            "med_rev_move_10b_pips": safe_med(comp_df["FUT_rev_move_pips_10"].values[leg_idxs]),
            "hit_13_5_near_pct": safe_mean_pct(comp_df["FUT_P_ORIG_A5_hit_near"].values[leg_idxs]),
            "med_bars_to_13_5_near": safe_med(comp_df["FUT_P_ORIG_A5_bars_to_near"].values[leg_idxs]),
            "hit_13_5_far_pct": safe_mean_pct(comp_df["FUT_P_ORIG_A5_hit_far"].values[leg_idxs]),
            "hit_13_6_near_pct": safe_mean_pct(comp_df["FUT_P_ORIG_A6_hit_near"].values[leg_idxs]),
            "hit_13_6_far_pct": safe_mean_pct(comp_df["FUT_P_ORIG_A6_hit_far"].values[leg_idxs]),
            "med_candles_earlier": safe_med(candles_earl),
            "iqr_candles_earlier": safe_iqr(candles_earl),
            "med_pips_saved_vs_conf": safe_med(pips_saved),
            "med_pips_saved_atr14": safe_med(pips_saved_atr),
            "med_stop_dist_p0_pips": safe_med(stop_p0),
            "med_rem_profit_room_pips": safe_med(rem_room),
        },
        "win_examples": win_exs,
        "loss_examples": loss_exs,
    }


def main():
    t0 = time.time()
    df = pd.read_parquet(STAGE1_CACHE)
    for c in df.columns:
        for b in BANNED_SUBSTRINGS:
            assert b not in c, f"Banned column found: {c}"

    # Completed legs ONLY (leg #286 has FUT_p0_is_final_pivot == NaN)
    comp_df = df[df["FUT_p0_is_final_pivot"].notna()].reset_index(drop=True).copy()
    n_comp_legs = int(comp_df["leg_id"].nunique())
    assert n_comp_legs == 286, f"Expected 286 completed legs, got {n_comp_legs}"

    # Pre-compute 100x intact leg-block shuffles (general + extension-bar conditioned for Part D)
    shuf_y_list = build_leg_block_shuffle_outcomes(comp_df, SHUF_CFG)
    ext_shuf_y_list = build_ext_conditioned_leg_block_shuffles(comp_df, SHUF_CFG)

    # Compute baselines:
    # 1) All-bar baseline (52.96%)
    # 2) Leg-first-bar baseline (34.97%)
    # 3) Post-extension-bar baseline (when ev == ±1.1 on same leg)
    y_all = comp_df["FUT_p0_is_final_pivot"].values
    leg_first_mask = comp_df["same_leg_as_prev"].values == 0
    post_ext_mask = comp_df["p0_extended"].values == 1
    baseline_all_wr = round(100.0 * float(np.mean(y_all)), 2)
    baseline_leg0_wr = round(100.0 * float(np.mean(y_all[leg_first_mask])), 2)
    baseline_ext_wr = round(100.0 * float(np.mean(y_all[post_ext_mask])), 2)

    baselines = {
        "completed_bars": int(len(comp_df)),
        "completed_legs": n_comp_legs,
        "excluded_incomplete_leg": int(df[df["FUT_p0_is_final_pivot"].isna()]["leg_id"].iloc[0]),
        "all_bar_p0_final_wr_pct": baseline_all_wr,
        "leg_first_bar_p0_final_wr_pct": baseline_leg0_wr,
        "post_extension_bar_p0_final_wr_pct": baseline_ext_wr,
        "all_bar_med_candles_earlier": safe_med(comp_df["FUT_candles_earlier"].values),
        "all_bar_med_pips_saved": safe_med(comp_df["FUT_pips_saved_vs_conf"].values),
        "all_bar_med_stop_p0_pips": safe_med(comp_df["FUT_stop_dist_p0_pips"].values),
        "all_bar_med_rem_room_pips": safe_med(comp_df["FUT_rem_profit_room_pips"].values),
    }

    # Build all evaluation tasks (name, mask, group, subgroup, baseline_ref)
    tasks = []

    # ------------------------------------------------------------------
    # PART A: All 9 Real Pair Patterns across all 10 pairs (ALL_ACTIVE & BOTH_RANGE_ONLY)
    # ------------------------------------------------------------------
    for i_s, j_s in PAIRS:
        m_arr = comp_df[f"P_ORIG_pair_{i_s}_{j_s}_mask"].values
        both_range = (comp_df[f"P_ORIG_A{i_s}_is_point"].values == 0) & (
            comp_df[f"P_ORIG_A{j_s}_is_point"].values == 0
        )
        for m_int, m_name in REAL_MASK_NAMES.items():
            raw_m = (m_arr == m_int)
            if np.any(raw_m):
                tasks.append((f"PART_A_ALL|13-{i_s}_vs_13-{j_s}|{m_name}", raw_m, baseline_all_wr))
            rng_m = raw_m & both_range
            if np.any(rng_m):
                tasks.append((f"PART_A_RANGE|13-{i_s}_vs_13-{j_s}|{m_name}", rng_m, baseline_all_wr))

    # ------------------------------------------------------------------
    # PART B: Same-Wall Stacks (3+, 4+ boxes), Active Count, Mixed 3-Box Chains, Top 5-Box Layouts
    # ------------------------------------------------------------------
    # Active box count 1..5 & 13-8 / 13-9 active vs inactive
    act_sum = sum(comp_df[f"P_ORIG_A{k}_active"].values for k in SETTINGS)
    for cnt in (1, 2, 3, 4, 5):
        tasks.append((f"PART_B_ACTIVE_CNT|{cnt}_Active_Boxes", act_sum == cnt, baseline_all_wr))
    tasks.append(("PART_B_ACTIVE_CNT|13-8_Active", comp_df["P_ORIG_A8_active"].values == 1, baseline_all_wr))
    tasks.append(("PART_B_ACTIVE_CNT|13-8_Inactive", comp_df["P_ORIG_A8_active"].values == 0, baseline_all_wr))
    tasks.append(("PART_B_ACTIVE_CNT|13-9_Active", comp_df["P_ORIG_A9_active"].values == 1, baseline_all_wr))
    tasks.append(("PART_B_ACTIVE_CNT|13-9_Inactive", comp_df["P_ORIG_A9_active"].values == 0, baseline_all_wr))

    # Same-wall 3+ and 4+ stacks (vectorized check across settings 5..9)
    n_c = len(comp_df)
    wall_defs = {
        "Left_Wall": lambda k: comp_df[f"P_ORIG_A{k}_left_bar"].values,
        "Right_Wall": lambda k: comp_df[f"P_ORIG_A{k}_right_bar"].values,
        "Near_Price": lambda k: comp_df[f"P_ORIG_A{k}_near_tick"].values,
        "Far_Price": lambda k: comp_df[f"P_ORIG_A{k}_far_tick"].values,
    }
    act_mat = np.column_stack([comp_df[f"P_ORIG_A{k}_active"].values == 1 for k in SETTINGS])
    rng_mat = np.column_stack([
        (comp_df[f"P_ORIG_A{k}_active"].values == 1) & (comp_df[f"P_ORIG_A{k}_is_point"].values == 0)
        for k in SETTINGS
    ])

    def max_same_wall_count(val_mat, valid_mat):
        res = np.zeros(n_c, dtype=np.int8)
        for t in range(n_c):
            v = valid_mat[t]
            if v.sum() < 3:
                continue
            vals = val_mat[t, v]
            _, counts = np.unique(vals, return_counts=True)
            res[t] = int(counts.max())
        return res

    # Single-wall and corner tuples
    lb_mat = np.column_stack([comp_df[f"P_ORIG_A{k}_left_bar"].values for k in SETTINGS])
    rb_mat = np.column_stack([comp_df[f"P_ORIG_A{k}_right_bar"].values for k in SETTINGS])
    nt_mat = np.column_stack([comp_df[f"P_ORIG_A{k}_near_tick"].values for k in SETTINGS])
    ft_mat = np.column_stack([comp_df[f"P_ORIG_A{k}_far_tick"].values for k in SETTINGS])

    # Encode 2D/4D tuples via unique hash ints
    near_corner_mat = lb_mat.astype(np.int64) * 10000000 + nt_mat.astype(np.int64)
    far_corner_mat = rb_mat.astype(np.int64) * 10000000 + ft_mat.astype(np.int64)
    all4_mat = (
        lb_mat.astype(np.int64) * 10**12
        + rb_mat.astype(np.int64) * 10**8
        + (nt_mat.astype(np.int64) % 10000) * 10**4
        + (ft_mat.astype(np.int64) % 10000)
    )

    for wname, vmat in [
        ("Left_Wall", lb_mat),
        ("Right_Wall", rb_mat),
        ("Locked_Near_Corner", near_corner_mat),
        ("Locked_Far_Corner", far_corner_mat),
        ("All_4_Sides", all4_mat),
    ]:
        c_all = max_same_wall_count(vmat, act_mat)
        c_rng = max_same_wall_count(vmat, rng_mat)
        for sz in (3, 4):
            if np.any(c_all >= sz):
                tasks.append((f"PART_B_STACK_ALL|{sz}plus_{wname}", c_all >= sz, baseline_all_wr))
            if np.any(c_rng >= sz):
                tasks.append((f"PART_B_STACK_RANGE|{sz}plus_{wname}", c_rng >= sz, baseline_all_wr))

    # Mixed 3-box opposite-wall chains on (13-5 vs 13-6, 13-6 vs 13-7)
    m56 = comp_df["P_ORIG_pair_5_6_mask"].values
    m67 = comp_df["P_ORIG_pair_6_7_mask"].values
    act567 = (m56 >= 0) & (m67 >= 0)
    left_near = lambda m: (m == 8) | (m == 10)
    right_far = lambda m: (m == 4) | (m == 5)
    mixed_chains = {
        "5-6_LeftNear_AND_6-7_RightFar": act567 & left_near(m56) & right_far(m67),
        "5-6_RightFar_AND_6-7_LeftNear": act567 & right_far(m56) & left_near(m67),
        "5-6_ExactNearCorner_AND_6-7_ExactFarCorner": act567 & (m56 == 10) & (m67 == 5),
        "5-6_ExactFarCorner_AND_6-7_ExactNearCorner": act567 & (m56 == 5) & (m67 == 10),
        "5-6_Floating_AND_6-7_LockedAny": act567 & (m56 == 0) & (m67 > 0),
        "5-6_LockedAny_AND_6-7_Floating": act567 & (m56 > 0) & (m67 == 0),
        "5-6_Floating_AND_6-7_Floating": act567 & (m56 == 0) & (m67 == 0),
        "5-6_LeftNear_AND_6-7_LeftNear": act567 & left_near(m56) & left_near(m67),
        "5-6_RightFar_AND_6-7_RightFar": act567 & right_far(m56) & right_far(m67),
        "5-6_All4_AND_6-7_Floating": act567 & (m56 == 15) & (m67 == 0),
        "5-6_Floating_AND_6-7_All4": act567 & (m56 == 0) & (m67 == 15),
    }
    for cname, cmask in mixed_chains.items():
        if np.any(cmask):
            tasks.append((f"PART_B_MIXED_CHAIN|{cname}", cmask, baseline_all_wr))

    # Top distinct full 5-box layouts occurring on >= 8 completed legs
    fp_strs = []
    for t in range(n_c):
        acts = "".join(str(int(comp_df[f"P_ORIG_A{k}_active"].iloc[t])) for k in SETTINGS)
        ms = ",".join(str(int(comp_df[f"P_ORIG_pair_{i}_{j}_mask"].iloc[t])) for (i, j) in PAIRS)
        fp_strs.append(f"A[{acts}]|M[{ms}]")
    fp_arr = np.array(fp_strs, dtype=object)
    fp_legs = defaultdict(set)
    for t, fp in enumerate(fp_arr):
        fp_legs[fp].add(int(comp_df["leg_id"].iloc[t]))
    for fp, lset in sorted(fp_legs.items(), key=lambda kv: -len(kv[1])):
        if len(lset) >= 8:
            tasks.append((f"PART_B_LAYOUT|{fp}", fp_arr == fp, baseline_all_wr))

    # ------------------------------------------------------------------
    # PART C: Projection Box (P_ORIG) vs Confirmed Box (C_STAT) for 13-5, 13-6, 13-7
    # ------------------------------------------------------------------
    for k in (5, 6, 7):
        ap = comp_df[f"P_ORIG_A{k}_active"].values == 1
        ac = comp_df[f"C_STAT_A{k}_active"].values == 1
        both = ap & ac
        x1 = comp_df[f"P_ORIG_A{k}_left_bar"].values
        x2 = comp_df[f"P_ORIG_A{k}_right_bar"].values
        y1 = comp_df[f"P_ORIG_A{k}_bottom_tick"].values
        y2 = comp_df[f"P_ORIG_A{k}_top_tick"].values
        X1 = comp_df[f"C_STAT_A{k}_left_bar"].values
        X2 = comp_df[f"C_STAT_A{k}_right_bar"].values
        Y1 = comp_df[f"C_STAT_A{k}_bottom_tick"].values
        Y2 = comp_df[f"C_STAT_A{k}_top_tick"].values

        exact = both & (x1 == X1) & (x2 == X2) & (y1 == Y1) & (y2 == Y2)
        p_in_c = both & (~exact) & (x1 >= X1) & (x2 <= X2) & (y1 >= Y1) & (y2 <= Y2)
        c_in_p = both & (~exact) & (X1 >= x1) & (X2 <= x2) & (Y1 >= y1) & (Y2 <= y2)
        disj = both & (~exact) & (~p_in_c) & (~c_in_p) & ((x2 < X1) | (X2 < x1) | (y2 < Y1) | (Y2 < y1))
        touch = both & (~exact) & (~p_in_c) & (~c_in_p) & (~disj) & (
            (np.minimum(x2, X2) == np.maximum(x1, X1)) | (np.minimum(y2, Y2) == np.maximum(y1, Y1))
        )
        ovlp = both & (~exact) & (~p_in_c) & (~c_in_p) & (~disj) & (~touch)

        for rname, rmask in [
            ("Disjoint_Apart", disj),
            ("Boundary_Touch_Only", touch),
            ("Partial_Overlap", ovlp),
            ("P_Inside_C", p_in_c),
        ]:
            if np.any(rmask):
                tasks.append((f"PART_C_PVC|13-{k}|{rname}", rmask, baseline_all_wr))

    # ------------------------------------------------------------------
    # PART D: Mid-Swing Dynamic Changes (t-1 -> t within SAME leg_id)
    # ------------------------------------------------------------------
    same_leg = comp_df["same_leg_as_prev"].values == 1
    for i_s, j_s in [(5, 6), (6, 7), (7, 8)]:
        tr = comp_df[f"P_ORIG_pair_{i_s}_{j_s}_trans"].values
        pm = comp_df[f"P_ORIG_pair_{i_s}_{j_s}_prev_mask"].values
        cm = comp_df[f"P_ORIG_pair_{i_s}_{j_s}_mask"].values
        for tcat in ("MID_SWING_DISCONNECT", "MID_SWING_CONNECT", "LOCK_UPGRADE", "LOCK_DOWNGRADE", "LOCK_SWAP"):
            tmask = same_leg & (tr == tcat)
            if np.any(tmask):
                tasks.append((f"PART_D_TRANS|13-{i_s}_vs_13-{j_s}|{tcat}", tmask, baseline_ext_wr))
        if (i_s, j_s) == (5, 6):
            for label_sw, p_val, c_val in [
                ("1000_OnlyLeft_to_0000_Inside", 8, 0),
                ("1010_NearCorner_to_0000_Inside", 10, 0),
                ("0000_Inside_to_1000_OnlyLeft", 0, 8),
                ("0000_Inside_to_1010_NearCorner", 0, 10),
                ("1101_3WallsFar_to_0101_FarCorner", 13, 5),
                ("0101_FarCorner_to_1101_3WallsFar", 5, 13),
                ("0101_FarCorner_to_1111_All4", 5, 15),
            ]:
                swm = same_leg & (pm == p_val) & (cm == c_val)
                if np.any(swm):
                    tasks.append((f"PART_D_SWITCH|13-5_vs_13-6|{label_sw}", swm, baseline_ext_wr))

    # Per-setting ratio flip vs stayed locked on extension bars (apples-to-apples!)
    p0_ext = comp_df["p0_extended"].values == 1
    for k in (5, 6, 7, 8, 9):
        rf = comp_df[f"P_ORIG_A{k}_ratio_changed"].values == 1
        app = comp_df[f"P_ORIG_A{k}_box_appeared"].values == 1
        van = comp_df[f"P_ORIG_A{k}_box_vanished"].values == 1
        if np.any(rf):
            tasks.append((f"PART_D_SETTING|13-{k}|Ratio_Flipped_MidSwing", rf, baseline_ext_wr))
        stayed = p0_ext & (~rf) & (comp_df[f"P_ORIG_A{k}_active"].values == 1)
        if np.any(stayed):
            tasks.append((f"PART_D_SETTING|13-{k}|Stayed_Locked_On_Ext", stayed, baseline_ext_wr))
        if np.any(app):
            tasks.append((f"PART_D_SETTING|13-{k}|Box_Appeared_MidSwing", app, baseline_ext_wr))
        if np.any(van):
            tasks.append((f"PART_D_SETTING|13-{k}|Box_Vanished_MidSwing", van, baseline_ext_wr))

    # Run all evaluations in parallel across available CPU cores
    eval_list = Parallel(n_jobs=-1, prefer="threads")(
        delayed(evaluate_pattern)(
            name, mask, comp_df,
            ext_shuf_y_list if name.startswith("PART_D_") else shuf_y_list,
            base_wr, REAL_CFG,
        )
        for (name, mask, base_wr) in tasks
    )

    # Organize results cleanly by section
    part_a_all, part_a_range = {}, {}
    part_b_active, part_b_stacks_all, part_b_stacks_range, part_b_mixed, part_b_layouts = {}, {}, {}, {}, {}
    part_c_pvc = {}
    part_d_trans, part_d_switches, part_d_settings = {}, {}, {}

    eval_by_name = {}
    for res in eval_list:
        nm = res["name"]
        eval_by_name[nm] = res
        parts = nm.split("|")
        sec = parts[0]
        key = "|".join(parts[1:])
        if sec == "PART_A_ALL":
            part_a_all[key] = res
        elif sec == "PART_A_RANGE":
            part_a_range[key] = res
        elif sec == "PART_B_ACTIVE_CNT":
            part_b_active[key] = res
        elif sec == "PART_B_STACK_ALL":
            part_b_stacks_all[key] = res
        elif sec == "PART_B_STACK_RANGE":
            part_b_stacks_range[key] = res
        elif sec == "PART_B_MIXED_CHAIN":
            part_b_mixed[key] = res
        elif sec == "PART_B_LAYOUT":
            part_b_layouts[key] = res
        elif sec == "PART_C_PVC":
            part_c_pvc[key] = res
        elif sec == "PART_D_TRANS":
            part_d_trans[key] = res
        elif sec == "PART_D_SWITCH":
            part_d_switches[key] = res
        elif sec == "PART_D_SETTING":
            part_d_settings[key] = res

    # ------------------------------------------------------------------
    # PART E: BACKWARD DISCOVERY (4 Market Regimes -> Enriched Box Patterns + Forward Win Rate)
    # ------------------------------------------------------------------
    # Compute leg-level regime attributes on all 286 completed legs
    leg_end_df = comp_df.groupby("leg_id").last().reset_index()
    h_vals = leg_end_df["A_Swing_H_pips"].values
    h_p33 = float(np.percentile(h_vals, 33.33))
    h_p67 = float(np.percentile(h_vals, 66.67))
    # Map leg-level attributes back to every bar in comp_df
    leg_final_h = comp_df["leg_id"].map(dict(zip(leg_end_df["leg_id"], leg_end_df["A_Swing_H_pips"]))).values
    leg_final_bars_to_conf = comp_df["leg_id"].map(
        dict(zip(leg_end_df["leg_id"], leg_end_df["FUT_candles_earlier"] + leg_end_df["bars_since_p0"]))
    ).values

    # 4 regime pairs (bar-level masks on comp_df)
    regimes = {
        "Regime1_True_Turn_vs_Fake_Pullback": (
            "True_Early_Turn_p0_Held", comp_df["FUT_p0_is_final_pivot"].values == 1.0,
            "Fake_Pullback_p0_Broken", comp_df["FUT_p0_is_final_pivot"].values == 0.0,
        ),
        "Regime2_Big_Trend_vs_Tight_Chop": (
            f"Big_Runaway_Trend_Leg_ge_{round(h_p67,1)}p", leg_final_h >= h_p67,
            f"Tight_Sideways_Chop_Leg_le_{round(h_p33,1)}p", leg_final_h <= h_p33,
        ),
        "Regime3_Fast_VTurn_vs_Slow_Turn": (
            "Sharp_Fast_VTurn_le_4bars_from_Bar0",
            (comp_df["FUT_p0_is_final_pivot"].values == 1.0) & ((comp_df["FUT_candles_earlier"].values + comp_df["bars_since_p0"].values) <= 4),
            "Slow_Dragging_Turn_ge_10bars_from_Bar0",
            (comp_df["FUT_p0_is_final_pivot"].values == 1.0) & ((comp_df["FUT_candles_earlier"].values + comp_df["bars_since_p0"].values) >= 10),
        ),
        "Regime4_Breakout_HHLL_vs_Inside_LHHL": (
            "Breakout_Leg_HH_or_LL", np.isin(comp_df["piv_p0_type"].values, ["HH", "LL"]),
            "Inside_Counter_Leg_LH_or_HL", np.isin(comp_df["piv_p0_type"].values, ["LH", "HL"]),
        ),
    }

    # Candidate patterns for Backward enrichment (all tasks with >= 15 unique legs)
    cand_masks = [
        (nm, msk) for (nm, msk, _) in tasks
        if eval_by_name[nm]["unique_legs"] >= 15 and not nm.startswith("PART_A_ALL")
    ]
    # Also include PART_A_ALL for 13-5 vs 13-6, 13-6 vs 13-7
    for nm, msk, _ in tasks:
        if nm.startswith("PART_A_ALL|13-5_vs_13-6") or nm.startswith("PART_A_ALL|13-6_vs_13-7"):
            if eval_by_name[nm]["unique_legs"] >= 15:
                cand_masks.append((nm, msk))

    part_e_backward = {}
    for rkey, (name_a, mask_a, name_b, mask_b) in regimes.items():
        n_a = int(np.sum(mask_a))
        n_b = int(np.sum(mask_b))
        enriched_a = []
        enriched_b = []
        for c_nm, c_msk in cand_masks:
            rate_a = float(np.sum(c_msk & mask_a)) / max(n_a, 1)
            rate_b = float(np.sum(c_msk & mask_b)) / max(n_b, 1)
            lift_a = rate_a / max(rate_b, 1e-6)
            lift_b = rate_b / max(rate_a, 1e-6)
            fwd = eval_by_name[c_nm]
            entry = {
                "pattern": c_nm,
                "rate_in_A_pct": round(rate_a * 100.0, 2),
                "rate_in_B_pct": round(rate_b * 100.0, 2),
                "lift_A_over_B": round(lift_a, 2),
                "lift_B_over_A": round(lift_b, 2),
                "forward_unique_legs": fwd["unique_legs"],
                "forward_win_rate_legs_pct": fwd["win_rate_legs_pct"],
                "forward_delta_vs_base_pct": fwd["delta_vs_baseline_pct"],
                "forward_honest_label": fwd["honest_label"],
                "forward_med_candles_earlier": fwd["after"]["med_candles_earlier"],
                "forward_med_pips_saved": fwd["after"]["med_pips_saved_vs_conf"],
            }
            if rate_a > rate_b and np.sum(c_msk & mask_a) >= 10:
                enriched_a.append(entry)
            elif rate_b > rate_a and np.sum(c_msk & mask_b) >= 10:
                enriched_b.append(entry)

        # Rank using scipy.stats.rankdata (ZERO np.argsort!)
        def top_k_by_lift(items, key_field, k=8):
            if not items:
                return []
            vals = np.array([x[key_field] for x in items], dtype=np.float64)
            ranks = rankdata(-vals, method="ordinal")
            ordered = [None] * len(items)
            for item, rnk in zip(items, ranks):
                ordered[int(rnk) - 1] = item
            return ordered[:k]

        part_e_backward[rkey] = {
            "bucket_A_name": name_a,
            "bucket_A_bars": n_a,
            "bucket_B_name": name_b,
            "bucket_B_bars": n_b,
            "top_enriched_in_A": top_k_by_lift(enriched_a, "lift_A_over_B", 8),
            "top_enriched_in_B": top_k_by_lift(enriched_b, "lift_B_over_A", 8),
        }

    # Summarize all STRONG_SIGNAL and MILD_LEAN patterns across Parts A-D
    strong_hits = [r for r in eval_list if r["honest_label"] == "STRONG_SIGNAL"]
    mild_hits = [r for r in eval_list if r["honest_label"] == "MILD_LEAN"]

    # Sort strong_hits by abs(delta_vs_shuf_p50_pct) using rankdata
    if strong_hits:
        vals = np.array([abs(x["delta_vs_shuf_p50_pct"]) for x in strong_hits], dtype=np.float64)
        rnks = rankdata(-vals, method="ordinal")
        ordered_strong = [None] * len(strong_hits)
        for it, rnk in zip(strong_hits, rnks):
            ordered_strong[int(rnk) - 1] = it
        strong_hits = ordered_strong

    out = {
        "script": "zz13_box_lab/stage3a_box_pattern_meanings.py",
        "elapsed_sec": round(time.time() - t0, 2),
        "real_cfg": REAL_CFG,
        "shuf_cfg": SHUF_CFG,
        "cfg_parity_verified": (REAL_CFG == SHUF_CFG),
        "baselines": baselines,
        "total_patterns_evaluated": len(eval_list),
        "strong_signal_count": len(strong_hits),
        "mild_lean_count": len(mild_hits),
        "strong_signals_ranked": [
            {
                "name": x["name"],
                "unique_legs": x["unique_legs"],
                "win_rate_legs_pct": x["win_rate_legs_pct"],
                "delta_vs_shuf_p50_pct": x["delta_vs_shuf_p50_pct"],
                "delta_vs_baseline_pct": x["delta_vs_baseline_pct"],
                "shuf_p05_p50_p95": [x["shuffle_100x"]["shuf_p05"], x["shuffle_100x"]["shuf_p50"], x["shuffle_100x"]["shuf_p95"]],
                "h1_vs_h2_wr": [x["chrono_split"]["h1_wr_pct"], x["chrono_split"]["h2_wr_pct"]],
                "med_candles_earlier": x["after"]["med_candles_earlier"],
                "med_pips_saved": x["after"]["med_pips_saved_vs_conf"],
            }
            for x in strong_hits
        ],
        "part_a_pairs_all_active": part_a_all,
        "part_a_pairs_both_range": part_a_range,
        "part_b_active_counts": part_b_active,
        "part_b_same_wall_stacks_all": part_b_stacks_all,
        "part_b_same_wall_stacks_range": part_b_stacks_range,
        "part_b_mixed_3box_chains": part_b_mixed,
        "part_b_top_5box_layouts": part_b_layouts,
        "part_c_proj_vs_conf": part_c_pvc,
        "part_d_mid_swing_transitions": part_d_trans,
        "part_d_mid_swing_switches_5_6": part_d_switches,
        "part_d_per_setting_flips": part_d_settings,
        "part_e_backward_discovery": part_e_backward,
    }

    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)

    print(
        f"[Stage 3A OK] Evaluated {len(eval_list)} patterns in {out['elapsed_sec']}s | "
        f"STRONG_SIGNAL={len(strong_hits)}, MILD_LEAN={len(mild_hits)}"
    )
    print(f"Baselines: all_bars={baseline_all_wr}%, leg0={baseline_leg0_wr}%, post_ext={baseline_ext_wr}%")
    print("\nTop 10 STRONG_SIGNAL patterns:")
    for s in out["strong_signals_ranked"][:15]:
        print(
            f"  {s['name']:58s} | legs={s['unique_legs']:3d} | WR={s['win_rate_legs_pct']:5.1f}% "
            f"(d_shuf={s['delta_vs_shuf_p50_pct']:+5.1f}%) | shuf={s['shuf_p05_p50_p95']} | H1/H2={s['h1_vs_h2_wr']} "
            f"| early={s['med_candles_earlier']}b | saved={s['med_pips_saved']}p"
        )


if __name__ == "__main__":
    main()
