"""
Student Experience Interface
Provides improved exam interface, progress tracking, and practice mode for IELTS students
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import logging
import threading
import time
import random

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class StudentInterface:
    def __init__(self, root, student_id=None):
        self.root = root
        self.root.title("IELTS Student Interface")
        self.root.geometry("1200x800")
        
        # If no student_id provided, show login screen
        self.student_id = student_id
        if not self.student_id:
            self.show_login()
            return
        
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
        
        # Initialize UI
        self.setup_ui()
        
        # Start auto-save timer for practice mode
        self.auto_save_timer = None
        
    def show_login(self):
        """Display login screen"""
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
            
        login_frame = ttk.LabelFrame(self.root, text="Student Login")
        login_frame.pack(expand=True, padx=20, pady=20)
        
        ttk.Label(login_frame, text="Email:").pack(pady=5)
        self.email_var = tk.StringVar()
        email_entry = ttk.Entry(login_frame, textvariable=self.email_var)
        email_entry.pack(pady=5)
        
        ttk.Label(login_frame, text="Password:").pack(pady=5)
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(login_frame, textvariable=self.password_var, show="*")
        password_entry.pack(pady=5)
        
        ttk.Button(login_frame, text="Login", command=self.login).pack(pady=20)
        
    def login(self):
        """Handle login process"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT user_id, name FROM students
                    WHERE email = :email
                """), {'email': self.email_var.get()})
                
                student = result.fetchone()
                if student:
                    self.student_id = student[0]
                    self.student_name = student[1]
                    self.setup_ui()
                else:
                    messagebox.showerror("Error", "Invalid login credentials")
                    
        except Exception as e:
            logger.error(f"Login failed: {e}")
            messagebox.showerror("Error", "Login failed")
            
    def setup_ui(self):
        """Setup the main UI components"""
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Create main notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Create tabs
        self.exams_frame = ttk.Frame(self.notebook)
        self.practice_frame = ttk.Frame(self.notebook)
        self.progress_frame = ttk.Frame(self.notebook)
        self.analytics_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.exams_frame, text='Exams')
        self.notebook.add(self.practice_frame, text='Practice Mode')
        self.notebook.add(self.progress_frame, text='Progress')
        self.notebook.add(self.analytics_frame, text='Analytics')
        
        # Setup individual tabs
        self.setup_exams_interface()
        self.setup_practice_mode()
        self.setup_progress_tracking()
        self.setup_performance_analytics()
        
    def setup_exams_interface(self):
        """Setup the exams interface tab"""
        # Available Exams
        available_frame = ttk.LabelFrame(self.exams_frame, text="Available Exams")
        available_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Exams tree view
        self.exams_tree = ttk.Treeview(
            available_frame,
            columns=('Title', 'Type', 'Duration', 'Status'),
            show='headings'
        )
        
        self.exams_tree.heading('Title', text='Title')
        self.exams_tree.heading('Type', text='Type')
        self.exams_tree.heading('Duration', text='Duration (mins)')
        self.exams_tree.heading('Status', text='Status')
        
        scrollbar = ttk.Scrollbar(available_frame, orient='vertical',
                                command=self.exams_tree.yview)
        self.exams_tree.configure(yscrollcommand=scrollbar.set)
        
        self.exams_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Action buttons
        button_frame = ttk.Frame(self.exams_frame)
        button_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(button_frame, text="Start Exam",
                  command=self.start_exam).pack(side='left', padx=5)
        ttk.Button(button_frame, text="View Results",
                  command=self.view_results).pack(side='left', padx=5)
        
        # Load available exams
        self.load_available_exams()
        
    def setup_practice_mode(self):
        """Setup the practice mode tab"""
        # Practice sections
        sections_frame = ttk.LabelFrame(self.practice_frame, text="Practice Sections")
        sections_frame.pack(fill='x', padx=5, pady=5)
        
        # Practice type selection
        self.practice_var = tk.StringVar()
        practice_types = ['Reading', 'Writing', 'Listening', 'Speaking']
        
        for ptype in practice_types:
            ttk.Radiobutton(sections_frame, text=ptype,
                          variable=self.practice_var,
                          value=ptype).pack(side='left', padx=10)
            
        # Difficulty selection
        difficulty_frame = ttk.LabelFrame(self.practice_frame, text="Difficulty")
        difficulty_frame.pack(fill='x', padx=5, pady=5)
        
        self.difficulty_var = tk.StringVar(value='Medium')
        difficulties = ['Easy', 'Medium', 'Hard']
        
        for diff in difficulties:
            ttk.Radiobutton(difficulty_frame, text=diff,
                          variable=self.difficulty_var,
                          value=diff).pack(side='left', padx=10)
            
        # Practice area
        practice_area = ttk.LabelFrame(self.practice_frame, text="Practice Area")
        practice_area.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.practice_text = tk.Text(practice_area, wrap=tk.WORD)
        self.practice_text.pack(fill='both', expand=True)
        
        # Action buttons
        button_frame = ttk.Frame(self.practice_frame)
        button_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(button_frame, text="Start Practice",
                  command=self.start_practice).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Submit Answer",
                  command=self.submit_practice).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Save Progress",
                  command=self.save_practice).pack(side='left', padx=5)
        
    def setup_progress_tracking(self):
        """Setup the progress tracking tab"""
        # Progress visualization
        self.progress_canvas_frame = ttk.Frame(self.progress_frame)
        self.progress_canvas_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Statistics
        stats_frame = ttk.LabelFrame(self.progress_frame, text="Your Statistics")
        stats_frame.pack(fill='x', padx=5, pady=5)
        
        self.avg_score_var = tk.StringVar(value="Average Score: N/A")
        self.improvement_var = tk.StringVar(value="Improvement Rate: N/A")
        self.completed_var = tk.StringVar(value="Exams Completed: N/A")
        
        ttk.Label(stats_frame, textvariable=self.avg_score_var).pack(side='left', padx=20)
        ttk.Label(stats_frame, textvariable=self.improvement_var).pack(side='left', padx=20)
        ttk.Label(stats_frame, textvariable=self.completed_var).pack(side='left', padx=20)
        
        # Load progress data
        self.load_progress_data()
        
    def setup_performance_analytics(self):
        """Setup the performance analytics tab"""
        # Skill breakdown
        skills_frame = ttk.LabelFrame(self.analytics_frame, text="Skills Breakdown")
        skills_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create performance graph
        self.create_skills_graph(skills_frame)
        
        # Recommendations
        rec_frame = ttk.LabelFrame(self.analytics_frame, text="Recommendations")
        rec_frame.pack(fill='x', padx=5, pady=5)
        
        self.rec_text = tk.Text(rec_frame, wrap=tk.WORD, height=6)
        self.rec_text.pack(fill='x', padx=5, pady=5)
        
        # Load analytics data
        self.load_analytics_data()
        
    def load_available_exams(self):
        """Load available exams for the student"""
        try:
            # Clear existing items
            for item in self.exams_tree.get_children():
                self.exams_tree.delete(item)
                
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT e.exam_id, e.title, e.exam_type, e.duration,
                           CASE WHEN er.result_id IS NULL THEN 'Available'
                                ELSE 'Completed'
                           END as status
                    FROM exams e
                    LEFT JOIN exam_results er ON e.exam_id = er.exam_id
                        AND er.student_id = :student_id
                    ORDER BY e.created_at DESC
                """), {'student_id': self.student_id})
                
                for row in result:
                    self.exams_tree.insert('', 'end', values=(
                        row[1], row[2], row[3], row[4]
                    ))
                    
        except Exception as e:
            logger.error(f"Failed to load exams: {e}")
            messagebox.showerror("Error", "Failed to load available exams")
            
    def start_exam(self):
        """Start selected exam"""
        selected = self.exams_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an exam to start")
            return
            
        exam_title = self.exams_tree.item(selected[0])['values'][0]
        status = self.exams_tree.item(selected[0])['values'][3]
        
        if status == 'Completed':
            messagebox.showinfo("Info", "You have already completed this exam")
            return
            
        # Create exam window
        exam_window = tk.Toplevel(self.root)
        exam_window.title(f"Exam: {exam_title}")
        exam_window.geometry("1000x800")
        
        # Load exam content
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT q.question_text, q.question_type, q.marks
                    FROM questions q
                    JOIN exams e ON q.exam_id = e.exam_id
                    WHERE e.title = :title
                    ORDER BY q.question_id
                """), {'title': exam_title})
                
                questions = result.fetchall()
                
                # Create scrollable frame
                canvas = tk.Canvas(exam_window)
                scrollbar = ttk.Scrollbar(exam_window, orient="vertical",
                                        command=canvas.yview)
                scrollable_frame = ttk.Frame(canvas)
                
                scrollable_frame.bind(
                    "<Configure>",
                    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
                )
                
                canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
                canvas.configure(yscrollcommand=scrollbar.set)
                
                # Add questions
                answers = {}
                for i, q in enumerate(questions, 1):
                    q_frame = ttk.LabelFrame(scrollable_frame,
                                          text=f"Question {i} ({q[2]} marks)")
                    q_frame.pack(fill='x', padx=5, pady=5)
                    
                    ttk.Label(q_frame, text=q[0], wraplength=900).pack(pady=5)
                    
                    answer_text = tk.Text(q_frame, height=4)
                    answer_text.pack(fill='x', padx=5, pady=5)
                    answers[i] = answer_text
                    
                # Add submit button
                def submit_exam():
                    try:
                        with self.engine.connect() as conn:
                            # Get exam_id
                            result = conn.execute(text("""
                                SELECT exam_id FROM exams WHERE title = :title
                            """), {'title': exam_title})
                            exam_id = result.scalar()
                            
                            # Create exam result
                            result = conn.execute(text("""
                                INSERT INTO exam_results (exam_id, student_id)
                                VALUES (:exam_id, :student_id)
                                RETURNING result_id
                            """), {
                                'exam_id': exam_id,
                                'student_id': self.student_id
                            })
                            result_id = result.scalar()
                            
                            # Save answers
                            for q_num, answer in answers.items():
                                conn.execute(text("""
                                    INSERT INTO answers (
                                        question_id, student_id, answer_text
                                    )
                                    VALUES (
                                        (SELECT question_id FROM questions 
                                         WHERE exam_id = :exam_id 
                                         OFFSET :q_num - 1 LIMIT 1),
                                        :student_id,
                                        :answer
                                    )
                                """), {
                                    'exam_id': exam_id,
                                    'q_num': q_num,
                                    'student_id': self.student_id,
                                    'answer': answer.get('1.0', tk.END).strip()
                                })
                                
                            conn.commit()
                            
                        messagebox.showinfo("Success", "Exam submitted successfully!")
                        exam_window.destroy()
                        self.load_available_exams()  # Refresh exam list
                        
                    except Exception as e:
                        logger.error(f"Failed to submit exam: {e}")
                        messagebox.showerror("Error", "Failed to submit exam")
                        
                ttk.Button(exam_window, text="Submit Exam",
                          command=submit_exam).pack(pady=10)
                
                # Pack scrollable components
                canvas.pack(side="left", fill="both", expand=True)
                scrollbar.pack(side="right", fill="y")
                
        except Exception as e:
            logger.error(f"Failed to load exam: {e}")
            messagebox.showerror("Error", "Failed to load exam")
            exam_window.destroy()
            
    def start_practice(self):
        """Start practice session"""
        practice_type = self.practice_var.get()
        if not practice_type:
            messagebox.showwarning("Warning", "Please select a practice type")
            return
            
        # Load practice content based on type and difficulty
        try:
            with open(f"comprehensive_{practice_type.lower()}_all_types.json") as f:
                practice_data = json.load(f)
                
            difficulty = self.difficulty_var.get().lower()
            questions = [q for q in practice_data 
                        if q.get('difficulty', 'medium').lower() == difficulty]
            
            if questions:
                question = random.choice(questions)
                self.practice_text.delete('1.0', tk.END)
                self.practice_text.insert('1.0', question['question'])
                
                # Start auto-save timer
                if self.auto_save_timer:
                    self.root.after_cancel(self.auto_save_timer)
                self.auto_save_timer = self.root.after(300000, self.auto_save_practice)  # 5 minutes
                
        except FileNotFoundError:
            messagebox.showerror("Error", f"No practice content available for {practice_type}")
        except Exception as e:
            logger.error(f"Failed to load practice content: {e}")
            messagebox.showerror("Error", "Failed to load practice content")
            
    def submit_practice(self):
        """Submit practice answer"""
        answer = self.practice_text.get('1.0', tk.END).strip()
        if not answer:
            messagebox.showwarning("Warning", "Please provide an answer")
            return
            
        try:
            with self.engine.connect() as conn:
                # Save practice attempt
                conn.execute(text("""
                    INSERT INTO practice_attempts (
                        student_id, practice_type, difficulty, answer_text
                    )
                    VALUES (
                        :student_id, :type, :difficulty, :answer
                    )
                """), {
                    'student_id': self.student_id,
                    'type': self.practice_var.get(),
                    'difficulty': self.difficulty_var.get(),
                    'answer': answer
                })
                
                conn.commit()
                
            messagebox.showinfo("Success", "Practice answer submitted successfully!")
            self.practice_text.delete('1.0', tk.END)
            
            # Cancel auto-save timer
            if self.auto_save_timer:
                self.root.after_cancel(self.auto_save_timer)
                
        except Exception as e:
            logger.error(f"Failed to submit practice: {e}")
            messagebox.showerror("Error", "Failed to submit practice answer")
            
    def auto_save_practice(self):
        """Auto-save practice progress"""
        self.save_practice()
        # Schedule next auto-save
        self.auto_save_timer = self.root.after(300000, self.auto_save_practice)
        
    def save_practice(self):
        """Save practice progress"""
        answer = self.practice_text.get('1.0', tk.END).strip()
        if not answer:
            return
            
        try:
            with self.engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO practice_drafts (
                        student_id, practice_type, draft_text
                    )
                    VALUES (
                        :student_id, :type, :draft
                    )
                    ON CONFLICT (student_id, practice_type) DO UPDATE
                    SET draft_text = :draft,
                        updated_at = CURRENT_TIMESTAMP
                """), {
                    'student_id': self.student_id,
                    'type': self.practice_var.get(),
                    'draft': answer
                })
                
                conn.commit()
                
            # Show small save notification
            save_label = ttk.Label(self.practice_frame, text="Progress saved!")
            save_label.pack(pady=5)
            self.root.after(2000, save_label.destroy)
            
        except Exception as e:
            logger.error(f"Failed to save practice: {e}")
            
    def load_progress_data(self):
        """Load and display progress data"""
        try:
            with self.engine.connect() as conn:
                # Get exam results
                result = conn.execute(text("""
                    SELECT e.title, er.marks_obtained, er.submitted_at,
                           e.total_marks
                    FROM exam_results er
                    JOIN exams e ON er.exam_id = e.exam_id
                    WHERE er.student_id = :student_id
                    ORDER BY er.submitted_at
                """), {'student_id': self.student_id})
                
                data = [(row[0], row[1], row[2], row[3]) for row in result]
                
                if data:
                    # Clear existing graph
                    for widget in self.progress_canvas_frame.winfo_children():
                        widget.destroy()
                        
                    # Create progress graph
                    fig, ax = plt.subplots(figsize=(10, 6))
                    dates = [row[2] for row in data]
                    scores = [row[1]/row[3]*100 if row[1] and row[3] else 0 
                             for row in data]
                    
                    ax.plot(dates, scores, 'b-o')
                    ax.set_title("Your Progress")
                    ax.set_xlabel("Date")
                    ax.set_ylabel("Score (%)")
                    ax.grid(True)
                    
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    
                    canvas = FigureCanvasTkAgg(fig, self.progress_canvas_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill='both', expand=True)
                    
                    # Update statistics
                    avg_score = sum(scores) / len(scores)
                    improvement = ((scores[-1] - scores[0]) / scores[0] * 100 
                                 if len(scores) > 1 and scores[0] != 0 else 0)
                    
                    self.avg_score_var.set(f"Average Score: {avg_score:.1f}%")
                    self.improvement_var.set(f"Improvement Rate: {improvement:+.1f}%")
                    self.completed_var.set(f"Exams Completed: {len(scores)}")
                    
        except Exception as e:
            logger.error(f"Failed to load progress: {e}")
            messagebox.showerror("Error", "Failed to load progress data")
            
    def load_analytics_data(self):
        """Load and display analytics data"""
        try:
            with self.engine.connect() as conn:
                # Get performance by skill
                result = conn.execute(text("""
                    SELECT q.question_type,
                           AVG(CASE WHEN a.marks_obtained IS NOT NULL 
                                   THEN a.marks_obtained/q.marks*100 
                                   ELSE 0 
                           END) as score_percentage
                    FROM questions q
                    JOIN answers a ON q.question_id = a.question_id
                    WHERE a.student_id = :student_id
                    GROUP BY q.question_type
                """), {'student_id': self.student_id})
                
                skills_data = dict(result.fetchall())
                
                if skills_data:
                    # Create skills breakdown chart
                    fig, ax = plt.subplots(figsize=(8, 6))
                    skills = list(skills_data.keys())
                    scores = list(skills_data.values())
                    
                    ax.bar(skills, scores)
                    ax.set_title("Skills Performance")
                    ax.set_ylabel("Score (%)")
                    ax.grid(True, axis='y')
                    
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    
                    # Add chart to frame
                    for widget in self.analytics_frame.winfo_children():
                        if isinstance(widget, FigureCanvasTkAgg):
                            widget.get_tk_widget().destroy()
                            
                    canvas = FigureCanvasTkAgg(fig, self.analytics_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill='both', expand=True)
                    
                    # Generate recommendations
                    recommendations = self.generate_recommendations(skills_data)
                    self.rec_text.delete('1.0', tk.END)
                    self.rec_text.insert('1.0', recommendations)
                    
        except Exception as e:
            logger.error(f"Failed to load analytics: {e}")
            messagebox.showerror("Error", "Failed to load analytics data")
            
    def generate_recommendations(self, skills_data):
        """Generate personalized recommendations based on performance"""
        recommendations = "Personalized Recommendations:\n\n"
        
        # Find weakest and strongest skills
        skills_sorted = sorted(skills_data.items(), key=lambda x: x[1])
        weakest = skills_sorted[0]
        strongest = skills_sorted[-1]
        
        # Generate recommendations
        recommendations += f"➤ Focus Area: {weakest[0]} ({weakest[1]:.1f}%)\n"
        recommendations += "   - Spend more time practicing this skill\n"
        recommendations += "   - Review study materials for this section\n\n"
        
        recommendations += f"➤ Strong Point: {strongest[0]} ({strongest[1]:.1f}%)\n"
        recommendations += "   - Maintain your performance in this area\n"
        recommendations += "   - Consider helping peers with this skill\n"
        
        return recommendations

    def view_results(self):
        """View results for completed exams"""
        selected = self.exams_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an exam to view results")
            return
            
        exam_title = self.exams_tree.item(selected[0])['values'][0]
        status = self.exams_tree.item(selected[0])['values'][3]
        
        if status != 'Completed':
            messagebox.showinfo("Info", "This exam has not been completed yet")
            return
            
        # Create results window
        results_window = tk.Toplevel(self.root)
        results_window.title(f"Results: {exam_title}")
        results_window.geometry("800x600")
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT er.marks_obtained, e.total_marks,
                           er.completion_time, er.submitted_at
                    FROM exam_results er
                    JOIN exams e ON er.exam_id = e.exam_id
                    WHERE e.title = :title AND er.student_id = :student_id
                """), {
                    'title': exam_title,
                    'student_id': self.student_id
                })
                
                row = result.fetchone()
                if row:
                    # Create results display
                    results_frame = ttk.LabelFrame(results_window, text="Exam Results")
                    results_frame.pack(fill='both', expand=True, padx=10, pady=10)
                    
                    score_percent = (row[0]/row[1]*100) if row[0] and row[1] else 0
                    
                    ttk.Label(results_frame,
                            text=f"Score: {row[0]}/{row[1]} ({score_percent:.1f}%)"
                            ).pack(pady=10)
                    
                    if row[2]:
                        ttk.Label(results_frame,
                                text=f"Completion Time: {row[2]} minutes"
                                ).pack(pady=5)
                        
                    ttk.Label(results_frame,
                            text=f"Submitted: {row[3].strftime('%Y-%m-%d %H:%M')}"
                            ).pack(pady=5)
                    
                    # Add detailed breakdown
                    details_frame = ttk.LabelFrame(results_window, text="Question Details")
                    details_frame.pack(fill='both', expand=True, padx=10, pady=10)
                    
                    result = conn.execute(text("""
                        SELECT q.question_text, q.marks, a.marks_obtained,
                               a.answer_text
                        FROM questions q
                        JOIN answers a ON q.question_id = a.question_id
                        WHERE q.exam_id = (
                            SELECT exam_id FROM exams WHERE title = :title
                        )
                        AND a.student_id = :student_id
                    """), {
                        'title': exam_title,
                        'student_id': self.student_id
                    })
                    
                    for i, row in enumerate(result, 1):
                        q_frame = ttk.LabelFrame(details_frame, text=f"Question {i}")
                        q_frame.pack(fill='x', padx=5, pady=5)
                        
                        ttk.Label(q_frame, text=row[0], wraplength=700).pack(pady=2)
                        ttk.Label(q_frame,
                                text=f"Your Answer: {row[3]}",
                                wraplength=700).pack(pady=2)
                        ttk.Label(q_frame,
                                text=f"Score: {row[2]}/{row[1]}").pack(pady=2)
                    
        except Exception as e:
            logger.error(f"Failed to load results: {e}")
            messagebox.showerror("Error", "Failed to load exam results")
            results_window.destroy()

def main():
    root = tk.Tk()
    app = StudentInterface(root)
    root.mainloop()

if __name__ == "__main__":
    main()