"""
Monitoring Agent - Continuously monitors system health and detects anomalies
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class SeverityLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

@dataclass
class MetricAlert:
    metric_name: str
    value: float
    threshold: float
    severity: SeverityLevel
    timestamp: datetime
    resource_id: str
    message: str

@dataclass
class HealthStatus:
    agent_id: str
    status: str  # "healthy", "degraded", "unhealthy"
    last_check_time: datetime
    metrics: dict
    issues: list

class MonitoringAgent:
    """
    Specialized agent for real-time system monitoring and anomaly detection.
    Continuously watches Azure Monitor metrics, Application Insights, and custom metrics.
    """
    
    def __init__(self, agent_id: str = "monitoring-agent"):
        self.agent_id = agent_id
        self.is_running = False
        self.check_interval = 30  # seconds
        self.alerts_buffer = []
        self.metrics_history = {}
        
        # Thresholds
        self.thresholds = {
            "error_rate": 5.0,  # percentage
            "cpu_usage": 80.0,  # percentage
            "memory_usage": 85.0,  # percentage
            "disk_usage": 90.0,  # percentage
            "response_time": 5000,  # milliseconds
        }
    
    async def start(self):
        """Start the monitoring agent"""
        logger.info(f"{self.agent_id} started")
        self.is_running = True
        await self.monitor_loop()
    
    async def stop(self):
        """Stop the monitoring agent"""
        self.is_running = False
        logger.info(f"{self.agent_id} stopped")
    
    async def monitor_loop(self):
        """Main monitoring loop - continuously checks system health"""
        while self.is_running:
            try:
                # Collect metrics from Azure Monitor
                metrics = await self._collect_metrics_from_azure()
                
                # Check for anomalies
                alerts = self._detect_anomalies(metrics)
                
                # Store alerts for orchestrator to process
                for alert in alerts:
                    self.alerts_buffer.append(alert)
                    logger.warning(f"Alert detected: {alert.metric_name} = {alert.value}")
                
                # Sleep before next check
                await asyncio.sleep(self.check_interval)
                
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                await asyncio.sleep(self.check_interval)
    
    async def _collect_metrics_from_azure(self) -> dict:
        """
        Collect metrics from Azure Monitor and Application Insights.
        In production, this would query real Azure APIs.
        """
        # Simulated metrics collection
        metrics = {
            "error_rate": self._simulate_metric("error_rate", base=2.5, variance=1.0),
            "cpu_usage": self._simulate_metric("cpu_usage", base=45, variance=15),
            "memory_usage": self._simulate_metric("memory_usage", base=60, variance=10),
            "disk_usage": self._simulate_metric("disk_usage", base=55, variance=5),
            "response_time": self._simulate_metric("response_time", base=500, variance=200),
            "pod_count": self._simulate_metric("pod_count", base=5, variance=0),
            "success_rate": self._simulate_metric("success_rate", base=97.5, variance=1.0),
        }
        
        # Store in history
        self.metrics_history[datetime.now()] = metrics
        
        return metrics
    
    def _simulate_metric(self, name: str, base: float, variance: float) -> float:
        """Simulate metric values for demo purposes"""
        import random
        return base + random.uniform(-variance, variance)
    
    def _detect_anomalies(self, metrics: dict) -> list:
        """Detect anomalies by comparing metrics to thresholds"""
        alerts = []
        
        for metric_name, value in metrics.items():
            if metric_name in self.thresholds:
                threshold = self.thresholds[metric_name]
                
                if value > threshold:
                    # Determine severity based on how much threshold is exceeded
                    percentage_over = ((value - threshold) / threshold) * 100
                    
                    if percentage_over > 50:
                        severity = SeverityLevel.CRITICAL
                    elif percentage_over > 25:
                        severity = SeverityLevel.HIGH
                    else:
                        severity = SeverityLevel.MEDIUM
                    
                    alert = MetricAlert(
                        metric_name=metric_name,
                        value=value,
                        threshold=threshold,
                        severity=severity,
                        timestamp=datetime.now(),
                        resource_id="azure-cluster-1",
                        message=f"{metric_name} exceeded threshold: {value:.2f} > {threshold}"
                    )
                    alerts.append(alert)
        
        return alerts
    
    async def get_recent_alerts(self, minutes: int = 5) -> list:
        """Get alerts from the last N minutes"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        return [a for a in self.alerts_buffer if a.timestamp > cutoff_time]
    
    async def get_health_status(self) -> HealthStatus:
        """Get current agent health status"""
        recent_alerts = await self.get_recent_alerts(5)
        
        # Determine status based on alert severity
        status = "healthy"
        if any(a.severity == SeverityLevel.CRITICAL for a in recent_alerts):
            status = "unhealthy"
        elif any(a.severity in [SeverityLevel.HIGH, SeverityLevel.MEDIUM] for a in recent_alerts):
            status = "degraded"
        
        return HealthStatus(
            agent_id=self.agent_id,
            status=status,
            last_check_time=datetime.now(),
            metrics=await self._collect_metrics_from_azure(),
            issues=[str(a.message) for a in recent_alerts]
        )
    
    async def clear_alerts(self):
        """Clear old alerts from buffer"""
        cutoff_time = datetime.now() - timedelta(hours=1)
        self.alerts_buffer = [a for a in self.alerts_buffer if a.timestamp > cutoff_time]
