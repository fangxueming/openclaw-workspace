import pandas as pd

file_path = r"C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx"

# Read the Excel file
print("正在读取文件...")
df = pd.read_excel(file_path)

print(f"\n总行数: {len(df)}")
print(f"总列数: {len(df.columns)}")

# 查看列名
print("\n=== 所有列名 ===")
for i, col in enumerate(df.columns):
    print(f"{i}: {col}")

# 查找高负荷相关的列
print("\n=== 高负荷相关列 ===")
high_load_cols = [col for col in df.columns if '高负荷' in col]
for col in high_load_cols:
    print(f"\n{col}:")
    print(df[col].value_counts())

# 统计达到高负荷门限的小区数量
print("\n=== 统计高负荷小区 ===")
for col in high_load_cols:
    count = df[col].sum() if df[col].dtype in ['int64', 'float64'] else (df[col] == '是').sum()
    print(f"{col}: {count} 个小区")

# 查看具体哪些小区达到高负荷
print("\n=== 达到高负荷门限的小区列表(前20条) ===")
# 假设高负荷门限列是数值型
for col in high_load_cols:
    if df[col].dtype in ['int64', 'float64']:
        high_load_cells = df[df[col] > 0]
        if len(high_load_cells) > 0:
            print(f"\n{col} 达到门限的小区:")
            print(high_load_cells[['日期', '基站名称', '小区名称', '频段', col]].head(20))
