#!/usr/bin/env python3
"""
Stage 2 — Exhaustive BOXES-ONLY Pattern Census for Pure Zigzag 13 (13-5..13-9 ONLY).

Covers:
  1) All 10 setting pairs x 16 exact 4-edge bitmasks (P_ORIG, C_STAT, P_EBAR)
     + Range-vs-Range vs Point-Box breakdown
     + Mathematical nesting violation check
     + Exact sum-to-3,321 accounting (Active + One Inactive + Both Inactive)
     + Candles, Unique Legs (out of 287 true legs), Unique Episodes, 3+ Florida dates
  2) Projection (P_ORIG) vs Confirmed (C_STAT) across all 5x5 = 25 combinations
     + Mutually exclusive spatial taxonomy + exact shared wall counts
  3) Multi-box webs (3, 4, 5 boxes together) via NetworkX + exact 5-box full-chart state fingerprints
  4) Mid-swing dynamic transitions (within the SAME leg_id) for all settings & pairs
"""

import json
import os
import time
from collections import Counter, defaultdict

import networkx as nx
import numpy as np
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE1_CACHE = os.path.join(
    REPO_ROOT, "zz13_box_lab", "cache", "stage1_cadchf_3321_boxes_and_teacher.parquet"
)
OUT_JSON = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage2_box_census.json")
OUT_TXT = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage2_box_census_summary.txt")

SETTINGS = [5, 6, 7, 8, 9]
PAIRS = [(i, j) for idx_i, i in enumerate(SETTINGS) for j in SETTINGS[idx_i + 1 :]]
FAMILIES = ["P_ORIG", "C_STAT", "P_EBAR"]

MASK_NAMES = {
    0: "0000_Completely_Inside_0_Walls",
    1: "0001_Only_Far_Price",
    2: "0010_Only_Near_Price",
    3: "0011_Near_and_Far_Price_Same_Height",
    4: "0100_Only_Right_Wall",
    5: "0101_Locked_Far_Corner_Right_Far",
    6: "0110_Right_and_Near_Price",
    7: "0111_Right_Near_Far_3_Walls",
    8: "1000_Only_Left_Wall",
    9: "1001_Left_and_Far_Price",
    10: "1010_Locked_Near_Corner_Left_Near",
    11: "1011_Left_Near_Far_3_Walls",
    12: "1100_Left_and_Right_Same_Width",
    13: "1101_Left_Right_Far_3_Walls",
    14: "1110_Left_Right_Near_3_Walls",
    15: "1111_All_4_Sides_Exact_Match",
}


def count_episodes(idxs: np.ndarray, leg_ids: np.ndarray) -> int:
    """Count consecutive runs of indices within the same leg_id."""
    if len(idxs) == 0:
        return 0
    eps = 1
    for k in range(1, len(idxs)):
        if idxs[k] != idxs[k - 1] + 1 or leg_ids[idxs[k]] != leg_ids[idxs[k - 1]]:
            eps += 1
    return eps


def pick_examples(idxs: np.ndarray, df: pd.DataFrame, max_n: int = 3):
    """Pick up to max_n well-spaced examples from distinct legs if possible."""
    if len(idxs) == 0:
        return []
    # Prefer distinct legs, spread across the dataset
    leg_ids = df["leg_id"].values
    seen_legs = set()
    distinct_idxs = []
    for i in idxs:
        lid = int(leg_ids[i])
        if lid not in seen_legs:
            seen_legs.add(lid)
            distinct_idxs.append(int(i))
    pool = distinct_idxs if len(distinct_idxs) >= max_n else [int(x) for x in idxs]
    if len(pool) <= max_n:
        chosen = pool
    else:
        pos = np.linspace(0, len(pool) - 1, max_n, dtype=int)
        chosen = [pool[p] for p in pos]
    out = []
    for i in chosen:
        out.append(
            {
                "row_idx": int(i),
                "tv_bar_index": int(df["tv_bar_index"].iloc[i]),
                "leg_id": int(df["leg_id"].iloc[i]),
                "leg_dir": int(df["leg_dir"].iloc[i]),
                "dt_ny": str(df["dt_ny"].iloc[i]),
            }
        )
    return out


