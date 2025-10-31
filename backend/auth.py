"""
Role-based authentication and access control for IELTS platform
"""
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from typing import Optional
import os

# API key header configuration
api_key_header = APIKeyHeader(name="X-Role", auto_error=False)

def verify_role(role: str, api_key: Optional[str] = Depends(api_key_header)) -> bool:
    """Verify the role from X-Role header matches the required role"""
    return api_key == role

def admin_only(api_key: str = Security(api_key_header)):
    """Dependency for admin-only endpoints"""
    if not verify_role('admin', api_key):
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return True

def student_only(api_key: str = Security(api_key_header)):
    """Dependency for student-only endpoints"""
    if not verify_role('student', api_key):
        raise HTTPException(
            status_code=403,
            detail="Student access required"
        )
    return True