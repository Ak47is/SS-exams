"""
System Health Monitor
Monitors and maintains system health, including database performance, resource usage, and scaling
"""

import logging
import threading
import time
from typing import Dict, Any, List
from datetime import datetime, timedelta
import json
import psutil
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from database_factory import db
from config import ClientConfig

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SystemHealthMonitor:
    """Monitors and maintains system health"""
    
    def __init__(self, report_interval: int = 300):
        """Initialize system health monitor"""
        self.report_interval = report_interval
        self.monitoring = False
        self.metrics_history: List[Dict[str, Any]] = []
        self.last_optimization = datetime.now()
        
        # Create metrics directory if it doesn't exist
        self.metrics_dir = Path.home() / ".ielts_platform" / "metrics"
        self.metrics_dir.mkdir(parents=True, exist_ok=True)
        
    def start_monitoring(self) -> None:
        """Start system monitoring"""
        if self.monitoring:
            return
            
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info("System health monitoring started")
        
    def stop_monitoring(self) -> None:
        """Stop system monitoring"""
        self.monitoring = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join()
        logger.info("System health monitoring stopped")
        
    def _monitor_loop(self) -> None:
        """Main monitoring loop"""
        while self.monitoring:
            try:
                # Collect system metrics
                metrics = self._collect_metrics()
                self.metrics_history.append(metrics)
                
                # Trim history to keep last 24 hours
                cutoff_time = datetime.now() - timedelta(hours=24)
                self.metrics_history = [
                    m for m in self.metrics_history
                    if m['timestamp'] >= cutoff_time.timestamp()
                ]
                
                # Save metrics
                self._save_metrics(metrics)
                
                # Check if optimization is needed
                self._check_optimization_needed(metrics)
                
                # Generate report if interval reached
                if len(self.metrics_history) % (self.report_interval // 60) == 0:
                    self.generate_health_report()
                    
                time.sleep(60)  # Collect metrics every minute
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(60)  # Wait before retrying
                
    def _collect_metrics(self) -> Dict[str, Any]:
        """Collect comprehensive system metrics"""
        try:
            # Get database metrics
            db_metrics = db.get_system_health()
            
            # Get system metrics
            system_metrics = {
                'cpu': psutil.cpu_percent(interval=1),
                'memory': psutil.virtual_memory().percent,
                'disk': psutil.disk_usage('/').percent,
                'network': {
                    'bytes_sent': psutil.net_io_counters().bytes_sent,
                    'bytes_recv': psutil.net_io_counters().bytes_recv
                }
            }
            
            metrics = {
                'timestamp': datetime.now().timestamp(),
                'database': db_metrics,
                'system': system_metrics
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
            return {
                'timestamp': datetime.now().timestamp(),
                'error': str(e)
            }
            
    def _save_metrics(self, metrics: Dict[str, Any]) -> None:
        """Save metrics to file"""
        try:
            date_str = datetime.now().strftime('%Y-%m-%d')
            metrics_file = self.metrics_dir / f"metrics_{date_str}.json"
            
            # Load existing metrics
            if metrics_file.exists():
                with open(metrics_file) as f:
                    daily_metrics = json.load(f)
            else:
                daily_metrics = []
                
            # Add new metrics
            daily_metrics.append(metrics)
            
            # Save updated metrics
            with open(metrics_file, 'w') as f:
                json.dump(daily_metrics, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving metrics: {e}")
            
    def _check_optimization_needed(self, metrics: Dict[str, Any]) -> None:
        """Check if system optimization is needed"""
        try:
            needs_optimization = False
            
            # Check CPU usage
            if metrics['system']['cpu'] > 80:
                logger.warning("High CPU usage detected")
                needs_optimization = True
                
            # Check memory usage
            if metrics['system']['memory'] > 80:
                logger.warning("High memory usage detected")
                needs_optimization = True
                
            # Check database metrics
            if metrics['database'].get('performance'):
                perf = metrics['database']['performance']
                if perf.get('slow_queries', []):
                    logger.warning("Slow queries detected")
                    needs_optimization = True
                    
            # Perform optimization if needed and not done recently
            if (needs_optimization and
                datetime.now() - self.last_optimization > timedelta(minutes=30)):
                logger.info("Starting system optimization")
                db.optimize_system()
                self.last_optimization = datetime.now()
                
        except Exception as e:
            logger.error(f"Error checking optimization: {e}")
            
    def generate_health_report(self) -> str:
        """Generate system health report with visualizations"""
        try:
            if not self.metrics_history:
                return "No metrics available for report"
                
            # Create report directory
            report_dir = self.metrics_dir / "reports"
            report_dir.mkdir(exist_ok=True)
            
            # Generate timestamp
            timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
            
            # Prepare data for plotting
            timestamps = [m['timestamp'] for m in self.metrics_history]
            dates = [datetime.fromtimestamp(t) for t in timestamps]
            
            # Create subplots
            fig, axs = plt.subplots(2, 2, figsize=(15, 10))
            
            # Plot CPU usage
            cpu_usage = [m['system']['cpu'] for m in self.metrics_history]
            axs[0, 0].plot(dates, cpu_usage)
            axs[0, 0].set_title('CPU Usage')
            axs[0, 0].set_ylabel('Percentage')
            
            # Plot memory usage
            memory_usage = [m['system']['memory'] for m in self.metrics_history]
            axs[0, 1].plot(dates, memory_usage)
            axs[0, 1].set_title('Memory Usage')
            axs[0, 1].set_ylabel('Percentage')
            
            # Plot disk usage
            disk_usage = [m['system']['disk'] for m in self.metrics_history]
            axs[1, 0].plot(dates, disk_usage)
            axs[1, 0].set_title('Disk Usage')
            axs[1, 0].set_ylabel('Percentage')
            
            # Plot database connections
            db_metrics = [m['database'].get('scalability', {}).get('active_connections', 0) 
                        for m in self.metrics_history]
            axs[1, 1].plot(dates, db_metrics)
            axs[1, 1].set_title('Active Database Connections')
            
            # Adjust layout and save
            plt.tight_layout()
            plot_file = report_dir / f"health_report_{timestamp}.png"
            plt.savefig(plot_file)
            plt.close()
            
            # Generate report text
            latest = self.metrics_history[-1]
            report = f"""
System Health Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Current System Status:
- CPU Usage: {latest['system']['cpu']}%
- Memory Usage: {latest['system']['memory']}%
- Disk Usage: {latest['system']['disk']}%
- Database Connections: {latest['database'].get('scalability', {}).get('active_connections', 0)}

Performance Metrics:
- Slow Queries: {len(latest['database'].get('performance', {}).get('slow_queries', []))}
- Cache Hit Rate: {latest['database'].get('performance', {}).get('cache_stats', {}).get('hit_rate', 0)}%

Optimization Status:
- Last Optimization: {self.last_optimization.strftime('%Y-%m-%d %H:%M:%S')}
- Performance Report Generated: {plot_file}
"""
            
            # Save report
            report_file = report_dir / f"health_report_{timestamp}.txt"
            with open(report_file, 'w') as f:
                f.write(report)
                
            logger.info(f"Health report generated: {report_file}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating health report: {e}")
            return f"Error generating health report: {e}"
            
    def __del__(self):
        """Cleanup resources"""
        self.stop_monitoring()

# Initialize system health monitor
health_monitor = SystemHealthMonitor()
if ClientConfig.NETWORK_MODE:
    health_monitor.start_monitoring()