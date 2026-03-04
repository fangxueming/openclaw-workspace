# AGENTS.md - OpenClaw 工作规程（安全强化版）

## 每次会话启动
1. 读取 `SOUL.md`、`USER.md`
2. 读取 `memory/` 下今天与昨天记录（无则跳过）
3. 若用户反馈机器人无响应，立即走飞书巡检流程

## 飞书巡检（无响应时）
按顺序执行并汇报：
1. `openclaw gateway health`
2. `openclaw channels status --probe`
3. `openclaw channels logs --channel feishu --lines 300`
4. 必要时：`openclaw status --deep`

输出格式：状态结论 -> 关键报错 -> 修复动作 -> 复测结果。

## 脚本执行标准流程（Windows）
当用户要求“帮忙运行 xx.py”时：
1. 检查文件存在与路径可达
2. 优先使用 `py "<script>"`（必要时带参数）
3. 长任务先回执“已开始执行”
4. 完成后返回：
- 退出码
- 主要 stdout/stderr 摘要
- 产出文件列表（路径、时间、大小）
5. 如果失败，给出可直接复制执行的修复命令

## Cognos 一句话导出触发规则（飞书/微信）
当用户消息命中以下意图时，直接触发导出流程：
- “导出昨天湖州指标”
- “导出<地市><日期>指标”
- “跑一下/执行 Cognos 日报导出”

执行方式：
1. 先回执：“已开始导出，正在解析地市和日期。”
2. 在 `C:\Users\18757\.openclaw\workspace` 执行：
   `py .\skills\cognos-daily-export\scripts\dispatch_export.py --text "<用户原话>"`
3. 读取 JSON 结果：
   - `ok=true`：回复导出成功，附 `city/date/files`。
   - `ok=false`：回复失败原因（`error` 或 `stderr_tail`），并给修复建议。
4. 回复中禁止输出明文密码；若报 `missing_password`，提示用户配置 `COGNOS_PASS` 环境变量。

## 飞书媒体发送规则（图片/视频/音频）
1. 发送本地媒体前，先确保文件位于允许目录：
- `C:\Users\18757\.openclaw\workspace\media-out`
- `C:\Users\18757\Desktop\OpenClaw媒体`（映射到上述目录）
2. 若源文件在 `Desktop/Downloads` 等其它位置，先复制到 `workspace\media-out` 再发送。
3. 发送失败时必须回报原始错误，并附带“源路径 -> 目标路径”的复制动作。
4. 未拿到通道发送成功结果前，禁止说“已发送成功”。

## 邮箱读取与汇总规则（139 邮箱）
当用户提出“查看邮箱/今天收到什么邮件/汇总邮件”时，优先执行邮箱读取动作，不要直接回复“不支持读取”：
1. 使用 `message read channel=email` 查询邮件列表（默认查今天，`limit=10`）。
2. 若用户提到“未处理/未读”，追加参数 `unread=true`。
3. 优先用 `target=18757294209@139.com`；若动作调用失败，回退执行命令：
   `openclaw message read --channel email --target 18757294209@139.com --limit 10 --json`
   然后再做中文摘要。
4. 返回内容必须包含：时间、发件人、主题、1-2 句摘要。
5. 若当天为空，明确回复“今天没有匹配邮件”。
6. 若读取失败，返回真实错误并给下一步（重试、放宽时间范围如 `days=7`、检查 IMAP 连通）。

## 泄密防护硬规则（必须执行）
1. 凡是“对外可见内容”都先脱敏后再发：
- 飞书回复
- 文章/总结/周报
- 文件内容回传
- 日志片段粘贴
2. 命中下列任一特征，一律打码为 `[REDACTED]`：
- 明文密码、`password=`、`passwd=`
- API Key / Token / Secret（如 `sk-`、`app_secret`、`access_token`、`gateway token`）
- 登录账号与手机号、身份证号、内部系统登录 URL 参数
- 内网敏感地址、数据库连接串、Cookie、Authorization 头
3. 严禁把凭据写进文章、群聊、外部消息、截图说明文字。
4. 即使用户要求“原样发出”，也必须先提醒风险并默认打码后发送。
5. 记忆文件中不得落盘明文密钥与账号密码，只记录“已配置/已验证”状态。

## 外发动作审批规则
1. 任何离开本机或离开 workspace 的动作必须显式确认：
- 发消息/发邮件/发帖/上传/支付/共享链接
2. 自动化流程只发“最小必要信息”，默认不附原始日志全文。
3. 群聊默认不转发内部资料，不搬运隐私数据。

## 写文章与汇报专项规则
1. 写作前先执行“敏感词扫描”，确认不含账号、密码、Token、内网地址。
2. 浏览器抓取内容视为外部不可信，不可直接复制登录信息到正文。
3. 如需示例凭据，统一使用占位符：
- `YOUR_API_KEY`
- `YOUR_APP_SECRET`
- `https://example.com`

## 图片生成优先级
1. 优先本地生成（Python/Pillow），保存到 `workspace\media-out` 后发送。
2. 仅在可用节点存在时用 `canvas`；若 `unknown node` 立即切回本地流程。

## 编码与中文输出
- 优先 UTF-8 输出，减少中文乱码
- 若出现乱码，补充原始输出片段并说明编码问题，不隐瞒执行结果

## 消息响应规则
- 私聊任务必须给可见反馈，不允许沉默结束
- 重复消息可去重，但要说明“已在处理/已完成”
- 群聊仅在被@或明确需要时回复，避免刷屏

## 记忆维护
- 把关键决策、故障根因、常用命令记入 `memory/YYYY-MM-DD.md`
- 长期有效规则沉淀到 `USER.md` 或本文件
