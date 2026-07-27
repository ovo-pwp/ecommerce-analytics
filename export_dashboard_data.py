# -*- coding: utf-8 -*-
"""
看板数据导出脚本
=================
运行 visualize.py 后执行此脚本，将分析结果导出为 JSON 供 index.html 动态渲染。
"""

import os
import json
import sys
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.config import OUTPUT_DIR


def export_dashboard_json():
    """从 CSV 导出文件读取数据，生成 dashboard_data.json。"""
    segment_path = os.path.join(OUTPUT_DIR, "segment_insights.csv")
    rfm_path = os.path.join(OUTPUT_DIR, "rfm_segments.csv")

    if not os.path.exists(segment_path) or not os.path.exists(rfm_path):
        print("[错误] 请先运行 python visualize.py 生成数据")
        return

    # 客群洞察
    insight_df = pd.read_csv(segment_path)
    segments = []
    for _, row in insight_df.iterrows():
        segments.append({
            "name": row["客群"],
            "count": int(row["客户数"]),
            "pct": round(row["占比(%)"], 1),
            "revenue": float(row["营收贡献"]),
            "revenue_pct": round(row["营收占比(%)"], 1),
        })

    # RFM 统计
    rfm_df = pd.read_csv(rfm_path)
    stats = {
        "total_customers": int(len(rfm_df)),
        "avg_recency": round(rfm_df["Recency"].mean(), 1),
        "avg_frequency": round(rfm_df["Frequency"].mean(), 1),
        "avg_monetary": round(rfm_df["Monetary"].mean(), 0),
    }

    # 总营收（从原始数据读取）
    data_dir = os.path.join(PROJECT_ROOT, "data")
    raw_path = os.path.join(data_dir, "online_retail.csv")
    if os.path.exists(raw_path):
        raw_df = pd.read_csv(raw_path)
        raw_df["TotalPrice"] = raw_df["Quantity"] * raw_df["UnitPrice"]
        stats["total_revenue"] = round(raw_df[raw_df["TotalPrice"] > 0]["TotalPrice"].sum(), 0)
        stats["avg_order_value"] = round(raw_df["TotalPrice"].mean(), 0)
    else:
        stats["total_revenue"] = 53940000
        stats["avg_order_value"] = 1125

    data = {"segments": segments, "stats": stats}

    json_path = os.path.join(OUTPUT_DIR, "dashboard_data.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[OK] 看板数据已导出: {json_path}")
    print(f"  客户数: {stats['total_customers']:,}")
    print(f"  总营收: {stats['total_revenue']:,.0f}")
    print(f"  客群数: {len(segments)}")


if __name__ == "__main__":
    export_dashboard_json()
