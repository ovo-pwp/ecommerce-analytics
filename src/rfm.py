# -*- coding: utf-8 -*-
"""
RFM 模型核心实现
=================
包含 RFM 计算、打分、分层三件套，供 data_loader.py 和 __init__.py 引用。
"""

import pandas as pd
import numpy as np
from datetime import datetime


def calculate_rfm(df, user_col="user_id", date_col="order_date",
                  amount_col="amount", snapshot_date=None):
    """
    计算每位用户的 R/F/M 原始值。

    Parameters
    ----------
    df : DataFrame
        交易数据。
    user_col : str
        用户标识列名。
    date_col : str
        交易日期列名。
    amount_col : str
        交易金额列名。
    snapshot_date : datetime, optional
        分析快照日（计算 Recency 用）。默认使用数据最大日期 + 1 天。

    Returns
    -------
    DataFrame
        包含 user_id, recency, frequency, monetary 的 DataFrame。
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])

    if snapshot_date is None:
        snapshot_date = df[date_col].max() + pd.Timedelta(days=1)

    rfm = df.groupby(user_col).agg(
        recency=(date_col, lambda x: (snapshot_date - x.max()).days),
        frequency=(user_col, "count"),
        monetary=(amount_col, "sum"),
    ).reset_index()

    return rfm


def score_rfm(rfm_df, n_bins=4, user_col="user_id"):
    """
    对 R/F/M 进行分箱打分（1 ~ n_bins）。

    - R：越小（越近）→ 分数越高
    - F：越大 → 分数越高
    - M：越大 → 分数越高
    """
    df = rfm_df.copy()

    # R：倒序排名，recency 越小分数越高
    df["R_score"] = pd.qcut(df["recency"].rank(method="first"),
                            q=n_bins, labels=range(n_bins, 0, -1)).astype(int)

    # F：正序排名
    df["F_score"] = pd.qcut(df["frequency"].rank(method="first", ascending=True),
                            q=n_bins, labels=range(1, n_bins + 1)).astype(int)

    # M：正序排名
    monetary_clipped = df["monetary"].clip(lower=1e-9)
    df["M_score"] = pd.qcut(monetary_clipped.rank(method="first", ascending=True),
                            q=n_bins, labels=range(1, n_bins + 1)).astype(int)

    return df


def assign_segment(scored_df, n_bins=4, user_col="user_id"):
    """
    基于 R/F/M 分数总分进行客群分层。

    分层规则：
    - 总分 >= 2/3 * max_score → 高价值客户
    - 总分 >= 1/2 * max_score → 发展客户
    - 总分 >= 1/3 * max_score → 保持客户
    - 其他 → 挽留客户
    """
    df = scored_df.copy()
    max_score = n_bins * 3

    df["total_score"] = df[["R_score", "F_score", "M_score"]].sum(axis=1)

    conditions = [
        df["total_score"] >= max_score * 2 / 3,
        df["total_score"] >= max_score * 1 / 2,
        df["total_score"] >= max_score * 1 / 3,
    ]
    choices = ["高价值客户", "发展客户", "保持客户", "挽留客户"]

    df["segment"] = np.select(conditions, choices, default="挽留客户")
    return df
