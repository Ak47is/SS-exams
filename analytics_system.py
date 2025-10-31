"""
Analytics System Module
Implements comprehensive analytics for tracking system performance, user behavior, and trends
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
from database_factory import db
import asyncio
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AnalyticsSystem:
    """Manages analytics and reporting for the IELTS platform"""
    
    def __init__(self):
        """Initialize analytics system"""
        self.analytics_dir = Path.home() / ".ielts_platform" / "analytics"
        self.analytics_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize data stores
        self.performance_metrics = defaultdict(list)
        self.usage_metrics = defaultdict(list)
        self.trend_data = defaultdict(list)
        
    async def track_performance(self, metrics: Dict[str, Any]) -> None:
        """Track system performance metrics"""
        try:
            timestamp = datetime.now()
            
            # Store performance metrics
            self.performance_metrics['timestamp'].append(timestamp)
            self.performance_metrics['response_time'].append(metrics.get('response_time', 0))
            self.performance_metrics['cpu_usage'].append(metrics.get('cpu_usage', 0))
            self.performance_metrics['memory_usage'].append(metrics.get('memory_usage', 0))
            self.performance_metrics['active_users'].append(metrics.get('active_users', 0))
            
            # Save metrics periodically
            if len(self.performance_metrics['timestamp']) >= 100:
                await self._save_metrics('performance')
                
        except Exception as e:
            logger.error(f"Error tracking performance: {e}")
            
    async def track_usage(self, event: Dict[str, Any]) -> None:
        """Track user activity and system usage"""
        try:
            timestamp = datetime.now()
            
            # Store usage metrics
            self.usage_metrics['timestamp'].append(timestamp)
            self.usage_metrics['user_id'].append(event.get('user_id'))
            self.usage_metrics['action'].append(event.get('action'))
            self.usage_metrics['module'].append(event.get('module'))
            self.usage_metrics['duration'].append(event.get('duration', 0))
            
            # Save metrics periodically
            if len(self.usage_metrics['timestamp']) >= 100:
                await self._save_metrics('usage')
                
        except Exception as e:
            logger.error(f"Error tracking usage: {e}")
            
    async def analyze_trends(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Analyze system trends over time period"""
        try:
            # Load historical data
            perf_data = await self._load_metrics('performance', start_date, end_date)
            usage_data = await self._load_metrics('usage', start_date, end_date)
            
            # Convert to pandas DataFrames
            perf_df = pd.DataFrame(perf_data)
            usage_df = pd.DataFrame(usage_data)
            
            # Calculate trends
            trends = {
                'performance': {
                    'avg_response_time': perf_df['response_time'].mean(),
                    'peak_cpu_usage': perf_df['cpu_usage'].max(),
                    'avg_memory_usage': perf_df['memory_usage'].mean(),
                    'max_concurrent_users': perf_df['active_users'].max()
                },
                'usage': {
                    'total_users': usage_df['user_id'].nunique(),
                    'most_used_modules': usage_df['module'].value_counts().head(5).to_dict(),
                    'avg_session_duration': usage_df['duration'].mean(),
                    'peak_usage_times': self._get_peak_usage_times(usage_df)
                }
            }
            
            # Generate visualizations
            await self._generate_trend_visualizations(perf_df, usage_df)
            
            return trends
            
        except Exception as e:
            logger.error(f"Error analyzing trends: {e}")
            return {}
            
    async def generate_report(self, report_type: str, start_date: datetime, 
                            end_date: datetime) -> str:
        """Generate analytics report"""
        try:
            # Analyze trends for the period
            trends = await self.analyze_trends(start_date, end_date)
            
            # Create report based on type
            if report_type == 'performance':
                return self._generate_performance_report(trends)
            elif report_type == 'usage':
                return self._generate_usage_report(trends)
            elif report_type == 'comprehensive':
                return self._generate_comprehensive_report(trends)
            else:
                raise ValueError(f"Unknown report type: {report_type}")
                
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return f"Error generating report: {e}"
            
    async def _save_metrics(self, metric_type: str) -> None:
        """Save metrics to file"""
        try:
            date_str = datetime.now().strftime('%Y-%m-%d')
            metrics_file = self.analytics_dir / f"{metric_type}_{date_str}.json"
            
            # Prepare metrics for saving
            if metric_type == 'performance':
                metrics = self.performance_metrics
                self.performance_metrics = defaultdict(list)
            else:
                metrics = self.usage_metrics
                self.usage_metrics = defaultdict(list)
                
            # Convert timestamps to strings
            metrics['timestamp'] = [ts.isoformat() for ts in metrics['timestamp']]
            
            # Save to file
            async with aiofiles.open(metrics_file, 'a') as f:
                await f.write(json.dumps(metrics) + '\n')
                
        except Exception as e:
            logger.error(f"Error saving metrics: {e}")
            
    async def _load_metrics(self, metric_type: str, start_date: datetime, 
                          end_date: datetime) -> Dict[str, List]:
        """Load metrics from files"""
        metrics = defaultdict(list)
        
        try:
            # Get all metric files in date range
            current = start_date
            while current <= end_date:
                date_str = current.strftime('%Y-%m-%d')
                file_path = self.analytics_dir / f"{metric_type}_{date_str}.json"
                
                if file_path.exists():
                    async with aiofiles.open(file_path) as f:
                        content = await f.read()
                        for line in content.split('\n'):
                            if line:
                                data = json.loads(line)
                                for key, values in data.items():
                                    metrics[key].extend(values)
                                    
                current += timedelta(days=1)
                
            # Convert timestamps back to datetime
            metrics['timestamp'] = [
                datetime.fromisoformat(ts) for ts in metrics['timestamp']
            ]
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error loading metrics: {e}")
            return {}
            
    def _get_peak_usage_times(self, usage_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze peak usage times"""
        try:
            usage_df['hour'] = usage_df['timestamp'].dt.hour
            hourly_usage = usage_df.groupby('hour').size()
            
            return {
                'peak_hours': hourly_usage.nlargest(3).to_dict(),
                'quiet_hours': hourly_usage.nsmallest(3).to_dict()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing peak usage: {e}")
            return {}
            
    async def _generate_trend_visualizations(self, perf_df: pd.DataFrame, 
                                          usage_df: pd.DataFrame) -> None:
        """Generate trend visualizations"""
        try:
            # Create visualization directory
            vis_dir = self.analytics_dir / "visualizations"
            vis_dir.mkdir(exist_ok=True)
            
            # Set style
            plt.style.use('seaborn')
            
            # Performance trends
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # Response time trend
            sns.lineplot(data=perf_df, x='timestamp', y='response_time', ax=axes[0, 0])
            axes[0, 0].set_title('Response Time Trend')
            
            # CPU usage trend
            sns.lineplot(data=perf_df, x='timestamp', y='cpu_usage', ax=axes[0, 1])
            axes[0, 1].set_title('CPU Usage Trend')
            
            # Memory usage trend
            sns.lineplot(data=perf_df, x='timestamp', y='memory_usage', ax=axes[1, 0])
            axes[1, 0].set_title('Memory Usage Trend')
            
            # Active users trend
            sns.lineplot(data=perf_df, x='timestamp', y='active_users', ax=axes[1, 1])
            axes[1, 1].set_title('Active Users Trend')
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'performance_trends.png')
            plt.close()
            
            # Usage patterns
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # Module usage distribution
            sns.barplot(data=usage_df, x='module', y='duration', estimator=len, ax=axes[0, 0])
            axes[0, 0].set_title('Module Usage Distribution')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Hourly usage pattern
            hourly = usage_df.groupby(usage_df['timestamp'].dt.hour).size()
            sns.barplot(x=hourly.index, y=hourly.values, ax=axes[0, 1])
            axes[0, 1].set_title('Hourly Usage Pattern')
            
            # User session duration distribution
            sns.histplot(data=usage_df, x='duration', ax=axes[1, 0])
            axes[1, 0].set_title('Session Duration Distribution')
            
            # Daily active users
            daily = usage_df.groupby(usage_df['timestamp'].dt.date)['user_id'].nunique()
            sns.lineplot(x=daily.index, y=daily.values, ax=axes[1, 1])
            axes[1, 1].set_title('Daily Active Users')
            axes[1, 1].tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            plt.savefig(vis_dir / 'usage_patterns.png')
            plt.close()
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
            
    def _generate_performance_report(self, trends: Dict[str, Any]) -> str:
        """Generate performance analysis report"""
        perf = trends.get('performance', {})
        
        return f"""
# IELTS Platform Performance Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Performance Metrics
- Average Response Time: {perf.get('avg_response_time', 0):.2f} ms
- Peak CPU Usage: {perf.get('peak_cpu_usage', 0):.1f}%
- Average Memory Usage: {perf.get('avg_memory_usage', 0):.1f}%
- Maximum Concurrent Users: {perf.get('max_concurrent_users', 0)}

## System Health
- Response Time Status: {'🟢 Good' if perf.get('avg_response_time', 1000) < 100 else '🔴 Needs Attention'}
- CPU Load Status: {'🟢 Good' if perf.get('peak_cpu_usage', 100) < 80 else '🔴 Needs Attention'}
- Memory Status: {'🟢 Good' if perf.get('avg_memory_usage', 100) < 80 else '🔴 Needs Attention'}
- Scalability Status: {'🟢 Good' if perf.get('max_concurrent_users', 0) < 50 else '🔴 Review Needed'}

## Visualizations
Performance trend visualizations have been generated and saved to:
{self.analytics_dir}/visualizations/performance_trends.png

## Recommendations
{self._generate_recommendations(trends)}
"""
            
    def _generate_usage_report(self, trends: Dict[str, Any]) -> str:
        """Generate usage analysis report"""
        usage = trends.get('usage', {})
        
        return f"""
# IELTS Platform Usage Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Usage Statistics
- Total Unique Users: {usage.get('total_users', 0)}
- Average Session Duration: {usage.get('avg_session_duration', 0):.1f} minutes

## Most Used Modules
{self._format_module_usage(usage.get('most_used_modules', {}))}

## Peak Usage Times
{self._format_peak_times(usage.get('peak_usage_times', {}))}

## Visualizations
Usage pattern visualizations have been generated and saved to:
{self.analytics_dir}/visualizations/usage_patterns.png

## Insights
{self._generate_insights(trends)}
"""
            
    def _generate_comprehensive_report(self, trends: Dict[str, Any]) -> str:
        """Generate comprehensive analysis report"""
        return f"""
# IELTS Platform Comprehensive Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{self._generate_performance_report(trends)}

---

{self._generate_usage_report(trends)}

## Overall System Status
{self._generate_system_status(trends)}

## Action Items
{self._generate_action_items(trends)}
"""
            
    def _generate_recommendations(self, trends: Dict[str, Any]) -> str:
        """Generate system recommendations based on trends"""
        recommendations = []
        perf = trends.get('performance', {})
        
        if perf.get('avg_response_time', 0) > 100:
            recommendations.append("- Consider implementing additional caching")
            
        if perf.get('peak_cpu_usage', 0) > 80:
            recommendations.append("- Review and optimize resource-intensive operations")
            
        if perf.get('avg_memory_usage', 0) > 80:
            recommendations.append("- Implement memory optimization strategies")
            
        if perf.get('max_concurrent_users', 0) > 50:
            recommendations.append("- Consider scaling system resources")
            
        return "\n".join(recommendations) if recommendations else "- System is performing optimally"
            
    def _format_module_usage(self, module_usage: Dict[str, int]) -> str:
        """Format module usage statistics"""
        return "\n".join([
            f"- {module}: {count} uses"
            for module, count in module_usage.items()
        ])
            
    def _format_peak_times(self, peak_times: Dict[str, Dict[int, int]]) -> str:
        """Format peak usage time statistics"""
        result = []
        
        if 'peak_hours' in peak_times:
            result.append("Peak Hours:")
            for hour, count in peak_times['peak_hours'].items():
                result.append(f"- {hour:02d}:00: {count} users")
                
        if 'quiet_hours' in peak_times:
            result.append("\nQuiet Hours:")
            for hour, count in peak_times['quiet_hours'].items():
                result.append(f"- {hour:02d}:00: {count} users")
                
        return "\n".join(result)
            
    def _generate_insights(self, trends: Dict[str, Any]) -> str:
        """Generate insights from usage patterns"""
        insights = []
        usage = trends.get('usage', {})
        
        if usage.get('total_users', 0) > 0:
            insights.append(
                f"- System is serving {usage['total_users']} unique users"
            )
            
        if usage.get('avg_session_duration', 0) > 30:
            insights.append(
                "- Users are showing high engagement with long session durations"
            )
            
        if 'most_used_modules' in usage:
            top_module = max(usage['most_used_modules'].items(), 
                           key=lambda x: x[1])[0]
            insights.append(f"- Most popular module: {top_module}")
            
        return "\n".join(insights) if insights else "No significant insights to report"
            
    def _generate_system_status(self, trends: Dict[str, Any]) -> str:
        """Generate overall system status summary"""
        status = []
        perf = trends.get('performance', {})
        usage = trends.get('usage', {})
        
        # Performance status
        if all(perf.get(metric, 0) < threshold for metric, threshold in [
            ('avg_response_time', 100),
            ('peak_cpu_usage', 80),
            ('avg_memory_usage', 80)
        ]):
            status.append("🟢 Performance: System is performing optimally")
        else:
            status.append("🔴 Performance: System needs optimization")
            
        # Usage status
        if usage.get('total_users', 0) > 0:
            status.append("🟢 Usage: System is actively being used")
        else:
            status.append("🔴 Usage: Low system utilization")
            
        return "\n".join(status)
            
    def _generate_action_items(self, trends: Dict[str, Any]) -> str:
        """Generate action items based on analysis"""
        actions = []
        perf = trends.get('performance', {})
        usage = trends.get('usage', {})
        
        if perf.get('avg_response_time', 0) > 100:
            actions.append("1. Optimize database queries and implement caching")
            
        if perf.get('peak_cpu_usage', 0) > 80:
            actions.append("2. Review and optimize CPU-intensive operations")
            
        if perf.get('avg_memory_usage', 0) > 80:
            actions.append("3. Implement memory optimization strategies")
            
        if usage.get('total_users', 0) < 10:
            actions.append("4. Investigate low user engagement")
            
        return "\n".join(actions) if actions else "No immediate actions required"
            
    def __del__(self):
        """Cleanup resources"""
        try:
            # Ensure any remaining metrics are saved
            asyncio.run(self._save_metrics('performance'))
            asyncio.run(self._save_metrics('usage'))
        except:
            pass