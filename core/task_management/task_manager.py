import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
import threading
import time
import logging
from config import TASK_HISTORY_DB, AI_NAME, NOTIFICATION_INTERVALS
from tkinter import messagebox
from win10toast import ToastNotifier
from playsound import playsound

def play_alert():
    try:
        playsound("alert.mp3")
    except Exception as e:
        print(f"Could not play sound: {e}")

def show_task_alert(message):
    try:
        messagebox.showinfo("Task Reminder", message)
    except Exception as e:
        print(f"Could not show popup: {e}")

class Task:
    """Enhanced Task class with smart features"""
    def __init__(self, title, description=None, priority=2, deadline=None, category="General", estimated_duration=None):
        self.id = None
        self.title = title
        self.description = description or ""
        self.priority = priority
        self.deadline = deadline
        self.category = category
        self.estimated_duration = estimated_duration
        self.status = 'pending'
        self.created_at = datetime.now()
        self.completed_at = None
        self.reminder_sent = False
        self.tags = []

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'category': self.category,
            'estimated_duration': self.estimated_duration,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'reminder_sent': self.reminder_sent,
            'tags': json.dumps(self.tags)
        }

    @classmethod
    def from_dict(cls, data):
        task = cls(
            title=data['title'],
            description=data['description'],
            priority=data['priority'],
            deadline=datetime.fromisoformat(data['deadline']) if data['deadline'] else None,
            category=data['category'],
            estimated_duration=data['estimated_duration']
        )
        task.id = data['id']
        task.status = data['status']
        task.created_at = datetime.fromisoformat(data['created_at'])
        task.completed_at = datetime.fromisoformat(data['completed_at']) if data['completed_at'] else None
        task.reminder_sent = data['reminder_sent']
        task.tags = json.loads(data['tags']) if data['tags'] else []
        return task

    def is_overdue(self):
        if self.deadline and self.status == 'pending':
            return datetime.now() > self.deadline
        return False

    def time_until_deadline(self):
        if self.deadline:
            delta = self.deadline - datetime.now()
            return int(delta.total_seconds() / 60)
        return None

    def get_priority_text(self):
        priority_map = {1: "🔴 High", 2: "🟡 Medium", 3: "🟢 Low", 4: "🔵 Someday"}
        return priority_map.get(self.priority, "Unknown")

