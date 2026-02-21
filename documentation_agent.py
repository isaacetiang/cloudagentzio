"""
Documentation Agent - Generates incident reports and runbooks
"""
import logging
from datetime import datetime
from typing import List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Runbook:
    title: str
    incident_type: str
    root_cause: str
    steps: List[str]
    prevention_measures: List[str]
    created_at: datetime

class DocumentationAgent:
    """
    Specialized agent for generating incident reports and runbooks.
    Creates post-mortems and preventive runbooks for future reference.
    """
    
    def __init__(self, agent_id: str = "documentation-agent"):
        self.agent_id = agent_id
        self.runbooks = []
        self.reports = []
    
    async def generate_incident_report(self, incident_data: dict, analysis: dict, remediation: dict) -> str:
        """
        Generate comprehensive incident report.
        
        Args:
            incident_data: Original incident information
            analysis: Incident analysis from Incident Agent
            remediation: Remediation actions taken
        
        Returns:
            Formatted incident report
        """
        report = self._format_report(incident_data, analysis, remediation)
        self.reports.append({
            "incident_id": incident_data.get("id"),
            "report": report,
            "generated_at": datetime.now()
        })
        
        logger.info(f"Generated incident report for {incident_data.get('id')}")
        return report
    
    def _format_report(self, incident_data: dict, analysis: dict, remediation: dict) -> str:
        """Format incident data into a report"""
        
        report = f"""
# Incident Report

**Incident ID:** {incident_data.get('id')}
**Time:** {datetime.now().isoformat()}

## Summary
Incident detected affecting {len(incident_data.get('affected_services', []))} services with {incident_data.get('error_rate', 0):.2f}% error rate.

## Root Cause Analysis
**Identified Cause:** {analysis.get('root_cause', 'Unknown')}
**Confidence Level:** {analysis.get('confidence', 0)*100:.0f}%

## Affected Services
{chr(10).join(f"- {svc}" for svc in incident_data.get('affected_services', []))}

## Remediation Actions Taken
{chr(10).join(f"- {action.get('action_type', 'UNKNOWN')}: {action.get('description', 'No description')}" for action in remediation.get('steps', []))}

## Timeline
- **Detection Time:** {incident_data.get('detection_time', 'N/A')}
- **Analysis Time:** ~{incident_data.get('analysis_duration', 0)}s
- **Resolution Time:** ~{remediation.get('resolution_duration', 0)}s
- **Total MTTR:** ~{incident_data.get('total_mttr', 0)}s

## Impact Assessment
- **Peak Error Rate:** {incident_data.get('peak_error_rate', 0):.2f}%
- **Affected Users:** {incident_data.get('affected_users', 'Unknown')}
- **Services Impacted:** {len(incident_data.get('affected_services', []))}

## Prevention Measures
1. Implement better memory monitoring and alerting
2. Enable automatic pod scaling before reaching limits
3. Add circuit breakers to prevent cascading failures
4. Implement health check improvements

## References
- Azure Monitor Query: [Logs Dashboard]
- Deployment History: [Versions Affected]
- Similar Incidents: [Related Issues]
"""
        return report
    
    async def generate_runbook(self, incident_type: str, root_cause: str, remediation_steps: List[dict]) -> Runbook:
        """
        Generate preventive runbook for future similar incidents.
        
        Args:
            incident_type: Type of incident (e.g., "high_error_rate", "memory_exhaustion")
            root_cause: Root cause identified
            remediation_steps: Steps that successfully resolved the issue
        
        Returns:
            Runbook with prevention and response procedures
        """
        
        steps = [
            "1. Check Azure Monitor alerts and Application Insights for error patterns",
            "2. Examine logs for any deployment changes in the last hour",
            "3. Review current resource utilization (CPU, Memory, Disk)",
            "4. Check pod scaling status and HPA metrics",
            "5. Verify database and external service connectivity",
        ]
        
        prevention_measures = [
            "Enable and monitor HPA (Horizontal Pod Autoscaler) metrics",
            "Set up better alerting thresholds tuned to your workload",
            "Implement gradual feature rollouts with canary deployments",
            "Add circuit breakers and retry policies to service calls",
            "Conduct regular chaos engineering tests to identify failure modes",
        ]
        
        runbook = Runbook(
            title=f"Runbook: {incident_type}",
            incident_type=incident_type,
            root_cause=root_cause,
            steps=steps,
            prevention_measures=prevention_measures,
            created_at=datetime.now()
        )
        
        self.runbooks.append(runbook)
        logger.info(f"Generated runbook for {incident_type}")
        
        return runbook
    
    def format_runbook_as_markdown(self, runbook: Runbook) -> str:
        """Format runbook as markdown"""
        
        markdown = f"""# {runbook.title}

## Incident Type
{runbook.incident_type}

## Root Cause
{runbook.root_cause}

## Response Steps
{chr(10).join(f"- {step}" for step in runbook.steps)}

## Prevention Measures
{chr(10).join(f"- {measure}" for measure in runbook.prevention_measures)}

---
*Runbook created: {runbook.created_at.isoformat()}*
"""
        return markdown
    
    async def get_runbooks(self, incident_type: str = None) -> List[Runbook]:
        """Get runbooks, optionally filtered by type"""
        if incident_type:
            return [r for r in self.runbooks if r.incident_type == incident_type]
        return self.runbooks
    
    async def get_recent_reports(self, limit: int = 5) -> List[dict]:
        """Get recent incident reports"""
        return self.reports[-limit:]
    
    async def get_health_status(self) -> dict:
        """Get agent health status"""
        return {
            "agent_id": self.agent_id,
            "status": "healthy",
            "runbooks_created": len(self.runbooks),
            "reports_generated": len(self.reports),
            "timestamp": datetime.now().isoformat()
        }