def run_pair_census(df: pd.DataFrame):
    n = len(df)
    leg_ids = df["leg_id"].values
    sb_vals = df["A_StartPivotBar"].values
    results = {}

    for fam in FAMILIES:
        fam_res = {}
        for i_s, j_s in PAIRS:
            pair_key = f"13-{i_s}_vs_13-{j_s}"
            act_i = df[f"{fam}_A{i_s}_active"].values == 1
            act_j = df[f"{fam}_A{j_s}_active"].values == 1
            pt_i = df[f"{fam}_A{i_s}_is_point"].values == 1
            pt_j = df[f"{fam}_A{j_s}_is_point"].values == 1
            mask = df[f"{fam}_pair_{i_s}_{j_s}_mask"].values

            both_act = act_i & act_j
            one_inact = act_i ^ act_j
            both_inact = (~act_i) & (~act_j)
            assert int(both_act.sum() + one_inact.sum() + both_inact.sum()) == n

            # Check mathematical nesting: does higher-pivot box j EVER protrude outside lower-pivot box i?
            # Since j > i, pattern j is a stricter subset of pattern i's historical matches,
            # so mathematically rmin_j >= rmin_i and rmax_j <= rmax_i -> box j must lie inside box i.
            lb_i = df[f"{fam}_A{i_s}_left_bar"].values
            rb_i = df[f"{fam}_A{i_s}_right_bar"].values
            tt_i = df[f"{fam}_A{i_s}_top_tick"].values
            bt_i = df[f"{fam}_A{i_s}_bottom_tick"].values
            lb_j = df[f"{fam}_A{j_s}_left_bar"].values
            rb_j = df[f"{fam}_A{j_s}_right_bar"].values
            tt_j = df[f"{fam}_A{j_s}_top_tick"].values
            bt_j = df[f"{fam}_A{j_s}_bottom_tick"].values

            nv_left = int(np.sum(both_act & (lb_j < lb_i)))
            nv_right = int(np.sum(both_act & (rb_j > rb_i)))
            nv_top = int(np.sum(both_act & (tt_j > tt_i)))
            nv_bot = int(np.sum(both_act & (bt_j < bt_i)))
            nv_any = int(
                np.sum(
                    both_act
                    & ((lb_j < lb_i) | (rb_j > rb_i) | (tt_j > tt_i) | (bt_j < bt_i))
                )
            )

            masks_dict = {}
            mask_sum = 0
            for m in range(16):
                idxs = np.where(both_act & (mask == m))[0]
                cnt = int(len(idxs))
                mask_sum += cnt
                both_range_cnt = int(np.sum((~pt_i[idxs]) & (~pt_j[idxs]))) if cnt > 0 else 0
                either_point_cnt = int(np.sum(pt_i[idxs] | pt_j[idxs])) if cnt > 0 else 0
                both_point_cnt = int(np.sum(pt_i[idxs] & pt_j[idxs])) if cnt > 0 else 0
                masks_dict[MASK_NAMES[m]] = {
                    "mask_int": m,
                    "candles": cnt,
                    "pct_of_active": round(100.0 * cnt / max(int(both_act.sum()), 1), 2),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))) if cnt > 0 else 0,
                    "unique_start_pivots": int(len(np.unique(sb_vals[idxs]))) if cnt > 0 else 0,
                    "episodes": count_episodes(idxs, leg_ids),
                    "both_range_candles": both_range_cnt,
                    "either_point_candles": either_point_cnt,
                    "both_point_candles": both_point_cnt,
                    "examples": pick_examples(idxs, df, 3),
                }

            assert mask_sum == int(both_act.sum()), f"Mask sum mismatch on {fam} {pair_key}"
            assert mask_sum + int(one_inact.sum()) + int(both_inact.sum()) == n

            fam_res[pair_key] = {
                "total_candles": n,
                "both_active_candles": int(both_act.sum()),
                "one_inactive_candles": int(one_inact.sum()),
                "both_inactive_candles": int(both_inact.sum()),
                "only_i_active_candles": int(np.sum(act_i & (~act_j))),
                "only_j_active_candles": int(np.sum((~act_i) & act_j)),
                "nested_violations": {
                    "any": nv_any,
                    "left": nv_left,
                    "right": nv_right,
                    "top": nv_top,
                    "bottom": nv_bot,
                },
                "masks_observed_count": int(sum(1 for v in masks_dict.values() if v["candles"] > 0)),
                "masks": masks_dict,
            }
        results[fam] = fam_res
    return results


