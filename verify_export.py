import pandas as pd
output_path = r"C:\Users\18757\Downloads\5G高负荷小区清单_20260219-25.xlsx"
df = pd.read_excel(output_path, nrows=5)
print(df.to_string())
