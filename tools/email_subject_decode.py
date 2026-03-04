# -*- coding: utf-8 -*-
"""
139邮箱主题解码工具
"""
import imaplib
import base64
import re

def decode_139_subject(encoded_subject):
    """解析139邮箱的特殊编码主题"""
    if not encoded_subject:
        return ""
    
    # 匹配 =?UTF-8?B?xxxx?= 格式的Base64编码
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
    
    from datetime import datetime
    today = datetime.now().strftime('%d-%b-%Y')
    
    typ, msgs = conn.search(None, f'SINCE {today}')
    
    # Write to file with UTF-8 encoding
    with open('email_today.txt', 'w', encoding='utf-8') as f:
        f.write(f'日期: {today}\n')
        f.write(f'主题列表:\n')
        f.write('='*50 + '\n')
        
        if msgs[0]:
            email_ids = msgs[0].split()
            for i, num in enumerate(email_ids):
                typ, data = conn.fetch(num, 'BODY.PEEK[HEADER.FIELDS (SUBJECT)]')
                try:
                    raw = data[0][1].decode('utf-8', errors='ignore')
                    # 匹配 Subject: 或 subject:
                    for line in raw.split('\r\n'):
                        if line.lower().startswith('subject:'):
                            subj = line[8:].strip()
                            decoded = decode_139_subject(subj)
                            f.write(f'{i+1}. {decoded}\n')
                            break
                except:
                    f.write(f'{i+1}. (解析失败)\n')
    
    conn.logout()
    print('已保存到 email_today.txt')
