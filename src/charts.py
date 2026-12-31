# -*- coding: utf-8 -*-
"""
可视化图表生成
==============

每张图一个独立函数，返回 matplotlib Figure 对象。
"""

import logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from math import pi

from .config import (
    SEGMENT_COLORS,
    SEGMENT_ORDER,
    COLOR_PALETTE,
    FIGURE_DPI,
    TITLE_SIZE,
    LABEL_SIZE,
    TICK_SIZE,
    OUTPUT_DIR,
    ensure_output_dir,
)

logger = logging.getLogger(__name__)


def save_fig(fig, filename):
    """统一保存图片。"""
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)
    logger.info("[图] 已保存: figures/%s", filename)


import os


# ====================================================================
# 图 1: 用户分层分布（柱状图）
# ====================================================================
def plot_segment_distribution(rfm):
    segment_counts = rfm["Segment"].value_counts()
    total = segment_counts.sum()

    fig, ax = plt.subplots(figsize=(12, 8))
    bars = ax.bar(
        segment_counts.index,
        segment_counts.values,
        color=[SEGMENT_COLORS.get(s, "#888") for s in segment_counts.index],
        edgecolor="white",
        linewidth=1.5,
    )

    for bar, val in zip(bars, segment_counts.values):
        pct = val / total * 100
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 15,
            "{}\n({:.1f}%)".format(val, pct),
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
        )

    ax.set_title("客户价值分层分布", fontsize=TITLE_SIZE, fontweight="bold", pad=20)
    ax.set_xlabel("客户类型", fontsize=LABEL_SIZE)
    ax.set_ylabel("客户数量", fontsize=LABEL_SIZE)
    ax.set_ylim(0, max(segment_counts.values) * 1.15)
    ax.tick_params(labelsize=TICK_SIZE)
    plt.tight_layout()

    save_fig(fig, "01_segment_distribution.png")
    return fig


# ====================================================================
# 图 2: 各层营收贡献（环形图）
# ====================================================================
def plot_revenue_contribution(rfm):
    seg_revenue = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=False)
    colors = [SEGMENT_COLORS.get(s, "#888") for s in seg_revenue.index]

    fig, ax = plt.subplots(figsize=(10, 7))
    wedges, texts, autotexts = ax.pie(
        seg_revenue.values,
        labels=seg_revenue.index,
        autopct=lambda pct: "{:.1f}%".format(pct),
        explode=[0.02] * len(seg_revenue),
        colors=colors,
        startangle=90,
        pctdistance=0.85,
        wedgeprops=dict(width=0.4, edgecolor="white", linewidth=2),
    )
    for text in texts:
        text.set_fontsize(12)
    for autotext in autotexts:
        autotext.set_fontsize(11)
        autotext.set_fontweight("bold")

    ax.set_title("各客群金额占比", fontsize=TITLE_SIZE, fontweight="bold", pad=20)
    plt.tight_layout()

    save_fig(fig, "02_revenue_contribution.png")
    return fig


# ====================================================================
# 图 3: 月度消费趋势
# ====================================================================
def plot_monthly_trend(df):
    df_copy = df.copy()
    df_copy["Month"] = df_copy["InvoiceDate"].dt.to_period("M")
    monthly_revenue = df_copy.groupby("Month")["TotalPrice"].sum()
    monthly_orders = df_copy.groupby("Month")["InvoiceNo"].count()

    fig, ax1 = plt.subplots(figsize=(12, 8))

    ax1.set_xlabel("月份", fontsize=LABEL_SIZE)
    ax1.set_ylabel("月度金额", fontsize=LABEL_SIZE, color="#2E86AB")
    bars = ax1.bar(
        monthly_revenue.index.astype(str),
        monthly_revenue.values,
        color="#2E86AB",
        alpha=0.7,
        width=0.6,
        label="金额",
    )
    ax1.tick_params(axis="y", labelcolor="#2E86AB")
    ax1.set_xticks(range(len(monthly_revenue)))
    ax1.set_xticklabels(monthly_revenue.index.astype(str), rotation=45, ha="right")

    ax2 = ax1.twinx()
    ax2.plot(
        monthly_orders.index.astype(str),
        monthly_orders.values,
        color="#C73E1D",
        marker="o",
        linewidth=2,
        markersize=6,
        label="明细行数",
    )
    ax2.set_ylabel("明细行数", fontsize=LABEL_SIZE, color="#C73E1D")
    ax2.tick_params(axis="y", labelcolor="#C73E1D")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=11)

    ax1.set_title("月度金额与明细行数趋势", fontsize=TITLE_SIZE, fontweight="bold", pad=20)
    plt.tight_layout()

    save_fig(fig, "03_monthly_trend.png")
    return fig


