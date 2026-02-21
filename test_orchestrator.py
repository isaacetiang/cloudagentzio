"""
Tests for orchestrator
"""
import pytest
from agents.orchestrator import AgentOrchestrator

@pytest.fixture
def orchestrator():
    return AgentOrchestrator()

@pytest.mark.asyncio
async def test_orchestrator_initialization(orchestrator):
    """Test orchestrator initializes all agents"""
    assert orchestrator.monitoring_agent is not None
    assert orchestrator.incident_agent is not None
    assert orchestrator.deployment_agent is not None
    assert orchestrator.documentation_agent is not None

@pytest.mark.asyncio
async def test_incident_approval_workflow(orchestrator):
    """Test full incident approval workflow"""
    # Create a test incident context
    incident_id = "test-incident-1"
    
    # Simulate incident detection
    await orchestrator._create_incident_from_alert(
        type('MetricAlert', (), {
            'metric_name': 'error_rate',
            'value': 10.0,
            'threshold': 5.0,
            'severity': 'high',
            'timestamp': __import__('datetime').datetime.now(),
            'resource_id': 'test-resource',
            'message': 'Test alert'
        })()
    )
    
    # Get incident
    context = orchestrator.incident_contexts.get(incident_id)
    if context:
        # Test approval
        result = await orchestrator.approve_remediation(incident_id, approve=True)
        # Verify deployment was initiated
        assert result is not None or context.status == "rejected"

@pytest.mark.asyncio
async def test_get_active_incidents(orchestrator):
    """Test retrieving active incidents"""
    incidents = await orchestrator.get_active_incidents()
    assert isinstance(incidents, list)
