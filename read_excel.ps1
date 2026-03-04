$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
$workbook = $excel.Workbooks.Open("C:\Users\18757\Downloads\20260219-20260225华为45G自忙时高负荷小区.xlsx")
$sheet = $workbook.Sheets.Item(1)
$usedRange = $sheet.UsedRange
$rowCount = $usedRange.Rows.Count
$colCount = $usedRange.Columns.Count

Write-Host "总行数: $rowCount, 总列数: $colCount"
Write-Host "---前10行数据---"

for ($i = 1; $i -le [Math]::Min(10, $rowCount); $i++) {
    $row = ""
    for ($j = 1; $j -le [Math]::Min(15, $colCount); $j++) {
        $cell = $sheet.Cells.Item($i, $j).Text
        $row += $cell + "|"
    }
    Write-Host $row
}

$workbook.Close($false)
$excel.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
