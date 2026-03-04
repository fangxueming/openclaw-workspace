# -*- coding: utf-8 -*-
import imaplib
import email
from email.header import decode_header
import os
import sys

# 设置输出编码
sys.stdout.reconfigure(encoding='utf-8')

# 配置
imap_host = 'imap.139.com'
imap_user = '18757294209@139.com'
imap_password = os.environ.get('EMAIL_139_APP_PASSWORD', '')

if not imap_password:
    print("请设置 EMAIL_139_APP_PASSWORD 环境变量")
    exit(1)

# 连接邮箱
mail = imaplib.IMAP4_SSL(imap_host)
mail.login(imap_user, imap_password)

# 选择收件箱
status, _ = mail.select('INBOX')
if status != 'OK':
    print("无法访问收件箱")
    exit(1)

# 获取今天的邮件
from datetime import datetime
today = datetime.now().date()
today_str = today.strftime('%d-%b-%Y')

# 搜索今天的邮件
status, messages = mail.search(None, f'SINCE {today_str}')
if status != 'OK':
    print("搜索失败")
    exit(1)

email_ids = messages[0].split()
print(f"=== 今日({today})收到邮件 {len(email_ids)} 封 ===\n")

def decode_email_header(header):
    """解码邮件头部"""
    if not header:
        return ""
    dh = decode_header(header)
    result = ""
    for part, encoding in dh:
        if isinstance(part, bytes):
            if encoding:
                result += part.decode(encoding)
            else:
                result += part.decode('utf-8', errors='ignore')
        else:
            result += str(part)
    return result

for eid in reversed(email_ids[-10:]):  # 显示最近10封
    status, msg_data = mail.fetch(eid, '(RFC822)')
    if status != 'OK':
        continue
    
    msg = email.message_from_bytes(msg_data[0][1])
    
    # 发件人
    from_str = decode_email_header(msg.get('From', ''))
    
    # 主题
    subject = decode_email_header(msg.get('Subject', ''))
    
    # 日期
    date_raw = msg.get('Date', '')
    
    # 摘要
    preview = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                try:
                    payload = part.get_payload(decode=True)
                    if payload:
                        preview = payload.decode('utf-8', errors='ignore')[:150]
                except:
                    pass
                break
    else:
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                preview = payload.decode('utf-8', errors='ignore')[:150]
        except:
            pass
    
    print(f"发件人: {from_str}")
    print(f"主题: {subject}")
    print(f"日期: {date_raw}")
    print(f"摘要: {preview.strip()}")
    print("-" * 50)

mail.close()
mail.logout()
