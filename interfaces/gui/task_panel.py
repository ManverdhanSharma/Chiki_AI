import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
from core.task_management.task_manager import TaskManager

class TaskPanel:
    """Task Management Panel for CHIKI GUI"""

    def __init__(self, parent, notification_callback=None):
        self.parent = parent
        self.task_manager = TaskManager()
        self.notification_callback = notification_callback

        # Add notification callback
        if notification_callback:
            self.task_manager.add_notification_callback(notification_callback)

        # Selection tracking
        self.selected_task = None
        self.selected_widget = None

        self.setup_ui()
        self.refresh_tasks()

    def setup_ui(self):
        """Setup the task panel UI"""
        self.task_frame = ctk.CTkFrame(self.parent)
        self.task_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Header
        header_frame = ctk.CTkFrame(self.task_frame)
        header_frame.pack(fill="x", padx=10, pady=(10, 5))

        title_label = ctk.CTkLabel(
            header_frame,
            text="📋 Task Manager",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(side="left", padx=10, pady=10)

        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Add Task",
            command=self.show_add_task_dialog,
            width=100
        )
        add_btn.pack(side="right", padx=10, pady=10)

        # Quick stats
        self.stats_frame = ctk.CTkFrame(self.task_frame)
        self.stats_frame.pack(fill="x", padx=10, pady=5)

        self.stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="Loading statistics...",
            font=ctk.CTkFont(size=12)
        )
        self.stats_label.pack(pady=5)

        # Task list
        list_frame = ctk.CTkFrame(self.task_frame)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.task_listbox = ctk.CTkScrollableFrame(list_frame)
        self.task_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        # Control buttons
        control_frame = ctk.CTkFrame(self.task_frame)
        control_frame.pack(fill="x", padx=10, pady=5)

        complete_btn = ctk.CTkButton(
            control_frame,
            text="✅ Complete",
            command=self.complete_selected_task,
            width=100
        )
        complete_btn.pack(side="left", padx=5, pady=5)

        edit_btn = ctk.CTkButton(
            control_frame,
            text="✏️ Edit",
            command=self.edit_selected_task,
            width=100
        )
        edit_btn.pack(side="left", padx=5, pady=5)

        delete_btn = ctk.CTkButton(
            control_frame,
            text="🗑️ Delete",
            command=self.delete_selected_task,
            width=100
        )
        delete_btn.pack(side="left", padx=5, pady=5)

        refresh_btn = ctk.CTkButton(
            control_frame,
            text="🔄 Refresh",
            command=self.refresh_tasks,
            width=100
        )
        refresh_btn.pack(side="right", padx=5, pady=5)

    def refresh_tasks(self):
        """Refresh the task list"""
        # Clear selection
        self.selected_task = None
        self.selected_widget = None

        # Clear current tasks
        for widget in self.task_listbox.winfo_children():
            widget.destroy()

        # Get tasks
        pending_tasks = self.task_manager.get_pending_tasks()
        overdue_tasks = self.task_manager.get_overdue_tasks()

        # Update stats
        stats = self.task_manager.get_productivity_stats()
        stats_text = f"📊 Total: {stats['total_tasks']} | ✅ Completed: {stats['completed_tasks']} | ⏳ Pending: {stats['pending_tasks']} | 🚨 Overdue: {stats['overdue_tasks']}"
        self.stats_label.configure(text=stats_text)

        # Show overdue tasks first
        if overdue_tasks:
            overdue_label = ctk.CTkLabel(
                self.task_listbox,
                text="🚨 OVERDUE TASKS",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#ff4444"
            )
            overdue_label.pack(pady=(5, 10))

            for task in overdue_tasks:
                self.create_task_widget(task, is_overdue=True)

        # Show regular pending tasks
        regular_tasks = [t for t in pending_tasks if not t.is_overdue()]
        if regular_tasks:
            if overdue_tasks:
                separator = ctk.CTkLabel(
                    self.task_listbox,
                    text="📋 PENDING TASKS",
                    font=ctk.CTkFont(size=14, weight="bold")
                )
                separator.pack(pady=(20, 10))

            for task in sorted(regular_tasks, key=lambda t: (t.priority, t.deadline or datetime.max)):
                self.create_task_widget(task)

        if not pending_tasks:
            no_tasks_label = ctk.CTkLabel(
                self.task_listbox,
                text="🎉 No pending tasks! Great job!",
                font=ctk.CTkFont(size=16)
            )
            no_tasks_label.pack(pady=50)

    def create_task_widget(self, task, is_overdue=False):
        """Create a widget for a single task"""
        task_color = "#ff4444" if is_overdue else None
        task_widget = ctk.CTkFrame(self.task_listbox, fg_color=task_color)
        task_widget.pack(fill="x", padx=5, pady=2)

        # Make clickable and highlight on selection
        task_widget.bind("<Button-1>", lambda e, t=task, w=task_widget: self.select_task(t, w))

        # Task content
        content_frame = ctk.CTkFrame(task_widget)
        content_frame.pack(fill="x", padx=5, pady=5)

        # Title and priority
        title_text = f"{task.get_priority_text()} {task.title}"
        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        title_label.pack(fill="x", padx=5)

        # Description
        if task.description:
            desc_label = ctk.CTkLabel(
                content_frame,
                text=task.description,
                font=ctk.CTkFont(size=12),
                anchor="w",
                text_color="gray"
            )
            desc_label.pack(fill="x", padx=5)

        # Deadline info
        if task.deadline:
            time_until = task.time_until_deadline()
            if time_until is not None:
                if time_until < 0:
                    deadline_text = f"⏰ OVERDUE by {abs(time_until)} minutes"
                    deadline_color = "#ff4444"
                elif time_until < 60:
                    deadline_text = f"⏰ Due in {time_until} minutes"
                    deadline_color = "#ffaa00"
                elif time_until < 1440:
                    hours = time_until // 60
                    deadline_text = f"⏰ Due in {hours} hour{'s' if hours > 1 else ''}"
                    deadline_color = "#ffaa00"
                else:
                    deadline_text = f"⏰ Due: {task.deadline.strftime('%Y-%m-%d %H:%M')}"
                    deadline_color = "gray"
                deadline_label = ctk.CTkLabel(
                    content_frame,
                    text=deadline_text,
                    font=ctk.CTkFont(size=11),
                    text_color=deadline_color,
                    anchor="w"
                )
                deadline_label.pack(fill="x", padx=5)

        task_widget.task = task

    def select_task(self, task, widget):
        """Select a task and highlight it"""
        # Remove highlight from previous
        if self.selected_widget is not None:
            self.selected_widget.configure(border_width=0, border_color=None)
        widget.configure(border_width=2, border_color="#00ffcc")
        self.selected_task = task
        self.selected_widget = widget

    def show_add_task_dialog(self):
        """Show dialog to add new task"""
        dialog = TaskDialog(self.parent, "Add New Task")
        if dialog.result:
            task_data = dialog.result
            self.task_manager.add_task(**task_data)
            self.refresh_tasks()
            if self.notification_callback:
                self.notification_callback(f"✅ Task created: {task_data['title']}")

    def complete_selected_task(self):
        """Complete the selected task"""
        if self.selected_task:
            self.task_manager.complete_task(self.selected_task.id)
            self.refresh_tasks()
            if self.notification_callback:
                self.notification_callback(f"🎉 Task completed: {self.selected_task.title}")
            self.selected_task = None
            self.selected_widget = None
        else:
            messagebox.showwarning("No Selection", "Please select a task to complete")

    def edit_selected_task(self):
        """Edit the selected task"""
        if self.selected_task:
            dialog = TaskDialog(self.parent, "Edit Task", self.selected_task)
            if dialog.result:
                task_data = dialog.result
                self.task_manager.update_task(self.selected_task.id, **task_data)
                self.refresh_tasks()
                if self.notification_callback:
                    self.notification_callback(f"✏️ Task updated: {task_data['title']}")
        else:
            messagebox.showwarning("No Selection", "Please select a task to edit")

    def delete_selected_task(self):
        """Delete the selected task"""
        if self.selected_task:
            if messagebox.askyesno("Confirm Delete", f"Delete task '{self.selected_task.title}'?"):
                self.task_manager.delete_task(self.selected_task.id)
                self.refresh_tasks()
                if self.notification_callback:
                    self.notification_callback(f"🗑️ Task deleted: {self.selected_task.title}")
                self.selected_task = None
                self.selected_widget = None
        else:
            messagebox.showwarning("No Selection", "Please select a task to delete")