# ====================================================================
# 图 4: RFM 二维散点图（R vs M，按分层着色）
# ====================================================================
def plot_rfm_scatter(rfm):
    fig, ax = plt.subplots(figsize=(12, 8))

    for seg in SEGMENT_ORDER:
        if seg not in rfm["Segment"].values:
            continue
        color = SEGMENT_COLORS[seg]
        subset = rfm[rfm["Segment"] == seg]
        ax.scatter(
            subset["Recency"], subset["Monetary"],
            c=color, alpha=0.5, s=25, label=seg, edgecolors="none",
        )

    ax.set_xlabel("Recency（距上次消费天数）", fontsize=LABEL_SIZE)
    ax.set_ylabel("Monetary（消费总额）", fontsize=LABEL_SIZE)
    ax.set_title("RFM 散点图（R vs M，按分层着色）", fontsize=TITLE_SIZE, fontweight="bold", pad=20)
    ax.legend(fontsize=11, loc="best", framealpha=0.9)
    plt.tight_layout()

    save_fig(fig, "04_rfm_scatter.png")
    return fig


# ====================================================================
# 图 5: 客群画像雷达图
# ====================================================================
def plot_radar_charts(rfm):
    segments = [s for s in SEGMENT_ORDER if s in rfm["Segment"].values]
    r_min, r_max = rfm["Recency"].min(), rfm["Recency"].max()
    f_min, f_max = rfm["Frequency"].min(), rfm["Frequency"].max()
    m_min, m_max = rfm["Monetary"].min(), rfm["Monetary"].max()

    fig, axes = plt.subplots(
        1, len(segments),
        figsize=(28, 7),
        subplot_kw={"polar": True},
    )
    if len(segments) == 1:
        axes = [axes]

    for idx, seg_name in enumerate(segments):
        ax = axes[idx]
        seg_data = rfm[rfm["Segment"] == seg_name]

        r_norm = 1 - (seg_data["Recency"].mean() - r_min) / (r_max - r_min + 1)
        f_norm = (seg_data["Frequency"].mean() - f_min) / (f_max - f_min + 1)
        m_norm = (seg_data["Monetary"].mean() - m_min) / (m_max - m_min + 1)

        categories = ["Recency", "Frequency", "Monetary"]
        n_cat = len(categories)
        angles = [n / float(n_cat) * 2 * pi for n in range(n_cat)]
        values = [r_norm, f_norm, m_norm] + [r_norm]
        angles_closed = angles + [angles[0]]

        color = SEGMENT_COLORS.get(seg_name, "#888888")
        ax.plot(angles_closed, values, "o-", linewidth=2.5, color=color, markersize=8)
        ax.fill(angles_closed, values, color=color, alpha=0.15)

        ax.set_xticks(angles)
        ax.set_xticklabels(categories, fontsize=11)
        ax.set_ylim(0, 1)
        ax.set_title(seg_name, fontsize=14, fontweight="bold", color=color, pad=20)

    plt.suptitle("各客群特征对比（归一化雷达图）", fontsize=TITLE_SIZE, fontweight="bold", y=1.02)
    plt.tight_layout()

    save_fig(fig, "05_radar_charts.png")
    return fig


