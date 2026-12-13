#!/usr/bin/env python3
"""
Stage 3C — Dark TradingView PNG Chart Renderer (5 Charts, BOXES ONLY, ZERO Arrows, ZERO Jargon).

Generates under zz13_box_lab/charts/:
  1) chart2b_missing_5_pair_patterns_and_mixed_chain.png (6-panel visual dictionary: E, F, G, H, I, J)
  2) chart4_stage3_only_left_win_vs_loss.png             (13-5 vs 13-6 ONLY Left Side: Real WIN vs Real LOSS)
  3) chart5_stage3_mid_swing_switch_win_vs_loss.png      (13-5 vs 13-6 Mid-Swing Lock Downgrade: Real Continuation vs Reversal)
  4) chart6_stage3_top_box_pattern_win_vs_loss.png       (13-5 vs 13-6 Locked Far Corner: Real Continuation vs Reversal)
  5) chart7_stage3_50_50_split_autopsy.png               (13-5 vs 13-6 Locked Near Corner + Close Past Near Wall: Real WIN vs LOSS)
"""

import json
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE1_CACHE = os.path.join(
    REPO_ROOT, "zz13_box_lab", "cache", "stage1_cadchf_3321_boxes_and_teacher.parquet"
)
STAGE3A_JSON = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage3a_meanings.json")
STAGE3B_JSON = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage3b_autopsy.json")
CHART_DIR = os.path.join(REPO_ROOT, "zz13_box_lab", "charts")
OUT_META = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage3_charts_meta.json")

TV_BAR_OFFSET = 8119
BG_DARK = "#131722"
GRID_DARK = "#1e222d"
AXIS_TEXT = "#b2b5be"
TITLE_TEXT = "#f0f3fa"
CANDLE_UP = "#26a69a"
CANDLE_DN = "#ef5350"
ZZ_UP = "#26a69a"
ZZ_DN = "#ff7043"
ZZ_LIVE = "#ffca28"
BAR0_GOLD = "#ffd54f"
AFTER_SHADE = "#263238"

SETTING_COLORS = {
    5: "#29b6f6",  # Sky Blue
    6: "#ff9800",  # Vivid Orange
    7: "#ab47bc",  # Crisp Purple
    8: "#66bb6a",  # Mint Green
    9: "#ec407a",  # Magenta
}


def draw_candlesticks(ax, df_win, tv_bars):
    o = df_win["open"].values
    h = df_win["high"].values
    l = df_win["low"].values
    c = df_win["close"].values
    for idx in range(len(df_win)):
        x = tv_bars[idx]
        up = c[idx] >= o[idx]
        col = CANDLE_UP if up else CANDLE_DN
        ax.plot([x, x], [l[idx], h[idx]], color=col, linewidth=1.0, zorder=2)
        body_lo = min(o[idx], c[idx])
        body_hi = max(o[idx], c[idx])
        body_h = max(body_hi - body_lo, 0.000015)
        ax.add_patch(
            Rectangle((x - 0.34, body_lo), 0.68, body_h, facecolor=col, edgecolor=col, linewidth=0.6, zorder=3)
        )


def draw_zigzag_legs(ax, df, row_idx, x_min, x_max):
    row = df.iloc[row_idx]
    pts = [
        (int(row["p0_bar"]), float(row["p0_price"])),
        (int(row["p1_bar"]), float(row["p1_price"])),
        (int(row["p2_bar"]), float(row["p2_price"])),
    ]
    for m in range(3, 11):
        pb = int(row[f"piv_p{m}_bar"])
        pt = int(row[f"piv_p{m}_tick"])
        if pb >= 0 and pt >= 0:
            pts.append((pb, pt / 100000.0))
    for idx in range(len(pts) - 1, 0, -1):
        b0, p0 = pts[idx]
        b1, p1 = pts[idx - 1]
        if max(b0, b1) < x_min - 5 or min(b0, b1) > x_max + 5:
            continue
        is_live = (idx == 1)
        col = ZZ_LIVE if is_live else (ZZ_UP if p1 >= p0 else ZZ_DN)
        ls = "--" if is_live else "-"
        lw = 2.0 if is_live else 1.7
        ax.plot([b0, b1], [p0, p1], color=col, linestyle=ls, linewidth=lw, zorder=4, alpha=0.92)


