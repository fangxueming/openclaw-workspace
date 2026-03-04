import pandas as pd

file_path = r"C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx"

# Read the Excel file
print("正在读取文件...")
df = pd.read_excel(file_path)

print(f"\n总行数(总高负荷记录数): {len(df)}")

# 查看列13-15的内容 (高负荷门限相关)
print("\n=== 列13-15的数据样本 ===")
print(df.iloc[:10, 13:16])

print("\n=== 列13的唯一值 ===")
print(df.iloc[:, 13].unique()[:20])

print("\n=== 列14的唯一值 ===")
print(df.iloc[:, 14].unique()[:20])

print("\n=== 列15的唯一值 ===")
print(df.iloc[:, 15].unique()[:20])

# 按日期统计
print("\n=== 按日期统计 ===")
print(df.iloc[:, 1].value_counts().sort_index())
