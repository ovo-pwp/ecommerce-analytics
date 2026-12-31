[项目首页](../README.md) · [交互看板源码](../index.html) · [客群汇总](../figures/segment_insights.csv)

# 口径与复现

## 样本来自哪里

看板来自[固定种子 42 的合成交易](../generate_sample_data.py)，使用 2010 年 12 月 1 日至 2011 年 12 月 9 日的模拟明细。项目借鉴 Online Retail 的字段，不包含真实交易原表，也不指定金额币种。

[质量报告](../figures/data_quality_report.md)共 54,191 行。3,754 行缺少客户编号，2,695 行属于退货，其中 196 行同时符合这两个条件。剔除无效行后还剩 **47,938 行、4,454 名客户**。每行金额只计算一次 `Quantity × UnitPrice`，合计 **1,538,663.45**，平均每行 **32.10**。不将明细均值直接称为客单价。

> **与旧快照的差异**　旧生成器将行金额写入单价列，分析时再次乘入数量，导致大批量明细的权重偏高。本次修复保留商品、日期、数量、客户抽样和评分规则，重新计算金额、M 分数与分组。旧版的 37.2% 等数字已被替换。新结果仅用于说明方法，不能推断真实商家的经营表现。

## 客户如何分组

1. 解析 `InvoiceDate`，排除日期无效、缺少 `CustomerID`、数量或单价不为正的明细。
2. 按客户分组。R 是最近一次购买与快照时点的整天差，快照时点为最后一笔有效交易时间加一天。F 是保留的明细行数，同一发票多行会计多次。M 是明细金额之和。
3. 用 `rank(method="first")` 排序，按 `qcut` 分为四档。R 的天数越少分数越高，F、M 的值越大分数越高。相同数值有可能因先后次序被分到不同档。
4. [visualize.py](../visualize.py) 调用 `generate_rfm` 中的 `_legacy_segment`，依次匹配以下规则。下表 R、F、M 均指 1–4 的分数。

| 客群 | 首个匹配条件 | 人数 | 人数占比 | 金额占比 | 人均样本金额 |
| --- | --- | ---: | ---: | ---: | ---: |
| 高价值 | R ≥ 3，F ≥ 3，M ≥ 3 | 933 | 20.9% | 32.1% | 530.12 |
| 发展 | R ≥ 3，F ≥ 2 | 899 | 20.2% | 15.7% | 269.26 |
| 保持 | R ≤ 2，F ≥ 3，M ≥ 3 | 649 | 14.6% | 21.6% | 511.26 |
| 挽留 | R ≤ 2，F ≤ 2，M ≤ 2 | 942 | 21.1% | 10.1% | 165.53 |
| 一般 | 其余组合 | 1,031 | 23.1% | 20.4% | 304.81 |

高价值组的人均金额约为挽留组的 **3.20 倍**。一般组中有 146 人的 R 得分不超过 2、M 得分为 4，值得单独观察。完整自然月中，2011 年 7 月的金额最高，为 137,599.42。2011 年 12 月仅有前 9 天的数据，不能与完整月份直接比较。

[rfm.py](../src/rfm.py) 另提供按总分划分四类的 `assign_segment` 接口。它不参与上述五分类输出。调整 `--n-bins` 也不会动态改写五分类阈值，复现时请保留默认四档。

## 不安装依赖也可以核验

直接在浏览器打开 `index.html`。看板使用内嵌的匿名聚合快照，点击左侧客群会联动右侧画像与下方 R × F 人数矩阵。可单独切换比较指标或将矩阵恢复为全部客群。每个客群的评分条为该组平均得分，满分 4 分。

在仓库根目录运行以下 Python 标准库代码，可以从已提交的客户级 CSV 核对显示结果。