def run_proj_vs_conf_census(df: pd.DataFrame):
    """P_ORIG vs C_STAT across all 5x5 = 25 combinations."""
    n = len(df)
    leg_ids = df["leg_id"].values
    out = {}

    for kp in SETTINGS:
        for kc in SETTINGS:
            key = f"P_13-{kp}_vs_C_13-{kc}"
            ap = df[f"P_ORIG_A{kp}_active"].values == 1
            ac = df[f"C_STAT_A{kc}_active"].values == 1
            both = ap & ac
            one_inact = ap ^ ac
            both_inact = (~ap) & (~ac)

            lb_p = df[f"P_ORIG_A{kp}_left_bar"].values
            rb_p = df[f"P_ORIG_A{kp}_right_bar"].values
            tt_p = df[f"P_ORIG_A{kp}_top_tick"].values
            bt_p = df[f"P_ORIG_A{kp}_bottom_tick"].values

            lb_c = df[f"C_STAT_A{kc}_left_bar"].values
            rb_c = df[f"C_STAT_A{kc}_right_bar"].values
            tt_c = df[f"C_STAT_A{kc}_top_tick"].values
            bt_c = df[f"C_STAT_A{kc}_bottom_tick"].values

            cats = {
                "All_4_Sides_Exact_Match": [],
                "Projection_Completely_Inside_Confirmed": [],
                "Confirmed_Completely_Inside_Projection": [],
                "Disjoint_Zero_Touch": [],
                "Boundary_Touch_Only": [],
                "Partial_Overlap_Straddle": [],
            }
            wall_hits = Counter()

            for i in np.where(both)[0]:
                x1, x2, y1, y2 = int(lb_p[i]), int(rb_p[i]), int(bt_p[i]), int(tt_p[i])
                X1, X2, Y1, Y2 = int(lb_c[i]), int(rb_c[i]), int(bt_c[i]), int(tt_c[i])

                if x1 == X1: wall_hits["Left==Left"] += 1
                if x2 == X2: wall_hits["Right==Right"] += 1
                if x1 == X2: wall_hits["P_Left==C_Right"] += 1
                if x2 == X1: wall_hits["P_Right==C_Left"] += 1
                if y2 == Y2: wall_hits["Top==Top"] += 1
                if y1 == Y1: wall_hits["Bottom==Bottom"] += 1
                if y2 == Y1: wall_hits["P_Top==C_Bottom"] += 1
                if y1 == Y2: wall_hits["P_Bottom==C_Top"] += 1

                if x1 == X1 and x2 == X2 and y1 == Y1 and y2 == Y2:
                    cats["All_4_Sides_Exact_Match"].append(i)
                elif x1 >= X1 and x2 <= X2 and y1 >= Y1 and y2 <= Y2:
                    cats["Projection_Completely_Inside_Confirmed"].append(i)
                elif X1 >= x1 and X2 <= x2 and Y1 >= y1 and Y2 <= y2:
                    cats["Confirmed_Completely_Inside_Projection"].append(i)
                elif x2 < X1 or X2 < x1 or y2 < Y1 or Y2 < y1:
                    cats["Disjoint_Zero_Touch"].append(i)
                elif min(x2, X2) == max(x1, X1) or min(y2, Y2) == max(y1, Y1):
                    cats["Boundary_Touch_Only"].append(i)
                else:
                    cats["Partial_Overlap_Straddle"].append(i)

            cat_summary = {}
            tot_chk = 0
            for cname, idxs_list in cats.items():
                idxs = np.array(idxs_list, dtype=np.int64)
                cnt = int(len(idxs))
                tot_chk += cnt
                cat_summary[cname] = {
                    "candles": cnt,
                    "pct_of_active": round(100.0 * cnt / max(int(both.sum()), 1), 2),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))) if cnt > 0 else 0,
                    "episodes": count_episodes(idxs, leg_ids),
                    "examples": pick_examples(idxs, df, 3),
                }
            assert tot_chk == int(both.sum())
            assert tot_chk + int(one_inact.sum()) + int(both_inact.sum()) == n

            out[key] = {
                "total_candles": n,
                "both_active_candles": int(both.sum()),
                "one_inactive_candles": int(one_inact.sum()),
                "both_inactive_candles": int(both_inact.sum()),
                "spatial_relations": cat_summary,
                "exact_shared_walls": dict(wall_hits),
            }
    return out


