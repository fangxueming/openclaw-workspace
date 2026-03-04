# -*- coding: utf-8 -*-
import imaplib
import email
from email.header import decode_header, make_header
import sys

# Set output encoding
sys.stdout.reconfigure(encoding='utf-8')

user = '18757294209@139.com'
password = '16addb353d57ccf5dd00'

conn = imaplib.IMAP4_SSL('imap.139.com')
conn.login(user, password)
conn.select('INBOX')

# Get today's emails
typ, msgs = conn.search(None, 'SINCE 02-Mar-2026')

if msgs[0]:
    email_ids = msgs[0].split()
    print(f'共{len(email_ids)}封邮件:\n')
    
    for i, num in enumerate(email_ids):
        typ, data = conn.fetch(num, 'RFC822')
        msg = email.message_from_bytes(data[0][1])
        
        # Properly decode the subject
        subject = msg.get('Subject', '')
        if subject:
            # Use make_header which handles encoding automatically
            decoded_subject = str(make_header(decode_header(subject)))
            print(f'{i+1}. {decoded_subject}')
        else:
            print(f'{i+1}. (无主题)')

conn.logout()
