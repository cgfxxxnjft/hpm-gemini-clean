#!/usr/bin/env python3
"""
Stage 3B — 50/50 Win-vs-Loss Extra-Clue Autopsy (BOXES ONLY — ZERO Arrows, ZERO FUT_* inputs).

Step 1: Shallow LightGBM Detective Spotlight (chronological 5-fold leg-block CV)
Step 2: Human-Readable 1-Clue & 2-Clue Visual Split Search with EXACT 1-to-1 Re-Fitted
        100x Intact Leg-Block Shuffle Parity (assert REAL_CFG == SHUF_CFG).
"""

import json
import os
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from joblib import Parallel, delayed
import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.stats import rankdata  # mandatory rankdata, ZERO np.argsort
from sklearn.metrics import roc_auc_score

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE1_CACHE = os.path.join(
    REPO_ROOT, "zz13_box_lab", "cache", "stage1_cadchf_3321_boxes_and_teacher.parquet"
)
OUT_JSON = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage3b_autopsy.json")

BANNED_SUBSTRINGS = (
    "B_Dir_EventCode", "B_StartPivotBar", "B_Swing_", "B_Candle_", "B_PrevLeg_",
    "Volume", "A2_", "A3_", "A4_", "_Med",
)

REAL_CFG = {
    "n_shuffles": 100,
    "shuffle_seed": 20261214,
    "min_legs": 15,
    "max_conds": 2,
    "delete_one_min_gain_pct": 3.0,
    "top_k_1clue_for_pairs": 14,
}
SHUF_CFG = dict(REAL_CFG)
assert REAL_CFG == SHUF_CFG, "REAL_CFG != SHUF_CFG parity violation!"


