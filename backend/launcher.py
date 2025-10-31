#!/usr/bin/env python3
"""
IELTS Platform Admin Server Launcher
Runs the FastAPI server directly with uvicorn and opens browser
"""

import os
import sys
import logging
import webbrowser
import time
import threading
from pathlib import Path

# Fix for windowed mode: redirect stdout/stderr if they're None
if sys.stdout is None or sys.stderr is None:
    import io
    sys.stdout = io.StringIO()
    sys.stderr = io.StringIO()

# Setup logging to file for debugging
log_file = Path.home() / 'IELTS_Admin_Server.log'
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file)
    ]
)
logger = logging.getLogger(__name__)

def open_browser_delayed():
    """Open browser after server starts"""
    try:
        # Wait for server to start
        time.sleep(3)
        logger.info("Opening browser to http://localhost:8000")
        webbrowser.open('http://localhost:8000')
    except Exception as e:
        logger.error(f"Error opening browser: {e}")

def main():
    try:
        logger.info("=" * 60)
        logger.info("Starting IELTS Platform Admin Server")
        logger.info("=" * 60)

        # Get the backend directory
        backend_dir = Path(__file__).parent
        logger.info(f"Backend directory: {backend_dir}")
        logger.info(f"Backend directory exists: {backend_dir.exists()}")
        logger.info(f"Backend directory contents: {list(backend_dir.glob('*'))[:10]}")

        # Change to backend directory
        os.chdir(backend_dir)
        logger.info(f"Changed to directory: {os.getcwd()}")

        # Add backend directory to Python path
        if str(backend_dir) not in sys.path:
            sys.path.insert(0, str(backend_dir))
            logger.info(f"Added {backend_dir} to sys.path")

        # Import server directly instead of using uvicorn string reference
        logger.info("Importing server module directly...")
        from server import app
        logger.info("Server module imported successfully")

        # Import and run uvicorn directly
        import uvicorn
        logger.info("Uvicorn imported successfully")

        # Start browser opening in background thread
        browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
        browser_thread.start()
        logger.info("Browser thread started")

        # Run the server with log_config=None to avoid formatter issues
        logger.info("Starting uvicorn server on 0.0.0.0:8000")
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            reload=False,
            log_config=None  # Disable uvicorn's logging config to avoid formatter issues
        )

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

if __name__ == '__main__':
    main()

