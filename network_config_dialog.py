"""
Network Configuration Dialog for IELTS Platform
Allows users to configure PostgreSQL server connection settings
"""

from PyQt5.QtWidgets import (QDialog, QFormLayout, QLineEdit, 
                           QPushButton, QSpinBox, QMessageBox)
from PyQt5.QtCore import Qt
import socket
from config import ClientConfig

class NetworkConfigDialog(QDialog):
    """Dialog for configuring network connection settings"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Network Configuration")
        self.setModal(True)
        self.setup_ui()
        self.load_current_config()
    
    def setup_ui(self):
        """Setup the dialog UI components"""
        layout = QFormLayout(self)
        
        # Server hostname/IP
        self.host_edit = QLineEdit()
        layout.addRow("Server Host:", self.host_edit)
        
        # Port number
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(5432)  # Default PostgreSQL port
        layout.addRow("Port:", self.port_spin)
        
        # Database name
        self.database_edit = QLineEdit()
        layout.addRow("Database:", self.database_edit)
        
        # Username
        self.username_edit = QLineEdit()
        layout.addRow("Username:", self.username_edit)
        
        # Password
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        layout.addRow("Password:", self.password_edit)
        
        # Buttons
        self.test_btn = QPushButton("Test Connection")
        self.test_btn.clicked.connect(self.test_connection)
        layout.addRow(self.test_btn)
        
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.save_config)
        layout.addRow(self.save_btn)
    
    def load_current_config(self):
        """Load current configuration values"""
        try:
            self.host_edit.setText(ClientConfig.DB_HOST)
            self.port_spin.setValue(int(ClientConfig.DB_PORT))
            self.database_edit.setText(ClientConfig.DB_NAME)
            self.username_edit.setText(ClientConfig.DB_USER)
            # Don't load password for security
        except:
            # Use defaults if config not available
            self.host_edit.setText("localhost")
            self.port_spin.setValue(5432)
            self.database_edit.setText("ielts_platform")
            self.username_edit.setText("ielts_user")
    
    def test_connection(self):
        """Test the database connection with current settings"""
        host = self.host_edit.text()
        port = self.port_spin.value()
        
        # First test if we can reach the host
        try:
            sock = socket.create_connection((host, port), timeout=5)
            sock.close()
            
            # Now test database connection
            from database_factory import db
            status = db.test_connection(
                host=host,
                port=port,
                database=self.database_edit.text(),
                user=self.username_edit.text(),
                password=self.password_edit.text()
            )
            
            if status:
                QMessageBox.information(self, "Success", 
                    "Successfully connected to database server!")
            else:
                QMessageBox.warning(self, "Connection Failed",
                    "Could not connect to database. Check credentials.")
                
        except Exception as e:
            QMessageBox.critical(self, "Connection Error",
                f"Failed to connect to server: {str(e)}")
    
    def save_config(self):
        """Save the configuration"""
        try:
            # Update configuration
            ClientConfig.DB_HOST = self.host_edit.text()
            ClientConfig.DB_PORT = str(self.port_spin.value())
            ClientConfig.DB_NAME = self.database_edit.text()
            ClientConfig.DB_USER = self.username_edit.text()
            if self.password_edit.text():
                ClientConfig.DB_PASSWORD = self.password_edit.text()
            
            # Save to config file
            ClientConfig.save()
            
            QMessageBox.information(self, "Success",
                "Configuration saved successfully!")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error",
                f"Failed to save configuration: {str(e)}")