def draw_box(ax, lb, rb, bot, top, color, label, linestyle="-", linewidth=1.9, alpha_fill=0.12, label_corner="tr", y_offset=0.0):
    w = max(rb - lb, 0.35)
    h = max(top - bot, 0.00003)
    x0 = lb - 0.175 if rb == lb else lb
    y0 = bot - 0.000015 if top == bot else bot
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor=color, edgecolor="none", alpha=alpha_fill, zorder=5))
    ax.add_patch(Rectangle((x0, y0), w, h, facecolor="none", edgecolor=color, linestyle=linestyle, linewidth=linewidth, zorder=6))
    if label:
        if label_corner == "tr":
            tx, ty, ha, va = rb + 0.35, top + y_offset, "left", "top"
        elif label_corner == "br":
            tx, ty, ha, va = rb + 0.35, bot + y_offset, "left", "bottom"
        elif label_corner == "tl":
            tx, ty, ha, va = lb, top + y_offset, "left", "bottom"
        else:
            tx, ty, ha, va = lb, bot + y_offset, "left", "top"
        ax.text(
            tx, ty, label, color=color, fontsize=8.0, fontweight="bold", ha=ha, va=va,
            bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_DARK, edgecolor=color, alpha=0.88, linewidth=0.8),
            zorder=9,
        )


def style_tv_axis(ax, title, subtitle):
    ax.set_facecolor(BG_DARK)
    ax.grid(True, color=GRID_DARK, linewidth=0.7, linestyle="-")
    ax.tick_params(colors=AXIS_TEXT, labelsize=8.2)
    for spine in ax.spines.values():
        spine.set_color("#2a2e39")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    ax.set_title(f"{title}\n{subtitle}", color=TITLE_TEXT, fontsize=9.8, fontweight="bold", loc="left", pad=7)


