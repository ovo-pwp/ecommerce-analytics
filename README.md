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
| **4,454 人** | **47,938 行** | **5 类** | **37.2%** |

[![电商客户价值分层桌面看板，点击进入互动页面](docs/dashboard.png)](https://ovo-pwp.github.io/ecommerce-analytics/)

## 高价值客户占多少，又贡献了多少？

高价值组有 **813 人**，占全部客户的 **18.3%**，贡献了样本金额的 **37.2%**。该组人均样本金额约为挽留组的 16.63 倍。

| 客群 | 客户数 | 人数占比 | 样本金额占比 |
| --- | ---: | ---: | ---: |
| 高价值 | 813 | 18.3% | 37.2% |
| 发展 | 1,019 | 22.9% | 12.3% |
| 保持 | 602 | 13.5% | 23.7% |
| 挽留 | 838 | 18.8% | 2.3% |
| 一般 | 1,182 | 26.5% | 24.5% |

「一般」组中还有 226 人的消费金额分值达到 4 分，但最近购买分值不超过 2 分。可以在 R × F 矩阵中继续查看这些客户的购买频次。各组比例经四舍五入，合计可能与 100% 略有差异。

## 数据与方法

仓库使用合成样本。F 按交易明细行计数。历史样本生成与清洗流程会重复计入数量，因此 M 保留为演示评分口径，不能解释为真实货币营收。看板沿用五分类结果，独立的总分接口另有四分类规则。

[分组汇总](figures/segment_insights.csv)　·　[数据质量](figures/data_quality_report.md)　·　[评分与金额口径](docs/analysis.md)

## 本地运行

下载后打开 [index.html](index.html) 即可离线查看。选择「金额占比」「人数占比」或「人均金额」，再点选客群观察图表联动。

要验证分析代码，请在项目根目录运行以下命令。

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

重建样本与图表的顺序见[分析说明](docs/analysis.md)。原始交易表未随仓库分发。

[样本生成](generate_sample_data.py) · [数据清洗](src/data_loader.py) · [分层函数](src/rfm.py) · [报表导出](src/segments.py)

---

**数据分析作品**　·　[共享单车](https://github.com/ovo-pwp/bike-share-analysis)　/　[销售预测](https://github.com/ovo-pwp/sales-forecasting)　/　**客户分层**　/　[校园看板](https://github.com/ovo-pwp/campus-dashboard)

<sub>MIT · OVO-PWP</sub>
