import os
import subprocess
import sys

os.environ['COGNOS_PASS'] = 'Huaweicognos2102'

cmd = [
    'py',
    r'C:\Users\18757\.openclaw\workspace\skills\cognos-daily-export\scripts\dispatch_export.py',
    '--text',
    '导出昨天湖州指标'
]

result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
print(result.stdout)
print(result.stderr)