def safe_med(arr):
    arr = np.asarray(arr, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
    return round(float(np.median(arr)), 2) if len(arr) > 0 else None


def build_causal_extra_clues(comp_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build strictly causal extra-clue features (0 FUT_*, 0 banned columns).
    """
    n = len(comp_df)
    ny_tz = ZoneInfo("America/New_York")
    hours_ny = np.array([
        datetime.fromtimestamp(int(ts), tz=timezone.utc).astimezone(ny_tz).hour
        for ts in comp_df["time"].values
    ], dtype=np.int8)

    atr14 = np.maximum(comp_df["atr14_pips"].values, 1e-6)
    tr_pips = comp_df["range_pips"].values
    atr5 = pd.Series(tr_pips).rolling(5, min_periods=1).mean().values
    atr50 = np.maximum(pd.Series(tr_pips).rolling(50, min_periods=5).mean().values, 1e-6)
    vol_ratio_5_50 = atr5 / atr50

    leg_dir = comp_df["leg_dir"].values
    close_t = comp_df["close_tick"].values
    open_t = comp_df["open_tick"].values
    high_t = comp_df["high_tick"].values
    low_t = comp_df["low_tick"].values
    p0_t = comp_df["p0_tick"].values

    # Reversal-color candle (close in -leg_dir direction)
    rev_color = np.where(leg_dir > 0, close_t < open_t, close_t > open_t).astype(np.int8)
    # Wick on the Bar 0 side (upper wick on UP leg, lower wick on DOWN leg) / candle range
    bar0_side_wick = np.where(
        leg_dir > 0, comp_df["upper_wick_pips"].values, comp_df["lower_wick_pips"].values
    )
    wick_rej_ratio = np.where(tr_pips > 0, bar0_side_wick / tr_pips, 0.0)
    dist_p0_atr = (np.abs(p0_t - close_t) * 0.1) / atr14

    # Box geometry (unit-free)
    prev_h = np.maximum(comp_df["A_PrevLeg_H_pips"].values, 1e-6)
    prev_w = np.maximum(comp_df["A_PrevLeg_W"].values.astype(np.float64), 1.0)
    a5_h = np.nan_to_num(comp_df["P_ORIG_A5_height_pips"].values, nan=0.0)
    a6_h = np.nan_to_num(comp_df["P_ORIG_A6_height_pips"].values, nan=0.0)
    a5_w = np.maximum(comp_df["P_ORIG_A5_width_bars"].values.astype(np.float64), 0.0)
    a6_w = np.maximum(comp_df["P_ORIG_A6_width_bars"].values.astype(np.float64), 0.0)
    a6_h_over_a5_h = np.where(a5_h > 0, a6_h / a5_h, 0.0)
    a6_w_over_a5_w = np.where(a5_w > 0, a6_w / a5_w, 0.0)

    # P vs C overlap for 13-5
    x1, x2 = comp_df["P_ORIG_A5_left_bar"].values, comp_df["P_ORIG_A5_right_bar"].values
    y1, y2 = comp_df["P_ORIG_A5_bottom_tick"].values, comp_df["P_ORIG_A5_top_tick"].values
    X1, X2 = comp_df["C_STAT_A5_left_bar"].values, comp_df["C_STAT_A5_right_bar"].values
    Y1, Y2 = comp_df["C_STAT_A5_bottom_tick"].values, comp_df["C_STAT_A5_top_tick"].values
    p5_disj_c5 = ((x2 < X1) | (X2 < x1) | (y2 < Y1) | (Y2 < y1)).astype(np.int8)
    p5_ovlp_c5 = (1 - p5_disj_c5).astype(np.int8)

    # Causal mid-swing cumulative counters within same leg_id
    leg_ids = comp_df["leg_id"].values
    p0_ext = comp_df["p0_extended"].values
    tr56 = comp_df["P_ORIG_pair_5_6_trans"].values
    ext_cum = np.zeros(n, dtype=np.int16)
    had_disc = np.zeros(n, dtype=np.int8)
    had_conn = np.zeros(n, dtype=np.int8)
    cur_e = 0
    cur_d = 0
    cur_c = 0
    for i in range(n):
        if i == 0 or leg_ids[i] != leg_ids[i - 1]:
            cur_e = 0
            cur_d = 0
            cur_c = 0
        else:
            cur_e += int(p0_ext[i])
            if tr56[i] == "MID_SWING_DISCONNECT":
                cur_d = 1
            if tr56[i] == "MID_SWING_CONNECT":
                cur_c = 1
        ext_cum[i] = cur_e
        had_disc[i] = cur_d
        had_conn[i] = cur_c

    is_hh_ll = np.isin(comp_df["piv_p0_type"].values, ["HH", "LL"]).astype(np.int8)
    is_lh_hl = np.isin(comp_df["piv_p0_type"].values, ["LH", "HL"]).astype(np.int8)

    X = pd.DataFrame({
        "a5_pierce_near": comp_df["P_ORIG_A5_pierce_near"].values.astype(np.int8),
        "a5_close_past_near": comp_df["P_ORIG_A5_close_past_near"].values.astype(np.int8),
        "a6_pierce_near": comp_df["P_ORIG_A6_pierce_near"].values.astype(np.int8),
        "a6_close_past_near": comp_df["P_ORIG_A6_close_past_near"].values.astype(np.int8),
        "a5_time_pos": comp_df["P_ORIG_A5_candle_time_pos"].values.astype(np.int8),
        "a6_time_pos": comp_df["P_ORIG_A6_candle_time_pos"].values.astype(np.int8),
        "body_over_atr14": comp_df["body_pips"].values / atr14,
        "range_over_atr14": tr_pips / atr14,
        "rev_candle_color": rev_color,
        "wick_rej_ratio": wick_rej_ratio,
        "dist_p0_over_atr14": dist_p0_atr,
        "a5_h_over_prev_leg": a5_h / prev_h,
        "a5_w_over_prev_leg": a5_w / prev_w,
        "a6_h_over_a5_h": a6_h_over_a5_h,
        "a6_w_over_a5_w": a6_w_over_a5_w,
        "p5_ovlp_c5": p5_ovlp_c5,
        "p5_disj_c5": p5_disj_c5,
        "curr_over_prev_leg_h": comp_df["A_Swing_H_pips"].values / prev_h,
        "curr_over_prev_leg_w": comp_df["A_Swing_W"].values.astype(np.float64) / prev_w,
        "prev_leg_h_over_atr14": prev_h / atr14,
        "is_breakout_hh_ll": is_hh_ll,
        "is_inside_lh_hl": is_lh_hl,
        "p0_ext_count_so_far": ext_cum,
        "had_disc_56_so_far": had_disc,
        "had_conn_56_so_far": had_conn,
        "bars_since_p0": comp_df["bars_since_p0"].values.astype(np.int16),
        "bars_since_p1": comp_df["bars_since_p1"].values.astype(np.int16),
        "is_asia_ny": ((hours_ny >= 18) | (hours_ny < 3)).astype(np.int8),
        "is_london_ny": ((hours_ny >= 3) & (hours_ny < 8)).astype(np.int8),
        "is_ny_session": ((hours_ny >= 8) & (hours_ny < 17)).astype(np.int8),
        "vol_ratio_5_50": vol_ratio_5_50,
        "is_giant_spike": (tr_pips / atr14 >= 2.0).astype(np.int8),
    })

    # Hard anti-leak assertions
    for c in X.columns:
        assert not c.startswith("FUT_"), f"FUT_ leaked into extra clues: {c}"
        for b in BANNED_SUBSTRINGS:
            assert b not in c, f"Banned substring leaked into extra clues: {c}"
    return X


def build_human_readable_clue_bank(X: pd.DataFrame):
    """Return (cond_names, cond_mat[n x m] bool) of clean, visual, unit-free extra clues."""
    conds = [
        ("Candle Closed Past 13-5 Near Price Wall", X["a5_close_past_near"].values == 1),
        ("Candle Touched/Pierced 13-5 Near Price Wall", X["a5_pierce_near"].values == 1),
        ("Candle Closed Past 13-6 Near Price Wall", X["a6_close_past_near"].values == 1),
        ("Candle Inside 13-5 Box Time Window", X["a5_time_pos"].values == 0),
        ("Candle Before 13-5 Left Time Wall", X["a5_time_pos"].values == -1),
        ("Reversal-Color Candle (Closed Toward Box)", X["rev_candle_color"].values == 1),
        ("Strong Candle Body (>= 0.7 Normal Candles)", X["body_over_atr14"].values >= 0.7),
        ("Small Quiet Candle (Range <= 0.8 Normal Candles)", X["range_over_atr14"].values <= 0.8),
        ("Bar 0 Side Wick Rejection (>= 40% of Candle)", X["wick_rej_ratio"].values >= 0.40),
        ("Price Already Pulled >= 0.6 Normal Candles From Bar 0", X["dist_p0_over_atr14"].values >= 0.6),
        ("Price Already Pulled >= 1.0 Normal Candle From Bar 0", X["dist_p0_over_atr14"].values >= 1.0),
        ("At Least 3 Candles After Bar 0 (Holding)", X["bars_since_p0"].values >= 3),
        ("At Least 5 Candles After Bar 0 (Holding)", X["bars_since_p0"].values >= 5),
        ("Current Leg >= 1.2x Prior Leg Height", X["curr_over_prev_leg_h"].values >= 1.2),
        ("Current Leg <= 0.8x Prior Leg Height", X["curr_over_prev_leg_h"].values <= 0.8),
        ("Breakout Swing (HH or LL Past Prior Pivot)", X["is_breakout_hh_ll"].values == 1),
        ("Inside Swing (LH or HL Inside Prior Pivot)", X["is_inside_lh_hl"].values == 1),
        ("13-5 Projection Box Overlaps 13-5 Confirmed Box", X["p5_ovlp_c5"].values == 1),
        ("13-5 Projection Box Apart From 13-5 Confirmed Box", X["p5_disj_c5"].values == 1),
        ("13-6 Box Height <= 50% of 13-5 Box Height", (X["a6_h_over_a5_h"].values > 0) & (X["a6_h_over_a5_h"].values <= 0.5)),
        ("Bar 0 Already Extended >= 1 Time Earlier on Leg", X["p0_ext_count_so_far"].values >= 1),
        ("Bar 0 Never Extended Yet (Fresh Leg)", X["p0_ext_count_so_far"].values == 0),
        ("Quiet Market (5-Bar Candles < 0.85x 50-Bar Avg)", X["vol_ratio_5_50"].values < 0.85),
        ("Fast Market (5-Bar Candles > 1.15x 50-Bar Avg)", X["vol_ratio_5_50"].values > 1.15),
        ("Asia Session (6 PM - 3 AM Florida)", X["is_asia_ny"].values == 1),
        ("London Session (3 AM - 8 AM Florida)", X["is_london_ny"].values == 1),
        ("New York Session (8 AM - 5 PM Florida)", X["is_ny_session"].values == 1),
    ]
    names = [c[0] for c in conds]
    mat = np.column_stack([c[1].astype(bool) for c in conds])
    return names, mat


def first_bar_per_leg_wr(mask: np.ndarray, y: np.ndarray, leg_ids: np.ndarray):
    idxs = np.where(mask)[0]
    if len(idxs) == 0:
        return 0, 0.0, np.array([], dtype=np.int64)
    seen = set()
    chosen = []
    for i in idxs:
        lid = int(leg_ids[i])
        if lid not in seen:
            seen.add(lid)
            chosen.append(int(i))
    chosen_arr = np.array(chosen, dtype=np.int64)
    n_legs = len(chosen_arr)
    wr = 100.0 * float(np.mean(y[chosen_arr]))
    return n_legs, wr, chosen_arr


def search_best_splits(
    base_mask: np.ndarray,
    cond_mat: np.ndarray,
    cond_names: list,
    y: np.ndarray,
    leg_ids: np.ndarray,
    cfg: dict,
):
    """
    EXACT unified search function used identically for REAL data and all 100 SHUFFLES (assert REAL_CFG == SHUF_CFG).
    Returns (best_1clue_dict, best_2clue_dict).
    """
    m = cond_mat.shape[1]
    min_legs = cfg["min_legs"]
    # 1-clue search
    one_results = []
    for j in range(m):
        mk = base_mask & cond_mat[:, j]
        n_l, wr, _ = first_bar_per_leg_wr(mk, y, leg_ids)
        if n_l >= min_legs:
            one_results.append((wr, n_l, j))

    best_1 = None
    if one_results:
        # Rank by highest WR using rankdata
        wrs = np.array([x[0] for x in one_results], dtype=np.float64)
        rnks = rankdata(-wrs, method="ordinal")
        top_idx = int(np.where(rnks == 1)[0][0])
        wr1, nl1, j1 = one_results[top_idx]
        best_1 = {"wr": wr1, "legs": nl1, "idxs": [j1], "names": [cond_names[j1]]}

    # 2-clue search among top_k_1clue_for_pairs (with delete-one-piece check!)
    best_2 = None
    if cfg["max_conds"] >= 2 and len(one_results) >= 2:
        wrs = np.array([x[0] for x in one_results], dtype=np.float64)
        rnks = rankdata(-wrs, method="ordinal")
        top_pool = [one_results[i] for i in range(len(one_results)) if rnks[i] <= cfg["top_k_1clue_for_pairs"]]
        wr_by_j = {j: wr for (wr, _, j) in one_results}
        two_results = []
        for a in range(len(top_pool)):
            for b in range(a + 1, len(top_pool)):
                ja, jb = top_pool[a][2], top_pool[b][2]
                mk = base_mask & cond_mat[:, ja] & cond_mat[:, jb]
                n_l, wr, _ = first_bar_per_leg_wr(mk, y, leg_ids)
                if n_l >= min_legs:
                    # Delete-one-piece check: 2-clue must beat BOTH single clues by >= delete_one_min_gain_pct
                    if wr >= max(wr_by_j[ja], wr_by_j[jb]) + cfg["delete_one_min_gain_pct"]:
                        two_results.append((wr, n_l, ja, jb))
        if two_results:
            wrs2 = np.array([x[0] for x in two_results], dtype=np.float64)
            rnks2 = rankdata(-wrs2, method="ordinal")
            top2_idx = int(np.where(rnks2 == 1)[0][0])
            wr2, nl2, ja, jb = two_results[top2_idx]
            best_2 = {
                "wr": wr2,
                "legs": nl2,
                "idxs": [ja, jb],
                "names": [cond_names[ja], cond_names[jb]],
                "single_wrs": [round(wr_by_j[ja], 2), round(wr_by_j[jb], 2)],
            }
    return best_1, best_2


def build_leg_block_shuffles(comp_df: pd.DataFrame, cfg: dict):
    leg_ids = comp_df["leg_id"].values
    y_real = comp_df["FUT_p0_is_final_pivot"].values.astype(np.float64)
    unique_legs = np.unique(leg_ids)
    leg_to_rows = {int(lid): np.where(leg_ids == lid)[0] for lid in unique_legs}
    leg_y = {int(lid): y_real[leg_to_rows[int(lid)]] for lid in unique_legs}
    rng = np.random.default_rng(cfg["shuffle_seed"])
    shuf_list = []
    for _ in range(cfg["n_shuffles"]):
        perm = rng.permutation(unique_legs)
        y_s = np.empty_like(y_real)
        for src_lid, dst_lid in zip(unique_legs, perm):
            dst_r = leg_to_rows[int(src_lid)]
            sb = leg_y[int(dst_lid)]
            if len(dst_r) == len(sb):
                y_s[dst_r] = sb
            else:
                pos = np.floor(np.linspace(0, len(sb) - 1, len(dst_r))).astype(np.int64)
                y_s[dst_r] = sb[pos]
        shuf_list.append(y_s)
    return shuf_list


def format_split_details(mask_split, comp_df, win_rate_pct, shuf_best_wrs, clue_names, single_wrs=None):
    leg_ids = comp_df["leg_id"].values
    y = comp_df["FUT_p0_is_final_pivot"].values
    n_legs, wr, chosen = first_bar_per_leg_wr(mask_split, y, leg_ids)
    wins = int(np.sum(y[chosen] == 1.0))
    losses = int(np.sum(y[chosen] == 0.0))

    h1 = chosen[leg_ids[chosen] < 143]
    h2 = chosen[leg_ids[chosen] >= 143]
    h1_wr = round(100.0 * float(np.mean(y[h1])), 2) if len(h1) > 0 else None
    h2_wr = round(100.0 * float(np.mean(y[h2])), 2) if len(h2) > 0 else None

    shuf_arr = np.array([x for x in shuf_best_wrs if x is not None], dtype=np.float64)
    shuf_p50 = round(float(np.percentile(shuf_arr, 50)), 2) if len(shuf_arr) > 0 else None
    shuf_p95 = round(float(np.percentile(shuf_arr, 95)), 2) if len(shuf_arr) > 0 else None
    beats_95 = bool(shuf_p95 is not None and wr > shuf_p95)
    pct_beat = round(100.0 * float(np.mean(shuf_arr < wr)), 1) if len(shuf_arr) > 0 else None

    atr14 = comp_df["atr14_pips"].values[chosen]
    pips_saved = comp_df["FUT_pips_saved_vs_conf"].values[chosen]
    pips_saved_atr = np.where(atr14 > 0, pips_saved / atr14, np.nan)

    def pick_exs(pool):
        if len(pool) == 0:
            return []
        sel = pool if len(pool) <= 3 else pool[np.linspace(0, len(pool) - 1, 3, dtype=int)]
        out = []
        for idx in sel:
            r = comp_df.iloc[int(idx)]
            out.append({
                "row_idx": int(r["row_idx"]),
                "tv_bar_index": int(r["tv_bar_index"]),
                "leg_id": int(r["leg_id"]),
                "leg_dir": int(r["leg_dir"]),
                "dt_ny": str(r["dt_ny"]),
                "candles_earlier": int(r["FUT_candles_earlier"]),
                "pips_saved": round(float(r["FUT_pips_saved_vs_conf"]), 2),
                "stop_dist_p0_pips": round(float(r["FUT_stop_dist_p0_pips"]), 2),
                "rem_profit_room_pips": round(float(r["FUT_rem_profit_room_pips"]), 2) if pd.notna(r["FUT_rem_profit_room_pips"]) else None,
            })
        return out

    return {
        "clues": clue_names,
        "single_clue_wrs_pct": single_wrs,
        "unique_legs": n_legs,
        "wins": wins,
        "losses": losses,
        "win_rate_pct": round(wr, 2),
        "chrono_split": {"h1_legs": int(len(h1)), "h1_wr_pct": h1_wr, "h2_legs": int(len(h2)), "h2_wr_pct": h2_wr},
        "refitted_shuffle_100x": {
            "shuf_best_p50": shuf_p50,
            "shuf_best_p95": shuf_p95,
            "pct_shuffles_beaten": pct_beat,
            "passed_95pct_gate": beats_95,
        },
        "timing_and_pips": {
            "med_candles_earlier": safe_med(comp_df["FUT_candles_earlier"].values[chosen]),
            "med_pips_saved": safe_med(pips_saved),
            "med_pips_saved_atr14": safe_med(pips_saved_atr),
            "med_stop_dist_p0_pips": safe_med(comp_df["FUT_stop_dist_p0_pips"].values[chosen]),
            "med_rem_profit_room_pips": safe_med(comp_df["FUT_rem_profit_room_pips"].values[chosen]),
        },
        "win_examples": pick_exs(chosen[y[chosen] == 1.0]),
        "loss_examples": pick_exs(chosen[y[chosen] == 0.0]),
    }


def main():
    t0 = time.time()
    df = pd.read_parquet(STAGE1_CACHE)
    for c in df.columns:
        for b in BANNED_SUBSTRINGS:
            assert b not in c, f"Banned column found: {c}"

    comp_df = df[df["FUT_p0_is_final_pivot"].notna()].reset_index(drop=True).copy()
    assert int(comp_df["leg_id"].nunique()) == 286
    y = comp_df["FUT_p0_is_final_pivot"].values.astype(np.float64)
    leg_ids = comp_df["leg_id"].values

    X = build_causal_extra_clues(comp_df)
    cond_names, cond_mat = build_human_readable_clue_bank(X)

    # ------------------------------------------------------------------
    # STEP 1: Shallow LightGBM Detective Spotlight (5 Chronological Leg Blocks)
    # ------------------------------------------------------------------
    n_folds = 5
    fold_id = (leg_ids * n_folds) // 286
    oof_preds = np.zeros(len(comp_df), dtype=np.float64)
    gains = np.zeros(X.shape[1], dtype=np.float64)
    for f in range(n_folds):
        tr = fold_id != f
        va = fold_id == f
        model = lgb.LGBMClassifier(
            max_depth=3,
            num_leaves=7,
            n_estimators=60,
            learning_rate=0.06,
            min_child_samples=25,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42 + f,
            verbosity=-1,
            n_jobs=2,
        )
        model.fit(X.iloc[tr], y[tr])
        oof_preds[va] = model.predict_proba(X.iloc[va])[:, 1]
        gains += model.booster_.feature_importance(importance_type="gain")

    oof_auc = round(float(roc_auc_score(y, oof_preds)), 4)
    # Rank LightGBM features via scipy.stats.rankdata (ZERO np.argsort!)
    g_ranks = rankdata(-gains, method="ordinal")
    top_lgb = [None] * len(gains)
    tot_gain = max(float(gains.sum()), 1e-9)
    for col_name, g_val, rnk in zip(X.columns, gains, g_ranks):
        top_lgb[int(rnk) - 1] = {
            "feature": col_name,
            "gain_share_pct": round(100.0 * float(g_val) / tot_gain, 2),
        }

    # ------------------------------------------------------------------
    # STEP 2: 1-Clue & 2-Clue Visual Split Search + 100x Re-Fitted Leg-Block Shuffles
    # ------------------------------------------------------------------
    shuf_y_list = build_leg_block_shuffles(comp_df, SHUF_CFG)

    m56 = comp_df["P_ORIG_pair_5_6_mask"].values
    m67 = comp_df["P_ORIG_pair_6_7_mask"].values
    tr56 = comp_df["P_ORIG_pair_5_6_trans"].values
    same_leg = comp_df["same_leg_as_prev"].values == 1

    target_patterns = [
        ("13-5_vs_13-6_ONLY_Left_Wall_1000", m56 == 8),
        ("13-5_vs_13-6_Locked_Near_Corner_1010", m56 == 10),
        ("13-5_vs_13-6_Locked_Far_Corner_0101", m56 == 5),
        ("13-5_vs_13-6_All_4_Sides_1111", m56 == 15),
        ("13-5_vs_13-6_Completely_Inside_0000", m56 == 0),
        ("Mixed_3Box_5-6_Floating_AND_6-7_Locked", (m56 == 0) & (m67 > 0)),
        ("13-5_Proj_Overlaps_13-5_Conf", X["p5_ovlp_c5"].values == 1),
        ("13-5_vs_13-6_MidSwing_Disconnect", same_leg & (tr56 == "MID_SWING_DISCONNECT")),
    ]

    autopsy_results = {}
    surviving_splits = []

    for pname, bmask in target_patterns:
        base_legs, base_wr, _ = first_bar_per_leg_wr(bmask, y, leg_ids)
        # Real search
        real_1, real_2 = search_best_splits(bmask, cond_mat, cond_names, y, leg_ids, REAL_CFG)
        # 100x re-fitted shuffles in parallel using IDENTICAL search_best_splits & SHUF_CFG
        shuf_res = Parallel(n_jobs=-1, prefer="threads")(
            delayed(search_best_splits)(bmask, cond_mat, cond_names, sy, leg_ids, SHUF_CFG)
            for sy in shuf_y_list
        )
        shuf_1_wrs = [r[0]["wr"] if r[0] is not None else None for r in shuf_res]
        shuf_2_wrs = [r[1]["wr"] if r[1] is not None else None for r in shuf_res]

        entry = {
            "base_pattern": pname,
            "base_unique_legs": base_legs,
            "base_win_rate_pct": round(base_wr, 2),
            "best_1clue_split": None,
            "best_2clue_split": None,
        }
        if real_1 is not None:
            mk1 = bmask & cond_mat[:, real_1["idxs"][0]]
            d1 = format_split_details(mk1, comp_df, real_1["wr"], shuf_1_wrs, real_1["names"])
            entry["best_1clue_split"] = d1
            if d1["refitted_shuffle_100x"]["passed_95pct_gate"]:
                surviving_splits.append({"pattern": pname, "type": "1-clue", **d1})
        if real_2 is not None:
            mk2 = bmask & cond_mat[:, real_2["idxs"][0]] & cond_mat[:, real_2["idxs"][1]]
            d2 = format_split_details(
                mk2, comp_df, real_2["wr"], shuf_2_wrs, real_2["names"], real_2["single_wrs"]
            )
            entry["best_2clue_split"] = d2
            if d2["refitted_shuffle_100x"]["passed_95pct_gate"]:
                surviving_splits.append({"pattern": pname, "type": "2-clue", **d2})

        autopsy_results[pname] = entry

    out = {
        "script": "zz13_box_lab/stage3b_50_50_clue_autopsy.py",
        "elapsed_sec": round(time.time() - t0, 2),
        "real_cfg": REAL_CFG,
        "shuf_cfg": SHUF_CFG,
        "cfg_parity_verified": (REAL_CFG == SHUF_CFG),
        "extra_clue_input_cols": list(X.columns),
        "human_clue_bank_size": len(cond_names),
        "lgbm_detective_spotlight": {
            "cv_folds": n_folds,
            "oof_auc": oof_auc,
            "top_15_features": top_lgb[:15],
        },
        "surviving_95pct_splits_count": len(surviving_splits),
        "surviving_95pct_splits": surviving_splits,
        "autopsy_by_pattern": autopsy_results,
    }

    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)

    print(
        f"[Stage 3B OK] LightGBM 5-fold OOF AUC={oof_auc} | "
        f"Surviving 95% re-fitted splits={len(surviving_splits)} in {out['elapsed_sec']}s"
    )
    print("Top 8 LightGBM Detective Features:")
    for f_it in top_lgb[:8]:
        print(f"  {f_it['feature']:28s}: {f_it['gain_share_pct']:5.2f}%")
    print("\nBest 1-Clue & 2-Clue Splits per Pattern:")
    for pname, ed in autopsy_results.items():
        b1 = ed["best_1clue_split"]
        b2 = ed["best_2clue_split"]
        s1 = (
            f"1C: {b1['win_rate_pct']}% ({b1['wins']}/{b1['unique_legs']}, p95={b1['refitted_shuffle_100x']['shuf_best_p95']}%, PASS={b1['refitted_shuffle_100x']['passed_95pct_gate']}) [{b1['clues'][0]}]"
            if b1 else "1C: None"
        )
        s2 = (
            f"2C: {b2['win_rate_pct']}% ({b2['wins']}/{b2['unique_legs']}, p95={b2['refitted_shuffle_100x']['shuf_best_p95']}%, PASS={b2['refitted_shuffle_100x']['passed_95pct_gate']}) [{' + '.join(b2['clues'])}]"
            if b2 else "2C: None"
        )
        print(f"  {pname} (base {ed['base_win_rate_pct']}% on {ed['base_unique_legs']} legs):")
        print(f"    {s1}")
        print(f"    {s2}")


if __name__ == "__main__":
    main()
