import imaplib
import email
from datetime import datetime, timedelta
import sys

user = '18757294209@139.com'
password = '16addb353d57ccf5dd00'

print('Connecting to IMAP...', flush=True)

conn = imaplib.IMAP4_SSL('imap.139.com')
print('Logging in...', flush=True)
conn.login(user, password)
print('Selecting INBOX...', flush=True)
conn.select('INBOX')

# Get emails from the last 2 days
today = datetime.now()
yesterday = today - timedelta(days=1)
date_str = yesterday.strftime('%d-%b-%Y')

print(f'Searching since {date_str}...', flush=True)
typ, msgs = conn.search(None, f'SINCE {date_str}')

if msgs[0]:
    email_ids = msgs[0].split()
    count = len(email_ids)
    print(f'Found {count} emails', flush=True)
    
    # Show last 5 emails
    for num in email_ids[-5:]:
        typ, msg_data = conn.fetch(num, '(RFC822)')
        msg = email.message_from_bytes(msg_data[0][1])
        subj = msg.get('Subject', 'No Subject')
        fm = msg.get('From')
        date = msg.get('Date')
        print(f'---', flush=True)
        print(f'From: {fm}', flush=True)
        print(f'Subject: {subj}', flush=True)
        print(f'Date: {date}', flush=True)
else:
    print('No emails found', flush=True)

conn.close()
conn.logout()
print('Done', flush=True)
