import pandas as pd
import os

file_path = r"C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx"

# Read the Excel file
print("正在读取文件...")
df = pd.read_excel(file_path)

print(f"总行数: {len(df)}")
print(f"总列数: {len(df.columns)}")
print("\n列名:")
print(df.columns.tolist())
print("\n前10行数据:")
print(df.head(10).to_string())
print("\n数据样本 - 前5行关键列:")
# 显示前几列
print(df.iloc[:5, :8].to_string())
