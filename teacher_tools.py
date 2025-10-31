"""
Teacher Tools Interface with Grading and Progress Tracking
Provides comprehensive tools for teachers to grade, track progress, and generate reports
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TeacherTools:
    def __init__(self, root):
        self.root = root
        self.root.title("IELTS Teacher Tools")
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
        
    def setup_ui(self):
        """Setup the main UI components"""
        # Create main notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Create tabs
        self.grading_frame = ttk.Frame(self.notebook)
        self.progress_frame = ttk.Frame(self.notebook)
        self.reports_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.grading_frame, text='Grading Interface')
        self.notebook.add(self.progress_frame, text='Progress Tracking')
        self.notebook.add(self.reports_frame, text='Reports')
        
        # Setup individual tabs
        self.setup_grading_interface()
        self.setup_progress_tracking()
        self.setup_reports_interface()
        
    def setup_grading_interface(self):
        """Setup the grading interface tab"""
        # Exam selection
        exam_frame = ttk.LabelFrame(self.grading_frame, text="Select Exam")
        exam_frame.pack(fill='x', padx=5, pady=5)
        
        self.exam_var = tk.StringVar()
        self.exam_combo = ttk.Combobox(exam_frame, textvariable=self.exam_var)
        self.exam_combo.pack(side='left', padx=5, pady=5)
        
        ttk.Button(exam_frame, text="Load Submissions", 
                  command=self.load_submissions).pack(side='left', padx=5)
        
        # Submissions list
        submissions_frame = ttk.LabelFrame(self.grading_frame, text="Submissions")
        submissions_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.submissions_tree = ttk.Treeview(
            submissions_frame, 
            columns=('Student', 'Status', 'Submission Time', 'Score'),
            show='headings'
        )
        
        self.submissions_tree.heading('Student', text='Student')
        self.submissions_tree.heading('Status', text='Status')
        self.submissions_tree.heading('Submission Time', text='Submission Time')
        self.submissions_tree.heading('Score', text='Score')
        
        scrollbar = ttk.Scrollbar(submissions_frame, orient='vertical', 
                                command=self.submissions_tree.yview)
        self.submissions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.submissions_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bulk grading frame
        bulk_frame = ttk.LabelFrame(self.grading_frame, text="Bulk Grading")
        bulk_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(bulk_frame, text="Score:").pack(side='left', padx=5)
        self.bulk_score = ttk.Entry(bulk_frame, width=10)
        self.bulk_score.pack(side='left', padx=5)
        
        ttk.Button(bulk_frame, text="Apply to Selected", 
                  command=self.bulk_grade).pack(side='left', padx=5)
        
        # Load available exams
        self.load_exams()
        
    def setup_progress_tracking(self):
        """Setup the progress tracking tab"""
        # Student selection
        student_frame = ttk.LabelFrame(self.progress_frame, text="Select Student")
        student_frame.pack(fill='x', padx=5, pady=5)
        
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(student_frame, textvariable=self.student_var)
        self.student_combo.pack(side='left', padx=5, pady=5)
        
        ttk.Button(student_frame, text="Load Progress", 
                  command=self.load_progress).pack(side='left', padx=5)
        
        # Progress visualization
        self.progress_canvas_frame = ttk.Frame(self.progress_frame)
        self.progress_canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(self.progress_frame, text="Statistics")
        stats_frame.pack(fill='x', padx=5, pady=5)
        
        self.avg_score_var = tk.StringVar(value="Average Score: N/A")
        self.improvement_var = tk.StringVar(value="Improvement Rate: N/A")
        self.exams_taken_var = tk.StringVar(value="Exams Taken: N/A")
        
        ttk.Label(stats_frame, textvariable=self.avg_score_var).pack(side='left', padx=20)
        ttk.Label(stats_frame, textvariable=self.improvement_var).pack(side='left', padx=20)
        ttk.Label(stats_frame, textvariable=self.exams_taken_var).pack(side='left', padx=20)
        
        # Load available students
        self.load_students()
        
    def setup_reports_interface(self):
        """Setup the reports interface tab"""
        # Report type selection
        report_frame = ttk.LabelFrame(self.reports_frame, text="Generate Report")
        report_frame.pack(fill='x', padx=5, pady=5)
        
        self.report_var = tk.StringVar()
        report_types = [
            "Class Performance Summary",
            "Individual Progress Report",
            "Exam Analysis Report",
            "Custom Report"
        ]
        report_combo = ttk.Combobox(report_frame, textvariable=self.report_var, 
                                  values=report_types)
        report_combo.pack(side='left', padx=5, pady=5)
        report_combo.set(report_types[0])
        
        ttk.Button(report_frame, text="Generate", 
                  command=self.generate_report).pack(side='left', padx=5)
        
        # Report preview
        preview_frame = ttk.LabelFrame(self.reports_frame, text="Preview")
        preview_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.report_text = tk.Text(preview_frame, wrap=tk.WORD)
        self.report_text.pack(fill='both', expand=True)
        
    def load_exams(self):
        """Load available exams into the combo box"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT exam_id, title FROM exams
                    ORDER BY created_at DESC
                """))
                
                exams = [(row[0], row[1]) for row in result]
                self.exam_combo['values'] = [exam[1] for exam in exams]
                self.exam_data = {exam[1]: exam[0] for exam in exams}
                
                if exams:
                    self.exam_combo.set(exams[0][1])
        except Exception as e:
            logger.error(f"Failed to load exams: {e}")
            messagebox.showerror("Error", "Failed to load exams")
            
    def load_submissions(self):
        """Load submissions for selected exam"""
        try:
            exam_title = self.exam_var.get()
            exam_id = self.exam_data.get(exam_title)
            
            if not exam_id:
                return
                
            # Clear existing items
            for item in self.submissions_tree.get_children():
                self.submissions_tree.delete(item)
                
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT s.name, 
                           CASE WHEN er.marks_obtained IS NULL 
                                THEN 'Pending' 
                                ELSE 'Graded' 
                           END as status,
                           er.submitted_at,
                           er.marks_obtained
                    FROM exam_results er
                    JOIN students s ON er.student_id = s.user_id
                    WHERE er.exam_id = :exam_id
                    ORDER BY er.submitted_at DESC
                """), {'exam_id': exam_id})
                
                for row in result:
                    self.submissions_tree.insert('', 'end', values=(
                        row[0],
                        row[1],
                        row[2].strftime('%Y-%m-%d %H:%M') if row[2] else 'N/A',
                        f"{row[3]:.1f}" if row[3] else 'N/A'
                    ))
        except Exception as e:
            logger.error(f"Failed to load submissions: {e}")
            messagebox.showerror("Error", "Failed to load submissions")
            
    def bulk_grade(self):
        """Apply bulk grading to selected submissions"""
        try:
            score = float(self.bulk_score.get())
            selected = self.submissions_tree.selection()
            
            if not selected:
                messagebox.showwarning("Warning", "No submissions selected")
                return
                
            exam_title = self.exam_var.get()
            exam_id = self.exam_data.get(exam_title)
            
            with self.engine.connect() as conn:
                for item in selected:
                    student_name = self.submissions_tree.item(item)['values'][0]
                    
                    # Update the score
                    conn.execute(text("""
                        UPDATE exam_results er
                        SET marks_obtained = :score
                        FROM students s
                        WHERE er.student_id = s.user_id
                        AND er.exam_id = :exam_id
                        AND s.name = :student_name
                    """), {
                        'score': score,
                        'exam_id': exam_id,
                        'student_name': student_name
                    })
                
                conn.commit()
                
            messagebox.showinfo("Success", "Grades updated successfully")
            self.load_submissions()  # Refresh the view
            
        except ValueError:
            messagebox.showerror("Error", "Invalid score value")
        except Exception as e:
            logger.error(f"Failed to apply bulk grading: {e}")
            messagebox.showerror("Error", "Failed to apply grades")
            
    def load_students(self):
        """Load available students into the combo box"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT user_id, name FROM students
                    ORDER BY name
                """))
                
                students = [(row[0], row[1]) for row in result]
                self.student_combo['values'] = [student[1] for student in students]
                self.student_data = {student[1]: student[0] for student in students}
                
                if students:
                    self.student_combo.set(students[0][1])
        except Exception as e:
            logger.error(f"Failed to load students: {e}")
            messagebox.showerror("Error", "Failed to load students")
            
    def load_progress(self):
        """Load and display student progress"""
        try:
            student_name = self.student_var.get()
            student_id = self.student_data.get(student_name)
            
            if not student_id:
                return
                
            with self.engine.connect() as conn:
                # Get student's exam results
                result = conn.execute(text("""
                    SELECT e.title, er.marks_obtained, er.submitted_at
                    FROM exam_results er
                    JOIN exams e ON er.exam_id = e.exam_id
                    WHERE er.student_id = :student_id
                    ORDER BY er.submitted_at
                """), {'student_id': student_id})
                
                data = [(row[0], row[1], row[2]) for row in result]
                
                if not data:
                    messagebox.showinfo("Info", "No exam data available for this student")
                    return
                    
                # Clear existing graph
                for widget in self.progress_canvas_frame.winfo_children():
                    widget.destroy()
                    
                # Create progress graph
                fig, ax = plt.subplots(figsize=(10, 6))
                dates = [row[2] for row in data]
                scores = [row[1] for row in data]
                
                ax.plot(dates, scores, 'b-o')
                ax.set_title(f"Progress Chart - {student_name}")
                ax.set_xlabel("Date")
                ax.set_ylabel("Score")
                ax.grid(True)
                
                # Rotate date labels for better readability
                plt.xticks(rotation=45)
                plt.tight_layout()
                
                # Add graph to the frame
                canvas = FigureCanvasTkAgg(fig, self.progress_canvas_frame)
                canvas.draw()
                canvas.get_tk_widget().pack(fill='both', expand=True)
                
                # Update statistics
                avg_score = sum(scores) / len(scores)
                improvement = ((scores[-1] - scores[0]) / scores[0] * 100 
                             if len(scores) > 1 else 0)
                
                self.avg_score_var.set(f"Average Score: {avg_score:.1f}")
                self.improvement_var.set(f"Improvement Rate: {improvement:+.1f}%")
                self.exams_taken_var.set(f"Exams Taken: {len(scores)}")
                
        except Exception as e:
            logger.error(f"Failed to load progress: {e}")
            messagebox.showerror("Error", "Failed to load progress data")
            
    def generate_report(self):
        """Generate selected report type"""
        report_type = self.report_var.get()
        
        try:
            with self.engine.connect() as conn:
                if report_type == "Class Performance Summary":
                    result = conn.execute(text("""
                        SELECT e.title as exam_title,
                               COUNT(er.student_id) as total_students,
                               AVG(er.marks_obtained) as avg_score,
                               MIN(er.marks_obtained) as min_score,
                               MAX(er.marks_obtained) as max_score
                        FROM exams e
                        LEFT JOIN exam_results er ON e.exam_id = er.exam_id
                        GROUP BY e.exam_id, e.title
                        ORDER BY e.created_at DESC
                    """))
                    
                    report = "Class Performance Summary\n"
                    report += "========================\n\n"
                    
                    for row in result:
                        report += f"Exam: {row[0]}\n"
                        report += f"Total Students: {row[1]}\n"
                        report += f"Average Score: {row[2]:.1f}\n"
                        report += f"Score Range: {row[3]:.1f} - {row[4]:.1f}\n"
                        report += "-" * 40 + "\n"
                        
                elif report_type == "Individual Progress Report":
                    student_name = self.student_var.get()
                    student_id = self.student_data.get(student_name)
                    
                    result = conn.execute(text("""
                        SELECT e.title,
                               er.marks_obtained,
                               er.submitted_at,
                               e.total_marks
                        FROM exam_results er
                        JOIN exams e ON er.exam_id = e.exam_id
                        WHERE er.student_id = :student_id
                        ORDER BY er.submitted_at DESC
                    """), {'student_id': student_id})
                    
                    report = f"Individual Progress Report - {student_name}\n"
                    report += "======================================\n\n"
                    
                    for row in result:
                        report += f"Exam: {row[0]}\n"
                        report += f"Score: {row[1]} out of {row[3]}\n"
                        report += f"Percentage: {(row[1]/row[3]*100):.1f}%\n"
                        report += f"Date: {row[2].strftime('%Y-%m-%d %H:%M')}\n"
                        report += "-" * 40 + "\n"
                        
                elif report_type == "Exam Analysis Report":
                    exam_title = self.exam_var.get()
                    exam_id = self.exam_data.get(exam_title)
                    
                    result = conn.execute(text("""
                        SELECT s.name,
                               er.marks_obtained,
                               er.completion_time,
                               e.total_marks
                        FROM exam_results er
                        JOIN students s ON er.student_id = s.user_id
                        JOIN exams e ON er.exam_id = e.exam_id
                        WHERE er.exam_id = :exam_id
                        ORDER BY er.marks_obtained DESC
                    """), {'exam_id': exam_id})
                    
                    report = f"Exam Analysis Report - {exam_title}\n"
                    report += "====================================\n\n"
                    
                    data = list(result)
                    if data:
                        avg_score = sum(row[1] for row in data) / len(data)
                        report += f"Average Score: {avg_score:.1f}\n"
                        report += f"Total Students: {len(data)}\n\n"
                        report += "Top Performers:\n"
                        
                        for row in data[:5]:
                            report += f"- {row[0]}: {row[1]} ({(row[1]/row[3]*100):.1f}%)\n"
                            
                else:  # Custom Report
                    report = "Custom Report\n"
                    report += "=============\n\n"
                    report += "This is a placeholder for custom report generation.\n"
                    report += "Please specify the required metrics and format."
                    
                # Display the report
                self.report_text.delete('1.0', tk.END)
                self.report_text.insert('1.0', report)
                
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            messagebox.showerror("Error", "Failed to generate report")

def main():
    root = tk.Tk()
    app = TeacherTools(root)
    root.mainloop()

if __name__ == "__main__":
    main()