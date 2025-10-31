"""
Admin Authentication API Routes
Handles admin login, logout, and security settings
"""

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
from admin_security_service import AdminSecurityService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin-authentication"])


class AdminLoginRequest(BaseModel):
    """Admin login request model"""
    username: str
    password: str


class AdminLoginResponse(BaseModel):
    """Admin login response model"""
    success: bool
    message: str
    admin: Optional[dict] = None


@router.post("/authenticate")
async def authenticate_admin(request: AdminLoginRequest):
    """
    Authenticate admin user
    
    Args:
        request: Admin login credentials
        
    Returns:
        Authentication result with success status
    """
    try:
        # Authenticate admin
        is_valid, error_message = AdminSecurityService.authenticate_admin(
            request.username,
            request.password
        )
        
        if not is_valid:
            logger.warning(f"Failed admin authentication attempt for user: {request.username}")
            raise HTTPException(status_code=401, detail=error_message)
        
        logger.info(f"Admin authenticated successfully: {request.username}")
        
        return {
            "success": True,
            "message": "Authentication successful",
            "admin": {
                "username": request.username,
                "role": "admin"
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during admin authentication: {e}")
        raise HTTPException(status_code=500, detail="Authentication error")


@router.get("/settings")
async def get_admin_settings(request: Request):
    """
    Get admin settings (admin only)
    
    Returns:
        Admin settings dictionary
    """
    try:
        # Verify admin authentication via header
        admin_user = request.headers.get("X-Admin-User")
        if not admin_user:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        settings = AdminSecurityService.get_admin_settings()
        
        return {
            "success": True,
            "settings": settings
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting admin settings: {e}")
        raise HTTPException(status_code=500, detail="Failed to get settings")


@router.get("/panel-status")
async def get_admin_panel_status():
    """
    Get admin panel lock status
    
    Returns:
        Admin panel status
    """
    try:
        is_locked = AdminSecurityService.is_admin_panel_locked()
        
        return {
            "success": True,
            "admin_panel_locked": is_locked,
            "message": "Admin panel is " + ("locked" if is_locked else "unlocked")
        }
    
    except Exception as e:
        logger.error(f"Error getting admin panel status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get panel status")


@router.put("/panel-lock")
async def set_admin_panel_lock(
    request: Request,
    locked: bool
):
    """
    Set admin panel lock status (admin only)
    
    Args:
        locked: True to lock, False to unlock
        
    Returns:
        Updated status
    """
    try:
        # Verify admin authentication via header
        admin_user = request.headers.get("X-Admin-User")
        if not admin_user:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        success = AdminSecurityService.set_admin_panel_locked(locked)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update panel lock status")
        
        logger.info(f"Admin panel lock status updated to: {locked}")
        
        return {
            "success": True,
            "admin_panel_locked": locked,
            "message": "Admin panel " + ("locked" if locked else "unlocked") + " successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting admin panel lock: {e}")
        raise HTTPException(status_code=500, detail="Failed to update panel lock")


@router.post("/change-password")
async def change_admin_password(
    request: Request,
    old_password: str,
    new_password: str
):
    """
    Change admin password (admin only)
    
    Args:
        old_password: Current admin password
        new_password: New admin password
        
    Returns:
        Success status
    """
    try:
        # Verify admin authentication via header
        admin_user = request.headers.get("X-Admin-User")
        if not admin_user:
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Verify old password
        is_valid, error_msg = AdminSecurityService.authenticate_admin(
            AdminSecurityService.DEFAULT_ADMIN_USERNAME,
            old_password
        )
        
        if not is_valid:
            raise HTTPException(status_code=401, detail="Current password is incorrect")
        
        # Validate new password
        if len(new_password) < 6:
            raise HTTPException(status_code=400, detail="New password must be at least 6 characters")
        
        # Update password
        success = AdminSecurityService.set_admin_password(new_password)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update password")
        
        logger.info("Admin password changed successfully")
        
        return {
            "success": True,
            "message": "Password changed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error changing admin password: {e}")
        raise HTTPException(status_code=500, detail="Failed to change password")

