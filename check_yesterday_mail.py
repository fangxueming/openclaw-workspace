# -*- coding: utf-8 -*-
import imaplib
import email
from datetime import datetime, timedelta

mail = imaplib.IMAP4_SSL('imap.139.com')
mail.login('18757294209@139.com', '16addb353d57ccf5dd00')
mail.select('INBOX')

yesterday = datetime.now() - timedelta(days=1)
date_str = yesterday.strftime('%d-%b-%Y')
typ, msgs = mail.search(None, f'SINCE {date_str}')

if typ == 'OK':
    num_list = msgs[0].split()
    print(f'昨天共 {len(num_list)} 封邮件：\n')
    
    for num in num_list:
        typ, msg_data = mail.fetch(num, '(RFC822)')
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                # Decode subject
                subject = msg['subject']
                if subject:
                    decoded_parts = email.header.decode_header(subject)
                    subject = ''
                    for part, encoding in decoded_parts:
                        if isinstance(part, bytes):
                            subject += part.decode(encoding or 'utf-8')
                        else:
                            subject += part
                # Decode from
                from_addr = msg['from']
                decoded_parts = email.header.decode_header(from_addr)
                from_addr = ''
                for part, encoding in decoded_parts:
                    if isinstance(part, bytes):
                        from_addr += part.decode(encoding or 'utf-8')
                    else:
                        from_addr += part
                print(f'* {from_addr}')
                print(f'  主题: {subject}')
                print()

mail.close()
mail.logout()
