import smtplib
from email.mime.text import MIMEText
from email.header import Header

# 邮件配置
smtp_host = 'smtp.139.com'
smtp_port = 465
smtp_user = '18757294209@139.com'
# 使用环境变量或直接输入密码（测试用）
import os
smtp_password = os.environ.get('EMAIL_139_APP_PASSWORD', '')

if not smtp_password:
    print("请设置 EMAIL_139_APP_PASSWORD 环境变量")
    exit(1)

# 邮件内容
to_addr = '18757294209@163.com'
subject = 'OpenClaw邮件测试'
body = 'OpenClaw邮件能力联调成功。'

# 构建邮件
msg = MIMEText(body, 'plain', 'utf-8')
msg['Subject'] = Header(subject, 'utf-8')
msg['From'] = f'OpenClaw <{smtp_user}>'
msg['To'] = to_addr

# 发送邮件
try:
    with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
        server.login(smtp_user, smtp_password)
        server.sendmail(smtp_user, [to_addr], msg.as_string())
    print(f"邮件发送成功！发送到: {to_addr}")
except Exception as e:
    print(f"发送失败: {e}")