class TaskManager:
    def __init__(self):
        self.logger = logging.getLogger('task_manager')
        self.db_path = TASK_HISTORY_DB
        self.notification_callbacks = []
        self.running = False
        self.notification_thread = None

        self.init_database()
        self.start_notification_system()

    def init_database(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    priority INTEGER DEFAULT 2,
                    deadline TEXT,
                    category TEXT DEFAULT 'General',
                    estimated_duration INTEGER,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    reminder_sent BOOLEAN DEFAULT 0,
                    tags TEXT
                )
            ''')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON tasks(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_deadline ON tasks(deadline)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_priority ON tasks(priority)')
            conn.commit()
            conn.close()
            self.logger.info("Task database initialized successfully")
        except Exception as e:
            self.logger.error(f"Error initializing task database: {e}")

    def add_task(self, title, description=None, priority=2, deadline=None, category="General", estimated_duration=None):
        try:
            task = Task(title, description, priority, deadline, category, estimated_duration)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            task_data = task.to_dict()
            del task_data['id']
            columns = ', '.join(task_data.keys())
            placeholders = ', '.join(['?' for _ in task_data])
            cursor.execute(f'''
                INSERT INTO tasks ({columns})
                VALUES ({placeholders})
            ''', list(task_data.values()))
            task.id = cursor.lastrowid
            conn.commit()
            conn.close()
            self.logger.info(f"Task added: {title}")
            self.notify_callbacks(f"✅ Task created: {title}")
            return task
        except Exception as e:
            self.logger.error(f"Error adding task: {e}")
            return None

    def get_all_tasks(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tasks ORDER BY created_at DESC')
            rows = cursor.fetchall()
            tasks = []
            columns = [desc[0] for desc in cursor.description]
            for row in rows:
                task_dict = dict(zip(columns, row))
                task = Task.from_dict(task_dict)
                tasks.append(task)
            conn.close()
            return tasks
        except Exception as e:
            self.logger.error(f"Error getting tasks: {e}")
            return []

    def get_pending_tasks(self):
        all_tasks = self.get_all_tasks()
        return [task for task in all_tasks if task.status == 'pending']

    def get_tasks_by_priority(self, priority):
        all_tasks = self.get_all_tasks()
        return [task for task in all_tasks if task.priority == priority and task.status == 'pending']

    def get_overdue_tasks(self):
        pending_tasks = self.get_pending_tasks()
        return [task for task in pending_tasks if task.is_overdue()]

    def get_upcoming_tasks(self, hours=24):
        pending_tasks = self.get_pending_tasks()
        cutoff_time = datetime.now() + timedelta(hours=hours)
        upcoming = []
        for task in pending_tasks:
            if task.deadline and task.deadline <= cutoff_time:
                upcoming.append(task)
        return sorted(upcoming, key=lambda t: t.deadline)

    def complete_task(self, task_id):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks 
                SET status = 'completed', completed_at = ?
                WHERE id = ?
            ''', (datetime.now().isoformat(), task_id))
            conn.commit()
            conn.close()
            self.logger.info(f"Task {task_id} marked as completed")
            self.notify_callbacks(f"🎉 Task completed!")
            return True
        except Exception as e:
            self.logger.error(f"Error completing task: {e}")
            return False

    def delete_task(self, task_id):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            conn.commit()
            conn.close()
            self.logger.info(f"Task {task_id} deleted")
            self.notify_callbacks(f"🗑️ Task deleted")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting task: {e}")
            return False

    def update_task(self, task_id, **kwargs):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            set_clauses = []
            values = []
            for field, value in kwargs.items():
                if field in ['title', 'description', 'priority', 'deadline', 'category', 'estimated_duration', 'status']:
                    set_clauses.append(f"{field} = ?")
                    if field == 'deadline' and isinstance(value, datetime):
                        values.append(value.isoformat())
                    else:
                        values.append(value)
            if set_clauses:
                values.append(task_id)
                query = f"UPDATE tasks SET {', '.join(set_clauses)} WHERE id = ?"
                cursor.execute(query, values)
                conn.commit()
                conn.close()
                self.logger.info(f"Task {task_id} updated")
                return True
        except Exception as e:
            self.logger.error(f"Error updating task: {e}")
            return False

    def get_productivity_stats(self):
        try:
            all_tasks = self.get_all_tasks()
            stats = {
                'total_tasks': len(all_tasks),
                'completed_tasks': len([t for t in all_tasks if t.status == 'completed']),
                'pending_tasks': len([t for t in all_tasks if t.status == 'pending']),
                'overdue_tasks': len(self.get_overdue_tasks()),
                'high_priority_pending': len(self.get_tasks_by_priority(1)),
                'completion_rate': 0
            }
            if stats['total_tasks'] > 0:
                stats['completion_rate'] = round((stats['completed_tasks'] / stats['total_tasks']) * 100, 1)
            return stats
        except Exception as e:
            self.logger.error(f"Error getting stats: {e}")
            return {}

    def start_notification_system(self):
        if not self.running:
            self.running = True
            self.notification_thread = threading.Thread(target=self._notification_loop, daemon=True)
            self.notification_thread.start()
            self.logger.info("Notification system started")

    def stop_notification_system(self):
        self.running = False
        if self.notification_thread:
            self.notification_thread.join()
        self.logger.info("Notification system stopped")

    def _notification_loop(self):
        while self.running:
            try:
                self._check_and_send_notifications()
                time.sleep(60)
            except Exception as e:
                self.logger.error(f"Error in notification loop: {e}")

    def _check_and_send_notifications(self):
        try:
            pending_tasks = self.get_pending_tasks()
            for task in pending_tasks:
                if task.deadline and not task.reminder_sent:
                    time_until = task.time_until_deadline()
                    if time_until is not None:
                        if time_until <= 0:
                            self._send_overdue_notification(task)
                            self._mark_reminder_sent(task.id)
                        else:
                            for interval in NOTIFICATION_INTERVALS:
                                if time_until <= interval and time_until > 0:
                                    self._send_notification(task, time_until)
                                    self._mark_reminder_sent(task.id)
                                    break
        except Exception as e:
            self.logger.error(f"Error checking notifications: {e}")

    def _send_notification(self, task, minutes_until):
        if minutes_until < 60:
            time_text = f"{minutes_until} minutes"
        else:
            hours = minutes_until // 60
            time_text = f"{hours} hour{'s' if hours > 1 else ''}"
        message = f"⏰ Reminder: '{task.title}' is due in {time_text}"
        self.notify_callbacks(message)
        self.logger.info(f"Notification sent for task: {task.title}")
        try:
            toaster = ToastNotifier()
            toaster.show_toast("CHIKI Task Reminder", message, duration=10, threaded=True)
        except Exception as e:
            self.logger.error(f"Toast notification error: {e}")
        show_task_alert(message)
        play_alert()

    def _send_overdue_notification(self, task):
        message = f"🚨 OVERDUE: '{task.title}' was due {abs(task.time_until_deadline())} minutes ago!"
        self.notify_callbacks(message)
        self.logger.warning(f"Overdue notification sent for task: {task.title}")
        try:
            toaster = ToastNotifier()
            toaster.show_toast("CHIKI Task Reminder", message, duration=10, threaded=True)
        except Exception as e:
            self.logger.error(f"Toast notification error: {e}")
        show_task_alert(message)
        play_alert()

    def _mark_reminder_sent(self, task_id):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('UPDATE tasks SET reminder_sent = 1 WHERE id = ?', (task_id,))
            conn.commit()
            conn.close()
        except Exception as e:
            self.logger.error(f"Error marking reminder sent: {e}")

    def add_notification_callback(self, callback):
        self.notification_callbacks.append(callback)

    def notify_callbacks(self, message):
        for callback in self.notification_callbacks:
            try:
                callback(message)
            except Exception as e:
                self.logger.error(f"Error in notification callback: {e}")
