import pandas as pd

file_path = r"C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx"
output_path = r"C:\Users\18757\Downloads\5G高负荷小区清单_20260219-25.xlsx"

# Read the Excel file
print("Reading file...")
df = pd.read_excel(file_path)

# Rename columns
df.columns = ['日期', '时间', '基站名称', '小区名称', '频段', 'CGI', 'E-RAB建立成功率', 
              '上行PDCP吞吐量_GB', '下行PDCP吞吐量_GB', 'PDCP总吞吐量',
              '上行PRB利用率_湖州', '下行PRB利用率_湖州', 'CCE占用率',
              '小区业务量高负荷', '小区用户数高负荷', '小区PRB高负荷',
              'PDCP吞吐量_4G', 'VOLTE用户数', '更新时间']

# Filter high load cells
high_load = df[
    (df['小区业务量高负荷'] > 0) | 
    (df['小区用户数高负荷'] > 0) | 
    (df['小区PRB高负荷'] > 0)
].copy()

# Select key columns
cols_to_keep = ['日期', '时间', '基站名称', '小区名称', '频段', 'CGI', 
                '上行PRB利用率_湖州', '下行PRB利用率_湖州', 'CCE占用率',
                '小区业务量高负荷', '小区用户数高负荷', '小区PRB高负荷',
                '上行PDCP吞吐量_GB', '下行PDCP吞吐量_GB', 'E-RAB建立成功率']

high_load_export = high_load[cols_to_keep]

# Sort by date and cell
high_load_export = high_load_export.sort_values(['日期', '时间', '基站名称', '小区名称'])

# Save to new Excel
high_load_export.to_excel(output_path, index=False)

print(f"Exported {len(high_load_export)} high-load records to:")
print(output_path)

# Statistics
print(f"\n=== Statistics ===")
print(f"Total records: {len(high_load_export)}")
print(f"Base stations: {high_load_export['基站名称'].nunique()}")
print(f"Cells: {high_load_export['小区名称'].nunique()}")