def run_multibox_webs(df: pd.DataFrame):
    """
    3, 4, and 5 box simultaneous webs via NetworkX connected components +
    exact 5-box full-chart configuration fingerprints.
    """
    n = len(df)
    leg_ids = df["leg_id"].values
    out = {}

    wall_types = [
        ("Left_Wall", lambda b: (b["lb"],)),
        ("Right_Wall", lambda b: (b["rb"],)),
        ("Near_Price", lambda b: (b["nt"],)),
        ("Far_Price", lambda b: (b["ft"],)),
        ("Locked_Near_Corner", lambda b: (b["lb"], b["nt"])),
        ("Locked_Far_Corner", lambda b: (b["rb"], b["ft"])),
        ("All_4_Sides", lambda b: (b["lb"], b["rb"], b["nt"], b["ft"])),
    ]

    for fam in FAMILIES:
        # 1) Full 5-box state fingerprint: active tuple (5 bools) + 10 pair masks
        act_cols = [df[f"{fam}_A{k}_active"].values for k in SETTINGS]
        mask_cols = [df[f"{fam}_pair_{i}_{j}_mask"].values for (i, j) in PAIRS]

        fp_to_rows = defaultdict(list)
        active_count_hist = Counter()
        for t in range(n):
            acts = tuple(int(act_cols[idx][t]) for idx in range(5))
            active_count_hist[sum(acts)] += 1
            masks = tuple(int(mask_cols[idx][t]) for idx in range(10))
            fp = (acts, masks)
            fp_to_rows[fp].append(t)

        # Rank top 25 full 5-box states
        sorted_fps = sorted(fp_to_rows.items(), key=lambda kv: -len(kv[1]))
        top_states = []
        for (acts, masks), rows_list in sorted_fps[:25]:
            idxs = np.array(rows_list, dtype=np.int64)
            active_settings = [f"13-{SETTINGS[idx]}" for idx in range(5) if acts[idx] == 1]
            pair_desc = {}
            for p_idx, (i_s, j_s) in enumerate(PAIRS):
                if masks[p_idx] >= 0:
                    pair_desc[f"{i_s}-{j_s}"] = MASK_NAMES[masks[p_idx]]
            top_states.append(
                {
                    "active_settings": active_settings,
                    "n_active": len(active_settings),
                    "pair_masks": pair_desc,
                    "candles": int(len(idxs)),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))),
                    "episodes": count_episodes(idxs, leg_ids),
                    "examples": pick_examples(idxs, df, 3),
                }
            )

        # 2) Multi-box shared-wall stacks (sizes 3, 4, 5) via NetworkX connected components
        # Pre-fetch arrays
        arrs = {}
        for k in SETTINGS:
            arrs[k] = {
                "act": df[f"{fam}_A{k}_active"].values,
                "lb": df[f"{fam}_A{k}_left_bar"].values,
                "rb": df[f"{fam}_A{k}_right_bar"].values,
                "nt": df[f"{fam}_A{k}_near_tick"].values,
                "ft": df[f"{fam}_A{k}_far_tick"].values,
            }

        stacks_by_wall = {}
        for wname, key_fn in wall_types:
            size_rows = {3: [], 4: [], 5: []}
            subset_rows = defaultdict(list)
            for t in range(n):
                active_k = [k for k in SETTINGS if arrs[k]["act"][t] == 1]
                if len(active_k) < 3:
                    continue
                G = nx.Graph()
                G.add_nodes_from(active_k)
                vals = {}
                for k in active_k:
                    vals[k] = key_fn(
                        {
                            "lb": int(arrs[k]["lb"][t]),
                            "rb": int(arrs[k]["rb"][t]),
                            "nt": int(arrs[k]["nt"][t]),
                            "ft": int(arrs[k]["ft"][t]),
                        }
                    )
                for idx_a in range(len(active_k)):
                    for idx_b in range(idx_a + 1, len(active_k)):
                        ka, kb = active_k[idx_a], active_k[idx_b]
                        if vals[ka] == vals[kb]:
                            G.add_edge(ka, kb)
                max_cc = 0
                for cc in nx.connected_components(G):
                    sz = len(cc)
                    if sz >= 3:
                        if sz > max_cc:
                            max_cc = sz
                        sub_key = "+".join(f"13-{k}" for k in sorted(cc))
                        subset_rows[sub_key].append(t)
                if max_cc >= 3:
                    size_rows[max_cc].append(t)

            # Build summary
            size_summary = {}
            for sz in (3, 4, 5):
                idxs = np.array(size_rows[sz], dtype=np.int64)
                size_summary[f"max_stack_{sz}_boxes"] = {
                    "candles": int(len(idxs)),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))) if len(idxs) > 0 else 0,
                    "episodes": count_episodes(idxs, leg_ids),
                    "examples": pick_examples(idxs, df, 3),
                }
            subset_summary = {}
            for sub_key, rlist in sorted(subset_rows.items(), key=lambda kv: -len(kv[1])):
                idxs = np.array(rlist, dtype=np.int64)
                subset_summary[sub_key] = {
                    "stack_size": sub_key.count("+") + 1,
                    "candles": int(len(idxs)),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))),
                    "episodes": count_episodes(idxs, leg_ids),
                    "examples": pick_examples(idxs, df, 3),
                }
            stacks_by_wall[wname] = {
                "by_max_stack_size": size_summary,
                "by_exact_subset": subset_summary,
            }

        out[fam] = {
            "distinct_full_5box_states": int(len(fp_to_rows)),
            "active_box_count_histogram": {str(k): int(v) for k, v in sorted(active_count_hist.items())},
            "top_25_full_5box_states": top_states,
            "multibox_stacks_3_to_5": stacks_by_wall,
        }
    return out