# ====================================================================
# 图 6: 消费金额分布直方图 + 箱线图
# ====================================================================
def plot_monetary_analysis(rfm):
    fig, axes = plt.subplots(1, 2, figsize=(12, 8))

    # 左侧：整体消费金额分布
    upper = rfm["Monetary"].max() * 1.05
    axes[0].hist(rfm["Monetary"], bins=50, color="#2E86AB", alpha=0.8, edgecolor="white", linewidth=0.5)
    axes[0].axvline(
        rfm["Monetary"].median(),
        color="#C73E1D",
        linestyle="--",
        linewidth=2,
        label="中位数 {:.0f}".format(rfm["Monetary"].median()),
    )
    axes[0].set_xlabel("消费总额", fontsize=LABEL_SIZE)
    axes[0].set_ylabel("客户数量", fontsize=LABEL_SIZE)
    axes[0].set_title("客户消费金额分布", fontsize=15, fontweight="bold")
    axes[0].legend(fontsize=11)
    axes[0].set_xlim(0, upper)

    # 右侧：各分层消费金额箱线图
    segments = [s for s in SEGMENT_ORDER if s in rfm["Segment"].values]
    box_data = [rfm[rfm["Segment"] == seg]["Monetary"].dropna().values for seg in segments]
    bp = axes[1].boxplot(
        box_data,
        tick_labels=segments,
        patch_artist=True,
        medianprops=dict(color="white", linewidth=2),
    )
    for patch, color in zip(bp["boxes"], [SEGMENT_COLORS.get(s, "#888") for s in segments]):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    axes[1].set_xlabel("客户类型", fontsize=LABEL_SIZE)
    axes[1].set_ylabel("消费总额", fontsize=LABEL_SIZE)
    axes[1].set_title("各客群消费金额分布", fontsize=15, fontweight="bold")
    axes[1].tick_params(labelsize=TICK_SIZE)
    axes[1].set_ylim(0, upper)

    plt.suptitle("消费金额分析", fontsize=TITLE_SIZE, fontweight="bold", y=1.02)
    plt.tight_layout()

    save_fig(fig, "06_monetary_analysis.png")
    return fig


# ====================================================================
# 图 7: 国家/地区消费分布
# ====================================================================
def plot_country_ranking(df):
    country_revenue = df.groupby("Country")["TotalPrice"].sum().nlargest(10)

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(
        country_revenue.index,
        country_revenue.values,
        color="#2E86AB",
        alpha=0.8,
        edgecolor="white",
    )
    for bar, val in zip(bars, country_revenue.values):
        ax.text(
            val + country_revenue.max() * 0.01,
            bar.get_y() + bar.get_height() / 2,
            "{:,.0f}".format(val),
            va="center",
            fontsize=10,
        )

    ax.invert_yaxis()
    ax.margins(x=.18)
    ax.set_xlabel("金额合计", fontsize=LABEL_SIZE)
    ax.set_ylabel("国家/地区", fontsize=LABEL_SIZE)
    ax.set_title("Top 10 国家/地区消费额排名", fontsize=TITLE_SIZE, fontweight="bold", pad=20)
    ax.tick_params(labelsize=TICK_SIZE)
    plt.tight_layout()

    save_fig(fig, "07_country_ranking.png")
    return fig


