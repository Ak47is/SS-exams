"""
Concurrency tests for database operations
Tests concurrent access and connection pooling
"""

import pytest
import threading
import time
from sqlalchemy.exc import SQLAlchemyError
from concurrent.futures import ThreadPoolExecutor, as_completed

def test_concurrent_connections(db_connection, test_postgresql):
    """Test concurrent database connections"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Concurrency tests require network mode")
    
    def worker():
        """Worker function for concurrent testing"""
        try:
            with db_connection.engine.connect() as conn:
                # Simulate some work
                time.sleep(0.1)
                return conn.execute("SELECT 1").scalar() == 1
        except SQLAlchemyError:
            return False
    
    # Test with multiple concurrent connections
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(worker) for _ in range(20)]
        results = [future.result() for future in as_completed(futures)]
    
    # Verify all connections succeeded
    assert all(results)
    assert len(results) == 20

def test_connection_pool_exhaustion(db_connection, test_postgresql):
    """Test behavior when connection pool is exhausted"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Pool exhaustion only applicable in network mode")
    
    # Configure small pool
    db_connection.connect_postgresql(
        test_postgresql.DATABASE_URL,
        pool_size=2,
        max_retries=1
    )
    
    def hold_connection(duration):
        """Hold a connection for specified duration"""
        try:
            conn = db_connection.engine.connect()
            conn.execute("SELECT 1")
            time.sleep(duration)
            conn.close()
            return True
        except SQLAlchemyError:
            return False
    
    # Start multiple long-running connections
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(hold_connection, 2)  # Hold each connection for 2 seconds
            for _ in range(10)
        ]
        results = [future.result() for future in as_completed(futures)]
    
    # Some connections should fail due to pool exhaustion
    assert not all(results)

def test_concurrent_queries(db_connection, test_postgresql):
    """Test concurrent query execution"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Concurrent queries test requires network mode")
    
    def execute_queries():
        """Execute a batch of queries"""
        try:
            with db_connection.engine.connect() as conn:
                # Execute multiple queries
                results = []
                for i in range(5):
                    result = conn.execute(f"SELECT {i}").scalar()
                    results.append(result == i)
                    time.sleep(0.1)  # Simulate work
                return all(results)
        except SQLAlchemyError:
            return False
    
    # Run concurrent query batches
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(execute_queries) for _ in range(10)]
        results = [future.result() for future in as_completed(futures)]
    
    # All query batches should succeed
    assert all(results)

def test_deadlock_prevention(db_connection, test_postgresql):
    """Test deadlock prevention in concurrent transactions"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Deadlock testing requires network mode")
    
    def transaction_worker(items):
        """Worker function that updates items in a specific order"""
        try:
            with db_connection.engine.connect() as conn:
                # Start transaction
                trans = conn.begin()
                try:
                    for item in items:
                        # Simulate update with delay
                        conn.execute(f"SELECT pg_sleep(0.1); SELECT {item}")
                    trans.commit()
                    return True
                except:
                    trans.rollback()
                    return False
        except SQLAlchemyError:
            return False
    
    # Create workers that access items in different orders
    worker1_items = [1, 2, 3]
    worker2_items = [3, 2, 1]
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        future1 = executor.submit(transaction_worker, worker1_items)
        future2 = executor.submit(transaction_worker, worker2_items)
        
        results = [future1.result(), future2.result()]
    
    # At least one transaction should succeed
    assert any(results)

def test_concurrent_client_operations(db_connection, test_postgresql):
    """Test concurrent operations from multiple clients"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Multi-client testing requires network mode")
    
    def client_worker(client_id):
        """Simulate client operations"""
        try:
            with db_connection.engine.connect() as conn:
                # Simulate typical client operations
                operations = [
                    f"SELECT 1 FROM pg_sleep(0.1) -- Client {client_id} Op 1",
                    f"SELECT 2 FROM pg_sleep(0.1) -- Client {client_id} Op 2",
                    f"SELECT 3 FROM pg_sleep(0.1) -- Client {client_id} Op 3"
                ]
                
                results = []
                for op in operations:
                    result = conn.execute(op).scalar()
                    results.append(result is not None)
                return all(results)
        except SQLAlchemyError:
            return False
    
    # Simulate multiple clients
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(client_worker, i) for i in range(10)]
        results = [future.result() for future in as_completed(futures)]
    
    # All client operations should complete successfully
    assert all(results)