"""
Enhanced Admin Dashboard
Implements real-time monitoring, batch operations, and advanced search capabilities
"""

import asyncio
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dataclasses import dataclass
from collections import defaultdict
import json
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
import psutil
import threading
from queue import Queue

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class SystemMetrics:
    cpu_usage: float
    memory_usage: float
    active_connections: int
    response_time: float
    database_size: float
    active_users: int
    exam_sessions: int

class EnhancedAdminDashboard:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize enhanced admin dashboard"""
        self.db_config = db_config
        self.engine = create_engine(
            f"postgresql://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}"
        )
        self.Session = sessionmaker(bind=self.engine)
        self.metrics_queue = Queue()
        self.monitoring_thread = None
        self.is_monitoring = False
        
    def start_monitoring(self):
        """Start real-time system monitoring"""
        if not self.monitoring_thread:
            self.is_monitoring = True
            self.monitoring_thread = threading.Thread(
                target=self._monitor_system_metrics
            )
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            logger.info("System monitoring started")
            
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
            self.monitoring_thread = None
            logger.info("System monitoring stopped")

    def _monitor_system_metrics(self):
        """Continuously monitor system metrics"""
        while self.is_monitoring:
            try:
                metrics = SystemMetrics(
                    cpu_usage=psutil.cpu_percent(),
                    memory_usage=psutil.virtual_memory().percent,
                    active_connections=self._get_active_connections(),
                    response_time=self._measure_response_time(),
                    database_size=self._get_database_size(),
                    active_users=self._get_active_users(),
                    exam_sessions=self._get_active_exam_sessions()
                )
                self.metrics_queue.put(metrics)
                
            except Exception as e:
                logger.error(f"Error monitoring metrics: {e}")
                
            asyncio.sleep(5)  # Update every 5 seconds

    def _get_active_connections(self) -> int:
        """Get number of active database connections"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT count(*) 
                    FROM pg_stat_activity 
                    WHERE state = 'active'
                """))
                return result.scalar()
        except Exception as e:
            logger.error(f"Error getting active connections: {e}")
            return 0

    def _measure_response_time(self) -> float:
        """Measure database response time"""
        try:
            start = datetime.now()
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return (datetime.now() - start).total_seconds()
        except Exception as e:
            logger.error(f"Error measuring response time: {e}")
            return 0.0

    def _get_database_size(self) -> float:
        """Get database size in MB"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT pg_database_size(current_database()) / 1024.0 / 1024.0
                """))
                return result.scalar()
        except Exception as e:
            logger.error(f"Error getting database size: {e}")
            return 0.0

    def _get_active_users(self) -> int:
        """Get number of active users"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT COUNT(DISTINCT user_id)
                    FROM active_sessions
                    WHERE last_activity > NOW() - INTERVAL '15 minutes'
                """))
                return result.scalar()
        except Exception as e:
            logger.error(f"Error getting active users: {e}")
            return 0

    def _get_active_exam_sessions(self) -> int:
        """Get number of active exam sessions"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT COUNT(*)
                    FROM exam_sessions
                    WHERE status = 'in_progress'
                """))
                return result.scalar()
        except Exception as e:
            logger.error(f"Error getting active exam sessions: {e}")
            return 0

    def get_current_metrics(self) -> Optional[SystemMetrics]:
        """Get latest system metrics"""
        try:
            return self.metrics_queue.get_nowait()
        except Exception:
            return None

    async def batch_operation(self, operation: str, target_ids: List[int],
                            **kwargs) -> Dict[str, Any]:
        """Perform batch operations on multiple records"""
        results = {
            'successful': [],
            'failed': [],
            'total': len(target_ids)
        }
        
        async def process_batch(ids: List[int]) -> None:
            try:
                with self.Session() as session:
                    if operation == 'approve_students':
                        await self._batch_approve_students(session, ids)
                    elif operation == 'grade_submissions':
                        await self._batch_grade_submissions(session, ids, **kwargs)
                    elif operation == 'archive_exams':
                        await self._batch_archive_exams(session, ids)
                    results['successful'].extend(ids)
            except Exception as e:
                logger.error(f"Batch operation failed for ids {ids}: {e}")
                results['failed'].extend(ids)

        # Process in batches of 100
        batch_size = 100
        tasks = []
        for i in range(0, len(target_ids), batch_size):
            batch = target_ids[i:i + batch_size]
            tasks.append(process_batch(batch))
            
        await asyncio.gather(*tasks)
        return results

    async def _batch_approve_students(self, session, student_ids: List[int]):
        """Batch approve student registrations"""
        try:
            session.execute(
                text("""
                    UPDATE students 
                    SET status = 'approved', 
                        approved_at = NOW(),
                        updated_at = NOW()
                    WHERE id = ANY(:ids)
                """),
                {'ids': student_ids}
            )
            session.commit()
        except Exception as e:
            session.rollback()
            raise e

    async def _batch_grade_submissions(self, session, submission_ids: List[int],
                                     grade: str, feedback: str):
        """Batch grade exam submissions"""
        try:
            session.execute(
                text("""
                    UPDATE exam_submissions
                    SET grade = :grade,
                        feedback = :feedback,
                        graded_at = NOW(),
                        updated_at = NOW()
                    WHERE id = ANY(:ids)
                """),
                {
                    'ids': submission_ids,
                    'grade': grade,
                    'feedback': feedback
                }
            )
            session.commit()
        except Exception as e:
            session.rollback()
            raise e

    async def _batch_archive_exams(self, session, exam_ids: List[int]):
        """Batch archive completed exams"""
        try:
            session.execute(
                text("""
                    UPDATE exams
                    SET status = 'archived',
                        archived_at = NOW(),
                        updated_at = NOW()
                    WHERE id = ANY(:ids)
                    AND status = 'completed'
                """),
                {'ids': exam_ids}
            )
            session.commit()
        except Exception as e:
            session.rollback()
            raise e

    async def advanced_search(self, entity_type: str, filters: Dict[str, Any],
                            sort_by: str = None, 
                            page: int = 1,
                            page_size: int = 50) -> Dict[str, Any]:
        """
        Advanced search functionality with filtering, sorting and pagination
        
        Args:
            entity_type: Type of entity to search (students, exams, submissions)
            filters: Search filters
            sort_by: Field to sort by (with optional -prefix for DESC)
            page: Page number
            page_size: Items per page
        """
        try:
            # Build base query
            base_query = self._build_search_query(entity_type, filters)
            
            # Add sorting
            if sort_by:
                direction = 'DESC' if sort_by.startswith('-') else 'ASC'
                sort_field = sort_by[1:] if sort_by.startswith('-') else sort_by
                base_query = f"{base_query} ORDER BY {sort_field} {direction}"
            
            # Add pagination
            offset = (page - 1) * page_size
            base_query = f"{base_query} LIMIT :limit OFFSET :offset"
            
            # Execute search
            with self.engine.connect() as conn:
                # Get total count
                count_query = f"SELECT COUNT(*) FROM ({base_query}) as count_query"
                total = conn.execute(
                    text(count_query),
                    {**filters, 'limit': page_size, 'offset': offset}
                ).scalar()
                
                # Get paginated results
                results = conn.execute(
                    text(base_query),
                    {**filters, 'limit': page_size, 'offset': offset}
                )
                
                return {
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total + page_size - 1) // page_size,
                    'results': [dict(row) for row in results]
                }
                
        except Exception as e:
            logger.error(f"Advanced search failed: {e}")
            raise

    def _build_search_query(self, entity_type: str,
                          filters: Dict[str, Any]) -> str:
        """Build SQL query based on entity type and filters"""
        if entity_type == 'students':
            query = """
                SELECT s.*, 
                       COUNT(DISTINCT es.id) as total_exams,
                       AVG(es.score) as average_score
                FROM students s
                LEFT JOIN exam_submissions es ON s.id = es.student_id
                WHERE 1=1
            """
            if 'status' in filters:
                query += " AND s.status = :status"
            if 'registration_date' in filters:
                query += " AND DATE(s.created_at) = :registration_date"
            if 'search' in filters:
                query += """ 
                    AND (
                        s.name ILIKE :search 
                        OR s.email ILIKE :search
                        OR s.student_id ILIKE :search
                    )
                """
            query += " GROUP BY s.id"
            
        elif entity_type == 'exams':
            query = """
                SELECT e.*,
                       COUNT(DISTINCT es.id) as submission_count,
                       AVG(es.score) as average_score
                FROM exams e
                LEFT JOIN exam_submissions es ON e.id = es.exam_id
                WHERE 1=1
            """
            if 'status' in filters:
                query += " AND e.status = :status"
            if 'date' in filters:
                query += " AND DATE(e.exam_date) = :date"
            if 'type' in filters:
                query += " AND e.exam_type = :type"
            query += " GROUP BY e.id"
            
        elif entity_type == 'submissions':
            query = """
                SELECT es.*,
                       s.name as student_name,
                       e.title as exam_title
                FROM exam_submissions es
                JOIN students s ON es.student_id = s.id
                JOIN exams e ON es.exam_id = e.id
                WHERE 1=1
            """
            if 'status' in filters:
                query += " AND es.status = :status"
            if 'grade' in filters:
                query += " AND es.grade = :grade"
            if 'submission_date' in filters:
                query += " AND DATE(es.submitted_at) = :submission_date"
                
        return query

    def generate_report(self, report_type: str,
                       parameters: Dict[str, Any]) -> pd.DataFrame:
        """Generate custom reports"""
        try:
            if report_type == 'student_performance':
                return self._generate_student_performance_report(parameters)
            elif report_type == 'exam_statistics':
                return self._generate_exam_statistics_report(parameters)
            elif report_type == 'system_usage':
                return self._generate_system_usage_report(parameters)
            else:
                raise ValueError(f"Unknown report type: {report_type}")
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            raise

    def _generate_student_performance_report(self,
                                           parameters: Dict[str, Any]) -> pd.DataFrame:
        """Generate student performance report"""
        query = """
            SELECT 
                s.student_id,
                s.name,
                COUNT(DISTINCT es.id) as exams_taken,
                AVG(es.score) as average_score,
                MIN(es.score) as lowest_score,
                MAX(es.score) as highest_score,
                COUNT(CASE WHEN es.status = 'passed' THEN 1 END) as exams_passed,
                COUNT(CASE WHEN es.status = 'failed' THEN 1 END) as exams_failed
            FROM students s
            LEFT JOIN exam_submissions es ON s.id = es.student_id
            WHERE es.submitted_at BETWEEN :start_date AND :end_date
            GROUP BY s.id
            ORDER BY average_score DESC
        """
        
        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn, params=parameters)
            return df

    def _generate_exam_statistics_report(self,
                                       parameters: Dict[str, Any]) -> pd.DataFrame:
        """Generate exam statistics report"""
        query = """
            SELECT 
                e.title,
                e.exam_type,
                COUNT(DISTINCT es.id) as total_submissions,
                AVG(es.score) as average_score,
                MIN(es.score) as lowest_score,
                MAX(es.score) as highest_score,
                PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY es.score) as median_score,
                COUNT(CASE WHEN es.status = 'passed' THEN 1 END)::float / 
                    COUNT(*) * 100 as pass_rate
            FROM exams e
            LEFT JOIN exam_submissions es ON e.id = es.exam_id
            WHERE e.exam_date BETWEEN :start_date AND :end_date
            GROUP BY e.id
            ORDER BY e.exam_date DESC
        """
        
        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn, params=parameters)
            return df

    def _generate_system_usage_report(self,
                                    parameters: Dict[str, Any]) -> pd.DataFrame:
        """Generate system usage report"""
        query = """
            WITH hourly_stats AS (
                SELECT 
                    date_trunc('hour', created_at) as hour,
                    COUNT(DISTINCT user_id) as unique_users,
                    COUNT(*) as total_actions,
                    COUNT(CASE WHEN action_type = 'exam_start' THEN 1 END) as exams_started,
                    COUNT(CASE WHEN action_type = 'exam_submit' THEN 1 END) as exams_submitted
                FROM user_actions
                WHERE created_at BETWEEN :start_date AND :end_date
                GROUP BY date_trunc('hour', created_at)
            )
            SELECT 
                hour,
                unique_users,
                total_actions,
                exams_started,
                exams_submitted,
                total_actions::float / unique_users as actions_per_user
            FROM hourly_stats
            ORDER BY hour
        """
        
        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn, params=parameters)
            return df

    def __del__(self):
        """Cleanup"""
        self.stop_monitoring()