def run_mid_swing_census(df: pd.DataFrame):
    """Exact mid-swing ratio flips and pair connect/disconnect transitions within SAME leg_id."""
    same_leg = df["same_leg_as_prev"].values == 1
    leg_ids = df["leg_id"].values
    out = {}

    # 1) Per-setting mid-swing ratio flips (P_ORIG and P_EBAR share P ratios; also check C_STAT staticness)
    per_setting = {}
    for fam in ("P_ORIG", "P_EBAR"):
        per_setting[fam] = {}
        for k in SETTINGS:
            rmin_c = int(df[f"{fam}_A{k}_rmin_changed"].sum())
            rmax_c = int(df[f"{fam}_A{k}_rmax_changed"].sum())
            rany_c = int(df[f"{fam}_A{k}_ratio_changed"].sum())
            app_c = int(df[f"{fam}_A{k}_box_appeared"].sum())
            van_c = int(df[f"{fam}_A{k}_box_vanished"].sum())
            # How many ratio flips happened WITHOUT p0 extending vs WITH p0 extending?
            rany_mask = df[f"{fam}_A{k}_ratio_changed"].values == 1
            p0_ext = df["p0_extended"].values == 1
            flips_with_ext = int(np.sum(rany_mask & p0_ext))
            flips_without_ext = int(np.sum(rany_mask & (~p0_ext)))
            per_setting[fam][f"13-{k}"] = {
                "rmin_changed_bars": rmin_c,
                "rmax_changed_bars": rmax_c,
                "any_ratio_changed_bars": rany_c,
                "flips_with_p0_extension": flips_with_ext,
                "flips_without_p0_extension": flips_without_ext,
                "box_appeared_mid_swing": app_c,
                "box_vanished_mid_swing": van_c,
                "unique_legs_with_ratio_flip": int(len(np.unique(leg_ids[rany_mask]))) if rany_c > 0 else 0,
            }

    # Verify C_STAT staticness within same leg
    c_stat_changes = {}
    for k in SETTINGS:
        rmin = df[f"C_STAT_A{k}_rmin"].values
        rmax = df[f"C_STAT_A{k}_rmax"].values
        chg = 0
        for t in range(1, len(df)):
            if same_leg[t]:
                if (np.isnan(rmin[t]) != np.isnan(rmin[t - 1])) or (
                    not np.isnan(rmin[t]) and rmin[t] != rmin[t - 1]
                ):
                    chg += 1
                elif (np.isnan(rmax[t]) != np.isnan(rmax[t - 1])) or (
                    not np.isnan(rmax[t]) and rmax[t] != rmax[t - 1]
                ):
                    chg += 1
        c_stat_changes[f"13-{k}"] = chg

    # 2) Pair transition matrices within SAME leg_id
    pair_trans = {}
    for fam in FAMILIES:
        pair_trans[fam] = {}
        for i_s, j_s in PAIRS:
            pkey = f"13-{i_s}_vs_13-{j_s}"
            tr = df[f"{fam}_pair_{i_s}_{j_s}_trans"].values
            pm = df[f"{fam}_pair_{i_s}_{j_s}_prev_mask"].values
            cm = df[f"{fam}_pair_{i_s}_{j_s}_mask"].values

            tr_counts = Counter(tr[same_leg])
            # Detailed prev_mask -> curr_mask for all active-to-active changes
            detail_rows = defaultdict(list)
            cat_rows = defaultdict(list)
            for t in np.where(same_leg)[0]:
                tcat = str(tr[t])
                cat_rows[tcat].append(t)
                if tcat in (
                    "MID_SWING_CONNECT",
                    "MID_SWING_DISCONNECT",
                    "LOCK_UPGRADE",
                    "LOCK_DOWNGRADE",
                    "LOCK_SWAP",
                ):
                    key_d = f"{MASK_NAMES[int(pm[t])]}  -->  {MASK_NAMES[int(cm[t])]}"
                    detail_rows[key_d].append(t)

            # Build examples for major transition categories
            cat_examples = {}
            for cname in (
                "MID_SWING_CONNECT",
                "MID_SWING_DISCONNECT",
                "LOCK_UPGRADE",
                "LOCK_DOWNGRADE",
                "LOCK_SWAP",
                "PAIR_APPEARED",
                "PAIR_VANISHED",
            ):
                idxs = np.array(cat_rows.get(cname, []), dtype=np.int64)
                ex_list = []
                for ex in pick_examples(idxs, df, 3):
                    r_i = ex["row_idx"]
                    ex["prev_dt_ny"] = str(df["dt_ny"].iloc[r_i - 1])
                    ex["prev_mask"] = MASK_NAMES[int(pm[r_i])] if int(pm[r_i]) >= 0 else "INACTIVE"
                    ex["curr_mask"] = MASK_NAMES[int(cm[r_i])] if int(cm[r_i]) >= 0 else "INACTIVE"
                    ex["p0_extended_on_bar"] = int(df["p0_extended"].iloc[r_i])
                    ex_list.append(ex)
                cat_examples[cname] = {
                    "candles": int(len(idxs)),
                    "unique_legs": int(len(np.unique(leg_ids[idxs]))) if len(idxs) > 0 else 0,
                    "examples": ex_list,
                }

            # Top specific wall-to-wall switches
            top_switches = []
            for dkey, rlist in sorted(detail_rows.items(), key=lambda kv: -len(kv[1]))[:15]:
                idxs = np.array(rlist, dtype=np.int64)
                exs = []
                for ex in pick_examples(idxs, df, 3):
                    r_i = ex["row_idx"]
                    ex["prev_dt_ny"] = str(df["dt_ny"].iloc[r_i - 1])
                    ex["p0_extended_on_bar"] = int(df["p0_extended"].iloc[r_i])
                    exs.append(ex)
                top_switches.append(
                    {
                        "transition": dkey,
                        "candles": int(len(idxs)),
                        "unique_legs": int(len(np.unique(leg_ids[idxs]))),
                        "examples": exs,
                    }
                )

            pair_trans[fam][pkey] = {
                "same_leg_bars_total": int(same_leg.sum()),
                "transition_counts": {k: int(v) for k, v in sorted(tr_counts.items())},
                "major_categories": cat_examples,
                "top_wall_to_wall_switches": top_switches,
            }

    out["per_setting_mid_swing"] = per_setting
    out["c_stat_mid_swing_ratio_changes_check"] = c_stat_changes
    out["pair_transitions"] = pair_trans
    return out


