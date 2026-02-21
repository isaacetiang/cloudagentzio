"""
Incident Agent - Analyzes incidents and recommends remediation
"""
import logging
from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    REMEDIATION_PROPOSED = "remediation_proposed"
    REMEDIATION_APPROVED = "remediation_approved"
    EXECUTING = "executing"
    RESOLVED = "resolved"
    FAILED = "failed"

@dataclass
class RemediationStep:
    action: str
    description: str
    estimated_duration_seconds: int
    risk_level: str  # "low", "medium", "high"
    rollback_plan: Optional[str] = None

@dataclass
class IncidentAnalysis:
    incident_id: str
    root_cause: str
    confidence: float  # 0-1
    affected_services: List[str]
    impact_assessment: str
    proposed_remediation: List[RemediationStep]
    estimated_resolution_time: int  # seconds

class IncidentAgent:
    """
    Specialized agent for analyzing incidents and determining remediation.
    Uses Azure OpenAI to intelligently analyze logs and propose fixes.
    """
    
    def __init__(self, agent_id: str = "incident-agent"):
        self.agent_id = agent_id
        self.analysis_cache = {}
    
    async def analyze_incident(self, incident_data: dict) -> IncidentAnalysis:
        """
        Analyze an incident and propose remediation.
        
        Args:
            incident_data: Dict containing error_rate, logs, metrics, affected_services, etc.
        
        Returns:
            IncidentAnalysis with root cause and remediation steps
        """
        incident_id = incident_data.get("id", "unknown")
        
        logger.info(f"Analyzing incident {incident_id}")
        
        # Simulate AI analysis of incident data
        # In production, this would call Azure OpenAI
        analysis = self._perform_analysis(incident_data)
        
        self.analysis_cache[incident_id] = analysis
        return analysis
    
    def _perform_analysis(self, incident_data: dict) -> IncidentAnalysis:
        """Simulate incident analysis using heuristics"""
        
        # Extract key information
        error_rate = incident_data.get("error_rate", 0)
        affected_services = incident_data.get("affected_services", ["unknown"])
        metrics = incident_data.get("metrics", {})
        
        # Determine root cause based on patterns
        root_cause = self._determine_root_cause({
            "error_rate": error_rate,
            "metrics": metrics,
            "affected_services": affected_services,
        })
        
        # Get proposed remediation
        remediation = self._get_remediation_for_cause(root_cause, affected_services)
        
        return IncidentAnalysis(
            incident_id=incident_data.get("id", "unknown"),
            root_cause=root_cause["cause"],
            confidence=root_cause["confidence"],
            affected_services=affected_services,
            impact_assessment=f"Error rate: {error_rate:.2f}%, Affected services: {len(affected_services)}",
            proposed_remediation=remediation,
            estimated_resolution_time=sum(r.estimated_duration_seconds for r in remediation)
        )
    
    def _determine_root_cause(self, analysis_input: dict) -> dict:
        """Determine likely root cause of incident"""
        error_rate = analysis_input["error_rate"]
        metrics = analysis_input["metrics"]
        services = analysis_input["affected_services"]
        
        # Simple heuristic-based analysis
        if error_rate > 20 and metrics.get("memory_usage", 0) > 85:
            return {
                "cause": "Memory exhaustion in affected services",
                "confidence": 0.85
            }
        elif error_rate > 10 and metrics.get("cpu_usage", 0) > 80:
            return {
                "cause": "CPU saturation causing timeouts",
                "confidence": 0.80
            }
        elif error_rate > 5:
            return {
                "cause": "Service degradation - possible resource constraint or cascading failure",
                "confidence": 0.70
            }
        else:
            return {
                "cause": "Minor service disruption",
                "confidence": 0.60
            }
    
    def _get_remediation_for_cause(self, root_cause: dict, services: List[str]) -> List[RemediationStep]:
        """Get remediation steps for identified root cause"""
        cause = root_cause["cause"]
        
        remediation = []
        
        if "Memory" in cause:
            remediation = [
                RemediationStep(
                    action="INCREASE_MEMORY",
                    description="Increase memory limits for affected pods",
                    estimated_duration_seconds=60,
                    risk_level="low",
                    rollback_plan="Revert to previous memory limits"
                ),
                RemediationStep(
                    action="RESTART_PODS",
                    description="Rolling restart of affected service pods",
                    estimated_duration_seconds=120,
                    risk_level="medium",
                    rollback_plan="Previous pods still available in deployment history"
                )
            ]
        elif "CPU" in cause:
            remediation = [
                RemediationStep(
                    action="SCALE_PODS",
                    description="Increase number of pod replicas to distribute load",
                    estimated_duration_seconds=90,
                    risk_level="low",
                    rollback_plan="Scale back to previous replica count"
                ),
                RemediationStep(
                    action="ENABLE_AUTO_SCALING",
                    description="Enable Horizontal Pod Autoscaler if not already active",
                    estimated_duration_seconds=30,
                    risk_level="low",
                    rollback_plan="Disable autoscaler"
                )
            ]
        else:
            remediation = [
                RemediationStep(
                    action="CANARY_ROLLBACK",
                    description="Roll back to previous stable deployment version",
                    estimated_duration_seconds=180,
                    risk_level="medium",
                    rollback_plan="Can re-deploy current version after analysis"
                )
            ]
        
        return remediation
    
    async def get_incident_history(self, limit: int = 10) -> List[dict]:
        """Get analysis history for recent incidents"""
        return list(self.analysis_cache.values())[-limit:]
    
    async def get_health_status(self) -> dict:
        """Get agent health status"""
        return {
            "agent_id": self.agent_id,
            "status": "healthy",
            "analyses_performed": len(self.analysis_cache),
            "timestamp": datetime.now().isoformat()
        }
