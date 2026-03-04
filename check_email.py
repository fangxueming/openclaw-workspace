import imaplib
import email
from datetime import datetime
import sys

user = '18757294209@139.com'
password = '16addb353d57ccf5dd00'

try:
    print('Connecting to IMAP...', file=sys.stderr)
    conn = imaplib.IMAP4_SSL('imap.139.com')
    print('Logging in...', file=sys.stderr)
    conn.login(user, password)
    print('Selecting INBOX...', file=sys.stderr)
    conn.select('INBOX')

    today = datetime.now().strftime('%d-%b-%Y')
    typ, msgs = conn.search(None, f'SINCE {today}')

    count = len(msgs[0].split()) if msgs[0] else 0
    print(f'今日邮件数: {count}')
    print()

    if count > 0:
        for num in msgs[0].split()[:10]:
            typ, msg_data = conn.fetch(num, '(RFC822)')
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subj = msg.get('Subject', '无主题')
                    fm = msg.get('From', '未知')
                    date = msg.get('Date', '')
                    print(f'[{date}]')
                    print(f'发件人: {fm}')
                    print(f'主题: {subj}')
                    print('---')
    else:
        print('今天没有收到任何邮件')
        
    conn.close()
    conn.logout()
    print('Done', file=sys.stderr)
except Exception as e:
    print(f'Error: {e}', file=sys.stderr)
    import traceback
    traceback.print_exc(file=sys.stderr)
