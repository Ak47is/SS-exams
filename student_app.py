"""
IELTS Platform Student Application
Supports both local SQLite and network PostgreSQL modes
"""

import os
import sys
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QMessageBox, 
                           QMenuBar, QMenu, QStatusBar, QLabel)
from PyQt5.QtCore import Qt, QTimer
from config import ClientConfig
from database_factory import db
from network_config_dialog import NetworkConfigDialog

class StudentWindow(QMainWindow):
    """Main student application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IELTS Platform - Student Portal")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize UI
        self.setup_ui()
        
        # Connect to database
        self.connect_database()
        
        # Setup connection monitoring
        self.setup_connection_monitor()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Add menu bar
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        network_config_action = file_menu.addAction("Network Configuration")
        network_config_action.triggered.connect(self.show_network_config)
        file_menu.addSeparator()
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)
        
        # Status bar
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # Connection status label
        self.conn_status_label = QLabel()
        self.statusbar.addPermanentWidget(self.conn_status_label)
        self.update_connection_status()
    
    def connect_database(self):
        """Connect to the appropriate database"""
        try:
            if ClientConfig.NETWORK_MODE:
                # Connect to PostgreSQL
                status = db.connect_postgresql(
                    ClientConfig.DATABASE_URL,
                    pool_size=ClientConfig.POOL_SIZE,
                    max_retries=ClientConfig.MAX_RETRIES
                )
            else:
                # Connect to SQLite
                status = db.connect_sqlite(ClientConfig.DATABASE_FILE)
            
            if not status:
                QMessageBox.critical(self, "Connection Error", 
                    "Failed to connect to database. Check configuration.")
                sys.exit(1)
                
            # Update connection status
            self.update_connection_status()
        
        except Exception as e:
            QMessageBox.critical(self, "Connection Error", 
                f"Database connection failed: {str(e)}")
            sys.exit(1)
    
    def setup_connection_monitor(self):
        """Setup periodic connection monitoring"""
        self.conn_monitor = QTimer()
        self.conn_monitor.timeout.connect(self.check_connection)
        self.conn_monitor.start(30000)  # Check every 30 seconds
    
    def check_connection(self):
        """Check database connection status"""
        try:
            if db.check_connection():
                self.update_connection_status(True)
            else:
                self.update_connection_status(False)
                self.attempt_reconnect()
        except:
            self.update_connection_status(False)
            self.attempt_reconnect()
    
    def update_connection_status(self):
        """Update the connection status display"""
        try:
            connected = db.check_connection()
            if connected:
                self.conn_status_label.setText("Connected")
                self.conn_status_label.setStyleSheet("color: green")
            else:
                self.conn_status_label.setText("Disconnected")
                self.conn_status_label.setStyleSheet("color: red")
        except:
            self.conn_status_label.setText("Disconnected")
            self.conn_status_label.setStyleSheet("color: red")
    
    def attempt_reconnect(self):
        """Attempt to reconnect to the database"""
        try:
            if ClientConfig.NETWORK_MODE:
                status = db.connect_postgresql(
                    ClientConfig.DATABASE_URL,
                    pool_size=ClientConfig.POOL_SIZE,
                    max_retries=ClientConfig.MAX_RETRIES
                )
            else:
                status = db.connect_sqlite(ClientConfig.DATABASE_FILE)
                
            if status:
                self.update_connection_status()
        except:
            pass  # Failed to reconnect, will try again next cycle
    
    def show_network_config(self):
        """Show the network configuration dialog"""
        dialog = NetworkConfigDialog(self)
        if dialog.exec_() == NetworkConfigDialog.Accepted:
            # Reconnect with new configuration
            self.connect_database()

def main():
    """Main entry point"""
    try:
        # Initialize configuration
        ClientConfig.initialize()
        
        # Create application
        app = QApplication(sys.argv)
        app.setStyle('Fusion')  # Use Fusion style for consistent look
        
        # Create and show main window
        window = StudentWindow()
        window.show()
        
        # Run application
        return app.exec_()
        
    except Exception as e:
        # Show error dialog for any unhandled exceptions
        app = QApplication(sys.argv)
        QMessageBox.critical(None, "Fatal Error", 
            f"Application failed to start: {str(e)}")
        return 1

if __name__ == '__main__':
    sys.exit(main())