def main():
    t0 = time.time()
    df = pd.read_parquet(STAGE1_CACHE)
    n = len(df)
    assert n == 3321, f"Expected 3321 rows, got {n}"

    pair_census = run_pair_census(df)
    proj_vs_conf = run_proj_vs_conf_census(df)
    multibox_webs = run_multibox_webs(df)
    mid_swing = run_mid_swing_census(df)

    # Compute high-level summary stats
    total_nested_violations = {
        fam: int(sum(v["nested_violations"]["any"] for v in pair_census[fam].values()))
        for fam in FAMILIES
    }

    census = {
        "script": "zz13_box_lab/stage2_exhaustive_box_census.py",
        "elapsed_sec": round(time.time() - t0, 2),
        "n_rows": n,
        "true_distinct_legs": int(df["leg_id"].max() + 1),
        "unique_start_pivot_bars": int(df["A_StartPivotBar"].nunique()),
        "total_nested_violations_by_family": total_nested_violations,
        "pair_census": pair_census,
        "proj_vs_conf_25_pairs": proj_vs_conf,
        "multibox_webs": multibox_webs,
        "mid_swing_dynamics": mid_swing,
    }

    with open(OUT_JSON, "w") as f:
        json.dump(census, f, indent=2)

    # Write concise human-readable text dump for fast inspection
    lines = []
    lines.append(f"STAGE 2 EXHAUSTIVE BOX CENSUS (13-5..13-9 ONLY) | {n} bars | {census['true_distinct_legs']} legs")
    lines.append(f"Nested violations by family: {total_nested_violations}")
    lines.append("")
    for fam in FAMILIES:
        mw = multibox_webs[fam]
        lines.append(f"=== {fam}: {mw['distinct_full_5box_states']} distinct 5-box states | active hist: {mw['active_box_count_histogram']} ===")
        for pkey, pdata in pair_census[fam].items():
            obs = pdata["masks_observed_count"]
            top3 = sorted(pdata["masks"].items(), key=lambda kv: -kv[1]["candles"])[:3]
            top_str = ", ".join(f"{k.split('_')[0]}={v['candles']}" for k, v in top3 if v["candles"] > 0)
            lines.append(
                f"  {pkey}: active={pdata['both_active_candles']} (1-inact={pdata['one_inactive_candles']}, 2-inact={pdata['both_inactive_candles']}) "
                f"| masks_seen={obs}/16 | nested_viol={pdata['nested_violations']['any']} | top: {top_str}"
            )
        lines.append("")

    lines.append("=== SAME-SETTING PROJECTION (P_ORIG) vs CONFIRMED (C_STAT) ===")
    for k in SETTINGS:
        pvc = proj_vs_conf[f"P_13-{k}_vs_C_13-{k}"]
        sr = pvc["spatial_relations"]
        lines.append(
            f"  13-{k}: active={pvc['both_active_candles']} | "
            f"Disjoint={sr['Disjoint_Zero_Touch']['candles']}, "
            f"Touch={sr['Boundary_Touch_Only']['candles']}, "
            f"Overlap={sr['Partial_Overlap_Straddle']['candles']}, "
            f"P_in_C={sr['Projection_Completely_Inside_Confirmed']['candles']}, "
            f"C_in_P={sr['Confirmed_Completely_Inside_Projection']['candles']}, "
            f"Exact={sr['All_4_Sides_Exact_Match']['candles']}"
        )

    lines.append("")
    lines.append("=== MID-SWING TRANSITIONS (P_ORIG) ===")
    for pkey, tdata in mid_swing["pair_transitions"]["P_ORIG"].items():
        tc = tdata["transition_counts"]
        lines.append(
            f"  {pkey}: CONN={tc.get('MID_SWING_CONNECT',0)}, DISC={tc.get('MID_SWING_DISCONNECT',0)}, "
            f"UP={tc.get('LOCK_UPGRADE',0)}, DOWN={tc.get('LOCK_DOWNGRADE',0)}, SWAP={tc.get('LOCK_SWAP',0)}, "
            f"APP={tc.get('PAIR_APPEARED',0)}, VAN={tc.get('PAIR_VANISHED',0)}"
        )

    with open(OUT_TXT, "w") as f:
        f.write("\n".join(lines) + "\n")

    print("\n".join(lines))
    print(f"\n[Stage 2 OK] Saved {OUT_JSON} and {OUT_TXT} in {census['elapsed_sec']}s")


if __name__ == "__main__":
    main()
