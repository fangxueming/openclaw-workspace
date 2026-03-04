---
name: cognos-daily-export
description: 通过一句中文指令触发 Cognos 日报导出（4 个固定报表 URL）。适用于“导出昨天湖州指标”“导出嘉兴3天前指标”“导出2026-03-01杭州指标”等需求。自动登录、设置日期与地市、执行 CSV 导出并返回文件路径。
allowed-tools: Bash(py:*)
---

# Cognos Daily Export

用于飞书/微信里的一句话触发导出。

## Trigger Phrases

- `导出昨天湖州指标`
- `导出嘉兴3天前指标`
- `导出2026-03-01杭州指标`
- `跑一下湖州昨天cognos日报`

## Required Setup

首次配置一次环境变量（避免把密码写进消息）：

```powershell
pwsh .\skills\cognos-daily-export\scripts\setup_env.ps1
```

重开 OpenClaw Gateway 后生效。

## Execution Command

在 workspace 根目录执行：

```powershell
py .\skills\cognos-daily-export\scripts\dispatch_export.py --text "<用户原话>"
```

默认导出目录：

`C:\Users\18757\.openclaw\workspace\media-out\cognos-csv`

## Output Contract

脚本输出 JSON：

- `ok`: 是否成功
- `city`, `date`: 解析后的参数
- `files`: 导出的 CSV 文件绝对路径列表
- `stdout_tail`, `stderr_tail`: 最近日志尾部

## Behavior Rules

1. 收到匹配请求时先回复“已开始导出（地市/日期）”。
2. 读取脚本 JSON，若 `ok=true`，回传导出文件路径与数量。
3. 若失败，回传 `error` 或 `stderr_tail` 关键报错，并给出下一步（如凭据缺失、页面元素变化）。
4. 回复中不得展示明文密码。
