import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent.parent / "data" / "databases" / "email_store.db"

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS important_emails (
            id TEXT PRIMARY KEY,
            subject TEXT,
            sender TEXT,
            date TEXT,
            body TEXT,
            added_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def add_important_email(email):
    email_id = email.get("Message-ID", "no-id")
    subject = email.get("Subject", "No Subject")
    sender = email.get("From", "Unknown")
    date = email.get("Date", "Unknown")
    body = ""
    if email.is_multipart():
        for part in email.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                break
    else:
        body = email.get_payload(decode=True).decode("utf-8", errors="ignore")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO important_emails (id, subject, sender, date, body, added_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (email_id, subject, sender, date, body, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_important_emails():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, subject, sender, date, body FROM important_emails ORDER BY added_at DESC')
    emails = []
    for row in cursor.fetchall():
        emails.append({
            "id": row[0],
            "subject": row[1],
            "sender": row[2],
            "date": row[3],
            "body": row[4]
        })
    conn.close()
    return emails

def remove_important_email(email_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM important_emails WHERE id = ?', (email_id,))
    conn.commit()
    conn.close()
