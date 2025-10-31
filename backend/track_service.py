"""
Track Management Service with Role-Based Access Control
CRUD operations for tracks with PostgreSQL support
"""

from fastapi import APIRouter, HTTPException, Depends, Query, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional, Literal
from datetime import datetime
import logging
import os
import uuid
import shutil
import re
from sqlalchemy import text
from database_factory import db
from backend.auth import admin_only, student_only

logger = logging.getLogger(__name__)
router = APIRouter()

# ============================================
# PYDANTIC MODELS
# ============================================

class TrackCreateRequest(BaseModel):
    """Create new track"""
    title: str
    type: Literal["listening", "reading", "writing"]
    description: Optional[str] = ""
    status: Optional[Literal["draft", "published", "archived"]] = "draft"


class TrackUpdateRequest(BaseModel):
    """Update track fields"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[Literal["draft", "published", "archived"]] = None
    tags: Optional[List[str]] = None
    audio_file_path: Optional[str] = None


# ============================================
# API ENDPOINTS
# ============================================

from database_factory import db

@router.get("/api/tracks", dependencies=[Depends(student_only)])
def get_all_tracks(
    track_type: Optional[str] = Query(None, regex="^(listening|reading|writing)$"),
    status: Optional[str] = Query(None, regex="^(draft|published|archived)$"),
):
    """
    Get all tracks with optional filtering (student access)
    
    Query params:
    - track_type: Filter by listening/reading/writing
    - status: Filter by draft/published/archived (default: only published)
    """
    try:
        logger.info("[DEBUG GET_TRACKS] Starting tracks retrieval")
        logger.info(f"[DEBUG GET_TRACKS] Database engine: {db.engine}")
        logger.info(f"[DEBUG GET_TRACKS] Track type filter: {track_type}")
        logger.info(f"[DEBUG GET_TRACKS] Status filter: {status}")
        
        # Get tracks from database (SQLite or PostgreSQL)
        # Database schema: id, title, type, description, total_questions, total_sections, status, created_by, created_at, updated_at, metadata, audio_file_path
        query = "SELECT id, title, type, description, total_questions, total_sections, status, created_by, created_at, updated_at, metadata, audio_file_path FROM tracks WHERE 1=1"
        params = {}
        print(f"[DEBUG GET_TRACKS] Initial query: {query}")

        if track_type:
            print(f"[DEBUG GET_TRACKS] Adding track_type filter: {track_type}")
            query += " AND type = :track_type"
            params["track_type"] = track_type

        if status:
            print(f"[DEBUG GET_TRACKS] Adding status filter: {status}")
            query += " AND status = :status"
            params["status"] = status
        else:
            print("[DEBUG GET_TRACKS] Adding default status filter (exclude archived)")
            query += " AND status != :status"
            params["status"] = "archived"

        query += " ORDER BY created_at DESC"
        print(f"[DEBUG GET_TRACKS] Final query: {query}")
        print(f"[DEBUG GET_TRACKS] Parameters: {params}")
        
        try:
            print("[DEBUG GET_TRACKS] Executing database query")
            with db.engine.begin() as conn:
                result = conn.execute(text(query), params)
                tracks = result.fetchall()
            print(f"[DEBUG GET_TRACKS] Query executed successfully, found {len(tracks) if tracks else 0} tracks")
            
            # Format response
            result = [
                {
                    "id": track[0],
                    "track_type": track[2],  # Changed from "type" to "track_type" for frontend compatibility
                    "title": track[1],
                    "description": track[3] or "",
                    "total_questions": track[4] or 0,
                    "total_sections": track[5] or 0,
                    "status": track[6] or "draft",
                    "created_by": track[7],
                    "created_at": track[8],
                    "updated_at": track[9],
                    "metadata": track[10] or "{}",
                    "audio_file_path": track[11] if len(track) > 11 else None,
                    "tags": [],
                    "source": "ai_import"  # Default to ai_import for newly created tracks
                }
                for track in tracks
            ]
            print(f"[DEBUG GET_TRACKS] Successfully formatted response with {len(result)} tracks")
            return result

        except Exception as inner_e:
            print(f"[DEBUG GET_TRACKS] Error executing query: {str(inner_e)}")
            print(f"[DEBUG GET_TRACKS] Query: {query}")
            print(f"[DEBUG GET_TRACKS] Parameters: {params}")
            raise inner_e

    except Exception as e:
        print(f"[DEBUG GET_TRACKS] Outer error: {str(e)}")
        logger.error(f"Error fetching tracks: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/tracks/{track_id}", dependencies=[Depends(student_only)])
async def get_track(track_id: str):
    """Get single track with full details (student access)"""
    try:
        from database_factory import db

        # Get track from database (SQLite or PostgreSQL)
        # Database schema: id, title, type, description, total_questions, total_sections, status, created_by, created_at, updated_at, metadata, audio_file_path
        track = db.execute("SELECT id, title, type, description, total_questions, total_sections, status, created_by, created_at, updated_at, metadata, audio_file_path FROM tracks WHERE id = ?", (track_id,)).fetchone()
        if not track:
            raise HTTPException(status_code=404, detail="Track not found")

        return {
            "id": track[0],
            "type": track[2],  # Exam type: listening, reading, writing
            "title": track[1],
            "description": track[3] or "",
            "total_questions": track[4] or 0,
            "total_sections": track[5] or 0,
            "status": track[6] or "draft",
            "created_by": track[7],
            "created_at": track[8],
            "updated_at": track[9],
            "metadata": track[10] or "{}",
            "audio_file_path": track[11] if len(track) > 11 else None,
            "tags": [],
            "source": "ai_import",  # Default to ai_import for newly created tracks
            "exam_details": None
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/tracks", dependencies=[Depends(admin_only)])
async def create_track(track_data: TrackCreateRequest):
    """
    Create a new track (admin only)

    Request body:
    {
        "title": "IELTS Listening Practice Test 1",
        "type": "listening",
        "description": "Practice test for students",
        "status": "draft"
    }
    """
    try:
        from database_factory import db
        import uuid

        # Generate track ID
        track_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        # Insert track into database
        db.execute("""
            INSERT INTO tracks (id, title, type, description, status, created_by, created_at, updated_at, total_questions, total_sections, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            track_id,
            track_data.title,
            track_data.type,
            track_data.description or "",
            track_data.status or "draft",
            "admin",  # Default creator
            now,
            now,
            0,  # Initial question count
            0,  # Initial section count
            "{}"  # Empty metadata
        ))
        db.commit()

        logger.info(f"✓ Created track {track_id}: {track_data.title} ({track_data.type})")

        # Return created track
        return {
            "id": track_id,
            "track_type": track_data.type,
            "title": track_data.title,
            "description": track_data.description or "",
            "status": track_data.status or "draft",
            "total_questions": 0,
            "total_sections": 0,
            "created_by": "admin",
            "created_at": now,
            "updated_at": now,
            "metadata": "{}",
            "tags": [],
            "source": "manual"
        }

    except Exception as e:
        logger.error(f"Error creating track: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/api/tracks/{track_id}", dependencies=[Depends(admin_only)])
