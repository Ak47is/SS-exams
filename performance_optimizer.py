"""
Performance Optimization Module
Implements caching, query optimization, and connection pool tuning
"""

from sqlalchemy import create_engine, text, event
from sqlalchemy.orm import sessionmaker, scoped_session
from functools import lru_cache
import redis
import logging
import time
from threading import Lock
import json
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PerformanceOptimizer:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize the performance optimizer"""
        self.db_config = db_config
        
        # Initialize Redis connection for caching
        self.redis_client = redis.Redis(
            host='localhost',
            port=6379,
            db=0,
            decode_responses=True
        )
        
        # Configure database engine with optimized pool
        self.engine = create_engine(
            f"postgresql://{db_config['user']}:{db_config['password']}@"
            f"{db_config['host']}:{db_config['port']}/{db_config['database']}",
            pool_size=20,  # Optimal for concurrent users
            max_overflow=40,  # Allow burst capacity
            pool_timeout=30,  # Connection timeout
            pool_recycle=1800,  # Recycle connections every 30 minutes
            echo=False  # Set to True for query logging
        )
        
        # Create session factory
        self.Session = scoped_session(sessionmaker(bind=self.engine))
        
        # Query cache
        self._query_cache: Dict[str, Any] = {}
        self._cache_lock = Lock()
        
        # Register event listeners
        self._register_events()
        
    def _register_events(self):
        """Register database event listeners for monitoring"""
        @event.listens_for(self.engine, 'before_cursor_execute')
        def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            conn.info.setdefault('query_start_time', []).append(time.time())
            
        @event.listens_for(self.engine, 'after_cursor_execute')
        def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            total_time = time.time() - conn.info['query_start_time'].pop()
            if total_time > 1.0:  # Log slow queries (>1 second)
                logger.warning(f"Slow query detected ({total_time:.2f}s): {statement}")
                
    @lru_cache(maxsize=100)
    def get_cached_value(self, key: str) -> Optional[Any]:
        """Get value from cache with LRU strategy"""
        try:
            return self.redis_client.get(key)
        except redis.RedisError as e:
            logger.error(f"Redis error: {e}")
            # Fallback to in-memory cache
            with self._cache_lock:
                return self._query_cache.get(key)
                
    def set_cached_value(self, key: str, value: Any, expire: int = 300) -> None:
        """Set value in cache with expiration"""
        try:
            self.redis_client.setex(key, expire, json.dumps(value))
        except redis.RedisError as e:
            logger.error(f"Redis error: {e}")
            # Fallback to in-memory cache
            with self._cache_lock:
                self._query_cache[key] = value
                
    def clear_cache(self, pattern: str = "*") -> None:
        """Clear cache entries matching pattern"""
        try:
            for key in self.redis_client.scan_iter(pattern):
                self.redis_client.delete(key)
        except redis.RedisError as e:
            logger.error(f"Redis error: {e}")
            # Clear in-memory cache
            with self._cache_lock:
                self._query_cache.clear()
                
    def optimize_query(self, query: str) -> str:
        """Optimize SQL query for better performance"""
        # Add query hints for the PostgreSQL optimizer
        if "SELECT" in query.upper():
            # Add parallel query hint if beneficial
            if "JOIN" in query.upper():
                query = f"/*+ PARALLEL(4) */ {query}"
            # Add index hints where appropriate
            if "WHERE" in query.upper():
                query = query.replace("WHERE", "/*+ INDEX(table_name idx_name) */ WHERE")
        return query
        
    def get_slow_queries(self) -> List[Dict[str, Any]]:
        """Get list of slow queries for analysis"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT query, calls, total_time, mean_time,
                           rows, shared_blks_hit, shared_blks_read
                    FROM pg_stat_statements
                    WHERE mean_time > 1000  -- queries taking > 1 second
                    ORDER BY mean_time DESC
                    LIMIT 10
                """))
                return [dict(row) for row in result]
        except Exception as e:
            logger.error(f"Failed to get slow queries: {e}")
            return []
            
    def analyze_table_stats(self) -> Dict[str, Any]:
        """Analyze table statistics for optimization"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT schemaname, relname, seq_scan, seq_tup_read,
                           idx_scan, idx_tup_fetch, n_live_tup, n_dead_tup
                    FROM pg_stat_user_tables
                    ORDER BY n_live_tup DESC
                """))
                return {row.relname: dict(row) for row in result}
        except Exception as e:
            logger.error(f"Failed to analyze table stats: {e}")
            return {}
            
    def optimize_tables(self) -> None:
        """Perform table optimization tasks"""
        try:
            with self.engine.connect() as conn:
                # Analyze tables for better query planning
                conn.execute(text("ANALYZE VERBOSE"))
                
                # Update table statistics
                conn.execute(text("VACUUM ANALYZE"))
                
                # Rebuild indices if needed
                result = conn.execute(text("""
                    SELECT schemaname, tablename, indexname, 
                           pg_size_pretty(pg_relation_size(indexrelid)) as index_size
                    FROM pg_stat_user_indexes
                    WHERE idx_scan = 0
                    AND pg_relation_size(indexrelid) > 100000
                """))
                
                for row in result:
                    logger.info(f"Rebuilding unused index: {row.indexname}")
                    conn.execute(text(f"REINDEX INDEX {row.indexname}"))
                    
        except Exception as e:
            logger.error(f"Failed to optimize tables: {e}")
            
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get database connection statistics"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT state, count(*) as count
                    FROM pg_stat_activity
                    GROUP BY state
                """))
                return dict(result.fetchall())
        except Exception as e:
            logger.error(f"Failed to get connection stats: {e}")
            return {}
            
    def optimize_connection_pool(self) -> None:
        """Optimize connection pool based on usage patterns"""
        stats = self.get_connection_stats()
        active_connections = stats.get('active', 0)
        
        # Adjust pool size based on active connections
        if active_connections > self.engine.pool.size:
            new_size = min(active_connections + 10, 50)  # Max 50 connections
            self.engine.pool.size = new_size
            logger.info(f"Adjusted pool size to {new_size}")
            
    @lru_cache(maxsize=1000)
    def cached_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """Execute query with caching"""
        cache_key = f"query:{query}:{str(params)}"
        
        # Try to get from cache
        cached_result = self.get_cached_value(cache_key)
        if cached_result:
            return json.loads(cached_result)
            
        # Execute query and cache result
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(self.optimize_query(query)), params or {})
                rows = [dict(row) for row in result]
                self.set_cached_value(cache_key, json.dumps(rows))
                return rows
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            return []
            
    def monitor_performance(self) -> Dict[str, Any]:
        """Monitor overall system performance"""
        stats = {
            'connection_stats': self.get_connection_stats(),
            'slow_queries': self.get_slow_queries(),
            'table_stats': self.analyze_table_stats(),
            'cache_stats': {
                'redis_connected': self.redis_client.ping(),
                'memory_cache_size': len(self._query_cache)
            }
        }
        
        # Log performance metrics
        logger.info(f"Performance metrics: {json.dumps(stats, indent=2)}")
        return stats
        
    def __del__(self):
        """Cleanup resources"""
        try:
            self.redis_client.close()
        except:
            pass