"""
Backup and Recovery System
Implements automated backup, point-in-time recovery, and data versioning
"""

import logging
import shutil
from pathlib import Path
import json
from datetime import datetime, timedelta
import tarfile
import os
import psutil
from typing import Dict, List, Optional, Any
import subprocess
import asyncio
from database_factory import db
import hashlib
import aiofiles
import pytz

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BackupSystem:
    """Manages system backup and recovery operations"""
    
    def __init__(self, retention_days: int = 30):
        """Initialize backup system"""
        self.backup_root = Path.home() / ".ielts_platform" / "backups"
        self.backup_root.mkdir(parents=True, exist_ok=True)
        
        # Create backup directories
        self.daily_backup_dir = self.backup_root / "daily"
        self.weekly_backup_dir = self.backup_root / "weekly"
        self.monthly_backup_dir = self.backup_root / "monthly"
        self.point_in_time_dir = self.backup_root / "point_in_time"
        
        for dir_path in [self.daily_backup_dir, self.weekly_backup_dir,
                        self.monthly_backup_dir, self.point_in_time_dir]:
            dir_path.mkdir(exist_ok=True)
            
        self.retention_days = retention_days
        self.timezone = pytz.timezone('Asia/Dhaka')  # Bangladesh timezone
        
    async def create_backup(self, backup_type: str = 'daily') -> Dict[str, Any]:
        """Create a new backup"""
        try:
            # Generate backup timestamp
            timestamp = datetime.now(self.timezone).strftime('%Y%m%d_%H%M%S')
            
            # Determine backup directory
            if backup_type == 'daily':
                backup_dir = self.daily_backup_dir
            elif backup_type == 'weekly':
                backup_dir = self.weekly_backup_dir
            elif backup_type == 'monthly':
                backup_dir = self.monthly_backup_dir
            else:
                backup_dir = self.point_in_time_dir
                
            # Create backup directory for this snapshot
            backup_path = backup_dir / timestamp
            backup_path.mkdir(parents=True)
            
            # Backup database
            db_backup = await self._backup_database(backup_path)
            
            # Backup configuration files
            config_backup = await self._backup_configs(backup_path)
            
            # Backup user data
            data_backup = await self._backup_user_data(backup_path)
            
            # Create backup manifest
            manifest = {
                'timestamp': timestamp,
                'type': backup_type,
                'database': db_backup,
                'config': config_backup,
                'user_data': data_backup,
                'checksum': await self._calculate_backup_checksum(backup_path)
            }
            
            # Save manifest
            manifest_file = backup_path / 'manifest.json'
            async with aiofiles.open(manifest_file, 'w') as f:
                await f.write(json.dumps(manifest, indent=2))
                
            # Create compressed archive
            archive_name = f"backup_{timestamp}.tar.gz"
            await self._create_archive(backup_path, archive_name)
            
            # Clean up old backups
            await self._cleanup_old_backups(backup_type)
            
            logger.info(f"Backup completed successfully: {archive_name}")
            return manifest
            
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            raise
            
    async def restore_backup(self, backup_id: str, 
                           restore_point: Optional[datetime] = None) -> bool:
        """Restore system from backup"""
        try:
            # Find backup archive
            backup_archive = None
            for backup_dir in [self.daily_backup_dir, self.weekly_backup_dir,
                             self.monthly_backup_dir, self.point_in_time_dir]:
                archive_path = backup_dir / f"backup_{backup_id}.tar.gz"
                if archive_path.exists():
                    backup_archive = archive_path
                    break
                    
            if not backup_archive:
                raise ValueError(f"Backup {backup_id} not found")
                
            # Create temporary restoration directory
            restore_dir = self.backup_root / "restore_temp"
            restore_dir.mkdir(exist_ok=True)
            
            # Extract backup
            await self._extract_archive(backup_archive, restore_dir)
            
            # Verify backup integrity
            manifest_file = restore_dir / 'manifest.json'
            async with aiofiles.open(manifest_file) as f:
                manifest = json.loads(await f.read())
                
            stored_checksum = manifest['checksum']
            current_checksum = await self._calculate_backup_checksum(restore_dir)
            
            if stored_checksum != current_checksum:
                raise ValueError("Backup integrity check failed")
                
            # Stop database connections
            if hasattr(db, 'engine'):
                db.engine.dispose()
                
            # Restore components
            await self._restore_database(restore_dir, restore_point)
            await self._restore_configs(restore_dir)
            await self._restore_user_data(restore_dir)
            
            # Cleanup
            shutil.rmtree(restore_dir)
            
            logger.info(f"Restore completed successfully from backup {backup_id}")
            return True
            
        except Exception as e:
            logger.error(f"Restore failed: {e}")
            raise
        finally:
            # Cleanup temporary directory if it exists
            if restore_dir.exists():
                shutil.rmtree(restore_dir)
                
    async def list_backups(self) -> List[Dict[str, Any]]:
        """List available backups"""
        backups = []
        
        try:
            for backup_dir in [self.daily_backup_dir, self.weekly_backup_dir,
                             self.monthly_backup_dir, self.point_in_time_dir]:
                for archive in backup_dir.glob("backup_*.tar.gz"):
                    # Extract timestamp from filename
                    timestamp = archive.stem.split('_')[1]
                    
                    # Get archive size
                    size = archive.stat().st_size
                    
                    backups.append({
                        'id': timestamp,
                        'type': backup_dir.name,
                        'timestamp': datetime.strptime(timestamp, '%Y%m%d_%H%M%S'),
                        'size': size,
                        'path': str(archive)
                    })
                    
            # Sort by timestamp descending
            backups.sort(key=lambda x: x['timestamp'], reverse=True)
            return backups
            
        except Exception as e:
            logger.error(f"Error listing backups: {e}")
            return []
            
    async def verify_backup(self, backup_id: str) -> Dict[str, Any]:
        """Verify backup integrity"""
        try:
            # Find backup archive
            backup_archive = None
            for backup_dir in [self.daily_backup_dir, self.weekly_backup_dir,
                             self.monthly_backup_dir, self.point_in_time_dir]:
                archive_path = backup_dir / f"backup_{backup_id}.tar.gz"
                if archive_path.exists():
                    backup_archive = archive_path
                    break
                    
            if not backup_archive:
                raise ValueError(f"Backup {backup_id} not found")
                
            # Create temporary verification directory
            verify_dir = self.backup_root / "verify_temp"
            verify_dir.mkdir(exist_ok=True)
            
            try:
                # Extract backup
                await self._extract_archive(backup_archive, verify_dir)
                
                # Read manifest
                manifest_file = verify_dir / 'manifest.json'
                async with aiofiles.open(manifest_file) as f:
                    manifest = json.loads(await f.read())
                    
                # Verify checksum
                stored_checksum = manifest['checksum']
                current_checksum = await self._calculate_backup_checksum(verify_dir)
                
                verification = {
                    'backup_id': backup_id,
                    'timestamp': manifest['timestamp'],
                    'type': manifest['type'],
                    'integrity_check': stored_checksum == current_checksum,
                    'size': backup_archive.stat().st_size,
                    'components': {
                        'database': manifest['database'],
                        'config': manifest['config'],
                        'user_data': manifest['user_data']
                    }
                }
                
                return verification
                
            finally:
                # Cleanup
                shutil.rmtree(verify_dir)
                
        except Exception as e:
            logger.error(f"Backup verification failed: {e}")
            raise
            
    async def _backup_database(self, backup_path: Path) -> Dict[str, Any]:
        """Backup database"""
        try:
            # Create database backup directory
            db_backup_dir = backup_path / "database"
            db_backup_dir.mkdir()
            
            if hasattr(db, 'engine') and 'postgresql' in str(db.engine.url):
                # PostgreSQL backup
                # Use pg_dump for PostgreSQL
                db_file = db_backup_dir / "database.sql"
                
                # Get connection details from engine URL
                url = db.engine.url
                env = os.environ.copy()
                env.update({
                    'PGHOST': url.host,
                    'PGPORT': str(url.port),
                    'PGUSER': url.username,
                    'PGPASSWORD': url.password,
                    'PGDATABASE': url.database
                })
                
                # Execute pg_dump
                process = await asyncio.create_subprocess_exec(
                    'pg_dump',
                    '-F', 'c',  # Custom format
                    '-f', str(db_file),
                    env=env,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate()
                
                if process.returncode != 0:
                    raise RuntimeError(f"pg_dump failed: {stderr.decode()}")
                    
            else:
                # SQLite backup
                db_file = db_backup_dir / "database.sqlite"
                
                # Get database path from engine URL
                src_path = str(db.engine.url).replace('sqlite:///', '')
                
                # Copy database file
                shutil.copy2(src_path, db_file)
                
            return {
                'type': 'postgresql' if hasattr(db, 'engine') and 'postgresql' in str(db.engine.url) else 'sqlite',
                'path': str(db_file.relative_to(backup_path)),
                'timestamp': datetime.now(self.timezone).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            raise
            
    async def _backup_configs(self, backup_path: Path) -> Dict[str, Any]:
        """Backup configuration files"""
        try:
            # Create config backup directory
            config_dir = backup_path / "config"
            config_dir.mkdir()
            
            # Define config files to backup
            config_files = [
                Path.home() / ".ielts_platform" / "config.json",
                Path.home() / ".ielts_platform" / "database.json"
            ]
            
            backed_up = []
            
            for config_file in config_files:
                if config_file.exists():
                    dest = config_dir / config_file.name
                    shutil.copy2(config_file, dest)
                    backed_up.append(str(dest.relative_to(backup_path)))
                    
            return {
                'files': backed_up,
                'timestamp': datetime.now(self.timezone).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Config backup failed: {e}")
            raise
            
    async def _backup_user_data(self, backup_path: Path) -> Dict[str, Any]:
        """Backup user data"""
        try:
            # Create user data backup directory
            data_dir = backup_path / "user_data"
            data_dir.mkdir()
            
            # Define user data directories to backup
            data_paths = [
                Path.home() / ".ielts_platform" / "data",
                Path.home() / ".ielts_platform" / "logs"
            ]
            
            backed_up = []
            
            for data_path in data_paths:
                if data_path.exists():
                    dest = data_dir / data_path.name
                    shutil.copytree(data_path, dest)
                    backed_up.append(str(dest.relative_to(backup_path)))
                    
            return {
                'directories': backed_up,
                'timestamp': datetime.now(self.timezone).isoformat()
            }
            
        except Exception as e:
            logger.error(f"User data backup failed: {e}")
            raise
            
    async def _create_archive(self, source_path: Path, archive_name: str) -> None:
        """Create compressed archive of backup"""
        try:
            with tarfile.open(source_path.parent / archive_name, 'w:gz') as tar:
                tar.add(source_path, arcname=source_path.name)
                
            # Remove original directory after successful archiving
            shutil.rmtree(source_path)
            
        except Exception as e:
            logger.error(f"Archive creation failed: {e}")
            raise
            
    async def _extract_archive(self, archive_path: Path, 
                             destination: Path) -> None:
        """Extract backup archive"""
        try:
            with tarfile.open(archive_path, 'r:gz') as tar:
                tar.extractall(path=destination)
                
        except Exception as e:
            logger.error(f"Archive extraction failed: {e}")
            raise
            
    async def _restore_database(self, restore_dir: Path,
                              restore_point: Optional[datetime] = None) -> None:
        """Restore database from backup"""
        try:
            # Read manifest
            manifest_file = restore_dir / 'manifest.json'
            async with aiofiles.open(manifest_file) as f:
                manifest = json.loads(await f.read())
                
            db_info = manifest['database']
            db_file = restore_dir / db_info['path']
            
            if db_info['type'] == 'postgresql':
                # PostgreSQL restore
                url = db.engine.url
                env = os.environ.copy()
                env.update({
                    'PGHOST': url.host,
                    'PGPORT': str(url.port),
                    'PGUSER': url.username,
                    'PGPASSWORD': url.password,
                    'PGDATABASE': url.database
                })
                
                # Drop existing connections
                with db.engine.connect() as conn:
                    conn.execute(text("""
                        SELECT pg_terminate_backend(pg_stat_activity.pid)
                        FROM pg_stat_activity
                        WHERE pg_stat_activity.datname = current_database()
                        AND pid <> pg_backend_pid()
                    """))
                    
                # Restore database
                process = await asyncio.create_subprocess_exec(
                    'pg_restore',
                    '-c',  # Clean (drop) database objects before recreating
                    '-F', 'c',  # Custom format
                    '-d', url.database,
                    str(db_file),
                    env=env,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate()
                
                if process.returncode != 0:
                    raise RuntimeError(f"pg_restore failed: {stderr.decode()}")
                    
            else:
                # SQLite restore
                dest_path = str(db.engine.url).replace('sqlite:///', '')
                shutil.copy2(db_file, dest_path)
                
        except Exception as e:
            logger.error(f"Database restore failed: {e}")
            raise
            
    async def _restore_configs(self, restore_dir: Path) -> None:
        """Restore configuration files"""
        try:
            # Read manifest
            manifest_file = restore_dir / 'manifest.json'
            async with aiofiles.open(manifest_file) as f:
                manifest = json.loads(await f.read())
                
            config_info = manifest['config']
            
            for config_file in config_info['files']:
                src = restore_dir / config_file
                dest = Path.home() / ".ielts_platform" / src.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                
        except Exception as e:
            logger.error(f"Config restore failed: {e}")
            raise
            
    async def _restore_user_data(self, restore_dir: Path) -> None:
        """Restore user data"""
        try:
            # Read manifest
            manifest_file = restore_dir / 'manifest.json'
            async with aiofiles.open(manifest_file) as f:
                manifest = json.loads(await f.read())
                
            data_info = manifest['user_data']
            
            for data_dir in data_info['directories']:
                src = restore_dir / data_dir
                dest = Path.home() / ".ielts_platform" / src.name
                
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(src, dest)
                
        except Exception as e:
            logger.error(f"User data restore failed: {e}")
            raise
            
    async def _calculate_backup_checksum(self, backup_path: Path) -> str:
        """Calculate checksum of backup contents"""
        try:
            hasher = hashlib.sha256()
            
            for root, _, files in os.walk(backup_path):
                for file in sorted(files):  # Sort for consistency
                    if file != 'manifest.json':  # Skip manifest file
                        file_path = Path(root) / file
                        async with aiofiles.open(file_path, 'rb') as f:
                            while chunk := await f.read(8192):
                                hasher.update(chunk)
                                
            return hasher.hexdigest()
            
        except Exception as e:
            logger.error(f"Checksum calculation failed: {e}")
            raise
            
    async def _cleanup_old_backups(self, backup_type: str) -> None:
        """Clean up old backups based on retention policy"""
        try:
            if backup_type == 'daily':
                retention = timedelta(days=self.retention_days)
                backup_dir = self.daily_backup_dir
            elif backup_type == 'weekly':
                retention = timedelta(days=self.retention_days * 4)
                backup_dir = self.weekly_backup_dir
            elif backup_type == 'monthly':
                retention = timedelta(days=self.retention_days * 12)
                backup_dir = self.monthly_backup_dir
            else:
                # Don't clean up point-in-time backups
                return
                
            cutoff_date = datetime.now(self.timezone) - retention
            
            for archive in backup_dir.glob("backup_*.tar.gz"):
                try:
                    # Extract timestamp from filename
                    timestamp_str = archive.stem.split('_')[1]
                    timestamp = datetime.strptime(
                        timestamp_str, '%Y%m%d_%H%M%S'
                    ).replace(tzinfo=self.timezone)
                    
                    if timestamp < cutoff_date:
                        archive.unlink()
                        logger.info(f"Removed old backup: {archive}")
                        
                except Exception as e:
                    logger.warning(f"Error processing backup file {archive}: {e}")
                    
        except Exception as e:
            logger.error(f"Backup cleanup failed: {e}")

# Initialize backup system
backup_system = BackupSystem()

# Schedule automatic backups
async def schedule_backups():
    """Schedule and run automatic backups"""
    while True:
        try:
            now = datetime.now(backup_system.timezone)
            
            # Daily backup at 1 AM
            if now.hour == 1 and now.minute == 0:
                await backup_system.create_backup('daily')
                
            # Weekly backup on Sunday at 2 AM
            if now.weekday() == 6 and now.hour == 2 and now.minute == 0:
                await backup_system.create_backup('weekly')
                
            # Monthly backup on 1st at 3 AM
            if now.day == 1 and now.hour == 3 and now.minute == 0:
                await backup_system.create_backup('monthly')
                
            await asyncio.sleep(60)  # Check every minute
            
        except Exception as e:
            logger.error(f"Scheduled backup failed: {e}")
            await asyncio.sleep(300)  # Wait 5 minutes before retry

# Start backup scheduler
asyncio.create_task(schedule_backups())