def render_signal_panel(
    ax, df, row_idx, settings_to_draw, title="", subtitle="", footer_note="",
    future_bars=0, badge_text="", badge_color="#26a69a", label_offsets=None,
):
    row = df.iloc[row_idx]
    tv_t = int(row["tv_bar_index"])
    p0_b = int(row["p0_bar"])
    p0_p = float(row["p0_price"])
    p1_b = int(row["p1_bar"])
    p1_p = float(row["p1_price"])

    x_lo = min(p1_b - 8, tv_t - 18)
    x_hi = tv_t + max(future_bars + 4, 12)
    y_vals = [p0_p, p1_p]

    for k in settings_to_draw:
        if int(row[f"P_ORIG_A{k}_active"]) == 1:
            x_hi = max(x_hi, int(row[f"P_ORIG_A{k}_right_bar"]) + 14)
            x_lo = min(x_lo, int(row[f"P_ORIG_A{k}_left_bar"]) - 5)
            y_vals.extend([float(row[f"P_ORIG_A{k}_bottom_price"]), float(row[f"P_ORIG_A{k}_top_price"])])

    win_start = max(0, x_lo - TV_BAR_OFFSET)
    win_end = min(len(df) - 1, row_idx + future_bars)
    df_win = df.iloc[win_start : win_end + 1]
    tv_bars = df_win["tv_bar_index"].values
    y_vals.extend([float(df_win["low"].min()), float(df_win["high"].max())])
    y_span = max(max(y_vals) - min(y_vals), 0.0005)
    y_lo_lim = min(y_vals) - 0.16 * y_span
    y_hi_lim = max(y_vals) + 0.17 * y_span

    # Lightly shaded AFTER SIGNAL zone when showing future outcome
    if future_bars > 0:
        ax.axvspan(tv_t + 0.5, x_hi, color=AFTER_SHADE, alpha=0.35, zorder=0)
        ax.text(
            tv_t + 1.0, y_hi_lim - 0.035 * (y_hi_lim - y_lo_lim), "AFTER SIGNAL ->",
            color="#90a4ae", fontsize=7.8, fontweight="bold", ha="left", va="top", zorder=8,
        )

    draw_candlesticks(ax, df_win, tv_bars)
    draw_zigzag_legs(ax, df, row_idx, x_lo, x_hi)

    # Vertical SIGNAL BAR line
    ax.axvline(tv_t, color="#ffd54f" if future_bars > 0 else "#5d606b", linestyle="--" if future_bars > 0 else ":", linewidth=1.3, zorder=7)
    if future_bars > 0:
        ax.text(
            tv_t - 0.4, y_hi_lim - 0.035 * (y_hi_lim - y_lo_lim), "SIGNAL BAR",
            color="#ffd54f", fontsize=7.6, fontweight="bold", ha="right", va="top", zorder=8,
        )

    # Future Zigzag 13 confirmation marker (if within visible window)
    if future_bars > 0 and pd.notna(row["FUT_conf_tv_bar"]):
        conf_b = int(row["FUT_conf_tv_bar"])
        conf_r = int(row["FUT_conf_row"])
        if conf_b <= tv_t + future_bars and conf_r < len(df):
            conf_c = float(df["close"].iloc[conf_r])
            ax.axvline(conf_b, color="#4dd0e1", linestyle=":", linewidth=1.2, zorder=7)
            ax.scatter([conf_b], [conf_c], marker="D", s=55, color="#4dd0e1", edgecolor=BG_DARK, zorder=10)
            ax.text(
                conf_b + 0.35, conf_c, "ZZ13 Confirm",
                color="#4dd0e1", fontsize=7.6, fontweight="bold", ha="left", va="center",
                bbox=dict(boxstyle="round,pad=0.14", facecolor=BG_DARK, edgecolor="#4dd0e1", alpha=0.88),
                zorder=11,
            )

    # Draw Projection Boxes that existed AT Signal Bar t
    for idx_k, k in enumerate(settings_to_draw):
        if int(row[f"P_ORIG_A{k}_active"]) == 0:
            continue
        lb = int(row[f"P_ORIG_A{k}_left_bar"])
        rb = int(row[f"P_ORIG_A{k}_right_bar"])
        bt = float(row[f"P_ORIG_A{k}_bottom_price"])
        tt = float(row[f"P_ORIG_A{k}_top_price"])
        w_b = int(row[f"P_ORIG_A{k}_width_bars"])
        h_p = float(row[f"P_ORIG_A{k}_height_pips"])
        lbl = f"13-{k} ({w_b}b, {h_p:.1f}p)"
        y_off = (label_offsets[k] * y_span) if (label_offsets and k in label_offsets) else 0.0
        corner = "tr" if idx_k % 2 == 0 else "br"
        draw_box(ax, lb, rb, bt, tt, SETTING_COLORS[k], lbl, linewidth=1.9, alpha_fill=0.11, label_corner=corner, y_offset=y_off)

    # Gold Star Marker at Bar 0 (p0)
    ax.scatter([p0_b], [p0_p], marker="*", s=200, color=BAR0_GOLD, edgecolor=BG_DARK, linewidth=0.8, zorder=10)
    is_up = int(row["leg_dir"]) > 0
    ax.annotate(
        f"Bar 0 ({p0_p:.5f})",
        xy=(p0_b, p0_p),
        xytext=(p0_b - 3.0 if is_up else p0_b + 1.0, p0_p + (0.06 * y_span if is_up else -0.075 * y_span)),
        color=BAR0_GOLD, fontsize=8.0, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=BAR0_GOLD, lw=1.0),
        bbox=dict(boxstyle="round,pad=0.18", facecolor=BG_DARK, edgecolor=BAR0_GOLD, alpha=0.9),
        zorder=11,
    )

    if badge_text:
        ax.text(
            0.985, 0.965, badge_text, transform=ax.transAxes,
            color="#ffffff", fontsize=8.6, fontweight="bold", ha="right", va="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=badge_color, edgecolor="#ffffff", alpha=0.92, linewidth=0.8),
            zorder=13,
        )

    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo_lim, y_hi_lim)
    ax.set_xlabel("TradingView Bar Index (CADCHF 30m)", color=AXIS_TEXT, fontsize=8.2)
    style_tv_axis(ax, title, subtitle)

    if footer_note:
        p0_frac = (p0_p - y_lo_lim) / max(y_hi_lim - y_lo_lim, 1e-9)
        if p0_frac < 0.30:
            fx, fy, fha, fva = 0.985, 0.025, "right", "bottom"
        else:
            fx, fy, fha, fva = 0.015, 0.025, "left", "bottom"
        ax.text(
            fx, fy, footer_note, transform=ax.transAxes,
            color="#e0e3eb", fontsize=7.9, va=fva, ha=fha,
            bbox=dict(boxstyle="round,pad=0.32", facecolor="#1c2030", edgecolor="#363a45", alpha=0.93),
            zorder=12,
        )


