# -*- coding: utf-8 -*-
"""
获取上周邮件主题汇总
"""
import imaplib
import base64
import re
from datetime import datetime, timedelta

def decode_139_subject(encoded_subject):
    if not encoded_subject:
        return ""
    
    pattern = r'=\?UTF-8\?B\?([A-Za-z0-9+/=]+)\?='
    match = re.search(pattern, encoded_subject, re.IGNORECASE)
    
    if match:
        b64_str = match.group(1)
        pad = 4 - len(b64_str) % 4
        if pad != 4:
            b64_str += '=' * pad
        
        try:
            decoded = base64.b64decode(b64_str)
            for enc in ['utf-8', 'gbk', 'gb18030', 'gb2312']:
                try:
                    return decoded.decode(enc)
                except:
                    continue
            return decoded.decode('utf-8', errors='ignore')
        except:
            pass
    
    return encoded_subject

if __name__ == '__main__':
    USER = '18757294209@139.com'
    PASSWORD = '16addb353d57ccf5dd00'
    
    conn = imaplib.IMAP4_SSL('imap.139.com')
    conn.login(USER, PASSWORD)
    conn.select('INBOX')
    
    # 上周日期范围
    today = datetime.now()
    last_monday = today - timedelta(days=today.weekday() + 7)
    start_date = last_monday.strftime('%d-%b-%Y')
    
    typ, msgs = conn.search(None, f'SINCE {start_date}')
    
    subjects = []
    if msgs[0]:
        email_ids = msgs[0].split()
        for num in email_ids:
            typ, data = conn.fetch(num, 'BODY.PEEK[HEADER.FIELDS (SUBJECT DATE)]')
            try:
                raw = data[0][1].decode('utf-8', errors='ignore')
                date_str = ""
                subj = ""
                for line in raw.split('\r\n'):
                    if line.lower().startswith('date:'):
                        date_str = line[5:].strip()
                    if line.lower().startswith('subject:'):
                        subj = line[8:].strip()
                
                if subj:
                    decoded = decode_139_subject(subj)
                    subjects.append((date_str, decoded))
            except:
                pass
    
    conn.logout()
    
    # 保存到文件
    with open('email_weekly_report.txt', 'w', encoding='utf-8') as f:
        f.write(f'上周邮件汇总 ({last_monday.strftime("%Y-%m-%d")} 至 {(last_monday + timedelta(days=6)).strftime("%Y-%m-%d")})\n')
        f.write(f'共 {len(subjects)} 封邮件\n')
        f.write('='*70 + '\n\n')
        
        for i, (date, subj) in enumerate(subjects, 1):
            f.write(f'{i}. [{date}]\n')
            f.write(f'   {subj}\n\n')
    
    print('已保存到 email_weekly_report.txt')
