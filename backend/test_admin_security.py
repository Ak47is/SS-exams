"""
Test Admin Security Implementation
Tests admin authentication, authorization, and panel lock functionality
"""

import pytest
import sys
import os
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from admin_security_service import AdminSecurityService
from database_factory import db


class TestAdminSecurityService:
    """Test admin security service"""

    def test_password_hashing(self):
        """Test password hashing and verification"""
        password = "test_password_123"
        hashed = AdminSecurityService.hash_password(password)
        
        # Hash should not be the same as password
        assert hashed != password
        
        # Verification should work
        assert AdminSecurityService.verify_password(password, hashed)
        
        # Wrong password should fail
        assert not AdminSecurityService.verify_password("wrong_password", hashed)

    def test_admin_panel_lock_status(self):
        """Test admin panel lock status"""
        # Get initial status
        initial_status = AdminSecurityService.is_admin_panel_locked()
        assert isinstance(initial_status, bool)
        
        # Set to opposite
        new_status = not initial_status
        result = AdminSecurityService.set_admin_panel_locked(new_status)
        assert result is True
        
        # Verify it was set
        current_status = AdminSecurityService.is_admin_panel_locked()
        assert current_status == new_status
        
        # Reset to original
        AdminSecurityService.set_admin_panel_locked(initial_status)

    def test_admin_authentication_with_correct_credentials(self):
        """Test admin authentication with correct credentials"""
        # Set a known password
        test_password = "test_admin_password"
        AdminSecurityService.set_admin_password(test_password)
        
        # Unlock admin panel
        AdminSecurityService.set_admin_panel_locked(False)
        
        # Authenticate with correct credentials
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            test_password
        )
        
        assert is_valid is True
        assert error_msg is None

    def test_admin_authentication_with_wrong_password(self):
        """Test admin authentication with wrong password"""
        # Unlock admin panel
        AdminSecurityService.set_admin_panel_locked(False)
        
        # Authenticate with wrong password
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            "wrong_password_xyz"
        )
        
        assert is_valid is False
        assert error_msg is not None
        assert "Invalid" in error_msg

    def test_admin_authentication_with_wrong_username(self):
        """Test admin authentication with wrong username"""
        # Unlock admin panel
        AdminSecurityService.set_admin_panel_locked(False)
        
        # Authenticate with wrong username
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            "wrong_username",
            "admin123"
        )
        
        assert is_valid is False
        assert error_msg is not None

    def test_admin_authentication_when_panel_locked(self):
        """Test admin authentication when panel is locked"""
        # Lock admin panel
        AdminSecurityService.set_admin_panel_locked(True)
        
        # Try to authenticate
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            "admin123"
        )
        
        assert is_valid is False
        assert "locked" in error_msg.lower()
        
        # Unlock for other tests
        AdminSecurityService.set_admin_panel_locked(False)

    def test_get_admin_settings(self):
        """Test getting admin settings"""
        settings = AdminSecurityService.get_admin_settings()
        
        assert isinstance(settings, dict)
        assert 'admin_panel_locked' in settings
        assert 'require_admin_login' in settings
        # Password should not be exposed
        assert 'admin_password' not in settings

    def test_update_admin_setting(self):
        """Test updating admin settings"""
        # Update a setting
        result = AdminSecurityService.update_admin_setting(
            'require_admin_login',
            'false'
        )
        
        assert result is True
        
        # Verify it was updated
        settings = AdminSecurityService.get_admin_settings()
        assert settings['require_admin_login'] == 'false'
        
        # Reset
        AdminSecurityService.update_admin_setting('require_admin_login', 'true')

    def test_cannot_update_password_through_update_setting(self):
        """Test that password cannot be updated through update_admin_setting"""
        result = AdminSecurityService.update_admin_setting(
            'admin_password',
            'new_password_hash'
        )
        
        # Should fail
        assert result is False

    def test_set_admin_password(self):
        """Test setting admin password"""
        new_password = "new_secure_password_123"
        
        # Set new password
        result = AdminSecurityService.set_admin_password(new_password)
        assert result is True
        
        # Unlock panel and verify authentication works
        AdminSecurityService.set_admin_panel_locked(False)
        is_valid, _ = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            new_password
        )
        assert is_valid is True
        
        # Reset to default
        AdminSecurityService.set_admin_password("admin123")


class TestAdminSecurityIntegration:
    """Integration tests for admin security"""

    def test_complete_admin_workflow(self):
        """Test complete admin authentication workflow"""
        # 1. Check panel status
        is_locked = AdminSecurityService.is_admin_panel_locked()
        
        # 2. Unlock panel
        AdminSecurityService.set_admin_panel_locked(False)
        assert AdminSecurityService.is_admin_panel_locked() is False
        
        # 3. Authenticate
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            "admin123"
        )
        assert is_valid is True
        
        # 4. Get settings
        settings = AdminSecurityService.get_admin_settings()
        assert isinstance(settings, dict)
        
        # 5. Update setting
        AdminSecurityService.update_admin_setting('require_admin_login', 'true')
        
        # 6. Lock panel
        AdminSecurityService.set_admin_panel_locked(True)
        assert AdminSecurityService.is_admin_panel_locked() is True
        
        # 7. Try to authenticate (should fail)
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            "admin123"
        )
        assert is_valid is False
        
        # Reset
        AdminSecurityService.set_admin_panel_locked(is_locked)


if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v', '--tb=short'])

