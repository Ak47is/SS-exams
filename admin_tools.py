"""
Administrative Tools Module
Provides comprehensive system administration capabilities including health monitoring,
user management, configuration management, and audit logging
"""

import logging
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
import asyncio
from dataclasses import dataclass, asdict
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from database_factory import db
from analytics_system import analytics_system
from backup_system import backup_system
from system_health_monitor import health_monitor
import pytz
import jwt
import bcrypt
from functools import wraps
import aiofiles
import yaml

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class AuditLog:
    """Audit log entry structure"""
    timestamp: datetime
    user_id: str
    action: str
    module: str
    details: Dict[str, Any]
    status: str
    ip_address: Optional[str] = None
    
@dataclass
class UserActivity:
    """User activity record structure"""
    user_id: str
    timestamp: datetime
    action: str
    resource: str
    status: str
    details: Dict[str, Any]

class AdminTools:
    """Administrative tools for system management"""
    
    def __init__(self):
        """Initialize administrative tools"""
        self.admin_dir = Path.home() / ".ielts_platform" / "admin"
        self.admin_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.audit_dir = self.admin_dir / "audit_logs"
        self.config_dir = self.admin_dir / "configs"
        self.reports_dir = self.admin_dir / "reports"
        
        for dir_path in [self.audit_dir, self.config_dir, self.reports_dir]:
            dir_path.mkdir(exist_ok=True)
            
        self.timezone = pytz.timezone('Asia/Dhaka')
        self.secret_key = self._load_or_generate_secret()
        
    def _load_or_generate_secret(self) -> str:
        """Load or generate secret key for JWT"""
        secret_file = self.admin_dir / "secret.key"
        try:
            if secret_file.exists():
                return secret_file.read_text().strip()
            else:
                import secrets
                secret = secrets.token_hex(32)
                secret_file.write_text(secret)
                return secret
        except Exception as e:
            logger.error(f"Error handling secret key: {e}")
            return secrets.token_hex(32)
            
    async def generate_system_health_report(self) -> Dict[str, Any]:
        """Generate comprehensive system health report"""
        try:
            # Get health metrics from various components
            system_metrics = health_monitor.get_system_metrics()
            db_metrics = db.get_system_health()
            analytics = await analytics_system.analyze_trends(
                start_date=datetime.now() - timedelta(days=1),
                end_date=datetime.now()
            )
            
            # Get backup status
            backups = await backup_system.list_backups()
            latest_backup = backups[0] if backups else None
            
            report = {
                'timestamp': datetime.now(self.timezone).isoformat(),
                'system_status': {
                    'cpu_usage': system_metrics['cpu'],
                    'memory_usage': system_metrics['memory'],
                    'disk_usage': system_metrics['disk'],
                    'network_status': system_metrics['network']
                },
                'database_status': {
                    'connection_pool': db_metrics['database']['performance'],
                    'active_connections': db_metrics['database']['scalability']['active_connections'],
                    'query_performance': db_metrics['database']['performance']['slow_queries']
                },
                'backup_status': {
                    'latest_backup': latest_backup,
                    'backup_health': await backup_system.verify_backup(
                        latest_backup['id']
                    ) if latest_backup else None
                },
                'performance_metrics': analytics['performance'],
                'usage_metrics': analytics['usage']
            }
            
            # Generate visualizations
            await self._generate_health_visualizations(report)
            
            # Save report
            await self._save_report('system_health', report)
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating system health report: {e}")
            raise
            
    async def audit_log(self, entry: Union[Dict, AuditLog]) -> None:
        """Log audit entry"""
        try:
            if isinstance(entry, dict):
                entry = AuditLog(**entry)
                
            # Ensure timestamp is timezone aware
            if entry.timestamp.tzinfo is None:
                entry.timestamp = self.timezone.localize(entry.timestamp)
                
            # Prepare log entry
            log_entry = asdict(entry)
            log_entry['timestamp'] = entry.timestamp.isoformat()
            
            # Get current date for file organization
            date_str = entry.timestamp.strftime('%Y-%m-%d')
            log_file = self.audit_dir / f"audit_log_{date_str}.jsonl"
            
            # Append to log file
            async with aiofiles.open(log_file, 'a') as f:
                await f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Error logging audit entry: {e}")
            raise
            
    async def search_audit_logs(self, criteria: Dict[str, Any]) -> List[AuditLog]:
        """Search audit logs with criteria"""
        try:
            logs = []
            start_date = criteria.get('start_date')
            end_date = criteria.get('end_date', datetime.now(self.timezone))
            
            current = start_date
            while current <= end_date:
                date_str = current.strftime('%Y-%m-%d')
                log_file = self.audit_dir / f"audit_log_{date_str}.jsonl"
                
                if log_file.exists():
                    async with aiofiles.open(log_file) as f:
                        async for line in f:
                            entry = json.loads(line)
                            if self._matches_criteria(entry, criteria):
                                entry['timestamp'] = datetime.fromisoformat(
                                    entry['timestamp']
                                )
                                logs.append(AuditLog(**entry))
                                
                current += timedelta(days=1)
                
            return logs
            
        except Exception as e:
            logger.error(f"Error searching audit logs: {e}")
            raise
            
    def _matches_criteria(self, entry: Dict[str, Any], 
                         criteria: Dict[str, Any]) -> bool:
        """Check if entry matches search criteria"""
        for key, value in criteria.items():
            if key in ['start_date', 'end_date']:
                continue
            if key not in entry or entry[key] != value:
                return False
        return True
        
    async def manage_user(self, action: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Manage user accounts"""
        try:
            if action == 'create':
                # Hash password
                salt = bcrypt.gensalt()
                hashed = bcrypt.hashpw(
                    user_data['password'].encode(), salt
                ).decode()
                user_data['password'] = hashed
                
                # Create user in database
                query = """
                INSERT INTO users (username, password, role, email, created_at)
                VALUES (:username, :password, :role, :email, CURRENT_TIMESTAMP)
                RETURNING id
                """
                result = await db.execute_optimized(query, user_data)
                user_data['id'] = result[0]['id']
                
                # Log action
                await self.audit_log(AuditLog(
                    timestamp=datetime.now(self.timezone),
                    user_id=user_data.get('created_by'),
                    action='create_user',
                    module='user_management',
                    details={'username': user_data['username']},
                    status='success'
                ))
                
            elif action == 'update':
                # Update user in database
                if 'password' in user_data:
                    # Hash new password
                    salt = bcrypt.gensalt()
                    user_data['password'] = bcrypt.hashpw(
                        user_data['password'].encode(), salt
                    ).decode()
                    
                query = """
                UPDATE users
                SET username = :username,
                    password = COALESCE(:password, password),
                    role = :role,
                    email = :email,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = :id
                """
                await db.execute_optimized(query, user_data)
                
                # Log action
                await self.audit_log(AuditLog(
                    timestamp=datetime.now(self.timezone),
                    user_id=user_data.get('updated_by'),
                    action='update_user',
                    module='user_management',
                    details={'user_id': user_data['id']},
                    status='success'
                ))
                
            elif action == 'delete':
                # Delete user from database
                query = "DELETE FROM users WHERE id = :id"
                await db.execute_optimized(query, {'id': user_data['id']})
                
                # Log action
                await self.audit_log(AuditLog(
                    timestamp=datetime.now(self.timezone),
                    user_id=user_data.get('deleted_by'),
                    action='delete_user',
                    module='user_management',
                    details={'user_id': user_data['id']},
                    status='success'
                ))
                
            return user_data
            
        except Exception as e:
            # Log error
            await self.audit_log(AuditLog(
                timestamp=datetime.now(self.timezone),
                user_id=user_data.get('modified_by'),
                action=f'{action}_user',
                module='user_management',
                details={'error': str(e)},
                status='error'
            ))
            raise
            
    async def manage_config(self, action: str, 
                          config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Manage system configuration"""
        try:
            config_file = self.config_dir / f"{config_data['module']}_config.yaml"
            
            if action == 'update':
                # Load existing config
                if config_file.exists():
                    async with aiofiles.open(config_file) as f:
                        content = await f.read()
                        current_config = yaml.safe_load(content)
                else:
                    current_config = {}
                    
                # Update configuration
                current_config.update(config_data['settings'])
                
                # Save updated config
                async with aiofiles.open(config_file, 'w') as f:
                    await f.write(yaml.dump(current_config))
                    
                # Log action
                await self.audit_log(AuditLog(
                    timestamp=datetime.now(self.timezone),
                    user_id=config_data.get('modified_by'),
                    action='update_config',
                    module=config_data['module'],
                    details={'changes': config_data['settings']},
                    status='success'
                ))
                
            elif action == 'get':
                if config_file.exists():
                    async with aiofiles.open(config_file) as f:
                        content = await f.read()
                        return yaml.safe_load(content)
                return {}
                
            return config_data
            
        except Exception as e:
            # Log error
            await self.audit_log(AuditLog(
                timestamp=datetime.now(self.timezone),
                user_id=config_data.get('modified_by'),
                action=f'{action}_config',
                module=config_data['module'],
                details={'error': str(e)},
                status='error'
            ))
            raise
            
    async def track_user_activity(self, activity: Union[Dict, UserActivity]) -> None:
        """Track user activity"""
        try:
            if isinstance(activity, dict):
                activity = UserActivity(**activity)
                
            # Ensure timestamp is timezone aware
            if activity.timestamp.tzinfo is None:
                activity.timestamp = self.timezone.localize(activity.timestamp)
                
            # Prepare activity entry
            activity_entry = asdict(activity)
            activity_entry['timestamp'] = activity.timestamp.isoformat()
            
            # Get current date for file organization
            date_str = activity.timestamp.strftime('%Y-%m-%d')
            activity_file = self.admin_dir / "user_activity" / f"activity_{date_str}.jsonl"
            activity_file.parent.mkdir(exist_ok=True)
            
            # Append to activity file
            async with aiofiles.open(activity_file, 'a') as f:
                await f.write(json.dumps(activity_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Error tracking user activity: {e}")
            raise
            
    async def generate_activity_report(self, user_id: Optional[str] = None,
                                     start_date: Optional[datetime] = None,
                                     end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Generate user activity report"""
        try:
            activities = []
            
            # Set default dates if not provided
            if not start_date:
                start_date = datetime.now(self.timezone) - timedelta(days=7)
            if not end_date:
                end_date = datetime.now(self.timezone)
                
            current = start_date
            while current <= end_date:
                date_str = current.strftime('%Y-%m-%d')
                activity_file = self.admin_dir / "user_activity" / f"activity_{date_str}.jsonl"
                
                if activity_file.exists():
                    async with aiofiles.open(activity_file) as f:
                        async for line in f:
                            activity = json.loads(line)
                            if not user_id or activity['user_id'] == user_id:
                                activities.append(activity)
                                
                current += timedelta(days=1)
                
            # Convert to DataFrame for analysis
            df = pd.DataFrame(activities)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Generate report
            report = {
                'total_activities': len(df),
                'unique_users': df['user_id'].nunique(),
                'activity_by_type': df['action'].value_counts().to_dict(),
                'activity_by_resource': df['resource'].value_counts().to_dict(),
                'success_rate': (df['status'] == 'success').mean() * 100,
                'hourly_distribution': df.groupby(
                    df['timestamp'].dt.hour
                ).size().to_dict(),
                'user_summary': df.groupby('user_id').agg({
                    'action': 'count',
                    'status': lambda x: (x == 'success').mean() * 100
                }).to_dict('index')
            }
            
            # Generate visualizations
            await self._generate_activity_visualizations(df)
            
            # Save report
            await self._save_report('user_activity', report)
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating activity report: {e}")
            raise
            
    async def _generate_health_visualizations(self, report: Dict[str, Any]) -> None:
        """Generate system health visualizations"""
        try:
            # Create visualization directory
            vis_dir = self.reports_dir / "visualizations"
            vis_dir.mkdir(exist_ok=True)
            
            # Set style
            plt.style.use('seaborn')
            
            # System metrics
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # CPU and Memory Usage
            metrics = pd.DataFrame({
                'CPU': [report['system_status']['cpu_usage']],
                'Memory': [report['system_status']['memory_usage']],
                'Disk': [report['system_status']['disk_usage']]
            })
            
            metrics.plot(kind='bar', ax=axes[0, 0])
            axes[0, 0].set_title('System Resource Usage')
            axes[0, 0].set_ylabel('Percentage')
            
            # Database Connections
            db_metrics = report['database_status']
            conn_data = pd.Series(db_metrics['connection_pool'])
            conn_data.plot(kind='bar', ax=axes[0, 1])
            axes[0, 1].set_title('Database Connection Pool')
            
            # Query Performance
            if db_metrics['query_performance']:
                query_df = pd.DataFrame(db_metrics['query_performance'])
                query_df.plot(x='query', y='mean_time', kind='bar', ax=axes[1, 0])
                axes[1, 0].set_title('Slow Queries')
                axes[1, 0].tick_params(axis='x', rotation=45)
                
            # Performance Trends
            perf_metrics = pd.DataFrame(report['performance_metrics'])
            perf_metrics.plot(ax=axes[1, 1])
            axes[1, 1].set_title('Performance Trends')
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'system_health.png')
            plt.close()
            
        except Exception as e:
            logger.error(f"Error generating health visualizations: {e}")
            
    async def _generate_activity_visualizations(self, df: pd.DataFrame) -> None:
        """Generate user activity visualizations"""
        try:
            # Create visualization directory
            vis_dir = self.reports_dir / "visualizations"
            vis_dir.mkdir(exist_ok=True)
            
            # Set style
            plt.style.use('seaborn')
            
            # Activity patterns
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # Activity by type
            sns.countplot(data=df, x='action', ax=axes[0, 0])
            axes[0, 0].set_title('Activities by Type')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Activity by hour
            hourly = df.groupby(df['timestamp'].dt.hour).size()
            sns.barplot(x=hourly.index, y=hourly.values, ax=axes[0, 1])
            axes[0, 1].set_title('Activity by Hour')
            
            # Success rate by user
            success_rate = df.groupby('user_id').agg({
                'status': lambda x: (x == 'success').mean() * 100
            })
            success_rate.plot(kind='bar', ax=axes[1, 0])
            axes[1, 0].set_title('Success Rate by User')
            axes[1, 0].tick_params(axis='x', rotation=45)
            
            # Activity timeline
            daily = df.groupby(df['timestamp'].dt.date).size()
            sns.lineplot(x=daily.index, y=daily.values, ax=axes[1, 1])
            axes[1, 1].set_title('Activity Timeline')
            axes[1, 1].tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'user_activity.png')
            plt.close()
            
        except Exception as e:
            logger.error(f"Error generating activity visualizations: {e}")
            
    async def _save_report(self, report_type: str, data: Dict[str, Any]) -> None:
        """Save report to file"""
        try:
            timestamp = datetime.now(self.timezone).strftime('%Y%m%d_%H%M%S')
            report_file = self.reports_dir / f"{report_type}_{timestamp}.json"
            
            async with aiofiles.open(report_file, 'w') as f:
                await f.write(json.dumps(data, indent=2))
                
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            
    def require_auth(self, roles: List[str] = None):
        """Decorator for requiring authentication and role-based access"""
        def decorator(f):
            @wraps(f)
            async def decorated_function(request, *args, **kwargs):
                token = request.headers.get('Authorization')
                if not token:
                    return {'error': 'No token provided'}, 401
                    
                try:
                    # Verify token
                    payload = jwt.decode(
                        token.split()[1],
                        self.secret_key,
                        algorithms=['HS256']
                    )
                    
                    # Check roles if specified
                    if roles and payload['role'] not in roles:
                        return {'error': 'Insufficient permissions'}, 403
                        
                    # Add user info to request
                    request.user = payload
                    
                    return await f(request, *args, **kwargs)
                    
                except jwt.ExpiredSignatureError:
                    return {'error': 'Token has expired'}, 401
                except jwt.InvalidTokenError:
                    return {'error': 'Invalid token'}, 401
                    
            return decorated_function
        return decorator

# Initialize admin tools
admin_tools = AdminTools()

# Schedule periodic health checks
async def schedule_health_checks():
    """Schedule and run periodic system health checks"""
    while True:
        try:
            await admin_tools.generate_system_health_report()
            await asyncio.sleep(3600)  # Check every hour
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            await asyncio.sleep(300)  # Wait 5 minutes before retry

# Start health check scheduler
asyncio.create_task(schedule_health_checks())