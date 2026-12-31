# -*- coding: utf-8 -*-
"""生成固定种子的零售演示数据，单价与数量独立存放。"""

from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import random

import numpy as np
import pandas as pd


# 原生成器以种子 42 导出的完整合成文件。只忽略 BOM 和平台换行差异。
_LEGACY_SAMPLE = '8420eaabd72f83ea4830781a1c8f84cbf9b894413f8810b08245f36140002c3b'
SAMPLE_PATH = Path(__file__).resolve().parent / 'data' / 'sample_retail.csv'


def _normalized_csv(path):
    return path.read_bytes().removeprefix(b'\xef\xbb\xbf').replace(b'\r\n', b'\n')


def is_legacy_sample(path):
    """仅验证原版合成文件，拒绝根据字段名、金额或数量推测数据来源。"""
    path = Path(path)
    if not path.is_file() or path.stat().st_size > 5_000_000:
        return False
    return sha256(_normalized_csv(path)).hexdigest() == _LEGACY_SAMPLE


products = [
    ('SET/7 BABUSHKA NESTING BOXES', 'Children\'s toys', 5.95),
    ('KNIGHTS CREAM CERAMICAL LANTERN', 'Home', 3.39),
    ('HAND WARMER RED', 'Home', 1.85),
    ('JUMPER ROPE SKIP ROPES', 'Sports', 2.73),
    ('RECORD TIN RED RATTLE', 'Baby', 1.99),
    ('PAINTING  TEA CUP SAUCER', 'Stationery', 4.95),
    ('WOODLAND ANIMALS BIRTHDAY CARD', 'Stationery', 1.25),
    ('RETRO CAKE STANDS SET THREE', 'Kitchen', 6.95),
    ('DOORMAT NEW ENGLAND', 'Home', 3.75),
    ('STRAWBERRY CERAMIC TRINKET POT', 'Home', 2.95),
    ('GLASS JUG MILK MEASURE 500ML', 'Kitchen', 2.95),
    ('POPPINS NIGHTMARE NIGHTLIGHT', 'Baby', 3.75),
    ('MINI METAL LANTERN TINTEDE', 'Home', 1.65),
    ('PAPER CHAIN KIT RETRORED', 'Party', 1.95),
    ('VICTORIAN SEWING KIT KNIT', 'Craft', 3.75),
    ('ASSORTED COLOUR BIRD BOX 12PK', 'Garden', 3.75),
    ('HEART WARMER BROWN', 'Baby', 1.65),
    ('REGENCY TEA CUP AND SAUCER', 'Kitchen', 4.95),
    ('IVORY PINK MUG', 'Kitchen', 1.49),
    ('PINK PETAL MUG', 'Kitchen', 1.49),
    ('SMALL BABOON WOODEN BEAD', 'Baby', 0.85),
    ('BIG BABOON WOODEN BEAD', 'Baby', 1.25),
    ('CAKE STAND SET THREE VINTAGE', 'Kitchen', 5.95),
    ('RED WOOLLY HOTTIE HEARTH RUG', 'Home', 4.95),
    ('PAINTING WOODLAND ANIMALS', 'Stationery', 3.75),
    ('METAL SIGN CHILDREN HOSPITAL', 'Home', 2.95),
    ('PINEAPPLE WHEELING BARROW', 'Garden', 5.95),
    ('JIGSAW BOX OF 20 CARROTS', 'Toys', 2.95),
    ('JIGSAW BOX OF 12 APPLES', 'Toys', 2.95),
    ('WOODEN CUTTING BOARD VINTAGE', 'Kitchen', 4.95),
]


