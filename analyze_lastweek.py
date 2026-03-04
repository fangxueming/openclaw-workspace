import pandas as pd

file_path = r"C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx"

# Read the Excel file
print("正在读取文件...")
df = pd.read_excel(file_path)

# 重命名列以便理解
df.columns = ['日期', '时间', '基站名称', '小区名称', '频段', 'CGI', 'E-RAB建立成功率', 
              '上行PDCP吞吐量_GB', '下行PDCP吞吐量_GB', 'PDCP总吞吐量',
              '上行PRB利用率_湖州', '下行PRB利用率_湖州', 'CCE占用率',
              '小区业务量达到高负荷门限', '小区用户数达到高负荷门限', '小区PRB达到高负荷门限',
              'PDCP吞吐量_4G', 'VOLTE用户数', '更新时间']

print(f"\n总记录数: {len(df)}")

# 查看日期范围
print("\n=== 日期范围 ===")
print(df['日期'].unique())

# 筛选上周数据 (假设上周是2月19日-25日，即本周之前的数据)
# 今天是2月26日，所以上周是2月19日-25日
print("\n=== 上周(2月19日-25日)数据 ===")
last_week = df[(df['日期'] >= '2026-02-19') & (df['日期'] <= '2026-02-25')]
print(f"上周记录数: {len(last_week)}")

# 统计高负荷小区 - 假设只要三个门限中任一个>0即为高负荷
print("\n=== 高负荷小区统计 ===")
high_load = last_week[
    (last_week['小区业务量达到高负荷门限'] > 0) | 
    (last_week['小区用户数达到高负荷门限'] > 0) | 
    (last_week['小区PRB达到高负荷门限'] > 0)
]
print(f"达到任一高负荷门限的记录数: {len(high_load)}")

# 按小区统计高负荷次数
print("\n=== 高负荷小区排名(按高负荷次数) ===")
cell_counts = high_load.groupby(['基站名称', '小区名称']).size().sort_values(ascending=False)
print("Top 20 高负荷次数最多的小区:")
print(cell_counts.head(20))

# 按日期统计
print("\n=== 按日期统计高负荷小区数 ===")
daily_counts = high_load.groupby('日期').size().sort_values(ascending=False)
print(daily_counts)

# 按小时统计
print("\n=== 按小时统计高负荷小区数(全天) ===")
hourly_counts = high_load.groupby('时间').size().sort_values(ascending=False)
print(hourly_counts)

# 找出PRB高负荷的小区(PRB利用率>70%通常为高负荷)
print("\n=== PRB高负荷小区(下行PRB利用率>70%) ===")
prb_high = last_week[last_week['下行PRB利用率_湖州'] > 70]
print(f"PRB高负荷记录数: {len(prb_high)}")
prb_cells = prb_high.groupby(['基站名称', '小区名称']).size().sort_values(ascending=False)
print("Top 10 PRB高负荷小区:")
print(prb_cells.head(10))
