"""
Scalability Manager
Handles load balancing, resource utilization, and connection management
"""

import psutil
import logging
import threading
from typing import Dict, List, Optional, Tuple
import time
from sqlalchemy import create_engine, text
import json
from datetime import datetime, timedelta
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ScalabilityManager:
    def __init__(self, db_config: Dict[str, str], max_workers: int = 4):
        """Initialize the scalability manager"""
        self.db_config = db_config
        self.max_workers = max_workers
        
        # Initialize thread pool
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # Resource monitoring
        self.resource_stats = {
            'cpu_usage': 0.0,
            'memory_usage': 0.0,
            'disk_usage': 0.0,
            'network_usage': 0.0
        }
        
        # Load balancing configuration
        self.load_balancers = []
        self.active_connections = 0
        
        # Start monitoring thread
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_resources)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
    def _monitor_resources(self) -> None:
        """Continuously monitor system resources"""
        while self.monitoring:
            try:
                # Update CPU usage
                self.resource_stats['cpu_usage'] = psutil.cpu_percent(interval=1)
                
                # Update memory usage
                memory = psutil.virtual_memory()
                self.resource_stats['memory_usage'] = memory.percent
                
                # Update disk usage
                disk = psutil.disk_usage('/')
                self.resource_stats['disk_usage'] = disk.percent
                
                # Update network usage
                net_io = psutil.net_io_counters()
                self.resource_stats['network_usage'] = (
                    net_io.bytes_sent + net_io.bytes_recv
                ) / 1024 / 1024  # Convert to MB
                
                # Log if resources are strained
                self._check_resource_thresholds()
                
                time.sleep(5)  # Update every 5 seconds
                
            except Exception as e:
                logger.error(f"Resource monitoring error: {e}")
                time.sleep(5)  # Wait before retrying
                
    def _check_resource_thresholds(self) -> None:
        """Check if resource usage exceeds thresholds"""
        if self.resource_stats['cpu_usage'] > 80:
            logger.warning("High CPU usage detected")
            self._optimize_resource_usage('cpu')
            
        if self.resource_stats['memory_usage'] > 80:
            logger.warning("High memory usage detected")
            self._optimize_resource_usage('memory')
            
        if self.resource_stats['disk_usage'] > 80:
            logger.warning("High disk usage detected")
            self._optimize_resource_usage('disk')
            
    def _optimize_resource_usage(self, resource_type: str) -> None:
        """Optimize resource usage based on type"""
        if resource_type == 'cpu':
            # Reduce thread pool size
            self.executor._max_workers = max(2, self.executor._max_workers - 1)
            
        elif resource_type == 'memory':
            # Clear unnecessary caches
            import gc
            gc.collect()
            
        elif resource_type == 'disk':
            try:
                # Clean up temporary files
                import tempfile
                import os
                temp_dir = tempfile.gettempdir()
                for file in os.listdir(temp_dir):
                    try:
                        os.remove(os.path.join(temp_dir, file))
                    except:
                        pass
            except Exception as e:
                logger.error(f"Failed to clean temp files: {e}")
                
    async def distribute_load(self, request_data: Dict) -> Tuple[bool, str]:
        """Distribute incoming requests across available resources"""
        try:
            # Check current load
            if self.resource_stats['cpu_usage'] > 90:
                return False, "System overloaded, please try again later"
                
            # Increment active connections
            self.active_connections += 1
            
            # Simulate request processing
            await asyncio.sleep(0.1)
            
            # Process request based on type
            if request_data.get('type') == 'exam':
                return await self._handle_exam_request(request_data)
            elif request_data.get('type') == 'practice':
                return await self._handle_practice_request(request_data)
            else:
                return await self._handle_general_request(request_data)
                
        finally:
            # Decrement active connections
            self.active_connections -= 1
            
    async def _handle_exam_request(self, request_data: Dict) -> Tuple[bool, str]:
        """Handle exam-related requests"""
        # Prioritize exam requests
        if self.active_connections > 50:  # Max concurrent exam sessions
            return False, "Maximum exam capacity reached"
            
        try:
            # Process exam request in thread pool
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor,
                self._process_exam_request,
                request_data
            )
            return True, "Exam request processed successfully"
            
        except Exception as e:
            logger.error(f"Exam request processing failed: {e}")
            return False, str(e)
            
    def _process_exam_request(self, request_data: Dict) -> None:
        """Process exam request in separate thread"""
        # Implement exam processing logic
        time.sleep(0.5)  # Simulate processing
        
    async def _handle_practice_request(self, request_data: Dict) -> Tuple[bool, str]:
        """Handle practice-related requests"""
        try:
            # Process practice request with lower priority
            if self.resource_stats['cpu_usage'] > 70:
                return False, "System is busy, please try again later"
                
            # Process request
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor,
                self._process_practice_request,
                request_data
            )
            return True, "Practice request processed successfully"
            
        except Exception as e:
            logger.error(f"Practice request processing failed: {e}")
            return False, str(e)
            
    def _process_practice_request(self, request_data: Dict) -> None:
        """Process practice request in separate thread"""
        # Implement practice processing logic
        time.sleep(0.3)  # Simulate processing
        
    async def _handle_general_request(self, request_data: Dict) -> Tuple[bool, str]:
        """Handle general requests"""
        try:
            # Process general request with normal priority
            result = await asyncio.get_event_loop().run_in_executor(
                self.executor,
                self._process_general_request,
                request_data
            )
            return True, "Request processed successfully"
            
        except Exception as e:
            logger.error(f"General request processing failed: {e}")
            return False, str(e)
            
    def _process_general_request(self, request_data: Dict) -> None:
        """Process general request in separate thread"""
        # Implement general request processing logic
        time.sleep(0.2)  # Simulate processing
        
    def optimize_memory_usage(self) -> None:
        """Optimize memory usage"""
        try:
            # Collect garbage
            import gc
            gc.collect()
            
            # Clear thread pool if unused
            if self.active_connections == 0:
                self.executor.shutdown(wait=False)
                self.executor = ThreadPoolExecutor(max_workers=self.max_workers)
                
        except Exception as e:
            logger.error(f"Memory optimization failed: {e}")
            
    def get_system_metrics(self) -> Dict[str, float]:
        """Get current system metrics"""
        return {
            'cpu_usage': self.resource_stats['cpu_usage'],
            'memory_usage': self.resource_stats['memory_usage'],
            'disk_usage': self.resource_stats['disk_usage'],
            'network_usage': self.resource_stats['network_usage'],
            'active_connections': self.active_connections
        }
        
    def adjust_resource_allocation(self) -> None:
        """Dynamically adjust resource allocation"""
        metrics = self.get_system_metrics()
        
        # Adjust thread pool size based on load
        if metrics['cpu_usage'] > 80:
            self.executor._max_workers = max(2, self.executor._max_workers - 1)
        elif metrics['cpu_usage'] < 50:
            self.executor._max_workers = min(8, self.executor._max_workers + 1)
            
        # Log adjustments
        logger.info(f"Adjusted thread pool size to {self.executor._max_workers}")
        
    def __del__(self):
        """Cleanup resources"""
        self.monitoring = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join()
        self.executor.shutdown(wait=True)