```python
import csv
from decimal import Decimal

with open("figures/rfm_segments.csv", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

value = lambda row: Decimal(row["Monetary"])
total = sum(map(value, rows))
print(len(rows), sum(int(row["Frequency"]) for row in rows), round(total, 2))
for key in ("高价值", "发展", "保持", "挽留", "一般"):
    group = [row for row in rows if row["Segment"] == key]
    amount = sum(map(value, group))
    print(key, len(group), f"{len(group)/len(rows):.1%}",
          f"{amount/total:.1%}", round(amount/len(group), 2))
```

预期首行是 `4454 47938 1538663.45`。百分比按组分别四舍五入。

## 两种 Python 接口

[`src/segments.py`](../src/segments.py) 保留两种表格布局。每位客户应在输入表中占一行。

| 输入表 | `segment_summary` | `revenue_contribution` |
| --- | --- | --- |
| `generate_rfm` 五组输出，大写 `Segment` | 以 `Segment` 为索引的中文汇总 | 中文金额和占比，以 `Segment` 为索引 |
| `assign_segment` 四组输出，小写 `segment` | `segment`、人数、R/F/M 均值、金额中位数、人数占比、ARPU | `客群`、`营收贡献`、`营收占比(%)` |

贡献函数的第二个参数接受总额或带 `TotalPrice` 的交易表。`export_report(汇总表, CSV路径)` 直接导出汇总，`export_report(RFM表, 交易表, 目录)` 在对应目录下生成 `segment_report.csv`。分组方式不同，两套结果不应逐组直接对比。

## 重新生成分析图表

建议使用 Python 3.11 或 3.12，在独立副本中执行。依赖见 [requirements.txt](../requirements.txt)，图表使用 Matplotlib 3.9 起提供的 `tick_labels` 参数。分析脚本会覆盖 `figures/` 中的报告、PNG 和 CSV。自有交易明细与客户级结果请留在本机。

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python generate_sample_data.py
python visualize.py --data data/sample_retail.csv
python export_dashboard_data.py --refresh-page
```

生成器会在脚本所在目录下自动创建 `data/`，使用跨平台路径写入 `sample_retail.csv`。遇到同名但内容不同的文件时不会覆盖。若已有旧版样本，[清洗器](../src/data_loader.py)仅在整个 CSV 与原版种子 42 文件的校验值一致时，才会在内存恢复单位售价。原始文件保持不变。其他数据不会按列名或金额模式猜测纠正。

如果旧版脚本在 Linux 或 macOS 下生成了文件名中带反斜杠的 CSV，可以保留它并执行上面的新生成命令。若旧版文件被手工修改或重新导出过，建议先备份到独立目录，然后重新生成。

如果换用自己的 CSV，请提供 `InvoiceNo`、`InvoiceDate`、`CustomerID`、`Quantity`、`UnitPrice`、`Country` 等列。日期格式为 `%m/%d/%Y %H:%M`。直接运行 `python visualize.py` 默认寻找 `data/online_retail.csv`，该文件不随仓库提供。

- 八幅图包含[人数分布](../figures/01_segment_distribution.png)、[金额贡献](../figures/02_revenue_contribution.png)、[月度趋势](../figures/03_monthly_trend.png)、[散点图](../figures/04_rfm_scatter.png)、[雷达图](../figures/05_radar_charts.png)、[金额分布](../figures/06_monetary_analysis.png)、[国家排名](../figures/07_country_ranking.png)与[综合看板](../figures/08_dashboard.png)。月度频次按明细行统计，国家排名按样本金额统计。
- `python export_dashboard_data.py` 直接用客户级 CSV 汇总并生成本地 `figures/dashboard_data.json`，不依赖原表或硬编码金额。看板打开时不联网拉取 JSON。
- 加上 `--refresh-page` 会重新生成标准合成样本核对客户级结果。全部记录一致后才更新 `index.html` 内的匿名聚合数据和数字提示，避免将自备数据误写进公开看板。矩阵按 R 从 4 到 1 排行、按 F 从 1 到 4 排列。
