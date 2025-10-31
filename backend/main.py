"""
Main FastAPI application entry point
Handles PostgreSQL connection and API routes
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from track_service import get_router
from database_factory import db
import os
import logging
from urllib.parse import urlparse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_database_url():
    """Get DATABASE_URL from environment"""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise ValueError(
            "DATABASE_URL not set. Set the environment variable DATABASE_URL to a PostgreSQL URL like:\n"
            "postgresql://user:password@localhost:5432/yourdb"
        )
    return database_url

@app.on_event("startup")
def startup_event():
    """Initialize database connection on startup"""
    logger.info("Connecting to PostgreSQL...")
    db_url = get_database_url()
    
    # Connect to PostgreSQL using DatabaseFactory
    if not db.connect_postgresql(db_url):
        raise RuntimeError("Failed to connect to PostgreSQL using DATABASE_URL")
        
    logger.info("Database connection established")

# Include routers
app.include_router(get_router())