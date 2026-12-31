# -*- coding: utf-8 -*-
"""客户级 RFM 汇总，兼容可视化流水线和独立评分接口。"""

from pathlib import Path

import pandas as pd


def _percent(series, total):
    """没有可分摊的总量时，避免无穷值。"""
    if total == 0:
        return series * 0.0
    return series.div(total).mul(100).round(1)


def segment_summary(rfm):
    """汇总每组客户数和 RFM。大写列输入保持原有中文、带索引的格式。"""
    if "Segment" in rfm.columns:
        return rfm.groupby("Segment").agg(
            客户数=("Recency", "count"),
            平均距上次消费=("Recency", "mean"),
            平均消费频次=("Frequency", "mean"),
            平均消费总额=("Monetary", "mean"),
        ).round(1)

    # calculate_rfm 每位用户一行，ARPU 为分组金额合计除以该组人数。
    result = rfm.groupby("segment", as_index=False).agg(
        user_count=("monetary", "size"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        median_monetary=("monetary", "median"),
        total=("monetary", "sum"),
    )
    result["share_pct"] = _percent(result["user_count"], len(rfm))
    result["arpu"] = result.pop("total").div(result["user_count"])
    return result


def revenue_contribution(rfm, total_revenue):
    """第二个参数可为总额或含 TotalPrice 的交易明细表。"""
    legacy = "Segment" in rfm.columns
    key, amount = ("Segment", "Monetary") if legacy else ("segment", "monetary")
    if isinstance(total_revenue, pd.DataFrame):
        total_revenue = total_revenue["TotalPrice"].sum()
    totals = rfm.groupby(key)[amount].sum().sort_values(ascending=False)
    result = totals.to_frame("营收贡献")
    result["营收占比(%)"] = _percent(totals, total_revenue)
    return result if legacy else result.rename_axis("客群").reset_index()


def export_report(rfm, df, output_dir=None):
    """支持 export_report(汇总表, CSV路径) 和原有的 (RFM, 交易表, 目录)。"""
    if output_dir is None:
        path = Path(df)
        report = rfm.reset_index() if rfm.index.name == "Segment" else rfm
    else:
        path = Path(output_dir) / "segment_report.csv"
        key = "Segment" if "Segment" in rfm.columns else "segment"
        counts = rfm.groupby(key).size()
        revenue = revenue_contribution(rfm, df)
        if key == "segment":
            revenue = revenue.set_index("客群")
        report = counts.to_frame("客户数")
        report["占比(%)"] = _percent(counts, len(rfm))
        report = report.join(revenue).rename_axis("客群").reset_index()
    path.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(path, index=False, encoding="utf-8-sig")
    return report
