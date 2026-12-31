[项目首页](../README.md) · [交互看板源码](../index.html) · [客群汇总](../figures/segment_insights.csv)

# 口径与复现

## 样本来自哪里

当前展示的是固定种子 42 生成的合成样本。样本设计借鉴 Online Retail 的字段，仓库没有附带真实交易原表。独立复算生成器中的随机序列后，4,454 个客户的明细行数与金额均能对应[现有快照](../figures/rfm_segments.csv)。

[质量报告](../figures/data_quality_report.md)记录了 54,191 行输入，其中 3,754 行缺少客户编号，2,695 行数量为负。两个集合有重叠，不能直接从总行数依次减去这两个数字。清洗后，客户级 `Frequency` 合计为 **47,938 行**。

> **金额限制**　[样本生成器](../generate_sample_data.py)将单价与数量相乘后写入 `UnitPrice`，[清洗器](../src/data_loader.py)又计算 `Quantity × UnitPrice`。因此快照中的金额近似按「商品单价 × 数量²」累计，大批量明细权重偏高。此处只展示已提交快照的分层结果，不指定货币，也不用于评估真实商家的表现。若要做业务分析，请使用准确的单位售价重新计算，M 分数和分层也可能变化。

## 客户如何分组

1. 解析 `InvoiceDate`，排除日期无效、缺少 `CustomerID`、数量或单价不为正的明细。
2. 按客户分组。R 是最近一次购买与快照时点的整天差，快照时点为最后一笔有效交易时间加一天。F 是保留的明细行数，同一发票多行会计多次。M 是明细金额之和。
3. 用 `rank(method="first")` 排序，按 `qcut` 分为四档。R 的天数越少分数越高，F、M 的值越大分数越高。相同数值有可能因先后次序被分到不同档。
4. [visualize.py](../visualize.py) 调用 `generate_rfm` 中的 `_legacy_segment`，依次匹配以下规则。下表 R、F、M 均指 1–4 的分数。

| 客群 | 首个匹配条件 | 人数 | 人数占比 | 金额占比 | 人均样本金额 |
| --- | --- | ---: | ---: | ---: | ---: |
| 高价值 | R ≥ 3，F ≥ 3，M ≥ 3 | 813 | 18.3% | 37.2% | 24,693.36 |
| 发展 | R ≥ 3，F ≥ 2 | 1,019 | 22.9% | 12.3% | 6,489.64 |
| 保持 | R ≤ 2，F ≥ 3，M ≥ 3 | 602 | 13.5% | 23.7% | 21,250.88 |
| 挽留 | R ≤ 2，F ≤ 2，M ≤ 2 | 838 | 18.8% | 2.3% | 1,485.27 |
| 一般 | 其余组合 | 1,182 | 26.5% | 24.5% | 11,183.25 |

高价值组的人均样本金额约为挽留组的 **16.63 倍**。一般组中有 226 人的 R 得分不超过 2、M 得分为 4，值得另看其消费频次。由于生成器的金额限制，这只能提出后续分析问题，不能作为营销效果的证据。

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

预期首行是 `4454 47938 53944931.07`。百分比按组分别四舍五入。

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
python -c "from pathlib import Path; Path('data').mkdir(exist_ok=True)"
python generate_sample_data.py
```

生成器输出路径写成了 Windows 风格的 `data\sample_retail.csv`。下面的命令会识别正斜杠和字面反斜杠两种文件名，适用于 Windows、Linux 与 macOS。

```bash
python -c "from pathlib import Path; p=Path('data'+chr(92)+'sample_retail.csv'); q=Path('data/sample_retail.csv'); p.replace(q) if p.exists() and p!=q and not q.exists() else None"
python visualize.py --data data/sample_retail.csv
```

如果换用自己的 CSV，请提供 `InvoiceNo`、`InvoiceDate`、`CustomerID`、`Quantity`、`UnitPrice`、`Country` 等列。日期格式为 `%m/%d/%Y %H:%M`。直接运行 `python visualize.py` 默认寻找 `data/online_retail.csv`，该文件不随仓库提供。

- 八幅图包含[人数分布](../figures/01_segment_distribution.png)、[金额贡献](../figures/02_revenue_contribution.png)、[月度趋势](../figures/03_monthly_trend.png)、[散点图](../figures/04_rfm_scatter.png)、[雷达图](../figures/05_radar_charts.png)、[金额分布](../figures/06_monetary_analysis.png)、[国家排名](../figures/07_country_ranking.png)与[综合看板](../figures/08_dashboard.png)。月度频次按明细行统计，国家排名按样本金额统计。
- `python export_dashboard_data.py` 可另外生成 `figures/dashboard_data.json`，但旧脚本在缺少默认原始表时会填入预设总额和客单价。交互页不读取该 JSON。更换数据或重新运行 Python 后，已发布的 HTML 快照不会自动变化。
- 刷新看板快照时，请只保留每组客户数、金额分、间隔天数之和、明细行总数、三项评分合计及 16 个矩阵计数。矩阵先按 R 从 4 到 1 排行，再按 F 从 1 到 4 排列。核对标题、注释和提示文字后再发布。