# ====================================================================
# 图 8: 综合仪表盘（一页汇总）
# ====================================================================
def plot_dashboard(df, rfm):
    """以同一份有效明细与五档 RFM 生成可复核的总览图。"""
    ink, accent, teal = "#103b42", "#ce6c36", "#087a76"
    fig = plt.figure(figsize=(16, 10), facecolor="#f7f6f0")
    fig.text(0.06, 0.936, "电商客户价值分层", color=ink, weight="bold", fontsize=25)
    dates = df["InvoiceDate"]
    period = f"{dates.min():%Y.%m.%d} — {dates.max():%Y.%m.%d}"
    fig.text(0.94, 0.94, period, ha="right", fontsize=12, color=teal)
    fig.text(0.06, 0.89, "RFM  /  正数量、正单价且有客户编号的有效明细", color=teal, fontsize=12)

    grouped = rfm.groupby("Segment")
    amount = grouped["Monetary"].sum().sort_values(ascending=False)
    counts = grouped.size().reindex(amount.index)
    metrics = [
        ("客户数", f"{len(rfm):,}"), ("有效明细行", f"{len(df):,}"),
        ("金额合计", f"{amount.sum():,.2f}"), ("每行平均金额", f"{df.TotalPrice.mean():,.2f}"),
    ]
    for i, (name, value) in enumerate(metrics):
        x = 0.06 + 0.23 * i
        fig.text(x, 0.812, name, color=ink, fontsize=12)
        fig.text(x, 0.76, value, color=teal, fontsize=23, weight="bold")

    gs = GridSpec(2, 2, figure=fig, top=.676, bottom=.085, left=.096,
                  right=.955, wspace=.32, hspace=.58)
    def panel(row, col, title):
        ax = fig.add_subplot(gs[row, col], facecolor="#f7f6f0")
        ax.set_title(title, fontsize=14, weight="bold", color=ink, loc="left", pad=14)
        ax.tick_params(labelsize=10, colors=ink)
        ax.spines[:].set_visible(False)
        ax.grid(False)
        return ax

    ax = panel(0, 0, "客户占比与金额占比（%）")
    y = np.arange(len(amount))
    for values, offset, label, color in [
        (counts / counts.sum() * 100, -.19, "客户占比", "#86c7bf"),
        (amount / amount.sum() * 100, .19, "金额占比", teal),
    ]:
        bars = ax.barh(y + offset, values, height=.32, color=color, label=label)
        ax.bar_label(bars, fmt="%.1f", padding=5, fontsize=9, color=ink)
    ax.set_yticks(y, amount.index)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.margins(x=.16)
    ax.legend(loc="upper right", fontsize=9, frameon=False, ncols=2, bbox_to_anchor=(1.0, 1.23))

    ax = panel(0, 1, "客群人均金额")
    bars = ax.barh(amount.index, amount/counts, color=teal, height=.56)
    bars[0].set_color(accent)
    ax.bar_label(bars, fmt="%.2f", padding=6, color=ink)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.margins(x=.22)

    ax = panel(1, 0, "月度金额（万，末月截至 " + dates.max().strftime("%m.%d") + "）")
    monthly = df.groupby(dates.dt.to_period("M"))["TotalPrice"].sum()/10000
    x = np.arange(len(monthly))
    ax.plot(x, monthly.values, marker="o", markersize=5, color=teal, linewidth=2)
    ax.fill_between(x, monthly.values, color=teal, alpha=.1)
    ax.set_xticks(x[::2], [m.strftime("%y-%m") for m in monthly.index[::2]])
    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=.45)

    ax = panel(1, 1, "客群平均得分（1–4）")
    scores = grouped[["R_Score","F_Score","M_Score"]].mean().reindex(amount.index)
    for i, (name, color) in enumerate(zip(["R", "F", "M"], [teal, "#4982a6", accent])):
        ax.bar(y + (i-1)*.23, scores[name+"_Score"], width=.21, color=color, label=name)
    ax.set_ylim(0,4)
    ax.set_xticks(y,amount.index)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.22), frameon=False, ncols=3)
    fig.text(.06,.024,"R 最近消费   /   F 明细频次   /   M 累计金额                                     金额单位沿用输入数据", color="#4f6869",fontsize=10)
    save_fig(fig, "08_dashboard.png")
    return fig

# ====================================================================
# 导出结果
# ====================================================================
def export_results(rfm, df):
    """导出客户分层 CSV 和业务洞察 CSV。"""
    ensure_output_dir()

    # 客户分层结果
    rfm_export = rfm[["Recency", "Frequency", "Monetary", "R_Score", "F_Score", "M_Score", "Segment"]].copy()
    rfm_export["Monetary"] = rfm_export["Monetary"].round(10)
    rfm_export.insert(0, "客户ID", rfm_export.index)
    rfm_export.to_csv(os.path.join(OUTPUT_DIR, "rfm_segments.csv"), index=False, encoding="utf-8-sig")
    logger.info("[导出] 客户分层结果: %d 条", len(rfm_export))

    # 业务洞察摘要
    segment_counts = rfm["Segment"].value_counts()
    total_customers = len(rfm)
    total_revenue = df["TotalPrice"].sum()
    seg_revenue = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=False)

    insight_df = pd.DataFrame({
        "客群": seg_revenue.index,
        "客户数": [segment_counts.get(s, 0) for s in seg_revenue.index],
        "占比(%)": ([segment_counts.get(s, 0) / total_customers * 100 for s in seg_revenue.index]),
        "营收贡献": seg_revenue.round(10).values,
        "营收占比(%)": (seg_revenue.values / total_revenue * 100).round(1),
    })
    insight_df["占比(%)"] = insight_df["占比(%)"].round(1)

    insight_df.to_csv(os.path.join(OUTPUT_DIR, "segment_insights.csv"), index=False, encoding="utf-8-sig")
    logger.info("[导出] 业务洞察摘要: %d 个客群", len(insight_df))

    return insight_df