# ... TaskDialog class remains unchanged ...

class TaskDialog:
    """Dialog for adding/editing tasks"""
    
    def __init__(self, parent, title, task=None):
        self.result = None
        
        # Create dialog window
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f"400x500+{x}+{y}")
        
        self.setup_dialog(task)
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def setup_dialog(self, task):
        """Setup the dialog UI"""
        # Title
        title_label = ctk.CTkLabel(self.dialog, text="Task Title:", font=ctk.CTkFont(size=14))
        title_label.pack(pady=(20, 5))
        
        self.title_entry = ctk.CTkEntry(self.dialog, width=350)
        self.title_entry.pack(pady=5)
        
        # Description
        desc_label = ctk.CTkLabel(self.dialog, text="Description:", font=ctk.CTkFont(size=14))
        desc_label.pack(pady=(10, 5))
        
        self.desc_entry = ctk.CTkTextbox(self.dialog, width=350, height=80)
        self.desc_entry.pack(pady=5)
        
        # Priority
        priority_label = ctk.CTkLabel(self.dialog, text="Priority:", font=ctk.CTkFont(size=14))
        priority_label.pack(pady=(10, 5))
        
        self.priority_var = tk.StringVar(value="Medium")
        priority_menu = ctk.CTkOptionMenu(
            self.dialog,
            values=["High", "Medium", "Low", "Someday"],
            variable=self.priority_var
        )
        priority_menu.pack(pady=5)
        
        # Category
        category_label = ctk.CTkLabel(self.dialog, text="Category:", font=ctk.CTkFont(size=14))
        category_label.pack(pady=(10, 5))
        
        self.category_entry = ctk.CTkEntry(self.dialog, width=350)
        self.category_entry.pack(pady=5)
        
        # Deadline
        deadline_label = ctk.CTkLabel(self.dialog, text="Deadline (optional):", font=ctk.CTkFont(size=14))
        deadline_label.pack(pady=(10, 5))
        
        deadline_frame = ctk.CTkFrame(self.dialog)
        deadline_frame.pack(pady=5)
        
        self.deadline_var = tk.StringVar(value="None")
        deadline_menu = ctk.CTkOptionMenu(
            deadline_frame,
            values=["None", "1 hour", "3 hours", "Tomorrow", "This week", "Custom"],
            variable=self.deadline_var,
            command=self.on_deadline_change
        )
        deadline_menu.pack(side="left", padx=5)
        
        self.custom_deadline_entry = ctk.CTkEntry(deadline_frame, width=200, placeholder_text="YYYY-MM-DD HH:MM")
        # Don't pack initially
        
        # Fill with existing task data if editing
        if task:
            self.title_entry.insert(0, task.title)
            self.desc_entry.insert("1.0", task.description)
            
            priority_map = {1: "High", 2: "Medium", 3: "Low", 4: "Someday"}
            self.priority_var.set(priority_map.get(task.priority, "Medium"))
            
            self.category_entry.insert(0, task.category)
            
            if task.deadline:
                self.deadline_var.set("Custom")
                self.custom_deadline_entry.pack(side="left", padx=5)
                self.custom_deadline_entry.insert(0, task.deadline.strftime("%Y-%m-%d %H:%M"))
        
        # Buttons
        button_frame = ctk.CTkFrame(self.dialog)
        button_frame.pack(pady=20)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="💾 Save",
            command=self.save_task,
            width=100
        )
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="❌ Cancel",
            command=self.dialog.destroy,
            width=100
        )
        cancel_btn.pack(side="left", padx=10)
    
    def on_deadline_change(self, value):
        """Handle deadline selection change"""
        if value == "Custom":
            self.custom_deadline_entry.pack(side="left", padx=5)
        else:
            self.custom_deadline_entry.pack_forget()
    
    def save_task(self):
        """Save the task"""
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror("Error", "Task title is required!")
            return
        
        description = self.desc_entry.get("1.0", "end-1c").strip()
        
        # Priority mapping
        priority_map = {"High": 1, "Medium": 2, "Low": 3, "Someday": 4}
        priority = priority_map.get(self.priority_var.get(), 2)
        
        category = self.category_entry.get().strip() or "General"
        
        # Handle deadline
        deadline = None
        deadline_choice = self.deadline_var.get()
        
        if deadline_choice == "1 hour":
            deadline = datetime.now() + timedelta(hours=1)
        elif deadline_choice == "3 hours":
            deadline = datetime.now() + timedelta(hours=3)
        elif deadline_choice == "Tomorrow":
            deadline = datetime.now() + timedelta(days=1)
        elif deadline_choice == "This week":
            deadline = datetime.now() + timedelta(days=7)
        elif deadline_choice == "Custom":
            try:
                deadline_str = self.custom_deadline_entry.get().strip()
                if deadline_str:
                    deadline = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid deadline format! Use YYYY-MM-DD HH:MM")
                return
        
        self.result = {
            'title': title,
            'description': description,
            'priority': priority,
            'deadline': deadline,
            'category': category
        }
        
        self.dialog.destroy()
