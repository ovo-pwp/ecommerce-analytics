# -*- coding: utf-8 -*-
"""
客群汇总与报告导出
===================
提供客群统计、营收贡献分析、报告导出功能。
"""

import pandas as pd
import os


def segment_summary(rfm):
    """按客群汇总客户数、平均 R/F/M 值。"""
    return rfm.groupby("Segment").agg(
        客户数=("Recency", "count"),
        平均距上次消费=("Recency", "mean"),
        平均消费频次=("Frequency", "mean"),
        平均消费总额=("Monetary", "mean"),
    ).round(1)


def revenue_contribution(rfm, total_revenue):
    """计算各客群营收贡献及占比。"""
    seg_revenue = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=False)
    contribution = pd.DataFrame({
        "营收贡献": seg_revenue.values,
        "营收占比(%)": (seg_revenue.values / total_revenue * 100).round(1),
    }, index=seg_revenue.index)
    return contribution


def export_report(rfm, df, output_dir):
    """导出客群报告 CSV。"""
    total_revenue = df["TotalPrice"].sum()
    seg_counts = rfm["Segment"].value_counts()
    seg_revenue = rfm.groupby("Segment")["Monetary"].sum()
    total_customers = len(rfm)

    report = pd.DataFrame({
        "客群": seg_revenue.index,
        "客户数": [seg_counts.get(s, 0) for s in seg_revenue.index],
        "占比(%)": [round(seg_counts.get(s, 0) / total_customers * 100, 1) for s in seg_revenue.index],
        "营收贡献": seg_revenue.values,
        "营收占比(%)": round(seg_revenue.values / total_revenue * 100, 1),
    })

    path = os.path.join(output_dir, "segment_report.csv")
    report.to_csv(path, index=False, encoding="utf-8-sig")
    return report
