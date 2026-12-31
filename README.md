<p align="center">
  <a href="https://ovo-pwp.github.io/ecommerce-analytics/"><img width="100%" src="docs/brand/cover.jpg" alt="电商客户价值分层 · RFM 客群分析"></a>
</p>

<p align="center">
  <strong>电商客户价值分层</strong>　·　Python · Pandas · NumPy · JavaScript
</p>
<p align="center">
  <a href="https://ovo-pwp.github.io/ecommerce-analytics/"><strong>打开交互看板 ↗</strong></a>　·　
  <a href="docs/mobile.png">手机预览</a>　·　
  <a href="docs/analysis.md">分析说明</a>　·　
  <a href="#本地运行">本地运行</a>
</p>

用 RFM 模型观察客户最近一次购买距今多久、买得多频繁、贡献了多少样本金额。点击任一客群，查看其画像与评分分布。

| 模拟客户 | 有效交易明细 | 客群数量 | 高价值组金额占比 |
| :---: | :---: | :---: | :---: |
| **4,454 人** | **47,938 行** | **5 类** | **32.1%** |

[![电商客户价值分层桌面看板，点击进入互动页面](docs/dashboard.png)](https://ovo-pwp.github.io/ecommerce-analytics/)

## 高价值客户占多少，又贡献了多少？

高价值组有 **933 人**，占全部客户的 **20.9%**，贡献了样本金额的 **32.1%**。该组人均金额为 530.12，约为挽留组 165.53 的 **3.20 倍**。

| 客群 | 客户数 | 人数占比 | 样本金额占比 |
| --- | ---: | ---: | ---: |
| 高价值 | 933 | 20.9% | 32.1% |
| 发展 | 899 | 20.2% | 15.7% |
| 保持 | 649 | 14.6% | 21.6% |
| 挽留 | 942 | 21.1% | 10.1% |
| 一般 | 1,031 | 23.1% | 20.4% |

「一般」组里有 146 人的消费金额得分为 4 分，但最近购买得分不超过 2 分。进一步分析时，可以先观察这部分客户的购买频次，再考虑是否需要单独分组。各组占比经四舍五入，合计可能与 100% 略有差异。

## 数据与方法

从 54,191 条合成明细中剔除客户编号缺失、退货等无效记录，得到 47,938 行，总金额为 **1,538,663.45**。F 按有效明细行计数，M 只计算一次数量与单价的乘积。金额不指定币种。2011 年 12 月只包含前 9 天，应与完整月份分开解读。

[查看综合图表](figures/08_dashboard.png) · [复核分层明细](figures/rfm_segments.csv)

[分组汇总](figures/segment_insights.csv)　·　[数据质量](figures/data_quality_report.md)　·　[评分与金额口径](docs/analysis.md)

## 本地运行

下载后打开 [index.html](index.html) 即可离线查看。选择「金额占比」「人数占比」或「人均金额」，再点选客群观察图表联动。

要验证分析代码，请在项目根目录运行以下命令。

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

在全新副本里生成样本、图表和看板数据。最后一步会刷新网页中的聚合快照。

```bash
python generate_sample_data.py
python visualize.py --data data/sample_retail.csv
python export_dashboard_data.py --refresh-page
```

[分析说明](docs/analysis.md)中列出了旧版样本的兼容方式，以及五类分层与另一套四类评分接口的区别。

[样本生成](generate_sample_data.py) · [数据清洗](src/data_loader.py) · [分层函数](src/rfm.py) · [报表导出](src/segments.py)

---

**数据分析作品**　·　[共享单车](https://github.com/ovo-pwp/bike-share-analysis)　/　[销售预测](https://github.com/ovo-pwp/sales-forecasting)　/　**客户分层**　/　[校园看板](https://github.com/ovo-pwp/campus-dashboard)

[![自动测试](https://github.com/ovo-pwp/ecommerce-analytics/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/ovo-pwp/ecommerce-analytics/actions/workflows/verify.yml)

<sub>MIT · OVO-PWP</sub>
