"""
Enhanced Teacher Tools
Implements improved grading interface, progress tracking, and batch assessment tools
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
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class GradingCriteria:
    category: str
    max_score: float
    weight: float
    rubric: Dict[str, str]

@dataclass
class StudentProgress:
    student_id: int
    name: str
    total_exams: int
    completed_exams: int
    average_score: float
    improvement_rate: float
    weak_areas: List[str]
    strong_areas: List[str]

class EnhancedTeacherTools:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize enhanced teacher tools"""
        self.db_config = db_config
        self.engine = create_engine(
            f"postgresql://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}"
        )
        self.Session = sessionmaker(bind=self.engine)
        
        # Initialize standard grading criteria
        self.standard_criteria = {
            'writing': {
                'task_achievement': GradingCriteria(
                    category='Task Achievement',
                    max_score=9.0,
                    weight=0.25,
                    rubric={
                        '9': 'Fully addresses all parts of the task...',
                        '8': 'Covers all requirements of the task...',
                        # ... more rubric details
                    }
                ),
                'coherence_cohesion': GradingCriteria(
                    category='Coherence and Cohesion',
                    max_score=9.0,
                    weight=0.25,
                    rubric={
                        '9': 'Uses cohesion in such a way that it attracts no attention...',
                        '8': 'Sequences information and ideas logically...',
                        # ... more rubric details
                    }
                ),
                # ... more writing criteria
            },
            'speaking': {
                'fluency': GradingCriteria(
                    category='Fluency and Coherence',
                    max_score=9.0,
                    weight=0.25,
                    rubric={
                        '9': 'Speaks fluently with only rare repetition...',
                        '8': 'Speaks fluently with only occasional repetition...',
                        # ... more rubric details
                    }
                ),
                # ... more speaking criteria
            }
        }

    async def batch_grade_submissions(self,
                                    submissions: List[Dict[str, Any]],
                                    criteria: Dict[str, float],
                                    feedback_template: str) -> Dict[str, Any]:
        """
        Grade multiple submissions in batch
        
        Args:
            submissions: List of submissions to grade
            criteria: Grading criteria and scores
            feedback_template: Template for feedback
        """
        results = {
            'successful': [],
            'failed': [],
            'total': len(submissions)
        }
        
        async def process_submission(submission: Dict[str, Any]) -> None:
            try:
                # Calculate total score
                total_score = sum(criteria.values())
                
                # Generate personalized feedback
                feedback = feedback_template.format(
                    student_name=submission['student_name'],
                    score=total_score,
                    **criteria
                )
                
                # Update submission in database
                with self.Session() as session:
                    session.execute(
                        text("""
                            UPDATE exam_submissions
                            SET score = :score,
                                feedback = :feedback,
                                grading_criteria = :criteria,
                                graded_at = NOW(),
                                graded_by = :teacher_id,
                                updated_at = NOW()
                            WHERE id = :submission_id
                        """),
                        {
                            'score': total_score,
                            'feedback': feedback,
                            'criteria': json.dumps(criteria),
                            'teacher_id': submission['teacher_id'],
                            'submission_id': submission['id']
                        }
                    )
                    session.commit()
                    
                results['successful'].append(submission['id'])
                
            except Exception as e:
                logger.error(f"Failed to grade submission {submission['id']}: {e}")
                results['failed'].append(submission['id'])
                
        # Process submissions concurrently
        tasks = [process_submission(sub) for sub in submissions]
        await asyncio.gather(*tasks)
        
        return results

    def track_student_progress(self, student_id: int,
                             time_period: str = 'last_3_months') -> StudentProgress:
        """
        Track detailed student progress
        
        Args:
            student_id: ID of the student
            time_period: Time period for progress tracking
        """
        try:
            with self.Session() as session:
                # Get basic student info
                student = session.execute(
                    text("""
                        SELECT id, name
                        FROM students
                        WHERE id = :student_id
                    """),
                    {'student_id': student_id}
                ).fetchone()
                
                if not student:
                    raise ValueError(f"Student {student_id} not found")
                
                # Calculate time period
                if time_period == 'last_3_months':
                    start_date = datetime.now() - timedelta(days=90)
                elif time_period == 'last_6_months':
                    start_date = datetime.now() - timedelta(days=180)
                else:
                    start_date = datetime.now() - timedelta(days=365)
                
                # Get exam statistics
                stats = session.execute(
                    text("""
                        WITH ExamStats AS (
                            SELECT 
                                COUNT(*) as total_exams,
                                COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_exams,
                                AVG(score) as avg_score,
                                JSON_AGG(
                                    JSON_BUILD_OBJECT(
                                        'exam_date', exam_date,
                                        'score', score,
                                        'category', category
                                    )
                                    ORDER BY exam_date
                                ) as exam_history
                            FROM exam_submissions
                            WHERE student_id = :student_id
                            AND created_at >= :start_date
                        ),
                        SkillAnalysis AS (
                            SELECT 
                                category,
                                AVG(score) as category_score,
                                COUNT(*) as attempts
                            FROM exam_submissions
                            WHERE student_id = :student_id
                            AND created_at >= :start_date
                            GROUP BY category
                        )
                        SELECT 
                            es.*,
                            JSON_AGG(
                                JSON_BUILD_OBJECT(
                                    'category', sa.category,
                                    'score', sa.category_score,
                                    'attempts', sa.attempts
                                )
                            ) as skill_analysis
                        FROM ExamStats es
                        CROSS JOIN SkillAnalysis sa
                        GROUP BY 
                            es.total_exams, 
                            es.completed_exams, 
                            es.avg_score, 
                            es.exam_history
                    """),
                    {
                        'student_id': student_id,
                        'start_date': start_date
                    }
                ).fetchone()
                
                # Calculate improvement rate
                exam_history = json.loads(stats['exam_history'])
                if len(exam_history) >= 2:
                    first_scores = [e['score'] for e in exam_history[:3]]
                    last_scores = [e['score'] for e in exam_history[-3:]]
                    improvement_rate = (
                        sum(last_scores) / len(last_scores) -
                        sum(first_scores) / len(first_scores)
                    )
                else:
                    improvement_rate = 0.0
                
                # Analyze strong and weak areas
                skill_analysis = json.loads(stats['skill_analysis'])
                sorted_skills = sorted(
                    skill_analysis,
                    key=lambda x: x['score'],
                    reverse=True
                )
                
                strong_areas = [
                    s['category'] for s in sorted_skills[:3]
                    if s['score'] >= 7.0
                ]
                weak_areas = [
                    s['category'] for s in sorted_skills[-3:]
                    if s['score'] < 6.0
                ]
                
                return StudentProgress(
                    student_id=student_id,
                    name=student['name'],
                    total_exams=stats['total_exams'],
                    completed_exams=stats['completed_exams'],
                    average_score=stats['avg_score'],
                    improvement_rate=improvement_rate,
                    weak_areas=weak_areas,
                    strong_areas=strong_areas
                )
                
        except Exception as e:
            logger.error(f"Error tracking student progress: {e}")
            raise

    def generate_progress_report(self, student_id: int,
                               report_type: str = 'detailed') -> pd.DataFrame:
        """
        Generate detailed progress report for a student
        
        Args:
            student_id: ID of the student
            report_type: Type of report (detailed/summary)
        """
        try:
            if report_type == 'detailed':
                query = """
                    WITH SkillProgression AS (
                        SELECT 
                            category,
                            exam_date,
                            score,
                            AVG(score) OVER (
                                PARTITION BY category 
                                ORDER BY exam_date
                                ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
                            ) as moving_average,
                            ROW_NUMBER() OVER (
                                PARTITION BY category 
                                ORDER BY exam_date
                            ) as attempt_number
                        FROM exam_submissions
                        WHERE student_id = :student_id
                        AND status = 'completed'
                    )
                    SELECT 
                        category,
                        exam_date,
                        score,
                        moving_average,
                        attempt_number,
                        score - LAG(score) OVER (
                            PARTITION BY category 
                            ORDER BY exam_date
                        ) as improvement
                    FROM SkillProgression
                    ORDER BY category, exam_date
                """
            else:  # summary
                query = """
                    SELECT 
                        category,
                        COUNT(*) as attempts,
                        MIN(score) as lowest_score,
                        MAX(score) as highest_score,
                        AVG(score) as average_score,
                        MAX(score) - MIN(score) as score_range
                    FROM exam_submissions
                    WHERE student_id = :student_id
                    AND status = 'completed'
                    GROUP BY category
                    ORDER BY average_score DESC
                """
                
            with self.engine.connect() as conn:
                df = pd.read_sql(
                    query,
                    conn,
                    params={'student_id': student_id}
                )
                return df
                
        except Exception as e:
            logger.error(f"Error generating progress report: {e}")
            raise

    def analyze_improvement_areas(self, student_id: int) -> Dict[str, Any]:
        """
        Analyze areas needing improvement and provide recommendations
        
        Args:
            student_id: ID of the student
        """
        try:
            query = """
                WITH SkillAnalysis AS (
                    SELECT 
                        category,
                        subcategory,
                        AVG(score) as avg_score,
                        COUNT(*) as attempts,
                        ARRAY_AGG(feedback) as feedbacks
                    FROM exam_submissions es
                    JOIN submission_details sd ON es.id = sd.submission_id
                    WHERE student_id = :student_id
                    AND status = 'completed'
                    GROUP BY category, subcategory
                ),
                WeakAreas AS (
                    SELECT 
                        category,
                        subcategory,
                        avg_score,
                        attempts,
                        feedbacks
                    FROM SkillAnalysis
                    WHERE avg_score < 6.0
                    ORDER BY avg_score
                )
                SELECT 
                    category,
                    JSON_AGG(
                        JSON_BUILD_OBJECT(
                            'subcategory', subcategory,
                            'score', avg_score,
                            'attempts', attempts,
                            'feedbacks', feedbacks
                        )
                    ) as details
                FROM WeakAreas
                GROUP BY category
            """
            
            with self.engine.connect() as conn:
                result = conn.execute(
                    text(query),
                    {'student_id': student_id}
                )
                
                improvement_areas = {}
                for row in result:
                    category = row['category']
                    details = json.loads(row['details'])
                    
                    # Analyze common issues from feedback
                    common_issues = self._analyze_feedback(
                        [d['feedbacks'] for d in details]
                    )
                    
                    # Generate recommendations
                    recommendations = self._generate_recommendations(
                        category,
                        details,
                        common_issues
                    )
                    
                    improvement_areas[category] = {
                        'details': details,
                        'common_issues': common_issues,
                        'recommendations': recommendations
                    }
                    
                return improvement_areas
                
        except Exception as e:
            logger.error(f"Error analyzing improvement areas: {e}")
            raise

    def _analyze_feedback(self, feedbacks: List[List[str]]) -> List[str]:
        """Analyze feedback to identify common issues"""
        # Flatten feedback lists
        all_feedback = [f for sublist in feedbacks for f in sublist]
        
        # Count issue occurrences
        issue_count = defaultdict(int)
        for feedback in all_feedback:
            # Extract issues from feedback text
            issues = self._extract_issues_from_feedback(feedback)
            for issue in issues:
                issue_count[issue] += 1
                
        # Return most common issues
        sorted_issues = sorted(
            issue_count.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return [issue for issue, _ in sorted_issues[:5]]

    def _extract_issues_from_feedback(self, feedback: str) -> List[str]:
        """Extract specific issues from feedback text"""
        # This is a simplified version - in practice, you might use
        # NLP techniques for better issue extraction
        common_phrases = [
            "needs improvement in",
            "work on",
            "focus on",
            "lacking in",
            "could improve"
        ]
        
        issues = []
        for phrase in common_phrases:
            if phrase in feedback.lower():
                # Get the text after the phrase
                start_idx = feedback.lower().index(phrase) + len(phrase)
                end_idx = feedback.find(".", start_idx)
                if end_idx == -1:
                    end_idx = len(feedback)
                    
                issue = feedback[start_idx:end_idx].strip()
                if issue:
                    issues.append(issue)
                    
        return issues

    def _generate_recommendations(self, category: str,
                                details: List[Dict[str, Any]],
                                common_issues: List[str]) -> List[str]:
        """Generate personalized recommendations based on issues"""
        recommendations = []
        
        # Category-specific recommendations
        if category == 'writing':
            if any(d['subcategory'] == 'grammar' for d in details):
                recommendations.append(
                    "Practice using complex grammatical structures"
                )
            if any(d['subcategory'] == 'vocabulary' for d in details):
                recommendations.append(
                    "Work on expanding academic vocabulary"
                )
                
        elif category == 'speaking':
            if any(d['subcategory'] == 'fluency' for d in details):
                recommendations.append(
                    "Practice speaking continuously for longer periods"
                )
            if any(d['subcategory'] == 'pronunciation' for d in details):
                recommendations.append(
                    "Focus on stress and intonation patterns"
                )
                
        # Add specific practice recommendations
        for issue in common_issues:
            practice = self._get_practice_recommendation(issue)
            if practice:
                recommendations.append(practice)
                
        return recommendations

    def _get_practice_recommendation(self, issue: str) -> Optional[str]:
        """Get specific practice recommendation for an issue"""
        # This could be expanded with a more comprehensive mapping
        practice_map = {
            "grammar": "Complete daily grammar exercises focusing on complex structures",
            "vocabulary": "Learn 5 new academic words daily and use them in sentences",
            "coherence": "Practice organizing ideas using transition signals",
            "pronunciation": "Record and analyze your speaking practice sessions",
            "fluency": "Practice speaking for 5 minutes daily without stopping"
        }
        
        for key in practice_map:
            if key in issue.lower():
                return practice_map[key]
                
        return None

    def __del__(self):
        """Cleanup"""
        # Perform any necessary cleanup
        pass