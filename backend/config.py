"""
Configuration manager for the IELTS Platform
Handles all application settings and environment variables
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class ConfigurationManager:
    """Manages all application configuration settings"""
    
    # Base Paths
    if getattr(sys, 'frozen', False):
        # Running as compiled EXE
        BASE_DIR = Path(os.getcwd())
    else:
        # Running as script
        BASE_DIR = Path(__file__).parent.parent
    
    # Data Directories
    APP_DATA_DIR = Path(os.getenv('APPDATA')) / 'IELTS-Platform'
    DATA_DIR = APP_DATA_DIR / 'data'
    UPLOAD_DIR = APP_DATA_DIR / 'uploads'
    LOG_DIR = APP_DATA_DIR / 'logs'
    
    # Ensure directories exist
    for directory in [APP_DATA_DIR, DATA_DIR, UPLOAD_DIR, LOG_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
    
    # Network Configuration
    NETWORK_MODE = os.getenv('NETWORK_MODE', 'false').lower() == 'true'
    HOST = os.getenv('HOST', '127.0.0.1' if not NETWORK_MODE else '0.0.0.0')
    PORT = int(os.getenv('PORT', '8000'))
    
    # Database Configuration
    DB_CONFIG = {
        'POSTGRES_HOST': os.getenv('POSTGRES_HOST', 'localhost'),
        'POSTGRES_PORT': int(os.getenv('POSTGRES_PORT', '5432')),
        'POSTGRES_DB': os.getenv('POSTGRES_DB', 'ielts_db'),
        'POSTGRES_USER': os.getenv('POSTGRES_USER', 'ielts_user'),
        'POSTGRES_PASSWORD': os.getenv('POSTGRES_PASSWORD', 'ielts_password_123'),
    }
    
    # Connection Pool Settings
    POOL_CONFIG = {
        'POOL_SIZE': int(os.getenv('DB_POOL_SIZE', '20')),
        'MAX_OVERFLOW': int(os.getenv('DB_MAX_OVERFLOW', '40')),
        'POOL_TIMEOUT': int(os.getenv('DB_POOL_TIMEOUT', '30')),
        'POOL_RECYCLE': int(os.getenv('DB_POOL_RECYCLE', '3600')),
    }
    
    # Security Settings
    JWT_SECRET = os.getenv('JWT_SECRET', 'your-secret-key-here')
    JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
    
    # CORS Settings
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '').split(',') if os.getenv('CORS_ORIGINS') else ["*"]
    
    # Upload Settings
    UPLOAD_MAX_SIZE = int(os.getenv('UPLOAD_MAX_SIZE', '10485760'))  # 10MB
    ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png'}
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = LOG_DIR / 'app.log'
    
    @classmethod
    def setup_logging(cls) -> None:
        """Configure logging for the application"""
        logging.basicConfig(
            level=getattr(logging, cls.LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(cls.LOG_FILE),
                logging.StreamHandler()
            ]
        )
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get the appropriate database URL based on mode"""
        if cls.NETWORK_MODE:
            return (f"postgresql://{cls.DB_CONFIG['POSTGRES_USER']}:"
                   f"{cls.DB_CONFIG['POSTGRES_PASSWORD']}@"
                   f"{cls.DB_CONFIG['POSTGRES_HOST']}:"
                   f"{cls.DB_CONFIG['POSTGRES_PORT']}/"
                   f"{cls.DB_CONFIG['POSTGRES_DB']}")
        return f"sqlite:///{cls.DATA_DIR}/ielts.db"
    
    @classmethod
    def get_upload_path(cls, filename: str) -> Path:
        """Get the full path for an uploaded file"""
        return cls.UPLOAD_DIR / filename
    
    @classmethod
    def is_allowed_file(cls, filename: str) -> bool:
        """Check if a filename has an allowed extension"""
        return Path(filename).suffix.lower() in cls.ALLOWED_EXTENSIONS
    
    @classmethod
    def get_config_summary(cls) -> Dict[str, Any]:
        """Get a summary of the current configuration"""
        return {
            'network_mode': cls.NETWORK_MODE,
            'host': cls.HOST,
            'port': cls.PORT,
            'database_url': cls.get_database_url(),
            'upload_dir': str(cls.UPLOAD_DIR),
            'log_file': str(cls.LOG_FILE),
            'cors_origins': cls.CORS_ORIGINS,
        }
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate the current configuration"""
        try:
            # Check critical directories
            for directory in [cls.APP_DATA_DIR, cls.DATA_DIR, cls.UPLOAD_DIR, cls.LOG_DIR]:
                if not directory.exists():
                    logging.error(f"Directory not found: {directory}")
                    return False
            
            # Validate database configuration
            if cls.NETWORK_MODE:
                required_db_vars = ['POSTGRES_HOST', 'POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD']
                for var in required_db_vars:
                    if not cls.DB_CONFIG.get(var):
                        logging.error(f"Missing required database configuration: {var}")
                        return False
            
            # Validate JWT configuration
            if cls.JWT_SECRET == 'your-secret-key-here':
                logging.warning("Using default JWT secret key - please change in production")
            
            # Validate CORS configuration
            if not cls.CORS_ORIGINS:
                logging.warning("No CORS origins specified - allowing all origins")
            
            return True
            
        except Exception as e:
            logging.error(f"Configuration validation failed: {e}")
            return False

# Initialize logging
ConfigurationManager.setup_logging()

# Validate configuration
if not ConfigurationManager.validate_config():
    logging.error("Invalid configuration - please check your settings")
    sys.exit(1)

# Log configuration summary
logging.info("Configuration loaded successfully")
logging.debug(f"Config summary: {ConfigurationManager.get_config_summary()}")

# Export configuration
config = ConfigurationManager