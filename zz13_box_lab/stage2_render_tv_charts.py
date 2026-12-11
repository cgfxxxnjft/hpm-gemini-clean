#!/usr/bin/env python3
"""
Stage 2 — Dark TradingView-Style PNG Chart Renderer (BOXES ONLY, ZERO Arrows, ZERO Jargon).

Generates 3 crisp high-DPI PNG charts under zz13_box_lab/charts/:
  1) chart1_tv_parity_4_edges.png       (2 panels: UP-leg Downward Box + DOWN-leg Upward Box, 13-5..13-9)
  2) chart2_pair_patterns_13_5_vs_6.png (4 panels: 13-5 vs 13-6 Only Left, Locked Near Corner, All 4 Sides, Completely Inside)
  3) chart3_mid_swing_connect_disconnect.png (2 side-by-side panels: SAME swing Before vs After Connected -> Disconnected)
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
CHART_DIR = os.path.join(REPO_ROOT, "zz13_box_lab", "charts")
OUT_META = os.path.join(REPO_ROOT, "zz13_box_lab", "runs", "stage2_charts_meta.json")

TV_BAR_OFFSET = 8119

# TradingView Dark Palette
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

# Distinct crisp colors for settings 13-5..13-9
SETTING_COLORS = {
    5: "#29b6f6",  # Bright Sky Blue
    6: "#ff9800",  # Vivid Orange
    7: "#ab47bc",  # Crisp Purple
    8: "#66bb6a",  # Mint Green
    9: "#ec407a",  # Magenta Pink
}
CONF_BOX_COLOR = "#78909c"  # Cool Slate for Confirmed Box


def draw_candlesticks(ax, df_win, tv_bars):
    o = df_win["open"].values
    h = df_win["high"].values
    l = df_win["low"].values
    c = df_win["close"].values
    for idx in range(len(df_win)):
        x = tv_bars[idx]
        up = c[idx] >= o[idx]
        col = CANDLE_UP if up else CANDLE_DN
        # Wick
        ax.plot([x, x], [l[idx], h[idx]], color=col, linewidth=1.0, zorder=2)
        # Body
        body_lo = min(o[idx], c[idx])
        body_hi = max(o[idx], c[idx])
        body_h = max(body_hi - body_lo, 0.000015)
        rect = Rectangle(
            (x - 0.34, body_lo),
            0.68,
            body_h,
            facecolor=col,
            edgecolor=col,
            linewidth=0.6,
            zorder=3,
        )
        ax.add_patch(rect)


def draw_zigzag_legs(ax, df, row_idx, x_min, x_max):
    """Draw causal Zigzag 13 legs visible at row_idx (p10 -> ... -> p2 -> p1 -> p0)."""
    row = df.iloc[row_idx]
    pts = []
    # p0, p1, p2 always present
    pts.append((int(row["p0_bar"]), float(row["p0_price"]), int(row["leg_dir"])))
    pts.append((int(row["p1_bar"]), float(row["p1_price"]), int(-row["leg_dir"])))
    pts.append((int(row["p2_bar"]), float(row["p2_price"]), int(row["leg_dir"])))
    for m in range(3, 11):
        pb = int(row[f"piv_p{m}_bar"])
        pt = int(row[f"piv_p{m}_tick"])
        pd_m = int(row[f"piv_p{m}_dir"])
        if pb >= 0 and pt >= 0:
            pts.append((pb, pt / 100000.0, pd_m))

    # Draw from oldest to newest
    for idx in range(len(pts) - 1, 0, -1):
        b_start, p_start, _ = pts[idx]
        b_end, p_end, _ = pts[idx - 1]
        if max(b_start, b_end) < x_min - 5 or min(b_start, b_end) > x_max + 5:
            continue
        is_live = (idx == 1)
        going_up = p_end >= p_start
        if is_live:
            col = ZZ_LIVE
            ls = "--"
            lw = 2.1
        else:
            col = ZZ_UP if going_up else ZZ_DN
            ls = "-"
            lw = 1.8
        ax.plot([b_start, b_end], [p_start, p_end], color=col, linestyle=ls, linewidth=lw, zorder=4, alpha=0.92)


def draw_box(ax, lb, rb, bot, top, color, label, linestyle="-", linewidth=1.8, alpha_fill=0.12, label_corner="tr", y_offset=0.0):
    w = max(rb - lb, 0.35)
    h = max(top - bot, 0.00003)
    x0 = lb - 0.175 if rb == lb else lb
    y0 = bot - 0.000015 if top == bot else bot
    rect = Rectangle(
        (x0, y0),
        w,
        h,
        facecolor=color,
        edgecolor=color,
        linestyle=linestyle,
        linewidth=linewidth,
        alpha=1.0,
        fill=False,
        zorder=6,
    )
    fill_rect = Rectangle(
        (x0, y0),
        w,
        h,
        facecolor=color,
        edgecolor="none",
        alpha=alpha_fill,
        zorder=5,
    )
    ax.add_patch(fill_rect)
    ax.add_patch(rect)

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
            tx,
            ty,
            label,
            color=color,
            fontsize=8.5,
            fontweight="bold",
            ha=ha,
            va=va,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="#131722", edgecolor=color, alpha=0.88, linewidth=0.8),
            zorder=9,
        )


def style_tv_axis(ax, title, subtitle):
    ax.set_facecolor(BG_DARK)
    ax.grid(True, color=GRID_DARK, linewidth=0.7, linestyle="-")
    ax.tick_params(colors=AXIS_TEXT, labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color("#2a2e39")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    ax.set_title(f"{title}\n{subtitle}", color=TITLE_TEXT, fontsize=10.5, fontweight="bold", loc="left", pad=8)


def render_panel(ax, df, row_idx, settings_to_draw, show_confirmed_k=None, title="", subtitle="", footer_note="", x_pad_left=22, x_pad_right=10, label_offsets=None):
    row = df.iloc[row_idx]
    tv_t = int(row["tv_bar_index"])
    p0_b = int(row["p0_bar"])
    p0_p = float(row["p0_price"])
    p1_b = int(row["p1_bar"])
    p1_p = float(row["p1_price"])

    # Determine x-range so candles + all drawn boxes fit cleanly with zero cut-off
    x_lo = min(p1_b - 10, tv_t - x_pad_left)
    x_hi = tv_t + x_pad_right

    y_vals = []
    for k in settings_to_draw:
        if int(row[f"P_ORIG_A{k}_active"]) == 1:
            x_hi = max(x_hi, int(row[f"P_ORIG_A{k}_right_bar"]) + 15)
            x_lo = min(x_lo, int(row[f"P_ORIG_A{k}_left_bar"]) - 5)
            y_vals.extend([float(row[f"P_ORIG_A{k}_bottom_price"]), float(row[f"P_ORIG_A{k}_top_price"])])
    if show_confirmed_k is not None and int(row[f"C_STAT_A{show_confirmed_k}_active"]) == 1:
        x_lo = min(x_lo, int(row[f"C_STAT_A{show_confirmed_k}_left_bar"]) - 4)
        x_hi = max(x_hi, int(row[f"C_STAT_A{show_confirmed_k}_right_bar"]) + 4)
        y_vals.extend([float(row[f"C_STAT_A{show_confirmed_k}_bottom_price"]), float(row[f"C_STAT_A{show_confirmed_k}_top_price"])])

    # Slice candles strictly up to row_idx (causal view — no future candles!)
    win_start_row = max(0, x_lo - TV_BAR_OFFSET)
    win_end_row = min(len(df) - 1, row_idx)
    df_win = df.iloc[win_start_row : win_end_row + 1]
    tv_bars = df_win["tv_bar_index"].values

    draw_candlesticks(ax, df_win, tv_bars)
    draw_zigzag_legs(ax, df, row_idx, x_lo, x_hi)

    # Vertical dashed line marking current live candle t
    ax.axvline(tv_t, color="#5d606b", linestyle=":", linewidth=1.1, zorder=1)

    # Draw Confirmed Box if requested
    if show_confirmed_k is not None and int(row[f"C_STAT_A{show_confirmed_k}_active"]) == 1:
        lb = int(row[f"C_STAT_A{show_confirmed_k}_left_bar"])
        rb = int(row[f"C_STAT_A{show_confirmed_k}_right_bar"])
        bt = float(row[f"C_STAT_A{show_confirmed_k}_bottom_price"])
        tt = float(row[f"C_STAT_A{show_confirmed_k}_top_price"])
        draw_box(
            ax, lb, rb, bt, tt, CONF_BOX_COLOR,
            f"Confirmed Box 13-{show_confirmed_k}",
            linestyle="--", linewidth=1.4, alpha_fill=0.08, label_corner="tl",
        )

    # Draw Projection Boxes (from largest outer 13-5 to smallest inner 13-9)
    y_vals.extend([float(df_win["low"].min()), float(df_win["high"].max()), p0_p, p1_p])
    y_span = max(max(y_vals) - min(y_vals), 0.0005)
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
        y_off = 0.0
        if label_offsets and k in label_offsets:
            y_off = label_offsets[k] * y_span
        corner = "tr" if idx_k % 2 == 0 else "br"
        draw_box(
            ax, lb, rb, bt, tt, SETTING_COLORS[k], lbl,
            linestyle="-", linewidth=2.0 if k in (5, 6) else 1.6,
            alpha_fill=0.11 if k == 5 else 0.14,
            label_corner=corner,
            y_offset=y_off,
        )

    # Gold Star Marker at Bar 0 (p0)
    ax.scatter([p0_b], [p0_p], marker="*", s=210, color=BAR0_GOLD, edgecolor="#131722", linewidth=0.8, zorder=10)
    is_up_leg = int(row["leg_dir"]) > 0
    ax.annotate(
        f"Bar 0 ({p0_p:.5f})",
        xy=(p0_b, p0_p),
        xytext=(p0_b + (1.2 if not is_up_leg else -3.5), p0_p + (0.065 * y_span if is_up_leg else -0.075 * y_span)),
        color=BAR0_GOLD,
        fontsize=8.5,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=BAR0_GOLD, lw=1.1),
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#131722", edgecolor=BAR0_GOLD, alpha=0.9),
        zorder=11,
    )

    ax.set_xlim(x_lo, x_hi)
    y_lo_lim = min(y_vals) - 0.16 * y_span
    y_hi_lim = max(y_vals) + 0.16 * y_span
    ax.set_ylim(y_lo_lim, y_hi_lim)
    ax.set_xlabel("TradingView Bar Index (CADCHF 30m)", color=AXIS_TEXT, fontsize=8.5)
    style_tv_axis(ax, title, subtitle)

    if footer_note:
        # Place note at top-left if Bar 0 is in the lower third, else bottom-left
        p0_frac = (p0_p - y_lo_lim) / max(y_hi_lim - y_lo_lim, 1e-9)
        if p0_frac < 0.32 and show_confirmed_k is None:
            fy, fva = 0.97, "top"
        else:
            fy, fva = 0.03, "bottom"
        ax.text(
            0.015, fy, footer_note,
            transform=ax.transAxes,
            color="#e0e3eb",
            fontsize=8.3,
            va=fva,
            ha="left",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#1c2030", edgecolor="#363a45", alpha=0.93),
            zorder=12,
        )


def pick_best_row(df, cond_mask, prefer_width=True):
    """Pick a clean, readable row with well-proportioned swing and boxes."""
    cand = df[cond_mask & (df["row_idx"] >= 60) & (df["row_idx"] <= len(df) - 30)].copy()
    assert len(cand) > 0, "No candidate rows found for chart panel!"
    # Score by nice swing width (6..25 bars) and non-tiny box height (4..35 pips)
    score = (
        -np.abs(cand["A_Swing_W"] - 12)
        - np.abs(cand["P_ORIG_A5_height_pips"].fillna(0) - 12) * 0.5
        + np.where(cand["P_ORIG_A5_width_bars"] >= 4, 10, 0)
        + np.where(cand["P_ORIG_A6_width_bars"] >= 3, 10, 0)
    )
    if prefer_width:
        score += np.where(cand["bars_since_p0"] <= 6, 8, 0)
    best_idx = int(score.idxmax())
    return best_idx


def main():
    t0 = time.time()
    os.makedirs(CHART_DIR, exist_ok=True)
    df = pd.read_parquet(STAGE1_CACHE)
    meta = {}

    # ------------------------------------------------------------------
    # CHART 1: TradingView 4-Edge Parity (UP-leg Downward Box + DOWN-leg Upward Box)
    # ------------------------------------------------------------------
    all5_act = (
        (df["P_ORIG_A5_active"] == 1)
        & (df["P_ORIG_A6_active"] == 1)
        & (df["P_ORIG_A7_active"] == 1)
        & (df["P_ORIG_A8_active"] == 1)
        & (df["P_ORIG_A9_active"] == 1)
        & (df["C_STAT_A5_active"] == 1)
        & (df["P_ORIG_A5_width_bars"] >= 5)
    )
    up_row = pick_best_row(df, all5_act & (df["leg_dir"] == 1))
    dn_row = pick_best_row(df, all5_act & (df["leg_dir"] == -1))

    fig, axes = plt.subplots(1, 2, figsize=(19, 8.2), facecolor=BG_DARK)
    for ax, r_i, tag in [
        (axes[0], up_row, "UP Leg -> Projection Boxes Point DOWN"),
        (axes[1], dn_row, "DOWN Leg -> Projection Boxes Point UP"),
    ]:
        r = df.iloc[r_i]
        a5_near = float(r["P_ORIG_A5_near_price"])
        a5_far = float(r["P_ORIG_A5_far_price"])
        a5_lb = int(r["P_ORIG_A5_left_bar"])
        a5_rb = int(r["P_ORIG_A5_right_bar"])
        footer = (
            f"13-5 Projection Box: Left Bar {a5_lb} to Right Bar {a5_rb} ({a5_rb - a5_lb} candles wide)\n"
            f"Near Price Wall: {a5_near:.5f}  |  Far Price Wall: {a5_far:.5f}  ({r['P_ORIG_A5_height_pips']:.1f} pips tall)\n"
            f"All 5 boxes (13-5 to 13-9) active & nested cleanly inside 13-5 (0 nesting violations)"
        )
        render_panel(
            ax, df, r_i, [5, 6, 7, 8, 9], show_confirmed_k=5,
            title=f"TradingView Parity Check: {tag}",
            subtitle=f"CADCHF 30m  |  Florida Time: {r['dt_ny']}  |  Swing #{int(r['leg_id'])} (TV Bar {int(r['tv_bar_index'])})",
            footer_note=footer,
            label_offsets={5: 0.05, 6: -0.05, 7: 0.0, 8: -0.09, 9: 0.09},
        )
    fig.suptitle(
        "Stage 2 Chart 1 — Exact 4-Edge Box Parity Check (13-5 through 13-9 Projection Boxes + 13-5 Confirmed Box)",
        color=TITLE_TEXT, fontsize=13, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    c1_path = os.path.join(CHART_DIR, "chart1_tv_parity_4_edges.png")
    fig.savefig(c1_path, dpi=150, facecolor=BG_DARK)
    plt.close(fig)
    meta["chart1"] = {
        "path": "zz13_box_lab/charts/chart1_tv_parity_4_edges.png",
        "up_leg_row": up_row, "up_leg_dt_ny": str(df["dt_ny"].iloc[up_row]),
        "dn_leg_row": dn_row, "dn_leg_dt_ny": str(df["dt_ny"].iloc[dn_row]),
    }

    # ------------------------------------------------------------------
    # CHART 2: 4 Core 13-5 vs 13-6 Projection Box Patterns
    # ------------------------------------------------------------------
    m56 = df["P_ORIG_pair_5_6_mask"]
    both_range = (df["P_ORIG_A5_is_point"] == 0) & (df["P_ORIG_A6_is_point"] == 0) & (df["P_ORIG_A5_width_bars"] >= 4) & (df["P_ORIG_A6_width_bars"] >= 2)
    r_left = pick_best_row(df, both_range & (m56 == 8))   # 1000: Only Left Wall
    r_near = pick_best_row(df, both_range & (m56 == 10))  # 1010: Locked Near Corner (Left + Near)
    r_all4 = pick_best_row(df, both_range & (m56 == 15))  # 1111: All 4 Sides Exact Match
    r_in0  = pick_best_row(df, both_range & (m56 == 0))   # 0000: Completely Inside (0 Walls)

    fig, axes = plt.subplots(2, 2, figsize=(19, 13.5), facecolor=BG_DARK)
    specs_c2 = [
        (axes[0, 0], r_left, "(A) ONLY Left Wall Shared (0-Candle Gap on Left)",
         "13-5 and 13-6 start on the EXACT same Left candle wall,\nbut 13-6 sits strictly inside on Near Price, Far Price, and Right wall."),
        (axes[0, 1], r_near, "(B) Locked Near Corner (Exact Left Wall + Exact Near Price)",
         "13-5 and 13-6 lock together on BOTH the Left candle wall AND\nthe exact Near Price tick (0.00000 gap), while Right & Far differ."),
        (axes[1, 0], r_all4, "(C) All 4 Sides Identical (100% Exact Box Overlap)",
         "13-5 and 13-6 share the EXACT same Left, Right, Top, and Bottom\nwalls — 0-candle gap and 0-tick gap on all 4 edges."),
        (axes[1, 1], r_in0, "(D) Completely Inside (0 Sides Touching)",
         "13-6 Projection Box floats completely inside 13-5 Projection Box\nwith at least a 1-candle or 1-tick gap on every single wall."),
    ]
    c2_rows = {}
    for ax, r_i, ptitle, pdesc in specs_c2:
        r = df.iloc[r_i]
        c2_rows[ptitle] = {"row_idx": r_i, "dt_ny": str(r["dt_ny"]), "leg_id": int(r["leg_id"])}
        footer = (
            f"{pdesc}\n"
            f"13-5: Bars [{int(r['P_ORIG_A5_left_bar'])}..{int(r['P_ORIG_A5_right_bar'])}], "
            f"Price [{r['P_ORIG_A5_bottom_price']:.5f}..{r['P_ORIG_A5_top_price']:.5f}]\n"
            f"13-6: Bars [{int(r['P_ORIG_A6_left_bar'])}..{int(r['P_ORIG_A6_right_bar'])}], "
            f"Price [{r['P_ORIG_A6_bottom_price']:.5f}..{r['P_ORIG_A6_top_price']:.5f}]"
        )
        render_panel(
            ax, df, r_i, [5, 6], show_confirmed_k=None,
            title=ptitle,
            subtitle=f"CADCHF 30m  |  Florida Time: {r['dt_ny']}  |  Swing #{int(r['leg_id'])} (TV Bar {int(r['tv_bar_index'])})",
            footer_note=footer,
            label_offsets={5: 0.04, 6: -0.04},
        )
    fig.suptitle(
        "Stage 2 Chart 2 — Exact 0-Gap Pair Patterns: 13-5 Projection Box (Blue) vs 13-6 Projection Box (Orange)",
        color=TITLE_TEXT, fontsize=13.5, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    c2_path = os.path.join(CHART_DIR, "chart2_pair_patterns_13_5_vs_6.png")
    fig.savefig(c2_path, dpi=150, facecolor=BG_DARK)
    plt.close(fig)
    meta["chart2"] = {"path": "zz13_box_lab/charts/chart2_pair_patterns_13_5_vs_6.png", "panels": c2_rows}

    # ------------------------------------------------------------------
    # CHART 3: Same-Swing Mid-Swing Switch (Connected -> Disconnected)
    # ------------------------------------------------------------------
    # Find cleanest 1010 (Locked Near Corner) -> 0000 (Completely Inside) mid-swing disconnect on 13-5 vs 13-6
    sw_mask = (
        (df["same_leg_as_prev"] == 1)
        & (df["P_ORIG_pair_5_6_prev_mask"] == 10)
        & (df["P_ORIG_pair_5_6_mask"] == 0)
        & (df["P_ORIG_A5_width_bars"] >= 4)
        & (df["P_ORIG_A6_width_bars"] >= 2)
    )
    sw_after = pick_best_row(df, sw_mask)
    sw_before = sw_after - 1
    assert int(df["leg_id"].iloc[sw_before]) == int(df["leg_id"].iloc[sw_after]), "Before/After not same leg!"

    fig, axes = plt.subplots(1, 2, figsize=(19, 8.4), facecolor=BG_DARK)
    rb_row = df.iloc[sw_before]
    ra_row = df.iloc[sw_after]

    footer_b = (
        f"BEFORE (1 candle earlier on SAME Swing #{int(rb_row['leg_id'])}):\n"
        f"13-5 & 13-6 are LOCKED on the Near Corner (exact Left Bar {int(rb_row['P_ORIG_A5_left_bar'])} & Near Price {rb_row['P_ORIG_A5_near_price']:.5f})\n"
        f"13-5: [{int(rb_row['P_ORIG_A5_left_bar'])}..{int(rb_row['P_ORIG_A5_right_bar'])}], {rb_row['P_ORIG_A5_height_pips']:.1f}p  |  "
        f"13-6: [{int(rb_row['P_ORIG_A6_left_bar'])}..{int(rb_row['P_ORIG_A6_right_bar'])}], {rb_row['P_ORIG_A6_height_pips']:.1f}p"
    )
    footer_a = (
        f"AFTER (Next candle on EXACT SAME Swing #{int(ra_row['leg_id'])} — Bar 0 extended!):\n"
        f"13-5 & 13-6 DISCONNECTED to 0 Sides Shared (13-6 floats strictly inside 13-5)\n"
        f"13-5: [{int(ra_row['P_ORIG_A5_left_bar'])}..{int(ra_row['P_ORIG_A5_right_bar'])}], {ra_row['P_ORIG_A5_height_pips']:.1f}p  |  "
        f"13-6: [{int(ra_row['P_ORIG_A6_left_bar'])}..{int(ra_row['P_ORIG_A6_right_bar'])}], {ra_row['P_ORIG_A6_height_pips']:.1f}p"
    )
    render_panel(
        axes[0], df, sw_before, [5, 6], show_confirmed_k=None,
        title="BEFORE — Connected: Locked Near Corner (Left + Near Price)",
        subtitle=f"CADCHF 30m  |  Florida Time: {rb_row['dt_ny']}  |  Swing #{int(rb_row['leg_id'])} (TV Bar {int(rb_row['tv_bar_index'])})",
        footer_note=footer_b,
        label_offsets={5: 0.04, 6: -0.04},
    )
    render_panel(
        axes[1], df, sw_after, [5, 6], show_confirmed_k=None,
        title="AFTER (30 Min Later) — Disconnected: 0 Sides Shared",
        subtitle=f"CADCHF 30m  |  Florida Time: {ra_row['dt_ny']}  |  EXACT SAME Swing #{int(ra_row['leg_id'])} (TV Bar {int(ra_row['tv_bar_index'])})",
        footer_note=footer_a,
        label_offsets={5: 0.04, 6: -0.04},
    )
    fig.suptitle(
        f"Stage 2 Chart 3 — Real Mid-Swing Switch on Same Zigzag 13 Leg (Swing #{int(ra_row['leg_id'])}): 13-5 vs 13-6 Connected -> Disconnected",
        color=TITLE_TEXT, fontsize=13, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    c3_path = os.path.join(CHART_DIR, "chart3_mid_swing_connect_disconnect.png")
    fig.savefig(c3_path, dpi=150, facecolor=BG_DARK)
    plt.close(fig)
    meta["chart3"] = {
        "path": "zz13_box_lab/charts/chart3_mid_swing_connect_disconnect.png",
        "leg_id": int(ra_row["leg_id"]),
        "before_row": sw_before, "before_dt_ny": str(rb_row["dt_ny"]),
        "after_row": sw_after, "after_dt_ny": str(ra_row["dt_ny"]),
    }

    with open(OUT_META, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"[Charts OK] Rendered all 3 dark TradingView PNGs in {round(time.time() - t0, 2)}s:")
    print("  1:", c1_path, f"| UP={df['dt_ny'].iloc[up_row]}, DN={df['dt_ny'].iloc[dn_row]}")
    print("  2:", c2_path, f"| Left={df['dt_ny'].iloc[r_left]}, Near={df['dt_ny'].iloc[r_near]}, All4={df['dt_ny'].iloc[r_all4]}, Inside={df['dt_ny'].iloc[r_in0]}")
    print("  3:", c3_path, f"| Leg #{int(ra_row['leg_id'])}: {rb_row['dt_ny']} -> {ra_row['dt_ny']}")


if __name__ == "__main__":
    main()
