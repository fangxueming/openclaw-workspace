import imaplib
import email
from datetime import datetime
import sys

user = '18757294209@139.com'
password = '16addb353d57ccf5dd00'

conn = imaplib.IMAP4_SSL('imap.139.com')
conn.login(user, password)
conn.select('INBOX')

# Get emails from this morning (before 12:00)
today = datetime.now()
date_str = today.strftime('%d-%b-%Y')

typ, msgs = conn.search(None, f'SINCE {date_str}')

if msgs[0]:
    email_ids = msgs[0].split()
    count = len(email_ids)
    print(f'今日共{count}封邮件，上午(12点前)收到的邮件：')
    print()
    
    for num in email_ids:
        typ, msg_data = conn.fetch(num, '(RFC822)')
        msg = email.message_from_bytes(msg_data[0][1])
        
        # Parse date
        date_header = msg.get('Date', '')
        # Try to parse the date
        try:
            from email.utils import parsedate_to_datetime
            msg_date = parsedate_to_datetime(date_header)
            hour = msg_date.hour
            if hour < 12:  # Morning emails only
                subj = msg.get('Subject', 'No Subject')
                fm = msg.get('From')
                print(f'[{hour:02d}:{msg_date.minute:02d}] {fm}')
                print(f'  主题: {subj}')
                print()
        except:
            pass

conn.close()
conn.logout()
