"""
Integration tests for network functionality
Tests network mode features and connection handling
"""

import pytest
from PyQt5.QtWidgets import QApplication, QDialog
from network_config_dialog import NetworkConfigDialog
from config import ClientConfig

@pytest.fixture
def app():
    """Create QApplication instance"""
    return QApplication([])

def test_network_config_dialog(app, test_postgresql):
    """Test network configuration dialog"""
    dialog = NetworkConfigDialog()
    
    # Test loading current config
    assert dialog.host_edit.text() == test_postgresql.DB_HOST
    assert str(dialog.port_spin.value()) == test_postgresql.DB_PORT
    assert dialog.database_edit.text() == test_postgresql.DB_NAME
    assert dialog.username_edit.text() == test_postgresql.DB_USER
    
    # Test setting new values
    new_config = {
        'host': 'testhost',
        'port': 5433,
        'database': 'testdb',
        'user': 'testuser',
        'password': 'testpass'
    }
    
    dialog.host_edit.setText(new_config['host'])
    dialog.port_spin.setValue(new_config['port'])
    dialog.database_edit.setText(new_config['database'])
    dialog.username_edit.setText(new_config['user'])
    dialog.password_edit.setText(new_config['password'])
    
    # Test connection test (should fail with fake values)
    assert not dialog.test_connection()

def test_network_mode_switching(db_connection, test_config):
    """Test switching between network and local modes"""
    # Start in network mode
    ClientConfig.NETWORK_MODE = True
    assert ClientConfig.NETWORK_MODE
    
    # Switch to local mode
    ClientConfig.NETWORK_MODE = False
    status = db_connection.connect_sqlite(test_config.DATABASE_FILE)
    assert status
    assert not ClientConfig.NETWORK_MODE
    
    # Verify connection works
    assert db_connection.check_connection()

def test_connection_monitoring(app, db_connection):
    """Test connection status monitoring"""
    from admin_app import AdminWindow
    
    # Create window
    window = AdminWindow()
    
    # Test initial connection status
    assert window.conn_status_label.text() == "Connected"
    
    # Test connection loss detection
    db_connection.engine.dispose()
    window.check_connection()
    assert window.conn_status_label.text() == "Disconnected"
    
    # Test auto-reconnect
    window.attempt_reconnect()
    assert window.conn_status_label.text() == "Connected"

def test_multi_client_connections(db_connection, test_postgresql):
    """Test multiple client connections"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Multiple clients only testable in network mode")
    
    from admin_app import AdminWindow
    from teacher_app import TeacherWindow
    from student_app import StudentWindow
    
    # Create multiple client windows
    admin = AdminWindow()
    teacher = TeacherWindow()
    student = StudentWindow()
    
    # Verify all clients connected
    assert admin.conn_status_label.text() == "Connected"
    assert teacher.conn_status_label.text() == "Connected"
    assert student.conn_status_label.text() == "Connected"
    
    # Test database access from each client
    clients = [admin, teacher, student]
    for client in clients:
        try:
            with db_connection.engine.connect() as conn:
                result = conn.execute("SELECT 1").scalar()
                assert result == 1
        except:
            pytest.fail(f"Database access failed for {client.__class__.__name__}")

def test_connection_recovery(db_connection, test_postgresql):
    """Test connection recovery after network interruption"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Recovery only testable in network mode")
    
    from admin_app import AdminWindow
    window = AdminWindow()
    
    # Verify initial connection
    assert window.conn_status_label.text() == "Connected"
    
    # Simulate network interruption
    db_connection.engine.dispose()
    window.check_connection()
    assert window.conn_status_label.text() == "Disconnected"
    
    # Test automatic recovery
    window.attempt_reconnect()
    assert window.conn_status_label.text() == "Connected"
    
    # Verify connection is functional
    with db_connection.engine.connect() as conn:
        result = conn.execute("SELECT 1").scalar()
        assert result == 1