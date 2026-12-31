"""Reconcile the published synthetic dashboard with the generator and line prices."""
import json
import re
from pathlib import Path

import pandas as pd
import pytest

from export_dashboard_data import summarize
from generate_sample_data import build_sample
from src.data_loader import generate_rfm, load_and_clean

ROOT = Path(__file__).resolve().parents[1]


def test_quantity_is_applied_only_once(tmp_path):
    order = tmp_path / "example.csv"
    order.write_text(
        "InvoiceNo,StockCode,Description,Quantity,InvoiceDate,UnitPrice,CustomerID,Country\n"
        "1,20001,Item,3,12/08/2011 12:00,2.50,100,UK\n"
        "2,20001,Item,10,12/08/2011 12:10,2.50,100,UK\n",
        encoding="utf8",
    )
    original = order.read_bytes()
    valid, _ = load_and_clean(order, tmp_path / "quality.md")
    assert valid["TotalPrice"].tolist() == [7.5, 25.0]
    assert order.read_bytes() == original


def test_fixed_sample_reproduces_published_tables_and_page(tmp_path):
    sample = build_sample()
    assert sample.groupby("Description")["UnitPrice"].nunique().max() == 1
    file = tmp_path / "sample.csv"
    sample.to_csv(file, index=False)
    valid, date = load_and_clean(file, tmp_path / "quality.md")
    assert len(valid) == 47938
    assert valid["TotalPrice"].sum() == pytest.approx(1_538_663.45, abs=0.005)
    actual = generate_rfm(valid, date).rename_axis("客户ID").reset_index()
    snapshot = pd.read_csv(ROOT / "figures/rfm_segments.csv", encoding="utf-8-sig")
    pd.testing.assert_frame_equal(actual, snapshot, check_dtype=False, rtol=0, atol=1e-8)
    series = summarize(actual)
    published = pd.read_csv(ROOT / "figures/segment_insights.csv", encoding="utf-8-sig").set_index("客群")
    for group in series:
        row = published.loc[group["name"]]
        assert group["n"] == row["客户数"] == sum(group["cells"])
        assert group["cents"] == round(row["营收贡献"] * 100)
    html = (ROOT / "index.html").read_text(encoding="utf8")
    data = re.search(r"^const groups = (.*);$", html, re.MULTILINE)
    assert data and json.loads(data.group(1)) == series
