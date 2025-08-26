import customtkinter as ctk
from connectors.email.email_processor import fetch_emails, is_important
from connectors.email.email_store import add_important_email, get_important_emails, remove_important_email
import os

class EmailPanel:
    def __init__(self, parent):
        self.parent = parent
        self.setup_ui()

    def setup_ui(self):
        self.email_frame = ctk.CTkFrame(self.parent)
        self.email_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.email_label = ctk.CTkLabel(
            self.email_frame,
            text="📧 Important Emails",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.email_label.pack(pady=(10, 20))

        self.email_listbox = ctk.CTkScrollableFrame(self.email_frame)
        self.email_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.refresh_btn = ctk.CTkButton(
            self.email_frame,
            text="🔄 Refresh Emails",
            command=self.refresh_emails,
            width=120
        )
        self.refresh_btn.pack(pady=10)

        self.important_senders = ["boss@company.com", "team@company.com"]  # Customize!
        self.important_keywords = ["urgent", "important", "meeting"]

        self.refresh_emails()

    def refresh_emails(self):
        for widget in self.email_listbox.winfo_children():
            widget.destroy()

        for email in get_important_emails():
            self.add_email_to_list(email["id"], email["subject"], email["sender"], email["date"], email["body"])

        new_emails = fetch_emails()
        for email in new_emails:
            if is_important(email, self.important_senders, self.important_keywords):
                add_important_email(email)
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
                self.add_email_to_list(email.get("Message-ID", "no-id"), subject, sender, date, body)

    def add_email_to_list(self, email_id, subject, sender, date, body):
        email_widget = ctk.CTkFrame(self.email_listbox)
        email_widget.pack(fill="x", padx=5, pady=2)

        subject_label = ctk.CTkLabel(
            email_widget,
            text=f"Subject: {subject}",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        subject_label.pack(fill="x", padx=5)

        sender_label = ctk.CTkLabel(
            email_widget,
            text=f"From: {sender}",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        sender_label.pack(fill="x", padx=5)

        date_label = ctk.CTkLabel(
            email_widget,
            text=f"Date: {date}",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        date_label.pack(fill="x", padx=5)

        remove_btn = ctk.CTkButton(
            email_widget,
            text="Remove",
            command=lambda id=email_id: self.remove_email(id),
            width=80
        )
        remove_btn.pack(pady=5)

    def remove_email(self, email_id):
        remove_important_email(email_id)
        self.refresh_emails()
