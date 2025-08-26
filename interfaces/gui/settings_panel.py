import customtkinter as ctk
import os
from dotenv import load_dotenv

load_dotenv()

class SettingsPanel:
    def __init__(self, parent):
        self.parent = parent
        self.setup_ui()

    def setup_ui(self):
        self.settings_frame = ctk.CTkFrame(self.parent)
        self.settings_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.email_label = ctk.CTkLabel(self.settings_frame, text="Email Address:")
        self.email_label.pack(pady=5)
        self.email_entry = ctk.CTkEntry(self.settings_frame)
        self.email_entry.pack(pady=5)
        self.email_entry.insert(0, os.getenv("FETCH_EMAIL", ""))

        self.password_label = ctk.CTkLabel(self.settings_frame, text="Password/App Password:")
        self.password_label.pack(pady=5)
        self.password_entry = ctk.CTkEntry(self.settings_frame, show="*")
        self.password_entry.pack(pady=5)
        self.password_entry.insert(0, os.getenv("FETCH_PASSWORD", ""))

        self.server_label = ctk.CTkLabel(self.settings_frame, text="IMAP Server:")
        self.server_label.pack(pady=5)
        self.server_entry = ctk.CTkEntry(self.settings_frame)
        self.server_entry.pack(pady=5)
        self.server_entry.insert(0, os.getenv("IMAP_SERVER", "imap.gmail.com"))

        self.port_label = ctk.CTkLabel(self.settings_frame, text="IMAP Port:")
        self.port_label.pack(pady=5)
        self.port_entry = ctk.CTkEntry(self.settings_frame)
        self.port_entry.pack(pady=5)
        self.port_entry.insert(0, os.getenv("IMAP_PORT", "993"))

        self.save_btn = ctk.CTkButton(
            self.settings_frame,
            text="Save Settings",
            command=self.save_settings
        )
        self.save_btn.pack(pady=10)

    def save_settings(self):
        with open(".env", "w") as f:
            f.write(f"FETCH_EMAIL={self.email_entry.get()}\n")
            f.write(f"FETCH_PASSWORD={self.password_entry.get()}\n")
            f.write(f"IMAP_SERVER={self.server_entry.get()}\n")
            f.write(f"IMAP_PORT={self.port_entry.get()}\n")
