"""
Enhanced Student Experience Module
Implements improved exam interface, progress visualization, and performance analytics
"""

from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pandas as pd
import json
from dataclasses import dataclass
import asyncio
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import base64

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class ExamStats:
    total_time: int
    time_per_question: Dict[int, int]
    answer_changes: Dict[int, int]
    correct_answers: int
    incorrect_answers: int
    score: float

@dataclass
class PerformanceMetrics:
    overall_score: float
    section_scores: Dict[str, float]
    time_management: Dict[str, float]
    accuracy_rate: float
    improvement_rate: float
    strengths: List[str]
    weaknesses: List[str]

class EnhancedStudentExperience:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize enhanced student experience module"""
        self.db_config = db_config
        self.engine = create_engine(
            f"postgresql://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}"
        )
        self.Session = sessionmaker(bind=self.engine)

    async def start_exam_session(self, student_id: int,
                               exam_id: int) -> Dict[str, Any]:
        """
        Start a new exam session with enhanced tracking
        
        Args:
            student_id: ID of the student
            exam_id: ID of the exam
        """
        try:
            with self.Session() as session:
                # Create exam session
                session.execute(
                    text("""
                        INSERT INTO exam_sessions (
                            student_id,
                            exam_id,
                            status,
                            started_at,
                            last_activity
                        )
                        VALUES (
                            :student_id,
                            :exam_id,
                            'in_progress',
                            NOW(),
                            NOW()
                        )
                        RETURNING session_id
                    """),
                    {
                        'student_id': student_id,
                        'exam_id': exam_id
                    }
                )
                
                # Get exam details
                exam_details = session.execute(
                    text("""
                        SELECT 
                            e.*,
                            JSON_AGG(
                                JSON_BUILD_OBJECT(
                                    'section_id', es.id,
                                    'name', es.name,
                                    'time_limit', es.time_limit,
                                    'question_count', es.question_count
                                )
                                ORDER BY es.order_num
                            ) as sections
                        FROM exams e
                        JOIN exam_sections es ON e.id = es.exam_id
                        WHERE e.id = :exam_id
                        GROUP BY e.id
                    """),
                    {'exam_id': exam_id}
                ).fetchone()
                
                session.commit()
                
                return {
                    'exam_details': dict(exam_details),
                    'session_started': datetime.now().isoformat(),
                    'status': 'in_progress'
                }
                
        except Exception as e:
            logger.error(f"Error starting exam session: {e}")
            raise

    async def track_exam_progress(self, session_id: str,
                                action: str,
                                data: Dict[str, Any]) -> None:
        """
        Track detailed exam progress
        
        Args:
            session_id: ID of the exam session
            action: Type of action (answer, review, time_update)
            data: Action-specific data
        """
        try:
            with self.Session() as session:
                # Record action
                session.execute(
                    text("""
                        INSERT INTO exam_progress_tracking (
                            session_id,
                            action_type,
                            action_data,
                            created_at
                        )
                        VALUES (
                            :session_id,
                            :action,
                            :data,
                            NOW()
                        )
                    """),
                    {
                        'session_id': session_id,
                        'action': action,
                        'data': json.dumps(data)
                    }
                )
                
                # Update session last activity
                session.execute(
                    text("""
                        UPDATE exam_sessions
                        SET last_activity = NOW()
                        WHERE session_id = :session_id
                    """),
                    {'session_id': session_id}
                )
                
                session.commit()
                
        except Exception as e:
            logger.error(f"Error tracking exam progress: {e}")
            raise

    def get_exam_stats(self, session_id: str) -> ExamStats:
        """
        Get detailed exam statistics
        
        Args:
            session_id: ID of the exam session
        """
        try:
            with self.Session() as session:
                # Get all progress tracking data
                tracking_data = session.execute(
                    text("""
                        SELECT 
                            action_type,
                            action_data,
                            created_at
                        FROM exam_progress_tracking
                        WHERE session_id = :session_id
                        ORDER BY created_at
                    """),
                    {'session_id': session_id}
                ).fetchall()
                
                # Process tracking data
                start_time = None
                end_time = None
                time_per_question = defaultdict(int)
                answer_changes = defaultdict(int)
                answers = {}
                
                for action in tracking_data:
                    data = json.loads(action['action_data'])
                    
                    if action['action_type'] == 'start':
                        start_time = action['created_at']
                    elif action['action_type'] == 'submit':
                        end_time = action['created_at']
                    elif action['action_type'] == 'answer':
                        question_id = data['question_id']
                        if question_id in answers:
                            answer_changes[question_id] += 1
                        answers[question_id] = data['answer']
                        time_per_question[question_id] += data.get('time_spent', 0)
                        
                # Calculate statistics
                total_time = int(
                    (end_time - start_time).total_seconds()
                ) if end_time and start_time else 0
                
                # Get correct answers
                correct_count = session.execute(
                    text("""
                        SELECT COUNT(*)
                        FROM exam_answers
                        WHERE session_id = :session_id
                        AND is_correct = true
                    """),
                    {'session_id': session_id}
                ).scalar()
                
                total_questions = len(answers)
                incorrect_count = total_questions - correct_count
                
                # Calculate score
                score = (correct_count / total_questions * 100) if total_questions > 0 else 0
                
                return ExamStats(
                    total_time=total_time,
                    time_per_question=dict(time_per_question),
                    answer_changes=dict(answer_changes),
                    correct_answers=correct_count,
                    incorrect_answers=incorrect_count,
                    score=score
                )
                
        except Exception as e:
            logger.error(f"Error getting exam stats: {e}")
            raise

    def analyze_performance(self, student_id: int,
                          time_period: str = 'last_3_months') -> PerformanceMetrics:
        """
        Analyze student performance across all exams
        
        Args:
            student_id: ID of the student
            time_period: Time period for analysis
        """
        try:
            with self.Session() as session:
                # Calculate date range
                end_date = datetime.now()
                if time_period == 'last_3_months':
                    start_date = end_date - timedelta(days=90)
                elif time_period == 'last_6_months':
                    start_date = end_date - timedelta(days=180)
                else:  # last_year
                    start_date = end_date - timedelta(days=365)
                    
                # Get exam results
                results = session.execute(
                    text("""
                        WITH SectionScores AS (
                            SELECT 
                                es.exam_id,
                                es.section_name,
                                es.score,
                                es.max_score,
                                es.time_spent,
                                es.time_limit,
                                es.created_at,
                                ROW_NUMBER() OVER (
                                    PARTITION BY es.section_name 
                                    ORDER BY es.created_at
                                ) as attempt_number
                            FROM exam_section_scores es
                            WHERE es.student_id = :student_id
                            AND es.created_at BETWEEN :start_date AND :end_date
                        )
                        SELECT 
                            section_name,
                            AVG(score / max_score * 100) as avg_score,
                            AVG(time_spent) as avg_time_spent,
                            AVG(time_limit) as avg_time_limit,
                            COUNT(*) as attempts,
                            ARRAY_AGG(score ORDER BY attempt_number) as score_progression
                        FROM SectionScores
                        GROUP BY section_name
                    """),
                    {
                        'student_id': student_id,
                        'start_date': start_date,
                        'end_date': end_date
                    }
                ).fetchall()
                
                # Calculate metrics
                section_scores = {}
                time_management = {}
                total_score = 0
                total_sections = 0
                
                for result in results:
                    section = result['section_name']
                    section_scores[section] = result['avg_score']
                    time_management[section] = (
                        result['avg_time_spent'] / result['avg_time_limit']
                        if result['avg_time_limit'] > 0 else 1
                    )
                    total_score += result['avg_score']
                    total_sections += 1
                    
                # Calculate overall metrics
                overall_score = total_score / total_sections if total_sections > 0 else 0
                accuracy_rate = overall_score / 100
                
                # Calculate improvement rate
                improvement_rates = []
                for result in results:
                    scores = result['score_progression']
                    if len(scores) >= 2:
                        first_scores = scores[:3]
                        last_scores = scores[-3:]
                        rate = (
                            sum(last_scores) / len(last_scores) -
                            sum(first_scores) / len(first_scores)
                        ) / max(scores) * 100
                        improvement_rates.append(rate)
                        
                avg_improvement = (
                    sum(improvement_rates) / len(improvement_rates)
                    if improvement_rates else 0
                )
                
                # Identify strengths and weaknesses
                sorted_sections = sorted(
                    section_scores.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                
                strengths = [
                    section for section, score in sorted_sections[:3]
                    if score >= 70
                ]
                weaknesses = [
                    section for section, score in sorted_sections[-3:]
                    if score < 60
                ]
                
                return PerformanceMetrics(
                    overall_score=overall_score,
                    section_scores=section_scores,
                    time_management=time_management,
                    accuracy_rate=accuracy_rate,
                    improvement_rate=avg_improvement,
                    strengths=strengths,
                    weaknesses=weaknesses
                )
                
        except Exception as e:
            logger.error(f"Error analyzing performance: {e}")
            raise

    def generate_performance_visualizations(self,
                                         student_id: int) -> Dict[str, str]:
        """
        Generate performance visualization charts
        
        Args:
            student_id: ID of the student
        """
        try:
            # Get performance data
            performance = self.analyze_performance(student_id)
            
            visualizations = {}
            
            # 1. Overall Progress Chart
            plt.figure(figsize=(10, 6))
            sections = list(performance.section_scores.keys())
            scores = list(performance.section_scores.values())
            
            plt.bar(sections, scores)
            plt.title('Performance by Section')
            plt.xlabel('Section')
            plt.ylabel('Score (%)')
            plt.xticks(rotation=45)
            
            # Save to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            visualizations['section_scores'] = base64.b64encode(
                buffer.getvalue()
            ).decode()
            plt.close()
            
            # 2. Time Management Chart
            plt.figure(figsize=(10, 6))
            sections = list(performance.time_management.keys())
            times = list(performance.time_management.values())
            
            plt.bar(sections, times)
            plt.title('Time Management by Section')
            plt.xlabel('Section')
            plt.ylabel('Time Usage Ratio')
            plt.xticks(rotation=45)
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            visualizations['time_management'] = base64.b64encode(
                buffer.getvalue()
            ).decode()
            plt.close()
            
            # 3. Skills Radar Chart
            plt.figure(figsize=(8, 8))
            categories = sections
            values = scores
            
            angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False)
            values = np.concatenate((values, [values[0]]))
            angles = np.concatenate((angles, [angles[0]]))
            
            ax = plt.subplot(111, projection='polar')
            ax.plot(angles, values)
            ax.fill(angles, values, alpha=0.25)
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories)
            plt.title('Skills Assessment')
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            visualizations['skills_radar'] = base64.b64encode(
                buffer.getvalue()
            ).decode()
            plt.close()
            
            return visualizations
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
            raise

    def get_personalized_recommendations(self,
                                       student_id: int) -> Dict[str, List[str]]:
        """
        Generate personalized study recommendations
        
        Args:
            student_id: ID of the student
        """
        try:
            performance = self.analyze_performance(student_id)
            
            recommendations = {
                'immediate_focus': [],
                'study_strategies': [],
                'practice_exercises': [],
                'time_management': []
            }
            
            # Immediate focus areas
            for weakness in performance.weaknesses:
                recommendations['immediate_focus'].append(
                    f"Focus on improving {weakness} - "
                    f"current score: {performance.section_scores[weakness]:.1f}%"
                )
                
            # Study strategies
            for section, score in performance.section_scores.items():
                if score < 60:
                    strategies = self._get_section_strategies(section)
                    recommendations['study_strategies'].extend(strategies)
                    
            # Practice exercises
            for section in performance.weaknesses:
                exercises = self._get_practice_exercises(section)
                recommendations['practice_exercises'].extend(exercises)
                
            # Time management
            for section, time_ratio in performance.time_management.items():
                if time_ratio > 1.2:  # Taking too long
                    recommendations['time_management'].append(
                        f"Work on completing {section} tasks more quickly - "
                        f"currently using {time_ratio:.1f}x allocated time"
                    )
                elif time_ratio < 0.8:  # Too rushed
                    recommendations['time_management'].append(
                        f"Take more time to review {section} answers - "
                        f"currently using only {time_ratio:.1f}x allocated time"
                    )
                    
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            raise

    def _get_section_strategies(self, section: str) -> List[str]:
        """Get study strategies for a specific section"""
        strategies = {
            'reading': [
                "Practice skimming and scanning techniques",
                "Focus on identifying main ideas quickly",
                "Work on reading speed while maintaining comprehension"
            ],
            'listening': [
                "Practice note-taking while listening",
                "Focus on identifying key words and phrases",
                "Work on understanding different accents"
            ],
            'writing': [
                "Practice essay planning and organization",
                "Work on developing ideas with examples",
                "Focus on grammar and vocabulary variety"
            ],
            'speaking': [
                "Practice speaking fluently without long pauses",
                "Work on pronunciation and intonation",
                "Focus on developing answers with examples"
            ]
        }
        
        return strategies.get(section.lower(), [
            f"Review {section} fundamentals",
            f"Practice {section} exercises regularly",
            f"Focus on areas where you lose most points in {section}"
        ])

    def _get_practice_exercises(self, section: str) -> List[str]:
        """Get practice exercises for a specific section"""
        exercises = {
            'reading': [
                "Complete 3 timed reading passages daily",
                "Practice summarizing main ideas",
                "Do keyword spotting exercises"
            ],
            'listening': [
                "Listen to academic lectures daily",
                "Practice with different accent recordings",
                "Do dictation exercises"
            ],
            'writing': [
                "Write one practice essay daily",
                "Do vocabulary building exercises",
                "Practice paraphrasing exercises"
            ],
            'speaking': [
                "Record yourself speaking for 2 minutes daily",
                "Practice with common speaking topics",
                "Do pronunciation drills"
            ]
        }
        
        return exercises.get(section.lower(), [
            f"Complete daily {section} exercises",
            f"Review previous {section} questions",
            f"Practice {section} under exam conditions"
        ])

    def __del__(self):
        """Cleanup"""
        # Perform any necessary cleanup
        pass