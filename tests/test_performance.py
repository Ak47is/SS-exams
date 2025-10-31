"""
Performance tests for database operations
Tests response times and resource usage
"""

import pytest
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

def measure_execution_time(func):
    """Decorator to measure function execution time"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        return result, (end_time - start_time)
    return wrapper

def test_query_performance(db_connection):
    """Test basic query performance"""
    @measure_execution_time
    def execute_query():
        with db_connection.engine.connect() as conn:
            return conn.execute("SELECT 1").scalar()
    
    # Execute multiple queries and measure times
    times = []
    for _ in range(100):
        _, execution_time = execute_query()
        times.append(execution_time)
    
    # Calculate statistics
    avg_time = statistics.mean(times)
    max_time = max(times)
    
    # Assert reasonable performance
    assert avg_time < 0.01  # Average query should take less than 10ms
    assert max_time < 0.1   # No query should take more than 100ms

def test_connection_pool_performance(db_connection, test_postgresql):
    """Test connection pool performance"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Pool performance only testable in network mode")
    
    @measure_execution_time
    def get_and_return_connection():
        conn = db_connection.engine.connect()
        conn.execute("SELECT 1")
        conn.close()
        return True
    
    # Test connection acquisition times
    times = []
    for _ in range(50):
        _, execution_time = get_and_return_connection()
        times.append(execution_time)
    
    # Calculate statistics
    avg_time = statistics.mean(times)
    
    # Connection pooling should make this fast
    assert avg_time < 0.05  # Should take less than 50ms on average

def test_concurrent_performance(db_connection, test_postgresql):
    """Test performance under concurrent load"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Concurrent performance only testable in network mode")
    
    @measure_execution_time
    def concurrent_worker():
        with db_connection.engine.connect() as conn:
            # Simulate typical workload
            for i in range(5):
                conn.execute(f"SELECT pg_sleep(0.1); SELECT {i}")
            return True
    
    # Test with different numbers of concurrent clients
    concurrent_clients = [5, 10, 20]
    results = {}
    
    for num_clients in concurrent_clients:
        times = []
        with ThreadPoolExecutor(max_workers=num_clients) as executor:
            futures = [executor.submit(concurrent_worker) for _ in range(num_clients)]
            for future in as_completed(futures):
                _, execution_time = future.result()
                times.append(execution_time)
        
        results[num_clients] = {
            'avg_time': statistics.mean(times),
            'max_time': max(times)
        }
    
    # Verify performance scales reasonably
    # Each 2x increase in clients should result in less than 3x slowdown
    for i in range(len(concurrent_clients)-1):
        clients_ratio = concurrent_clients[i+1] / concurrent_clients[i]
        time_ratio = results[concurrent_clients[i+1]]['avg_time'] / results[concurrent_clients[i]]['avg_time']
        assert time_ratio < clients_ratio * 1.5

def test_network_latency(db_connection, test_postgresql):
    """Test network operation latency"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Network latency only testable in network mode")
    
    @measure_execution_time
    def measure_roundtrip():
        with db_connection.engine.connect() as conn:
            return conn.execute("SELECT 1").scalar()
    
    # Measure network roundtrip times
    times = []
    for _ in range(100):
        _, execution_time = measure_roundtrip()
        times.append(execution_time)
    
    # Calculate statistics
    avg_time = statistics.mean(times)
    percentile_95 = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    # Assert reasonable network performance
    assert avg_time < 0.02      # Average roundtrip under 20ms
    assert percentile_95 < 0.05 # 95% of requests under 50ms

def test_resource_usage(db_connection, test_postgresql):
    """Test resource usage under load"""
    if not test_postgresql.NETWORK_MODE:
        pytest.skip("Resource usage only testable in network mode")
    
    import psutil
    import os
    
    def monitor_resources():
        process = psutil.Process(os.getpid())
        return {
            'cpu_percent': process.cpu_percent(),
            'memory_mb': process.memory_info().rss / 1024 / 1024
        }
    
    # Measure baseline
    baseline = monitor_resources()
    time.sleep(0.1)  # Let CPU usage stabilize
    
    # Generate load
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = []
        for _ in range(50):
            futures.append(executor.submit(
                lambda: db_connection.engine.connect().execute("SELECT 1").scalar()
            ))
        
        # Wait for completion
        [f.result() for f in futures]
    
    # Measure under load
    under_load = monitor_resources()
    
    # Assert reasonable resource usage
    cpu_increase = under_load['cpu_percent'] - baseline['cpu_percent']
    memory_increase = under_load['memory_mb'] - baseline['memory_mb']
    
    assert cpu_increase < 50  # CPU usage shouldn't spike too high
    assert memory_increase < 100  # Memory increase should be reasonable