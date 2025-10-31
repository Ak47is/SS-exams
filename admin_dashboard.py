"""
Enhanced Admin Dashboard with Real-time Monitoring
Provides comprehensive system overview and management capabilities
"""

import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from datetime import datetime
import json
import threading
import time
from sqlalchemy import create_engine, text
import logging

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("IELTS Admin Dashboard")
        self.root.geometry("1200x800")
        
        # Database configuration
        self.db_config = {
            'host': 'localhost',
            'port': 5432,
            'database': 'ielts_db',
            'user': 'ielts_user',
            'password': 'ielts_password_123'
        }
        
        self.engine = create_engine(
            f"postgresql://{self.db_config['user']}:{self.db_config['password']}@"
            f"{self.db_config['host']}:{self.db_config['port']}/{self.db_config['database']}"
        )
        
        # Initialize UI components
        self.setup_ui()
        
        # Start monitoring thread
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self.monitor_system, daemon=True)
        self.monitor_thread.start()

    def setup_ui(self):
        """Setup the main UI components"""
        # Create main container
        self.main_container = ttk.Notebook(self.root)
        self.main_container.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Dashboard tab
        self.dashboard_frame = ttk.Frame(self.main_container)
        self.main_container.add(self.dashboard_frame, text='Dashboard')
        
        # System Metrics Frame
        self.metrics_frame = ttk.LabelFrame(self.dashboard_frame, text="System Metrics")
        self.metrics_frame.pack(fill='x', padx=5, pady=5)
        
        # Active Users
        self.active_users_var = tk.StringVar(value="Active Users: Loading...")
        ttk.Label(self.metrics_frame, textvariable=self.active_users_var).pack(pady=2)
        
        # Database Status
        self.db_status_var = tk.StringVar(value="Database Status: Checking...")
        ttk.Label(self.metrics_frame, textvariable=self.db_status_var).pack(pady=2)
        
        # Current Exams
        self.current_exams_var = tk.StringVar(value="Current Exams: Loading...")
        ttk.Label(self.metrics_frame, textvariable=self.current_exams_var).pack(pady=2)
        
        # Quick Actions Frame
        actions_frame = ttk.LabelFrame(self.dashboard_frame, text="Quick Actions")
        actions_frame.pack(fill='x', padx=5, pady=5)
        
        # Action Buttons
        ttk.Button(actions_frame, text="Create New Exam", command=self.create_exam).pack(side='left', padx=5, pady=5)
        ttk.Button(actions_frame, text="View Reports", command=self.view_reports).pack(side='left', padx=5, pady=5)
        ttk.Button(actions_frame, text="Manage Users", command=self.manage_users).pack(side='left', padx=5, pady=5)
        ttk.Button(actions_frame, text="System Settings", command=self.system_settings).pack(side='left', padx=5, pady=5)
        
        # Recent Activity Frame
        self.activity_frame = ttk.LabelFrame(self.dashboard_frame, text="Recent Activity")
        self.activity_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Activity List
        self.activity_tree = ttk.Treeview(self.activity_frame, columns=('Time', 'Event', 'Details'), show='headings')
        self.activity_tree.heading('Time', text='Time')
        self.activity_tree.heading('Event', text='Event')
        self.activity_tree.heading('Details', text='Details')
        self.activity_tree.pack(fill='both', expand=True)

    def monitor_system(self):
        """Monitor system metrics in real-time"""
        while self.monitoring_active:
            try:
                with self.engine.connect() as conn:
                    # Update active users
                    result = conn.execute(text("""
                        SELECT COUNT(DISTINCT student_id) 
                        FROM exam_results 
                        WHERE submitted_at > NOW() - INTERVAL '1 hour'
                    """))
                    active_users = result.scalar() or 0
                    self.active_users_var.set(f"Active Users: {active_users}")
                    
                    # Update current exams
                    result = conn.execute(text("""
                        SELECT COUNT(*) FROM exams 
                        WHERE created_at > NOW() - INTERVAL '24 hours'
                    """))
                    current_exams = result.scalar() or 0
                    self.current_exams_var.set(f"Current Exams: {current_exams}")
                    
                    # Update database status
                    self.db_status_var.set("Database Status: Connected")
                    
                    # Update recent activity
                    result = conn.execute(text("""
                        SELECT submitted_at, 'Exam Submission' as event_type,
                               CONCAT('Student ID: ', student_id) as details
                        FROM exam_results
                        WHERE submitted_at > NOW() - INTERVAL '1 hour'
                        ORDER BY submitted_at DESC
                        LIMIT 10
                    """))
                    
                    # Clear existing items
                    for item in self.activity_tree.get_children():
                        self.activity_tree.delete(item)
                    
                    # Add new items
                    for row in result:
                        self.activity_tree.insert('', 'end', values=(
                            row[0].strftime('%H:%M:%S'),
                            row[1],
                            row[2]
                        ))
                    
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                self.db_status_var.set("Database Status: Error")
            
            time.sleep(5)  # Update every 5 seconds

    def create_exam(self):
        """Open exam creation window"""
        exam_window = tk.Toplevel(self.root)
        exam_window.title("Create New Exam")
        exam_window.geometry("600x400")
        
        # Exam creation form
        ttk.Label(exam_window, text="Exam Title:").pack(pady=5)
        title_entry = ttk.Entry(exam_window)
        title_entry.pack(pady=5)
        
        ttk.Label(exam_window, text="Exam Type:").pack(pady=5)
        type_combo = ttk.Combobox(exam_window, values=['IELTS', 'Practice', 'Mock'])
        type_combo.pack(pady=5)
        
        ttk.Label(exam_window, text="Duration (minutes):").pack(pady=5)
        duration_entry = ttk.Entry(exam_window)
        duration_entry.pack(pady=5)
        
        ttk.Label(exam_window, text="Total Marks:").pack(pady=5)
        marks_entry = ttk.Entry(exam_window)
        marks_entry.pack(pady=5)
        
        def save_exam():
            try:
                with self.engine.connect() as conn:
                    conn.execute(text("""
                        INSERT INTO exams (title, exam_type, duration, total_marks)
                        VALUES (:title, :type, :duration, :marks)
                    """), {
                        'title': title_entry.get(),
                        'type': type_combo.get(),
                        'duration': int(duration_entry.get()),
                        'marks': int(marks_entry.get())
                    })
                    conn.commit()
                messagebox.showinfo("Success", "Exam created successfully!")
                exam_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create exam: {str(e)}")
        
        ttk.Button(exam_window, text="Save Exam", command=save_exam).pack(pady=20)

    def view_reports(self):
        """Open reports window"""
        reports_window = tk.Toplevel(self.root)
        reports_window.title("Exam Reports")
        reports_window.geometry("800x600")
        
        # Reports tree view
        tree = ttk.Treeview(reports_window, columns=('Exam', 'Students', 'Avg Score', 'Date'), show='headings')
        tree.heading('Exam', text='Exam')
        tree.heading('Students', text='Students')
        tree.heading('Avg Score', text='Avg Score')
        tree.heading('Date', text='Date')
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT e.title, COUNT(r.student_id) as students,
                           AVG(r.marks_obtained) as avg_score,
                           e.created_at
                    FROM exams e
                    LEFT JOIN exam_results r ON e.exam_id = r.exam_id
                    GROUP BY e.exam_id, e.title, e.created_at
                    ORDER BY e.created_at DESC
                """))
                
                for row in result:
                    tree.insert('', 'end', values=(
                        row[0],
                        row[1],
                        f"{row[2]:.2f}" if row[2] else "N/A",
                        row[3].strftime('%Y-%m-%d')
                    ))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load reports: {str(e)}")

    def manage_users(self):
        """Open user management window"""
        users_window = tk.Toplevel(self.root)
        users_window.title("User Management")
        users_window.geometry("800x600")
        
        # Users tree view
        tree = ttk.Treeview(users_window, columns=('ID', 'Name', 'Email', 'Institute'), show='headings')
        tree.heading('ID', text='ID')
        tree.heading('Name', text='Name')
        tree.heading('Email', text='Email')
        tree.heading('Institute', text='Institute')
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Add user button
        def add_user():
            add_window = tk.Toplevel(users_window)
            add_window.title("Add User")
            add_window.geometry("400x300")
            
            ttk.Label(add_window, text="Name:").pack(pady=5)
            name_entry = ttk.Entry(add_window)
            name_entry.pack(pady=5)
            
            ttk.Label(add_window, text="Email:").pack(pady=5)
            email_entry = ttk.Entry(add_window)
            email_entry.pack(pady=5)
            
            ttk.Label(add_window, text="Institute:").pack(pady=5)
            institute_entry = ttk.Entry(add_window)
            institute_entry.pack(pady=5)
            
            def save_user():
                try:
                    with self.engine.connect() as conn:
                        conn.execute(text("""
                            INSERT INTO students (name, email, institute)
                            VALUES (:name, :email, :institute)
                        """), {
                            'name': name_entry.get(),
                            'email': email_entry.get(),
                            'institute': institute_entry.get()
                        })
                        conn.commit()
                    messagebox.showinfo("Success", "User added successfully!")
                    add_window.destroy()
                    refresh_users()
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to add user: {str(e)}")
            
            ttk.Button(add_window, text="Save User", command=save_user).pack(pady=20)
        
        def refresh_users():
            for item in tree.get_children():
                tree.delete(item)
            
            try:
                with self.engine.connect() as conn:
                    result = conn.execute(text("""
                        SELECT user_id, name, email, institute
                        FROM students
                        ORDER BY name
                    """))
                    
                    for row in result:
                        tree.insert('', 'end', values=row)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load users: {str(e)}")
        
        ttk.Button(users_window, text="Add User", command=add_user).pack(pady=10)
        ttk.Button(users_window, text="Refresh", command=refresh_users).pack(pady=5)
        
        # Load initial data
        refresh_users()

    def system_settings(self):
        """Open system settings window"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("System Settings")
        settings_window.geometry("600x400")
        
        # Settings notebook
        settings_notebook = ttk.Notebook(settings_window)
        settings_notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Database Settings
        db_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(db_frame, text='Database')
        
        ttk.Label(db_frame, text="Connection Pool Size:").pack(pady=5)
        pool_size = ttk.Entry(db_frame)
        pool_size.insert(0, "20")
        pool_size.pack(pady=5)
        
        ttk.Label(db_frame, text="Max Overflow:").pack(pady=5)
        max_overflow = ttk.Entry(db_frame)
        max_overflow.insert(0, "40")
        max_overflow.pack(pady=5)
        
        # Security Settings
        security_frame = ttk.Frame(settings_notebook)
        settings_notebook.add(security_frame, text='Security')
        
        ttk.Label(security_frame, text="Session Timeout (minutes):").pack(pady=5)
        timeout = ttk.Entry(security_frame)
        timeout.insert(0, "30")
        timeout.pack(pady=5)
        
        ttk.Label(security_frame, text="Max Login Attempts:").pack(pady=5)
        max_attempts = ttk.Entry(security_frame)
        max_attempts.insert(0, "3")
        max_attempts.pack(pady=5)
        
        def save_settings():
            try:
                # Save settings to config file
                settings = {
                    'database': {
                        'pool_size': int(pool_size.get()),
                        'max_overflow': int(max_overflow.get())
                    },
                    'security': {
                        'session_timeout': int(timeout.get()),
                        'max_login_attempts': int(max_attempts.get())
                    }
                }
                
                with open('system_settings.json', 'w') as f:
                    json.dump(settings, f, indent=4)
                
                messagebox.showinfo("Success", "Settings saved successfully!")
                settings_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
        
        ttk.Button(settings_window, text="Save Settings", command=save_settings).pack(pady=20)

    def __del__(self):
        """Cleanup when closing"""
        self.monitoring_active = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join()

def main():
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()