async def update_track(
    track_id: str,
    update_data: TrackUpdateRequest,
):
    """Update track metadata (admin only)"""
    try:
        from database_factory import db

        # Check if track exists
        track = db.execute("SELECT * FROM tracks WHERE id = ?", (track_id,)).fetchone()
        if not track:
            raise HTTPException(status_code=404, detail="Track not found")

        # Build update
        update_fields = []
        params = []

        if update_data.title:
            update_fields.append("title = ?")
            params.append(update_data.title)
        if update_data.description:
            update_fields.append("description = ?")
            params.append(update_data.description)
        if update_data.status:
            update_fields.append("status = ?")
            params.append(update_data.status)
        if update_data.audio_file_path is not None:
            update_fields.append("audio_file_path = ?")
            params.append(update_data.audio_file_path)

        if update_fields:
            params.append(track_id)
            query = f"UPDATE tracks SET {', '.join(update_fields)} WHERE id = ?"
            db.execute(query, params)
            db.commit()

        return {"success": True, "message": "Track updated successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/api/tracks/{track_id}", dependencies=[Depends(admin_only)])
async def delete_track(track_id: str):
    """
    Delete track and all related sections and questions (hard delete, admin only)
    """
    try:
        from database_factory import db

        # Use the database service's delete_track method which handles cascade deletion
        result = db.delete_track(track_id)

        if not result['success']:
            raise HTTPException(status_code=400, detail=result.get('error', 'Failed to delete track'))

        return {"success": True, "message": "Track and all related data deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class SectionCreateRequest(BaseModel):
    """Create new section"""
    section_number: int
    title: str
    description: Optional[str] = ""


@router.post("/api/tracks/{track_id}/sections", dependencies=[Depends(admin_only)])
async def create_section(track_id: str, section_data: SectionCreateRequest):
    """
    Create a new section for a track

    Request body:
    {
        "section_number": 1,
        "title": "Listening Section 1",
        "description": "Questions 1-10"
    }
    """
    try:
        from database_factory import db
        import uuid

        # Check if track exists
        track = db.execute("SELECT * FROM tracks WHERE id = ?", (track_id,)).fetchone()
        if not track:
            raise HTTPException(status_code=404, detail="Track not found")

        # Generate section ID
        section_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        # Insert section into database
        db.execute("""
            INSERT INTO sections (id, track_id, section_number, title, description, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            section_id,
            track_id,
            section_data.section_number,
            section_data.title,
            section_data.description or "",
            now,
            now
        ))

        # Update track's section count
        db.execute("""
            UPDATE tracks
            SET total_sections = (SELECT COUNT(*) FROM sections WHERE track_id = ?),
                updated_at = ?
            WHERE id = ?
        """, (track_id, now, track_id,))

        db.commit()

        logger.info(f"✓ Created section {section_id} for track {track_id}")

        # Return created section
        return {
            "id": section_id,
            "track_id": track_id,
            "section_number": section_data.section_number,
            "title": section_data.title,
            "description": section_data.description or "",
            "created_at": now,
            "updated_at": now
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating section: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/tracks/{track_id}/sections", dependencies=[Depends(student_only)])
async def get_track_sections(track_id: str):
    """
    Get all sections for a track
    """
    try:
        from database_factory import db

        logger.info(f"🔍 Getting sections for track: {track_id}")

        # Get sections from database
        sections = db.execute("""
            SELECT id, track_id, section_number, title, description, question_count, duration_minutes, created_at, updated_at
            FROM sections
            WHERE track_id = ?
            ORDER BY section_number ASC
        """, (track_id,)).fetchall()

        logger.info(f"🔍 Query returned {len(sections)} rows")

        result = []
        for section in sections:
            logger.info(f"🔍 Processing section: {section[0]} - {section[3]}")
            result.append({
                "id": section[0],
                "track_id": section[1],
                "section_number": section[2],
                "title": section[3],
                "description": section[4] or "",
                "question_count": section[5] or 0,
                "duration_minutes": section[6] or 0,
                "created_at": section[7],
                "updated_at": section[8]
            })

        logger.info(f"✓ Retrieved {len(result)} sections for track {track_id}")
        return result

    except Exception as e:
        logger.error(f"Error getting track sections: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/tracks/{track_id}/upload-audio", dependencies=[Depends(admin_only)])
async def upload_audio_file(
    track_id: str,
    audio_file: UploadFile = File(...)
):
    """
    Upload audio file for a listening track
    Accepts: MP3, WAV, OGG formats
    Saves to: backend/static/audio/
    """
    try:
        # Validate file type
        allowed_extensions = ['.mp3', '.wav', '.ogg', '.m4a']
        file_ext = os.path.splitext(audio_file.filename)[1].lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
            )

        # Verify track exists
        with db.engine.connect() as conn:
            result = conn.execute(text("SELECT id, type FROM tracks WHERE id = :track_id"), {"track_id": track_id})
            track = result.fetchone()

        if not track:
            raise HTTPException(status_code=404, detail="Track not found")

        # Verify it's a listening track
        if track[1] != 'listening':
            raise HTTPException(
                status_code=400,
                detail="Audio files can only be uploaded for listening tracks"
            )

        # Create unique filename
        unique_filename = f"{track_id}_{uuid.uuid4().hex[:8]}{file_ext}"

        # Ensure audio directory exists
        audio_dir = os.path.join("backend", "static", "audio")
        os.makedirs(audio_dir, exist_ok=True)

        # Save file
        file_path = os.path.join(audio_dir, unique_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(audio_file.file, buffer)

        # Update track with audio file path (relative path for serving)
        relative_path = f"/static/audio/{unique_filename}"

        with db.engine.connect() as conn:
            conn.execute(
                text("UPDATE tracks SET audio_file_path = :path, updated_at = :updated_at WHERE id = :track_id"),
                {
                    "path": relative_path,
                    "updated_at": datetime.now().isoformat(),
                    "track_id": track_id
                }
            )
            conn.commit()

        logger.info(f"✓ Audio file uploaded for track {track_id}: {unique_filename}")

        return {
            "success": True,
            "message": "Audio file uploaded successfully",
            "audio_file_path": relative_path,
            "filename": unique_filename
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading audio file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Export router
def get_router():
    return router