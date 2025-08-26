import imaplib
from email import message_from_bytes
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

def get_imap_dates():
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    imap_date_format = "%d-%b-%Y"
    since_date = yesterday.strftime(imap_date_format)
    before_date = (today + timedelta(days=1)).strftime(imap_date_format)
    return since_date, before_date

def fetch_emails(max_emails=20):
    email = os.getenv("FETCH_EMAIL")
    password = os.getenv("FETCH_PASSWORD")
    imap_server = os.getenv("IMAP_SERVER")
    imap_port = int(os.getenv("IMAP_PORT"))

    try:
        imap = imaplib.IMAP4_SSL(imap_server, imap_port)
        imap.login(email, password)
        imap.select('inbox')

        since_date, before_date = get_imap_dates()
        status, msg_ids = imap.search(None, f'(SINCE "{since_date}" BEFORE "{before_date}")')
        msg_ids = msg_ids[0].split()[-max_emails:] if status == 'OK' else []

        emails = []
        for msg_id in msg_ids:
            _, msg_data = imap.fetch(msg_id, '(RFC822)')
            msg = message_from_bytes(msg_data[0][1])
            emails.append(msg)

        imap.close()
        imap.logout()
        return emails
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return []

def is_important(email, important_senders=None, important_keywords=None):
    if important_senders is None:
        important_senders = []
    if important_keywords is None:
        important_keywords = ["urgent", "important", "meeting"]

    sender = str(email.get("From", "")).lower()
    subject = str(email.get("Subject", "")).lower()
    body = ""
    if email.is_multipart():
        for part in email.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode("utf-8", errors="ignore").lower()
                break
    else:
        body = email.get_payload(decode=True).decode("utf-8", errors="ignore").lower()

    for s in important_senders:
        if s.lower() in sender:
            return True

    for kw in important_keywords:
        if kw.lower() in subject or kw.lower() in body:
            return True

    return False
