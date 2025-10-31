"""
Admin Security Integration Tests
Tests the complete admin authentication flow with API endpoints
"""

import pytest
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from server import app
from admin_security_service import AdminSecurityService

# Create test client
client = TestClient(app)


class TestAdminAuthenticationAPI:
    """Test admin authentication API endpoints"""

    def setup_method(self):
        """Setup before each test"""
        # Unlock admin panel for tests
        AdminSecurityService.set_admin_panel_locked(False)
        # Reset to default password
        AdminSecurityService.set_admin_password("admin123")

    def teardown_method(self):
        """Cleanup after each test"""
        # Lock admin panel
        AdminSecurityService.set_admin_panel_locked(False)

    def test_authenticate_admin_success(self):
        """Test successful admin authentication"""
        response = client.post(
            "/api/admin/authenticate",
            json={
                "username": "admin",
                "password": "admin123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "admin" in data
        assert data["admin"]["username"] == "admin"

    def test_authenticate_admin_wrong_password(self):
        """Test authentication with wrong password"""
        response = client.post(
            "/api/admin/authenticate",
            json={
                "username": "admin",
                "password": "wrong_password"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    def test_authenticate_admin_wrong_username(self):
        """Test authentication with wrong username"""
        response = client.post(
            "/api/admin/authenticate",
            json={
                "username": "wrong_user",
                "password": "admin123"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data

    def test_authenticate_admin_panel_locked(self):
        """Test authentication when panel is locked"""
        # Lock the panel
        AdminSecurityService.set_admin_panel_locked(True)
        
        response = client.post(
            "/api/admin/authenticate",
            json={
                "username": "admin",
                "password": "admin123"
            }
        )
        
        assert response.status_code == 401
        data = response.json()
        assert "locked" in data["detail"].lower()

    def test_get_admin_panel_status(self):
        """Test getting admin panel status"""
        response = client.get("/api/admin/panel-status")
        
        assert response.status_code == 200
        data = response.json()
        assert "admin_panel_locked" in data
        assert isinstance(data["admin_panel_locked"], bool)

    def test_get_admin_settings_requires_auth(self):
        """Test that getting settings requires authentication"""
        response = client.get("/api/admin/settings")
        
        # Should fail without auth header
        assert response.status_code == 403

    def test_get_admin_settings_with_auth(self):
        """Test getting admin settings with authentication"""
        response = client.get(
            "/api/admin/settings",
            headers={"X-Admin-User": "admin"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "settings" in data
        # Password should not be exposed
        assert "admin_password" not in data["settings"]

    def test_set_admin_panel_lock_requires_auth(self):
        """Test that setting panel lock requires authentication"""
        response = client.put(
            "/api/admin/panel-lock?locked=true"
        )
        
        # Should fail without auth header
        assert response.status_code == 403

    def test_set_admin_panel_lock_with_auth(self):
        """Test setting admin panel lock with authentication"""
        response = client.put(
            "/api/admin/panel-lock?locked=true",
            headers={"X-Admin-User": "admin"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["admin_panel_locked"] is True

    def test_change_password_requires_auth(self):
        """Test that changing password requires authentication"""
        response = client.post(
            "/api/admin/change-password?old_password=admin123&new_password=newpass123"
        )
        
        # Should fail without auth header
        assert response.status_code == 403

    def test_change_password_wrong_old_password(self):
        """Test changing password with wrong old password"""
        response = client.post(
            "/api/admin/change-password?old_password=wrong&new_password=newpass123",
            headers={"X-Admin-User": "admin"}
        )
        
        assert response.status_code == 401

    def test_change_password_success(self):
        """Test successful password change"""
        new_password = "new_secure_password_123"
        
        response = client.post(
            f"/api/admin/change-password?old_password=admin123&new_password={new_password}",
            headers={"X-Admin-User": "admin"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        # Verify new password works
        auth_response = client.post(
            "/api/admin/authenticate",
            json={
                "username": "admin",
                "password": new_password
            }
        )
        assert auth_response.status_code == 200
        
        # Reset password
        AdminSecurityService.set_admin_password("admin123")

    def test_change_password_too_short(self):
        """Test changing password to one that's too short"""
        response = client.post(
            "/api/admin/change-password?old_password=admin123&new_password=short",
            headers={"X-Admin-User": "admin"}
        )
        
        assert response.status_code == 400


class TestAdminSecurityFlow:
    """Test complete admin security flow"""

    def setup_method(self):
        """Setup before each test"""
        AdminSecurityService.set_admin_panel_locked(False)
        AdminSecurityService.set_admin_password("admin123")

    def test_complete_admin_flow(self):
        """Test complete admin authentication and settings flow"""
        
        # Step 1: Check panel status
        status_response = client.get("/api/admin/panel-status")
        assert status_response.status_code == 200
        assert status_response.json()["admin_panel_locked"] is False
        
        # Step 2: Authenticate
        auth_response = client.post(
            "/api/admin/authenticate",
            json={"username": "admin", "password": "admin123"}
        )
        assert auth_response.status_code == 200
        
        # Step 3: Get settings
        settings_response = client.get(
            "/api/admin/settings",
            headers={"X-Admin-User": "admin"}
        )
        assert settings_response.status_code == 200
        
        # Step 4: Lock panel
        lock_response = client.put(
            "/api/admin/panel-lock?locked=true",
            headers={"X-Admin-User": "admin"}
        )
        assert lock_response.status_code == 200
        
        # Step 5: Verify panel is locked
        status_response = client.get("/api/admin/panel-status")
        assert status_response.json()["admin_panel_locked"] is True
        
        # Step 6: Try to authenticate (should fail)
        auth_response = client.post(
            "/api/admin/authenticate",
            json={"username": "admin", "password": "admin123"}
        )
        assert auth_response.status_code == 401
        
        # Reset
        AdminSecurityService.set_admin_panel_locked(False)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])

