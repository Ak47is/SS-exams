"""
Exam Image Service - Folder-based image storage for 100% local system
Stores images in exam-specific folders for easy management and backup
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import uuid
import json

logger = logging.getLogger(__name__)

class ExamImageService:
    """Manages image storage in exam-specific folders"""
    
    def __init__(self, base_data_dir: str = None):
        """Initialize with base data directory"""
        if base_data_dir is None:
            base_data_dir = Path(__file__).parent / "data"
        
        self.base_data_dir = Path(base_data_dir)
        self.exams_dir = self.base_data_dir / "exams"
        self.exams_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Exam image service initialized at {self.exams_dir}")
    
    def get_exam_folder(self, exam_id: str) -> Path:
        """Get or create exam folder"""
        exam_folder = self.exams_dir / exam_id
        exam_folder.mkdir(parents=True, exist_ok=True)
        return exam_folder
    
    def get_images_folder(self, exam_id: str) -> Path:
        """Get or create images folder for exam"""
        images_folder = self.get_exam_folder(exam_id) / "images"
        images_folder.mkdir(parents=True, exist_ok=True)
        return images_folder
    
    def save_image(self, exam_id: str, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Save image to exam-specific folder
        
        Args:
            exam_id: Exam/Track ID
            file_content: Image file bytes
            filename: Original filename
            
        Returns:
            {
                'success': bool,
                'image_id': str,  # UUID for the image
                'filename': str,  # Saved filename
                'relative_path': str,  # Path relative to exam folder (e.g., 'images/uuid.jpg')
                'size': int,  # File size in bytes
                'error': str  # Error message if failed
            }
        """
        try:
            # Validate file size
            max_size = 5 * 1024 * 1024  # 5MB
            if len(file_content) > max_size:
                return {
                    'success': False,
                    'error': f'File too large. Maximum size is 5MB. Got: {len(file_content) / 1024 / 1024:.2f}MB'
                }
            
            if len(file_content) < 1024:
                return {
                    'success': False,
                    'error': 'File too small. Minimum size is 1KB'
                }
            
            # Get file extension
            file_ext = Path(filename).suffix.lower()
            if not file_ext:
                file_ext = '.jpg'
            
            # Generate unique image ID
            image_id = str(uuid.uuid4())
            saved_filename = f"{image_id}{file_ext}"
            
            # Get images folder
            images_folder = self.get_images_folder(exam_id)
            file_path = images_folder / saved_filename
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"✓ Image saved: {exam_id}/images/{saved_filename} ({len(file_content) / 1024:.2f}KB)")
            
            return {
                'success': True,
                'image_id': image_id,
                'filename': saved_filename,
                'relative_path': f'images/{saved_filename}',
                'size': len(file_content)
            }
        
        except Exception as e:
            logger.error(f"Error saving image: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_image_path(self, exam_id: str, relative_path: str) -> Optional[Path]:
        """Get full path to image file"""
        exam_folder = self.get_exam_folder(exam_id)
        image_path = exam_folder / relative_path
        
        # Security check: ensure path is within exam folder
        try:
            image_path.resolve().relative_to(exam_folder.resolve())
        except ValueError:
            logger.warning(f"Security: Attempted access outside exam folder: {image_path}")
            return None
        
        if image_path.exists() and image_path.is_file():
            return image_path
        
        return None
    
    def delete_image(self, exam_id: str, relative_path: str) -> Dict[str, Any]:
        """Delete image from exam folder"""
        try:
            image_path = self.get_image_path(exam_id, relative_path)
            if not image_path:
                return {'success': False, 'error': 'Image not found'}
            
            image_path.unlink()
            logger.info(f"✓ Image deleted: {exam_id}/{relative_path}")
            return {'success': True}
        
        except Exception as e:
            logger.error(f"Error deleting image: {e}")
            return {'success': False, 'error': str(e)}
    
    def list_exam_images(self, exam_id: str) -> Dict[str, Any]:
        """List all images in exam folder"""
        try:
            images_folder = self.get_images_folder(exam_id)
            images = []
            
            for image_file in images_folder.glob('*'):
                if image_file.is_file():
                    relative_path = f"images/{image_file.name}"
                    images.append({
                        'filename': image_file.name,
                        'relative_path': relative_path,
                        'size': image_file.stat().st_size,
                        'created_at': image_file.stat().st_ctime
                    })
            
            return {
                'success': True,
                'exam_id': exam_id,
                'images': images,
                'total': len(images)
            }
        
        except Exception as e:
            logger.error(f"Error listing images: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_exam_structure(self, exam_id: str) -> Dict[str, Any]:
        """Get complete exam folder structure"""
        try:
            exam_folder = self.get_exam_folder(exam_id)
            structure = {
                'exam_id': exam_id,
                'exam_folder': str(exam_folder),
                'images': self.list_exam_images(exam_id),
                'questions_file': str(exam_folder / 'questions.json'),
                'submissions_folder': str(exam_folder / 'submissions')
            }
            return structure
        
        except Exception as e:
            logger.error(f"Error getting exam structure: {e}")
            return {'error': str(e)}

