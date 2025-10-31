"""
Security Enhancement Module
Implements advanced encryption, session management, and security auditing
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import os
import jwt
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Any, Tuple
import json
from sqlalchemy import create_engine, text
import hashlib
import re
from functools import wraps
import ipaddress
import socket

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SecurityManager:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize the security manager"""
        self.db_config = db_config
        
        # Generate encryption key
        self.encryption_key = self._generate_key()
        self.fernet = Fernet(self.encryption_key)
        
        # JWT configuration
        self.jwt_secret = os.urandom(32)
        self.jwt_algorithm = 'HS256'
        
        # Initialize database connection
        self.engine = create_engine(
            f"postgresql://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}"
        )
        
        # Initialize security tables
        self._init_security_tables()
        
        # Load blocked IPs
        self.blocked_ips = set()
        self._load_blocked_ips()
        
    def _generate_key(self) -> bytes:
        """Generate encryption key"""
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(os.urandom(32)))
        return key
        
    def _init_security_tables(self) -> None:
        """Initialize security-related database tables"""
        try:
            with self.engine.connect() as conn:
                # Audit log table
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS security_audit_log (
                        log_id SERIAL PRIMARY KEY,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        event_type VARCHAR(50) NOT NULL,
                        user_id INTEGER,
                        ip_address INET,
                        details TEXT,
                        severity VARCHAR(20)
                    )
                """))
                
                # Failed login attempts table
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS failed_login_attempts (
                        attempt_id SERIAL PRIMARY KEY,
                        username VARCHAR(255),
                        ip_address INET,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                
                # Blocked IPs table
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS blocked_ips (
                        ip_address INET PRIMARY KEY,
                        reason TEXT,
                        blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                
                # Active sessions table
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS active_sessions (
                        session_id VARCHAR(255) PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        ip_address INET,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        expires_at TIMESTAMP NOT NULL,
                        last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Failed to initialize security tables: {e}")
            
    def _load_blocked_ips(self) -> None:
        """Load blocked IPs from database"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT ip_address FROM blocked_ips
                """))
                self.blocked_ips = {str(row[0]) for row in result}
        except Exception as e:
            logger.error(f"Failed to load blocked IPs: {e}")
            
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        try:
            return self.fernet.encrypt(data.encode()).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
            
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt encrypted data"""
        try:
            return self.fernet.decrypt(encrypted_data.encode()).decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
            
    def generate_token(self, user_id: int, expiration: int = 3600) -> str:
        """Generate JWT token"""
        try:
            payload = {
                'user_id': user_id,
                'exp': datetime.utcnow() + timedelta(seconds=expiration),
                'iat': datetime.utcnow()
            }
            return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
        except Exception as e:
            logger.error(f"Token generation failed: {e}")
            raise
            
    def validate_token(self, token: str) -> Optional[Dict]:
        """Validate JWT token"""
        try:
            return jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return None
            
    def log_security_event(self, event_type: str, user_id: Optional[int],
                          ip_address: str, details: str,
                          severity: str = 'INFO') -> None:
        """Log security event to audit log"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO security_audit_log (
                        event_type, user_id, ip_address, details, severity
                    )
                    VALUES (:event_type, :user_id, :ip_address, :details, :severity)
                """), {
                    'event_type': event_type,
                    'user_id': user_id,
                    'ip_address': ip_address,
                    'details': details,
                    'severity': severity
                })
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to log security event: {e}")
            
    def check_ip_blocked(self, ip_address: str) -> bool:
        """Check if IP is blocked"""
        return ip_address in self.blocked_ips
        
    def block_ip(self, ip_address: str, reason: str) -> None:
        """Block an IP address"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO blocked_ips (ip_address, reason)
                    VALUES (:ip_address, :reason)
                    ON CONFLICT (ip_address) DO NOTHING
                """), {
                    'ip_address': ip_address,
                    'reason': reason
                })
                conn.commit()
                
            self.blocked_ips.add(ip_address)
            logger.warning(f"Blocked IP {ip_address}: {reason}")
            
        except Exception as e:
            logger.error(f"Failed to block IP: {e}")
            
    def track_failed_login(self, username: str, ip_address: str) -> None:
        """Track failed login attempts"""
        try:
            with self.engine.connect() as conn:
                # Record failed attempt
                conn.execute(text("""
                    INSERT INTO failed_login_attempts (username, ip_address)
                    VALUES (:username, :ip_address)
                """), {
                    'username': username,
                    'ip_address': ip_address
                })
                
                # Check for multiple failures
                result = conn.execute(text("""
                    SELECT COUNT(*)
                    FROM failed_login_attempts
                    WHERE ip_address = :ip_address
                    AND timestamp > NOW() - INTERVAL '1 hour'
                """), {'ip_address': ip_address})
                
                attempts = result.scalar()
                if attempts >= 5:  # Block after 5 failures
                    self.block_ip(ip_address, "Multiple failed login attempts")
                    
                conn.commit()
                
        except Exception as e:
            logger.error(f"Failed to track login attempt: {e}")
            
    def create_session(self, user_id: int, ip_address: str) -> str:
        """Create new session"""
        try:
            session_id = base64.urlsafe_b64encode(os.urandom(32)).decode()
            expires_at = datetime.utcnow() + timedelta(hours=24)
            
            with self.engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO active_sessions (
                        session_id, user_id, ip_address, expires_at
                    )
                    VALUES (:session_id, :user_id, :ip_address, :expires_at)
                """), {
                    'session_id': session_id,
                    'user_id': user_id,
                    'ip_address': ip_address,
                    'expires_at': expires_at
                })
                conn.commit()
                
            return session_id
            
        except Exception as e:
            logger.error(f"Failed to create session: {e}")
            raise
            
    def validate_session(self, session_id: str, ip_address: str) -> Optional[int]:
        """Validate session and return user_id if valid"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT user_id
                    FROM active_sessions
                    WHERE session_id = :session_id
                    AND ip_address = :ip_address
                    AND expires_at > NOW()
                """), {
                    'session_id': session_id,
                    'ip_address': ip_address
                })
                
                row = result.fetchone()
                if row:
                    # Update last activity
                    conn.execute(text("""
                        UPDATE active_sessions
                        SET last_activity = NOW()
                        WHERE session_id = :session_id
                    """), {'session_id': session_id})
                    
                    conn.commit()
                    return row[0]
                    
                return None
                
        except Exception as e:
            logger.error(f"Failed to validate session: {e}")
            return None
            
    def end_session(self, session_id: str) -> None:
        """End a session"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("""
                    DELETE FROM active_sessions
                    WHERE session_id = :session_id
                """), {'session_id': session_id})
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to end session: {e}")
            
    def cleanup_expired_sessions(self) -> None:
        """Clean up expired sessions"""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("""
                    DELETE FROM active_sessions
                    WHERE expires_at < NOW()
                """))
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to cleanup sessions: {e}")
            
    def get_security_metrics(self) -> Dict[str, Any]:
        """Get security-related metrics"""
        try:
            with self.engine.connect() as conn:
                metrics = {}
                
                # Get active sessions count
                result = conn.execute(text("""
                    SELECT COUNT(*) FROM active_sessions
                    WHERE expires_at > NOW()
                """))
                metrics['active_sessions'] = result.scalar()
                
                # Get blocked IPs count
                result = conn.execute(text("""
                    SELECT COUNT(*) FROM blocked_ips
                """))
                metrics['blocked_ips'] = result.scalar()
                
                # Get recent failed login attempts
                result = conn.execute(text("""
                    SELECT COUNT(*) FROM failed_login_attempts
                    WHERE timestamp > NOW() - INTERVAL '24 hours'
                """))
                metrics['recent_failed_logins'] = result.scalar()
                
                # Get security events by severity
                result = conn.execute(text("""
                    SELECT severity, COUNT(*)
                    FROM security_audit_log
                    WHERE timestamp > NOW() - INTERVAL '24 hours'
                    GROUP BY severity
                """))
                metrics['security_events'] = dict(result.fetchall())
                
                return metrics
                
        except Exception as e:
            logger.error(f"Failed to get security metrics: {e}")
            return {}
            
    def validate_password(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < 12:
            return False, "Password must be at least 12 characters long"
            
        if not re.search(r"[A-Z]", password):
            return False, "Password must contain at least one uppercase letter"
            
        if not re.search(r"[a-z]", password):
            return False, "Password must contain at least one lowercase letter"
            
        if not re.search(r"\d", password):
            return False, "Password must contain at least one number"
            
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            return False, "Password must contain at least one special character"
            
        return True, "Password meets security requirements"
        
    def hash_password(self, password: str) -> str:
        """Hash password using strong algorithm"""
        salt = os.urandom(32)
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt,
            100000
        )
        return f"{base64.b64encode(salt).decode()}:{base64.b64encode(key).decode()}"
        
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        try:
            salt, key = hashed.split(':')
            salt = base64.b64decode(salt)
            key = base64.b64decode(key)
            
            new_key = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode(),
                salt,
                100000
            )
            return key == new_key
        except Exception:
            return False
            
    def __del__(self):
        """Cleanup"""
        # Perform cleanup tasks here
        pass