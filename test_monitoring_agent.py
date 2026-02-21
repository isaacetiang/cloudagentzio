"""
Tests for monitoring agent
"""
import pytest
from datetime import datetime
from agents.monitoring_agent import MonitoringAgent, SeverityLevel

@pytest.fixture
def monitoring_agent():
    return MonitoringAgent()

@pytest.mark.asyncio
async def test_monitoring_agent_initialization(monitoring_agent):
    """Test agent initializes correctly"""
    assert monitoring_agent.agent_id == "monitoring-agent"
    assert not monitoring_agent.is_running
    assert len(monitoring_agent.alerts_buffer) == 0

@pytest.mark.asyncio
async def test_anomaly_detection(monitoring_agent):
    """Test anomaly detection logic"""
    # Create metrics that exceed thresholds
    metrics = {
        "error_rate": 8.0,  # threshold is 5.0
        "cpu_usage": 85.0,  # threshold is 80.0
        "memory_usage": 60.0,  # below threshold
    }
    
    alerts = monitoring_agent._detect_anomalies(metrics)
    
    assert len(alerts) == 2  # Should detect error_rate and cpu_usage
    assert any(a.metric_name == "error_rate" for a in alerts)
    assert any(a.metric_name == "cpu_usage" for a in alerts)

@pytest.mark.asyncio
async def test_severity_levels(monitoring_agent):
    """Test severity level assignment"""
    metrics = {"cpu_usage": 95.0}  # 18% over threshold of 80
    alerts = monitoring_agent._detect_anomalies(metrics)
    
    assert len(alerts) == 1
    assert alerts[0].severity == SeverityLevel.HIGH

@pytest.mark.asyncio
async def test_get_recent_alerts(monitoring_agent):
    """Test retrieving recent alerts"""
    # Manually add alerts
    monitoring_agent.alerts_buffer.append(
        monitoring_agent._detect_anomalies({"cpu_usage": 90.0})[0]
    )
    
    recent = await monitoring_agent.get_recent_alerts(minutes=5)
    assert len(recent) >= 1

@pytest.mark.asyncio
async def test_health_status(monitoring_agent):
    """Test health status reporting"""
    status = await monitoring_agent.get_health_status()
    
    assert status.agent_id == "monitoring-agent"
    assert status.status in ["healthy", "degraded", "unhealthy"]
    assert isinstance(status.metrics, dict)