def build_sample():
    """保持历史商品目录、抽样顺序及随机数算法，且不影响调用者的全局状态。"""
    n = 54_191
    np_rng = np.random.RandomState(42)
    rng = random.Random(42)
    # Time range: 2010-12-01 to 2011-12-09
    start_date = datetime(2010, 12, 1)
    end_date = datetime(2011, 12, 9, 12, 0, 0)
    total_minutes = int((end_date - start_date).total_seconds() / 60)
    date_offsets = np_rng.randint(0, total_minutes, n)
    dates = [start_date + timedelta(minutes=int(off)) for off in date_offsets]
    dates.sort()

    # Synthetic customer pool
    customer_ids = np.arange(12336, 16791)

    # Countries with realistic distribution
    countries = ['United Kingdom', 'Germany', 'France', 'Netherlands',
                 'Australia', 'Belgium', 'Spain', 'EIRE', 'Norway',
                 'Sweden', 'Italy', 'Portugal', 'Switzerland', 'Japan']
    country_weights = [0.73, 0.07, 0.05, 0.03, 0.03, 0.02, 0.02, 0.02,
                       0.01, 0.01, 0.01, 0.005, 0.005, 0.005]

    # Stock codes: realistic 5-digit codes from original dataset
    stock_codes_pool = [f'{np_rng.randint(10000, 99999)}' for _ in range(len(products))]

    # Quantities: mostly positive, some negative (returns)
    quantities = []
    for _ in range(n):
        r = rng.random()
        if r < 0.05:
            quantities.append(-rng.choice([1, 2, 3]))  # ~5% returns
        elif r < 0.15:
            quantities.append(rng.choice([15, 20, 25, 50, 100]))  # bulk
        else:
            quantities.append(rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12]))

    records = []
    inv_counter = 53649

    for i in range(n):
        # ~7% missing customer IDs
        if rng.random() < 0.07:
            cust_id = None
        else:
            cust_id = int(rng.choice(customer_ids))

        prod_idx = np_rng.randint(0, len(products))
        prod_name, _, unit_price = products[prod_idx]

        qty = quantities[i]

        # InvoiceNo: normal invoices are numeric, credits (returns) start with 'C'
        if qty < 0:
            inv_num = f'C{inv_counter:06d}'
            inv_counter += 1
        else:
            inv_num = f'{inv_counter:06d}'
            inv_counter += 1

        country = str(rng.choices(countries, weights=country_weights, k=1)[0])

        # Format invoice date like original
        inv_date = dates[i].strftime('%m/%d/%Y %H:%M')

        stock_code = stock_codes_pool[prod_idx]

        records.append([inv_num, stock_code, prod_name, qty, inv_date, unit_price, cust_id, country])

    return pd.DataFrame(records, columns=[
        'InvoiceNo', 'StockCode', 'Description', 'Quantity',
        'InvoiceDate', 'UnitPrice', 'CustomerID', 'Country'
    ])


def main():
    frame = build_sample()
    SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if SAMPLE_PATH.is_symlink():
        raise FileExistsError("样本输出路径不能是符号链接")
    data = frame.to_csv(index=False, lineterminator='\n').encode('utf-8')
    if SAMPLE_PATH.exists():
        if is_legacy_sample(SAMPLE_PATH):
            print("发现原版合成文件。分析时会自动修正单价，保留原文件。")
            return
        if SAMPLE_PATH.stat().st_size > 5_000_000 or _normalized_csv(SAMPLE_PATH) != data:
            raise FileExistsError("样本路径已有其他数据，请另存原文件后再运行")
    else:
        with SAMPLE_PATH.open('xb') as output:
            output.write(data)

    dates = pd.to_datetime(frame['InvoiceDate'], format='%m/%d/%Y %H:%M')
    valid = frame['CustomerID'].notna() & frame['Quantity'].gt(0) & frame['UnitPrice'].gt(0)
    amounts = frame.loc[valid, 'UnitPrice'] * frame.loc[valid, 'Quantity']
    print(f"样本文件 {SAMPLE_PATH}，共 {len(frame):,} 行")
    print(f"日期范围 {dates.min()} 至 {dates.max()}")
    print(f"有效明细 {valid.sum():,} 行，合计 {amounts.sum():,.2f}")


if __name__ == '__main__':
    main()
