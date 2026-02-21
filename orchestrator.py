"""
Agent Orchestrator - Coordinates multi-agent collaboration
"""
import asyncio
import logging
from datetime import datetime
from typing import List, Optional
from dataclasses import dataclass

from agents.monitoring_agent import MonitoringAgent, MetricAlert
from agents.incident_agent import IncidentAgent, IncidentAnalysis
from agents.deployment_agent import DeploymentAgent, DeploymentAction
from agents.documentation_agent import DocumentationAgent

logger = logging.getLogger(__name__)

@dataclass
class IncidentContext:
    incident_id: str
    created_at: datetime
    monitoring_data: dict
    analysis: Optional[IncidentAnalysis] = None
    proposed_deployments: List[DeploymentAction] = None
    approved_deployment: Optional[DeploymentAction] = None
    status: str = "open"
    
    def __post_init__(self):
        if self.proposed_deployments is None:
            self.proposed_deployments = []

class AgentOrchestrator:
    """
    Central coordinator that orchestrates multi-agent collaboration.
    
    Workflow:
    1. Monitoring Agent detects anomalies
    2. Incident Agent analyzes and proposes remediation
    3. Orchestrator presents to human for approval
    4. Deployment Agent executes approved actions
    5. Documentation Agent generates reports and runbooks
    """
    
    def __init__(self):
        self.monitoring_agent = MonitoringAgent()
        self.incident_agent = IncidentAgent()
        self.deployment_agent = DeploymentAgent()
        self.documentation_agent = DocumentationAgent()
        
        self.incident_contexts = {}  # incident_id -> IncidentContext
        self.is_running = False
    
    async def start(self):
        """Start the orchestrator and all agents"""
        logger.info("Starting CloudGuard AI Orchestrator")
        self.is_running = True
        
        # Start monitoring agent in background
        monitoring_task = asyncio.create_task(self.monitoring_agent.start())
        
        # Start incident processing loop
        processing_task = asyncio.create_task(self._incident_processing_loop())
        
        return [monitoring_task, processing_task]
    
    async def stop(self):
        """Stop the orchestrator and all agents"""
        self.is_running = False
        await self.monitoring_agent.stop()
        logger.info("CloudGuard AI Orchestrator stopped")
    
    async def _incident_processing_loop(self):
        """Main loop that processes detected incidents"""
        check_interval = 10  # Check every 10 seconds
        
        while self.is_running:
            try:
                # Get recent alerts from monitoring agent
                alerts = await self.monitoring_agent.get_recent_alerts(minutes=5)
                
                for alert in alerts:
                    # Check if we already have an incident for this
                    existing = self._find_related_incident(alert)
                    
                    if not existing:
                        # Create new incident
                        await self._create_incident_from_alert(alert)
                
                await asyncio.sleep(check_interval)
                
            except Exception as e:
                logger.error(f"Error in incident processing loop: {e}")
                await asyncio.sleep(check_interval)
    
    async def _create_incident_from_alert(self, alert: MetricAlert):
        """Create and analyze a new incident"""
        incident_id = f"inc-{datetime.now().timestamp()}"
        
        # Create incident context
        incident_data = {
            "id": incident_id,
            "alert": alert,
            "error_rate": alert.value if "error" in alert.metric_name.lower() else 5.0,
            "affected_services": ["service-a", "service-b"],
            "metrics": {
                "cpu_usage": 75 if "cpu" in alert.metric_name.lower() else 45,
                "memory_usage": 88 if "memory" in alert.metric_name.lower() else 60,
            },
            "detection_time": alert.timestamp.isoformat(),
        }
        
        context = IncidentContext(
            incident_id=incident_id,
            created_at=datetime.now(),
            monitoring_data=incident_data
        )
        
        self.incident_contexts[incident_id] = context
        
        logger.info(f"Created incident {incident_id} from alert: {alert.message}")
        
        # Analyze the incident
        try:
            analysis = await self.incident_agent.analyze_incident(incident_data)
            context.analysis = analysis
            
            logger.info(f"Incident {incident_id} analyzed: {analysis.root_cause}")
            
            # Prepare deployment actions for approval
            await self._prepare_remediation_actions(context)
            
        except Exception as e:
            logger.error(f"Error analyzing incident {incident_id}: {e}")
    
    async def _prepare_remediation_actions(self, context: IncidentContext):
        """Prepare deployment actions based on analysis"""
        if not context.analysis:
            return
        
        # Convert remediation steps to deployment actions
        for step in context.analysis.proposed_remediation:
            action_dict = {
                "action_type": step.action,
                "target_service": context.analysis.affected_services[0] if context.analysis.affected_services else "unknown",
                "parameters": {
                    "risk_level": step.risk_level,
                    "estimated_duration": step.estimated_duration_seconds,
                }
            }
            
            # Create deployment action (pending approval)
            deployment = DeploymentAction(
                action_id=f"{context.incident_id}-{step.action}",
                action_type=step.action,
                target_service=action_dict["target_service"],
                parameters=action_dict["parameters"],
                status="pending",
                created_at=datetime.now()
            )
            
            context.proposed_deployments.append(deployment)
        
        context.status = "remediation_proposed"
        logger.info(f"Prepared {len(context.proposed_deployments)} remediation actions for {context.incident_id}")
    
    async def approve_remediation(self, incident_id: str, approve: bool = True) -> Optional[DeploymentAction]:
        """Handle human approval of remediation"""
        context = self.incident_contexts.get(incident_id)
        
        if not context:
            logger.warning(f"Incident {incident_id} not found")
            return None
        
        if not approve:
            context.status = "rejected"
            logger.info(f"Remediation for incident {incident_id} rejected")
            return None
        
        # Execute first proposed remediation
        if context.proposed_deployments:
            action_to_execute = context.proposed_deployments[0]
            
            logger.info(f"Approved remediation for {incident_id}, executing {action_to_execute.action_type}")
            
            # Execute deployment
            deployment_result = await self.deployment_agent.execute_deployment({
                "action_type": action_to_execute.action_type,
                "target_service": action_to_execute.target_service,
                "parameters": action_to_execute.parameters,
            })
            
            context.approved_deployment = deployment_result
            context.status = "executing"
            
            # After deployment completes
            if deployment_result.status == "succeeded":
                context.status = "resolved"
                
                # Generate report and runbook
                await self.documentation_agent.generate_incident_report(
                    incident_data=context.monitoring_data,
                    analysis=context.analysis.__dict__ if context.analysis else {},
                    remediation={"steps": [context.approved_deployment.__dict__]}
                )
            
            return deployment_result
        
        return None
    
    def _find_related_incident(self, alert: MetricAlert) -> Optional[IncidentContext]:
        """Find existing incident related to this alert"""
        # Simple logic: look for open incidents with same metric
        for context in self.incident_contexts.values():
            if context.status in ["open", "investigating", "remediation_proposed"]:
                if alert.resource_id == context.monitoring_data.get("resource_id", ""):
                    return context
        
        return None
    
    async def get_incident_details(self, incident_id: str) -> Optional[dict]:
        """Get detailed information about an incident"""
        context = self.incident_contexts.get(incident_id)
        
        if not context:
            return None
        
        return {
            "incident_id": context.incident_id,
            "status": context.status,
            "created_at": context.created_at.isoformat(),
            "monitoring_data": context.monitoring_data,
            "analysis": context.analysis.__dict__ if context.analysis else None,
            "proposed_deployments": [d.__dict__ for d in context.proposed_deployments],
            "approved_deployment": context.approved_deployment.__dict__ if context.approved_deployment else None,
        }
    
    async def get_active_incidents(self) -> List[dict]:
        """Get list of active incidents"""
        active = [
            (incident_id, context.status)
            for incident_id, context in self.incident_contexts.items()
            if context.status in ["open", "investigating", "remediation_proposed", "executing"]
        ]
        
        return [
            {
                "incident_id": incident_id,
                "status": status,
                "timestamp": self.incident_contexts[incident_id].created_at.isoformat()
            }
            for incident_id, status in active
        ]
    
    async def get_system_status(self) -> dict:
        """Get overall system health status"""
        return {
            "status": "operational" if self.is_running else "stopped",
            "timestamp": datetime.now().isoformat(),
            "agents": {
                "monitoring": (await self.monitoring_agent.get_health_status()).__dict__,
                "incident": await self.incident_agent.get_health_status(),
                "deployment": await self.deployment_agent.get_health_status(),
                "documentation": await self.documentation_agent.get_health_status(),
            },
            "active_incidents": len(await self.get_active_incidents()),
            "recent_deployments": len(await self.deployment_agent.get_deployment_history(limit=10)),
        }
