"""从 RFM 表导出匿名汇总。--refresh-page 仅刷新仓库自带的合成样本。"""

import argparse
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "figures"


def summarize(frame):
    """按金额降序输出客群，并汇总矩阵，R 由高到低，F 由低到高。"""
    groups = []
    for name, rows in frame.groupby("Segment"):
        cells = pd.crosstab(rows["R_Score"], rows["F_Score"])
        cells = cells.reindex(index=[4, 3, 2, 1], columns=[1, 2, 3, 4], fill_value=0)
        groups.append({
            "name": str(name),
            "n": len(rows),
            "cents": round(rows["Monetary"].sum() * 100),
            "days": int(rows["Recency"].sum()),
            "lines": int(rows["Frequency"].sum()),
            "scores": [int(rows[key + "_Score"].sum()) for key in "RFM"],
            "cells": cells.to_numpy().ravel().tolist(),
        })
    return sorted(groups, key=lambda row: row["cents"], reverse=True)


def verify_sample(frame):
    """校验所有客户及 RFM 字段，避免公开页面嵌入自备数据。"""
    from generate_sample_data import build_sample
    from src.data_loader import generate_rfm

    raw = build_sample()
    df = raw.loc[raw.CustomerID.notna() & raw.Quantity.gt(0)].copy()
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], format="%m/%d/%Y %H:%M")
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
    reference = generate_rfm(df, df.InvoiceDate.max() + pd.Timedelta(days=1))
    reference = reference.rename_axis("客户ID").reset_index()
    try:
        pd.testing.assert_frame_equal(
            frame, reference, check_dtype=False, check_exact=False, atol=1e-8, rtol=0
        )
    except AssertionError:
        raise ValueError("客户表与固定种子合成样本不符，不更新公开看板。") from None


def refresh_page(path, frame, groups):
    verify_sample(frame)
    html = path.read_text(encoding="utf-8")
    amount = sum(g["cents"] for g in groups)
    high = next(g for g in groups if g["name"] == "高价值")
    general = (frame["Segment"] == "一般") & (frame["R_Score"] <= 2) & (frame["M_Score"] == 4)
    updates = [
        (r"(?m)^const groups = .*;$", "const groups = " + json.dumps(
            groups, ensure_ascii=False, separators=(",", ":")) + ";"),
        (r'(<strong id="high-count">)[^<]+', f'{high["n"] / len(frame):.1%}'),
        (r'(<strong id="high-amount">)[^<]+', f'{high["cents"] / amount:.1%}'),
        (r'(<b id="all-count">)[^<]+', f'{len(frame):,}'),
        (r'(<b id="all-lines">)[^<]+', f'{frame.Frequency.sum():,}'),
        (r'(<b id="all-amount">)[^<]+', f'{amount / 1_000_000:,.2f}'),
        (r"(?m)^const generalCount = [0-9]+;$", f"const generalCount = {int(general.sum())};"),
    ]
    for pattern, replacement in updates:
        html, count = re.subn(
            pattern, lambda m: (m.group(1) if m.groups() else "") + replacement, html
        )
        if count != 1:
            raise ValueError(f"看板中的数据标记缺失或重复：{pattern}")
    path.write_text(html, encoding="utf-8", newline="\n")


def export_dashboard_json(update_page=False):
    """始终使用清洗后的客户表计算汇总，不回退到固定金额。"""
    frame = pd.read_csv(RESULTS / "rfm_segments.csv")
    if frame.empty:
        raise ValueError("请先使用 visualize.py 生成非空的客户分层表。")
    groups = summarize(frame)
    total = sum(g["cents"] for g in groups)
    lines = int(frame["Frequency"].sum())
    stats = {
        "total_customers": len(frame),
        "total_revenue": total / 100,
        "total_lines": lines,
        "avg_line_value": round(total / 100 / lines, 2) if lines else None,
        "avg_recency": round(frame["Recency"].mean(), 1),
        "avg_frequency": round(frame["Frequency"].mean(), 1),
        "avg_monetary": round(frame["Monetary"].mean(), 2),
    }
    segments = [{
        "name": g["name"], "count": g["n"], "pct": round(g["n"] / len(frame) * 100, 1),
        "revenue": g["cents"] / 100,
        "revenue_pct": round(g["cents"] / total * 100, 1) if total else 0,
    } for g in groups]

    if update_page:
        refresh_page(ROOT / "index.html", frame, groups)

    path = RESULTS / "dashboard_data.json"
    path.write_text(json.dumps({"segments": segments, "stats": stats}, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    print(f"已导出 {path.name}，共 {len(frame):,} 人，金额合计 {total / 100:,.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-page", action="store_true", help="同时刷新合成样本的 HTML 快照")
    export_dashboard_json(parser.parse_args().refresh_page)
