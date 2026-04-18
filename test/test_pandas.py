import csv
from collections import defaultdict
import random

csv_file_path = 'C:\\Users\\song\\Downloads\\mingxi.csv'

date_item_sum = defaultdict(int)

with open(csv_file_path, mode='r', encoding='utf-8') as csvfile:
    csv_reader = csv.DictReader(csvfile)
    for row in csv_reader:
        date = row['出库日期'][:10] 
        item = row['品名']
        
        date_item_sum[(date, item)] += int(row['数量'])

for (date, item), total in sorted(date_item_sum.items()):
    print(f"日期: {date}, 品名: {item}, 累计数量: {total}")

# 生成新的明细数据，确保明细条目总数等于累计数量
new_details = []
for (date, item), total in date_item_sum.items():
# 计算明细条目的最小数量和最大数量（不超过total的130%）
    min_detail_count = total
    max_detail_count = int(total * 1.3)
    
    # 随机选择一个数量，确保在[min_detail_count, max_detail_count]之间
    detail_count = random.randint(min_detail_count, max_detail_count)

        # 创建明细记录
    for _ in range(detail_count):
        detail = {'日期': date, '品名': item, '数量': 1}
        new_details.append(detail)

# 打印新的明细数据
for detail in new_details:
    print(f"日期: {detail['日期']}, 品名: {detail['品名']}, 数量: {detail['数量']}")