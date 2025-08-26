import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
from pathlib import Path
import os
from config import AI_NAME, AI_FULL_NAME, VERSION
import pystray
from PIL import Image, ImageDraw
from .email_panel import EmailPanel
from .settings_panel import SettingsPanel

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# Import TaskPanel
from interfaces.gui.task_panel import TaskPanel

class ChikiGUI:
    """Modern GUI Dashboard for CHIKI AI Assistant"""

    def __init__(self):
        self.root = ctk.CTk()
        self.root.title(f"{AI_FULL_NAME} v{VERSION}")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        self.tray_icon = None
        self.tray_thread = None
        self.setup_system_tray()
        self.setup_ui()
    def setup_system_tray(self):    
        def on_quit():
            self.root.quit()
            if self.tray_icon:
                self.tray_icon.stop()

        def on_show():
            self.root.deiconify()

        def on_hide():
            self.root.withdraw()

        try:
            image = Image.open("chiki_icon.jpg")
        except FileNotFoundError:
            from PIL import ImageDraw
            image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            draw.ellipse((16, 16, 48, 48), fill='blue')
            draw.text((24, 24), 'C', fill='white')

        menu = (
            pystray.MenuItem("Show", on_show),
            pystray.MenuItem("Hide", on_hide),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", on_quit)
        )

        def tray_thread():
            self.tray_icon = pystray.Icon("CHIKI", image, "CHIKI Assistant", menu)
            self.tray_icon.run()

        self.tray_thread = threading.Thread(target=tray_thread, daemon=True)
        self.tray_thread.start()

        self.root.protocol('WM_DELETE_WINDOW', on_hide)
        

        # Initialize file organizer
        from core.file_intelligence.file_organizer import FileOrganizer
        self.file_organizer = FileOrganizer()

        # Status variables
        self.status_var = tk.StringVar(value="Ready")
        self.files_organized_var = tk.StringVar(value="0")
        self.last_action_var = tk.StringVar(value="None")

        self.setup_ui()
        self.update_status()

    def setup_ui(self):
        """Setup the main user interface"""

        # Main container
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        self.create_header(main_frame)

        # Main content area
        content_frame = ctk.CTkFrame(main_frame)
        content_frame.pack(fill="both", expand=True, pady=(20, 0))

        # Left panel - Controls
        self.create_control_panel(content_frame)

        # Right panel - Status and logs
        self.create_status_panel(content_frame)

        # Bottom panel - File selection area
        self.create_file_selection_area(main_frame)
        self.email_panel = EmailPanel(self.root)
        self.settings_panel = SettingsPanel(self.root)

    def create_header(self, parent):
        """Create the header with logo and title"""
        header_frame = ctk.CTkFrame(parent)
        header_frame.pack(fill="x", pady=(0, 20))

        # Title
        title_label = ctk.CTkLabel(
            header_frame, 
            text=f"🤖 {AI_FULL_NAME}",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=15)

        # Status indicator
        self.status_indicator = ctk.CTkLabel(
            header_frame,
            text="🟢 Online",
            font=ctk.CTkFont(size=14)
        )
        self.status_indicator.pack(side="right", padx=20, pady=15)

    def create_control_panel(self, parent):
        """Create the left control panel"""
        control_frame = ctk.CTkFrame(parent)
        control_frame.pack(side="left", fill="y", padx=(0, 10))

        # Control panel title
        control_title = ctk.CTkLabel(
            control_frame,
            text="📋 Control Panel",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        control_title.pack(pady=(20, 30))

        # Organize button
        self.organize_btn = ctk.CTkButton(
            control_frame,
            text="📁 Organize Downloads",
            command=self.organize_files,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.organize_btn.pack(pady=10, padx=20, fill="x")

        # Create test files button
        self.test_btn = ctk.CTkButton(
            control_frame,
            text="🧪 Create Test Files",
            command=self.create_test_files,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.test_btn.pack(pady=10, padx=20, fill="x")

        # Browse folder button
        self.browse_btn = ctk.CTkButton(
            control_frame,
            text="📂 Browse Downloads",
            command=self.browse_downloads,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.browse_btn.pack(pady=10, padx=20, fill="x")

        # Select custom folder button
        self.custom_folder_btn = ctk.CTkButton(
            control_frame,
            text="📁 Select Custom Folder",
            command=self.select_custom_folder,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.custom_folder_btn.pack(pady=10, padx=20, fill="x")

        # Task Manager button
        self.task_btn = ctk.CTkButton(
            control_frame,
            text="📋 Task Manager",
            command=self.open_task_manager,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.task_btn.pack(pady=10, padx=20, fill="x")

        # Settings button
        self.settings_btn = ctk.CTkButton(
            control_frame,
            text="⚙️ Settings",
            command=self.open_settings,
            height=50,
            font=ctk.CTkFont(size=14)
        )
        self.settings_btn.pack(pady=10, padx=20, fill="x")

        # Statistics frame
        stats_frame = ctk.CTkFrame(control_frame)
        stats_frame.pack(pady=(30, 20), padx=20, fill="x")

        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📊 Statistics",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        stats_title.pack(pady=(10, 5))

        # Files organized counter
        files_label = ctk.CTkLabel(
            stats_frame,
            text="Files Organized:",
            font=ctk.CTkFont(size=12)
        )
        files_label.pack(pady=2)

        self.files_count_label = ctk.CTkLabel(
            stats_frame,
            textvariable=self.files_organized_var,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#00ff00"
        )
        self.files_count_label.pack(pady=5)

        # Last action
        last_action_label = ctk.CTkLabel(
            stats_frame,
            text="Last Action:",
            font=ctk.CTkFont(size=12)
        )
        last_action_label.pack(pady=(10, 2))

        self.last_action_display = ctk.CTkLabel(
            stats_frame,
            textvariable=self.last_action_var,
            font=ctk.CTkFont(size=10),
            wraplength=200
        )
        self.last_action_display.pack(pady=(0, 10))

    def create_status_panel(self, parent):
        """Create the right status panel"""
        status_frame = ctk.CTkFrame(parent)
        status_frame.pack(side="right", fill="both", expand=True)

        # Status panel title
        status_title = ctk.CTkLabel(
            status_frame,
            text="📋 Activity Log",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        status_title.pack(pady=(20, 10))

        # Log text area
        self.log_text = ctk.CTkTextbox(
            status_frame,
            height=400,
            font=ctk.CTkFont(size=12)
        )
        self.log_text.pack(pady=10, padx=20, fill="both", expand=True)

        # Add initial log
        self.add_log("🤖 CHIKI GUI Dashboard initialized")
        self.add_log("🛡️ Safe mode: Only working with Downloads folder")
        self.add_log("✅ Ready for file organization")

    def create_file_selection_area(self, parent):
        """Create file selection area (instead of drag-drop)"""
        selection_frame = ctk.CTkFrame(parent)
        selection_frame.pack(fill="x", pady=(20, 0))

        self.selection_label = ctk.CTkLabel(
            selection_frame,
            text="📁 Use buttons above to organize files\n💡 Click 'Select Custom Folder' to choose a different folder",
            font=ctk.CTkFont(size=16),
            height=80
        )
        self.selection_label.pack(pady=20)

    def organize_files(self):
        """Organize files in Downloads folder"""
        def organize_thread():
            try:
                self.organize_btn.configure(state="disabled", text="🔄 Organizing...")
                self.add_log("🔄 Starting file organization...")

                # Get initial file count
                downloads_path = Path.home() / "Downloads"
                initial_files = len([f for f in downloads_path.iterdir() if f.is_file() and not f.name.startswith('.')])

                # Organize files
                self.file_organizer.organize_existing_files()

                # Update statistics
                organized_count = int(self.files_organized_var.get()) + initial_files
                self.files_organized_var.set(str(organized_count))
                self.last_action_var.set("Organized Downloads folder")

                self.add_log(f"✅ Successfully organized {initial_files} files")
                self.add_log(f"📁 Check Downloads/CHIKI_Organized folder")

            except Exception as e:
                self.add_log(f"❌ Error organizing files: {e}")
            finally:
                self.organize_btn.configure(state="normal", text="📁 Organize Downloads")

        # Run in separate thread to prevent GUI freezing
        threading.Thread(target=organize_thread, daemon=True).start()

    def create_test_files(self):
        """Create test files for demonstration"""
        def test_thread():
            try:
                self.test_btn.configure(state="disabled", text="🔄 Creating...")
                self.add_log("🧪 Creating test files...")

                self.file_organizer.create_test_files()
                self.last_action_var.set("Created test files")

                self.add_log("✅ Test files created successfully")
                self.add_log("📁 Ready to organize test files")

            except Exception as e:
                self.add_log(f"❌ Error creating test files: {e}")
            finally:
                self.test_btn.configure(state="normal", text="🧪 Create Test Files")

        threading.Thread(target=test_thread, daemon=True).start()

    def browse_downloads(self):
        """Open Downloads folder in file explorer"""
        try:
            downloads_path = Path.home() / "Downloads"
            if downloads_path.exists():
                os.startfile(str(downloads_path))  # Windows
                self.add_log("📂 Opened Downloads folder")
                self.last_action_var.set("Opened Downloads folder")
            else:
                self.add_log("❌ Downloads folder not found")
        except Exception as e:
            self.add_log(f"❌ Error opening folder: {e}")

    def select_custom_folder(self):
        """Select a custom folder to organize"""
        try:
            folder_path = filedialog.askdirectory(title="Select folder to organize")
            if folder_path:
                # Check if it's safe (only allow Downloads or subfolders for safety)
                downloads_path = str(Path.home() / "Downloads")
                if folder_path.startswith(downloads_path):
                    self.add_log(f"📁 Selected folder: {folder_path}")
                    # Organize the selected folder
                    self.file_organizer.organize_existing_files(folder_path)
                    self.last_action_var.set(f"Organized custom folder")
                else:
                    self.add_log("🛡️ For safety, only Downloads folder and subfolders are allowed")
                    messagebox.showwarning("Safety Restriction", "For safety, only Downloads folder and subfolders are allowed")
        except Exception as e:
            self.add_log(f"❌ Error selecting folder: {e}")

    def open_task_manager(self):
        """Open task manager window"""
        task_window = ctk.CTkToplevel(self.root)
        task_window.title("CHIKI Task Manager")
        task_window.geometry("800x600")

        # Create task panel
        task_panel = TaskPanel(task_window, notification_callback=self.add_log)

        self.add_log("📋 Task Manager opened")

    def open_settings(self):
        """Open settings window"""
        settings_window = ctk.CTkToplevel(self.root)
        settings_window.title("CHIKI Settings")
        settings_window.geometry("400x300")

        settings_label = ctk.CTkLabel(
            settings_window,
            text="⚙️ CHIKI Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        settings_label.pack(pady=20)

        # Theme selection
        theme_label = ctk.CTkLabel(settings_window, text="Theme:")
        theme_label.pack(pady=5)

        theme_var = tk.StringVar(value="dark")
        theme_menu = ctk.CTkOptionMenu(
            settings_window,
            values=["dark", "light", "system"],
            variable=theme_var,
            command=self.change_theme
        )
        theme_menu.pack(pady=5)

        self.add_log("⚙️ Settings window opened")

    def change_theme(self, theme):
        """Change application theme"""
        ctk.set_appearance_mode(theme)
        self.add_log(f"🎨 Theme changed to {theme}")

    def add_log(self, message):
        """Add message to log"""
        timestamp = time.strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"

        self.log_text.insert("end", log_message)
        self.log_text.see("end")  # Auto-scroll to bottom

    def update_status(self):
        """Update status indicators"""
        # This could be expanded to show real-time file monitoring
        self.root.after(5000, self.update_status)  # Update every 5 seconds

    def run(self):
        """Start the GUI application"""
        self.add_log("🚀 CHIKI GUI Dashboard started")
        self.root.mainloop()

def start_gui():
    """Start the CHIKI GUI application"""
    app = ChikiGUI()
    app.run()

if __name__ == "__main__":
    start_gui()