def pick_clean_row(df, mask, prefer_future_room=True, exclude_leg_id=None, min_pips_saved=None):
    m = mask & (df["row_idx"] >= 40) & (df["row_idx"] <= len(df) - 25)
    if exclude_leg_id is not None:
        m = m & (df["leg_id"] != exclude_leg_id)
    if min_pips_saved is not None:
        m = m & (df["FUT_pips_saved_vs_conf"].fillna(-999) >= min_pips_saved)
    cand = df[m].copy()
    assert len(cand) > 0, "No candidate row found for chart!"
    score = (
        -np.abs(cand["A_Swing_W"] - 10)
        - np.abs(cand["P_ORIG_A5_height_pips"].fillna(10) - 12) * 0.4
        + np.where(cand["P_ORIG_A5_width_bars"] >= 4, 8, 0)
        + np.where(cand["P_ORIG_A5_width_bars"] <= 35, 10, -15)
    )
    if prefer_future_room:
        score += np.where(cand["FUT_candles_earlier"].fillna(99) <= 14, 10, 0)
    return int(score.idxmax())


def main():
    t0 = time.time()
    os.makedirs(CHART_DIR, exist_ok=True)
    df = pd.read_parquet(STAGE1_CACHE)
    s3a = json.load(open(STAGE3A_JSON))
    s3b = json.load(open(STAGE3B_JSON))
    meta = {}

    # ------------------------------------------------------------------
    # CHART 2B: 6-Panel Visual Dictionary Completing ALL 9/9 Pair Patterns + Mixed 3-Box Chain
    # ------------------------------------------------------------------
    m56 = df["P_ORIG_pair_5_6_mask"].values
    m67 = df["P_ORIG_pair_6_7_mask"].values
    r_e = pick_clean_row(df, (m67 == 4) & (df["P_ORIG_A6_is_point"] == 0) & (df["P_ORIG_A7_is_point"] == 0), False)
    r_f = pick_clean_row(df, (m56 == 5) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0), False)
    r_g = pick_clean_row(df, (m56 == 12) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0), False)
    r_h = pick_clean_row(df, (m56 == 14) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0), False)
    r_i = pick_clean_row(df, (m56 == 13) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0), False)
    r_j = pick_clean_row(df, (m56 == 10) & (m67 == 5) & (df["P_ORIG_A7_is_point"] == 0), False)

    fig, axes = plt.subplots(2, 3, figsize=(22, 12.8), facecolor=BG_DARK)
    c2b_specs = [
        (axes[0, 0], r_e, [6, 7], "(E) ONLY Right Wall Shared (0100) — 13-6 vs 13-7",
         "13-6 and 13-7 end on the EXACT same Right candle wall,\nwhile Left, Near Price, and Far Price all differ."),
        (axes[0, 1], r_f, [5, 6], "(F) Locked Far Corner (0101) — 13-5 vs 13-6",
         "13-5 and 13-6 lock on BOTH Right Wall & Far Price tick.\nIn Stage 3A, Bar 0 gets broken 80% of the time (63/79 legs)!"),
        (axes[0, 2], r_g, [5, 6], "(G) Left + Right Same Width Only (1100) — 13-5 vs 13-6",
         "13-5 and 13-6 share EXACT Left & Right candle walls,\nbut 13-6 sits strictly inside on both Near & Far Price."),
        (axes[1, 0], r_h, [5, 6], "(H) 3 Walls: Left + Right + Near Price (1110) — 13-5 vs 13-6",
         "13-5 and 13-6 match on Left, Right, and Near Price;\nONLY the Far Price wall differs."),
        (axes[1, 1], r_i, [5, 6], "(I) 3 Walls: Left + Right + Far Price (1101) — 13-5 vs 13-6",
         "13-5 and 13-6 match on Left, Right, and Far Price;\nONLY the Near Price wall differs."),
        (axes[1, 2], r_j, [5, 6, 7], "(J) Mixed 3-Box Opposite-Wall Chain (13-5, 13-6, 13-7)",
         "13-5 & 13-6 lock on the NEAR Corner (Left + Near Price),\nwhile 13-6 & 13-7 lock on the OPPOSITE FAR Corner!"),
    ]
    c2b_meta = {}
    for ax, ri, sets, ptitle, pdesc in c2b_specs:
        r = df.iloc[ri]
        c2b_meta[ptitle] = {"row_idx": ri, "dt_ny": str(r["dt_ny"]), "leg_id": int(r["leg_id"])}
        render_signal_panel(
            ax, df, ri, sets, title=ptitle,
            subtitle=f"CADCHF 30m | Florida: {r['dt_ny']} | Swing #{int(r['leg_id'])} (TV Bar {int(r['tv_bar_index'])})",
            footer_note=pdesc, future_bars=0,
            label_offsets={5: 0.05, 6: -0.05, 7: 0.0},
        )
    fig.suptitle(
        "Stage 3 Visual Dictionary (Chart 2B) — Completing ALL 9/9 Exact Pair Patterns + Mixed 3-Box Opposite-Wall Chain",
        color=TITLE_TEXT, fontsize=13.5, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    p2b = os.path.join(CHART_DIR, "chart2b_missing_5_pair_patterns_and_mixed_chain.png")
    fig.savefig(p2b, dpi=150, facecolor=BG_DARK)
    plt.close(fig)
    meta["chart2b"] = {"path": "zz13_box_lab/charts/chart2b_missing_5_pair_patterns_and_mixed_chain.png", "panels": c2b_meta}

    # Helper to render a 2-panel WIN vs LOSS chart
    def render_win_loss_chart(
        filename, suptitle, win_row, loss_row, settings_to_draw,
        win_title, loss_title, win_badge, loss_badge, win_col, loss_col,
        rule_summary_win, rule_summary_loss, future_bars=14,
    ):
        fig, axes = plt.subplots(1, 2, figsize=(19.5, 8.6), facecolor=BG_DARK)
        rw = df.iloc[win_row]
        rl = df.iloc[loss_row]
        render_signal_panel(
            axes[0], df, win_row, settings_to_draw,
            title=win_title,
            subtitle=f"CADCHF 30m | Florida: {rw['dt_ny']} | Swing #{int(rw['leg_id'])} (TV Bar {int(rw['tv_bar_index'])})",
            footer_note=rule_summary_win, future_bars=future_bars,
            badge_text=win_badge, badge_color=win_col,
            label_offsets={5: 0.05, 6: -0.05, 7: 0.0},
        )
        render_signal_panel(
            axes[1], df, loss_row, settings_to_draw,
            title=loss_title,
            subtitle=f"CADCHF 30m | Florida: {rl['dt_ny']} | Swing #{int(rl['leg_id'])} (TV Bar {int(rl['tv_bar_index'])})",
            footer_note=rule_summary_loss, future_bars=future_bars,
            badge_text=loss_badge, badge_color=loss_col,
            label_offsets={5: 0.05, 6: -0.05, 7: 0.0},
        )
        fig.suptitle(suptitle, color=TITLE_TEXT, fontsize=13.0, fontweight="bold", y=0.985)
        plt.tight_layout(rect=[0, 0, 1, 0.955])
        out_p = os.path.join(CHART_DIR, filename)
        fig.savefig(out_p, dpi=150, facecolor=BG_DARK)
        plt.close(fig)
        return {
            "path": f"zz13_box_lab/charts/{filename}",
            "win_row": win_row, "win_dt_ny": str(rw["dt_ny"]), "win_leg_id": int(rw["leg_id"]),
            "loss_row": loss_row, "loss_dt_ny": str(rl["dt_ny"]), "loss_leg_id": int(rl["leg_id"]),
        }

    comp_mask = df["FUT_p0_is_final_pivot"].notna().values
    y_final = df["FUT_p0_is_final_pivot"].fillna(-1).values

    # ------------------------------------------------------------------
    # CHART 4: 13-5 vs 13-6 ONLY Left Wall (1000) — Real WIN vs Real LOSS
    # ------------------------------------------------------------------
    st_left = s3a["part_a_pairs_both_range"]["13-5_vs_13-6|1000_Only_Left_Wall"]
    m_left = comp_mask & (m56 == 8) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0)
    c4_w = pick_clean_row(df, m_left & (y_final == 1.0), min_pips_saved=3.0)
    c4_l = pick_clean_row(df, m_left & (y_final == 0.0), exclude_leg_id=int(df["leg_id"].iloc[c4_w]))
    rw4, rl4 = df.iloc[c4_w], df.iloc[c4_l]
    meta["chart4"] = render_win_loss_chart(
        "chart4_stage3_only_left_win_vs_loss.png",
        f"Stage 3 Chart 4 — 13-5 & 13-6 Sharing ONLY Left Wall Alone: Near 50/50 ({st_left['wins_legs']}/{st_left['unique_legs']} Turns = {st_left['win_rate_legs_pct']}%)",
        c4_w, c4_l, [5, 6],
        "REAL TURN (WIN) — Bar 0 Held & Price Entered Projection Box",
        "REAL FAKEOUT (LOSS) — Bar 0 Got Broken on Same Swing",
        f"WIN: {int(rw4['FUT_candles_earlier'])}b Early | {rw4['FUT_pips_saved_vs_conf']:+.1f}p Saved",
        "LOSS: Bar 0 Broken (Continuation)",
        "#1b5e20", "#b71c1c",
        (
            f"Rule: 13-5 & 13-6 Projection Boxes share ONLY Left Wall (0-candle gap).\n"
            f"Alone: {st_left['wins_legs']} Turns vs {st_left['losses_legs']} Continuations ({st_left['unique_legs']} swings) | Median {st_left['after']['med_candles_earlier']}b early, {st_left['after']['med_pips_saved_vs_conf']}p saved.\n"
            f"This Win: Price reversed cleanly right after Signal Bar without breaking Bar 0."
        ),
        (
            f"EXACT SAME Pattern: 13-5 & 13-6 share ONLY Left Wall.\n"
            f"Why it failed alone: No candle closed past 13-6 Near Price wall yet — price\n"
            f"pushed right past Bar 0 and extended the swing further."
        ),
    )

    # ------------------------------------------------------------------
    # CHART 5: Strongest Mid-Swing Switch (13-5 vs 13-6 Lock Downgrade -> 85.7% Continuation!)
    # ------------------------------------------------------------------
    st_dn = s3a["part_d_mid_swing_transitions"]["13-5_vs_13-6|LOCK_DOWNGRADE"]
    m_dn = comp_mask & (df["same_leg_as_prev"] == 1) & (df["P_ORIG_pair_5_6_trans"] == "LOCK_DOWNGRADE")
    c5_w = pick_clean_row(df, m_dn & (y_final == 0.0))
    c5_l = pick_clean_row(df, m_dn & (y_final == 1.0), exclude_leg_id=int(df["leg_id"].iloc[c5_w]))
    rw5, rl5 = df.iloc[c5_w], df.iloc[c5_l]
    cont_rate = round(100.0 - st_dn["win_rate_legs_pct"], 1)
    meta["chart5"] = render_win_loss_chart(
        "chart5_stage3_mid_swing_switch_win_vs_loss.png",
        f"Stage 3 Chart 5 — Mid-Swing Lock Downgrade (13-5 vs 13-6): Strong Continuation Warning ({st_dn['losses_legs']}/{st_dn['unique_legs']} = {cont_rate}% Break Bar 0!)",
        c5_w, c5_l, [5, 6],
        "SIGNAL WORKED (CONTINUATION) — Bar 0 Broken After Lock Downgrade",
        "SIGNAL FAILED (RARE TURN) — Bar 0 Held Despite Lock Downgrade",
        f"CONTINUATION WORKED ({st_dn['losses_legs']}/{st_dn['unique_legs']} = {cont_rate}%)",
        f"RARE EXCEPTION ({st_dn['wins_legs']}/{st_dn['unique_legs']} = {st_dn['win_rate_legs_pct']}%)",
        "#1565c0", "#b71c1c",
        (
            f"Mid-Swing Event: On the SAME swing, 13-5 & 13-6 dropped from more shared\n"
            f"walls to fewer shared walls (e.g., 3 Walls -> Far Corner). Beats 95%+ of shuffles!\n"
            f"Meaning: Do NOT fight this leg yet — price broke Bar 0 {st_dn['losses_legs']}/{st_dn['unique_legs']} times ({cont_rate}%)."
        ),
        (
            f"EXACT SAME Mid-Swing Lock Downgrade on 13-5 vs 13-6.\n"
            f"Rare Exception ({st_dn['wins_legs']}/{st_dn['unique_legs']} swings): Price stalled right at Bar 0 and\n"
            f"reversed anyway ({int(rl5['FUT_candles_earlier'])}b before Zigzag 13 confirmed)."
        ),
    )

    # ------------------------------------------------------------------
    # CHART 6: #1 Strongest Box-Only Pattern (13-5 vs 13-6 Locked Far Corner -> 79.8% Continuation!)
    # ------------------------------------------------------------------
    st_far = s3a["part_a_pairs_both_range"]["13-5_vs_13-6|0101_Locked_Far_Corner_Right_Far"]
    m_far = comp_mask & (m56 == 5) & (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0)
    c6_w = pick_clean_row(df, m_far & (y_final == 0.0))
    c6_l = pick_clean_row(df, m_far & (y_final == 1.0), exclude_leg_id=int(df["leg_id"].iloc[c6_w]))
    rw6, rl6 = df.iloc[c6_w], df.iloc[c6_l]
    far_cont = round(100.0 - st_far["win_rate_legs_pct"], 1)
    meta["chart6"] = render_win_loss_chart(
        "chart6_stage3_top_box_pattern_win_vs_loss.png",
        f"Stage 3 Chart 6 — #1 Standalone Box Pattern: 13-5 vs 13-6 Locked Far Corner ({st_far['losses_legs']}/{st_far['unique_legs']} = {far_cont}% Break Bar 0!)",
        c6_w, c6_l, [5, 6],
        "SIGNAL WORKED (CONTINUATION) — Price Kept Pushing Past Bar 0",
        "SIGNAL FAILED (RARE TURN) — Bar 0 Held & Reversed Early",
        f"CONTINUATION WORKED ({st_far['losses_legs']}/{st_far['unique_legs']} = {far_cont}%)",
        f"RARE TURN ({st_far['wins_legs']}/{st_far['unique_legs']} = {st_far['win_rate_legs_pct']}%)",
        "#1565c0", "#b71c1c",
        (
            f"Rule: 13-5 & 13-6 Projection Boxes lock on the FAR Corner (Right Wall + Far Price).\n"
            f"Result: {st_far['losses_legs']}/{st_far['unique_legs']} swings ({far_cont}%) kept extending past Bar 0!\n"
            f"Consistent in both halves (H1: 76.3% cont, H2: 82.9% cont; beats 100% of shuffles)."
        ),
        (
            f"EXACT SAME Pattern: 13-5 & 13-6 Locked Far Corner.\n"
            f"Exception ({st_far['wins_legs']}/{st_far['unique_legs']} swings): Bar 0 held as the real pivot and\n"
            f"price reversed {int(rl6['FUT_candles_earlier'])} candles before Zigzag 13 confirmed."
        ),
    )

    # ------------------------------------------------------------------
    # CHART 7: Cleanest Extra-Clue Split Surviving 100x Re-Fitted Shuffles
    # (13-5 vs 13-6 Locked Near Corner + Candle Closed Past 13-5 Near Price Wall: 40/45 = 88.9%!)
    # ------------------------------------------------------------------
    st_split = s3b["autopsy_by_pattern"]["13-5_vs_13-6_Locked_Near_Corner_1010"]["best_1clue_split"]
    m_sp = comp_mask & (m56 == 10) & (df["P_ORIG_A5_close_past_near"] == 1)
    c7_w = pick_clean_row(df, m_sp & (y_final == 1.0), min_pips_saved=3.0)
    c7_l = pick_clean_row(df, m_sp & (y_final == 0.0), exclude_leg_id=int(df["leg_id"].iloc[c7_w]))
    rw7, rl7 = df.iloc[c7_w], df.iloc[c7_l]
    tp7 = st_split["timing_and_pips"]
    meta["chart7"] = render_win_loss_chart(
        "chart7_stage3_50_50_split_autopsy.png",
        f"Stage 3 Chart 7 — Surviving 100x Shuffle Split: Locked Near Corner + Candle Close Past Near Wall ({st_split['wins']}/{st_split['unique_legs']} = {st_split['win_rate_pct']}%!)",
        c7_w, c7_l, [5, 6],
        "REAL WIN — Locked Near Corner + Close Past Near Wall Held Bar 0",
        "REAL LOSS (1 OF ONLY 5) — Same Setup, Then Bar 0 Got Broken",
        f"WIN: {int(rw7['FUT_candles_earlier'])}b Early | {rw7['FUT_pips_saved_vs_conf']:+.1f}p Saved",
        f"LOSS ({st_split['losses']}/{st_split['unique_legs']} = {round(100-st_split['win_rate_pct'],1)}%)",
        "#1b5e20", "#b71c1c",
        (
            f"1) 13-5 & 13-6 Projection Boxes lock on NEAR Corner (Left Wall + Near Price).\n"
            f"2) Signal candle CLOSES past that shared 13-5/13-6 Near Price wall.\n"
            f"Score: {st_split['wins']}/{st_split['unique_legs']} ({st_split['win_rate_pct']}%, H1: 91.3%, H2: 86.4%) | "
            f"Median {tp7['med_candles_earlier']}b early, {tp7['med_pips_saved']:+.1f}p saved, {tp7['med_rem_profit_room_pips']}p room vs {tp7['med_stop_dist_p0_pips']}p stop."
        ),
        (
            f"EXACT SAME 2-Step Rule: Locked Near Corner + Close Past Near Price Wall.\n"
            f"One of only {st_split['losses']} losses in {st_split['unique_legs']} swings: price reversed back across Bar 0\n"
            f"before Zigzag 13 confirmed, showing why stop discipline at Bar 0 matters."
        ),
    )

    with open(OUT_META, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"[Stage 3C OK] Rendered all 5 dark TradingView PNG charts in {round(time.time() - t0, 2)}s:")
    for k, v in meta.items():
        print(f"  {k}: {v['path']}")


if __name__ == "__main__":
    main()
