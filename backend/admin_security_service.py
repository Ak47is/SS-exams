"""
Admin Security Service
Handles admin authentication, authorization, and security settings
"""

import logging
from typing import Optional, Dict, Tuple
from database_factory import db
import hashlib
import hmac

logger = logging.getLogger(__name__)


class AdminSecurityService:
    """Service for managing admin panel security"""

    # Default admin credentials (should be changed on first login)
    DEFAULT_ADMIN_USERNAME = 'admin'
    DEFAULT_ADMIN_PASSWORD = 'admin123'

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return hmac.compare_digest(
            AdminSecurityService.hash_password(password),
            password_hash
        )

    @staticmethod
    def is_admin_panel_locked() -> bool:
        """Check if admin panel is locked"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT setting_value FROM admin_settings WHERE setting_key = ?',
                ('admin_panel_locked',)
            )
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return result[0].lower() == 'true'
            return True  # Default to locked if setting not found
        except Exception as e:
            logger.error(f"Error checking admin panel lock status: {e}")
            return True  # Default to locked on error

    @staticmethod
    def set_admin_panel_locked(locked: bool) -> bool:
        """Set admin panel lock status"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            value = 'true' if locked else 'false'
            cursor.execute(
                'UPDATE admin_settings SET setting_value = ? WHERE setting_key = ?',
                (value, 'admin_panel_locked')
            )
            conn.commit()
            conn.close()
            
            logger.info(f"Admin panel lock status set to: {locked}")
            return True
        except Exception as e:
            logger.error(f"Error setting admin panel lock status: {e}")
            return False

    @staticmethod
    def get_admin_password() -> str:
        """Get current admin password hash"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT setting_value FROM admin_settings WHERE setting_key = ?',
                ('admin_password',)
            )
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return result[0]
            return AdminSecurityService.hash_password(
                AdminSecurityService.DEFAULT_ADMIN_PASSWORD
            )
        except Exception as e:
            logger.error(f"Error getting admin password: {e}")
            return AdminSecurityService.hash_password(
                AdminSecurityService.DEFAULT_ADMIN_PASSWORD
            )

    @staticmethod
    def set_admin_password(new_password: str) -> bool:
        """Set new admin password"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            password_hash = AdminSecurityService.hash_password(new_password)
            cursor.execute(
                'UPDATE admin_settings SET setting_value = ? WHERE setting_key = ?',
                (password_hash, 'admin_password')
            )
            conn.commit()
            conn.close()
            
            logger.info("Admin password updated successfully")
            return True
        except Exception as e:
            logger.error(f"Error setting admin password: {e}")
            return False

    @staticmethod
    def authenticate_admin(username: str, password: str) -> Tuple[bool, Optional[str]]:
        """
        Authenticate admin user
        
        Args:
            username: Admin username
            password: Admin password
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check if admin panel is locked
            if AdminSecurityService.is_admin_panel_locked():
                return False, "Admin panel is locked. Contact system administrator."

            # Verify username
            if username != AdminSecurityService.DEFAULT_ADMIN_USERNAME:
                return False, "Invalid username or password"

            # Get stored password hash
            stored_hash = AdminSecurityService.get_admin_password()

            # Verify password
            if not AdminSecurityService.verify_password(password, stored_hash):
                return False, "Invalid username or password"

            logger.info(f"Admin authentication successful for user: {username}")
            return True, None

        except Exception as e:
            logger.error(f"Error during admin authentication: {e}")
            return False, "Authentication error. Please try again."

    @staticmethod
    def get_admin_settings() -> Dict:
        """Get all admin settings"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT setting_key, setting_value FROM admin_settings')
            results = cursor.fetchall()
            conn.close()
            
            settings = {}
            for key, value in results:
                # Don't expose password hash in settings
                if key != 'admin_password':
                    settings[key] = value
            
            return settings
        except Exception as e:
            logger.error(f"Error getting admin settings: {e}")
            return {}

    @staticmethod
    def update_admin_setting(setting_key: str, setting_value: str) -> bool:
        """Update a specific admin setting"""
        try:
            # Prevent direct password updates through this method
            if setting_key == 'admin_password':
                logger.warning("Attempted to update admin password through update_admin_setting")
                return False

            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute(
                'UPDATE admin_settings SET setting_value = ? WHERE setting_key = ?',
                (setting_value, setting_key)
            )
            conn.commit()
            conn.close()
            
            logger.info(f"Admin setting updated: {setting_key}")
            return True
        except Exception as e:
            logger.error(f"Error updating admin setting: {e}")
            return False

