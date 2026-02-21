"""
FastAPI application - REST API and WebSocket endpoints for CloudGuard AI
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from agents.orchestrator import AgentOrchestrator

logger = logging.getLogger(__name__)

# Initialize orchestrator
orchestrator = AgentOrchestrator()

# Pydantic models for API
class IncidentResponse(BaseModel):
    incident_id: str
    status: str
    created_at: str
    monitoring_data: dict
    analysis: Optional[dict] = None
    proposed_deployments: List[dict] = []
    approved_deployment: Optional[dict] = None

class SystemStatus(BaseModel):
    status: str
    timestamp: str
    agents: dict
    active_incidents: int
    recent_deployments: int

class ApprovalRequest(BaseModel):
    approve: bool
    reason: Optional[str] = None

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting CloudGuard AI API")
    tasks = await orchestrator.start()
    yield
    # Shutdown
    await orchestrator.stop()
    logger.info("CloudGuard AI API stopped")

# Create FastAPI app
app = FastAPI(
    title="CloudGuard AI",
    description="Intelligent Multi-Agent DevOps Orchestrator",
    version="0.1.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to websocket: {e}")

manager = ConnectionManager()

# ==================== REST API Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "cloudguard-ai"}

@app.get("/api/system/status", response_model=SystemStatus)
async def get_system_status():
    """Get overall system health and statistics"""
    status = await orchestrator.get_system_status()
    return SystemStatus(**status)

@app.get("/api/incidents")
async def list_incidents():
    """Get list of active incidents"""
    incidents = await orchestrator.get_active_incidents()
    return {"incidents": incidents}

@app.get("/api/incidents/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: str):
    """Get detailed information about a specific incident"""
    details = await orchestrator.get_incident_details(incident_id)
    
    if not details:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
    
    return IncidentResponse(**details)

@app.post("/api/incidents/{incident_id}/approve")
async def approve_incident_remediation(incident_id: str, request: ApprovalRequest):
    """Approve or reject remediation for an incident"""
    logger.info(f"{'Approving' if request.approve else 'Rejecting'} remediation for {incident_id}")
    
    deployment = await orchestrator.approve_remediation(incident_id, request.approve)
    
    if not deployment:
        raise HTTPException(status_code=404, detail=f"Could not process approval for {incident_id}")
    
    # Notify WebSocket clients
    await manager.broadcast({
        "type": "incident_update",
        "incident_id": incident_id,
        "action": "approved" if request.approve else "rejected"
    })
    
    return {
        "incident_id": incident_id,
        "approved": request.approve,
        "deployment": deployment.__dict__
    }

@app.get("/api/deployments")
async def get_deployment_history():
    """Get recent deployment history"""
    deployments = await orchestrator.deployment_agent.get_deployment_history(limit=20)
    return {
        "deployments": [d.__dict__ for d in deployments]
    }

@app.get("/api/agents/status")
async def get_agents_status():
    """Get health status of all agents"""
    return await orchestrator.get_system_status()

# ==================== WebSocket Endpoints ====================

@app.websocket("/ws/incidents")
async def websocket_incidents(websocket: WebSocket):
    """WebSocket for real-time incident updates"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client (for keep-alive)
            data = await websocket.receive_text()
            
            # Echo back acknowledgment
            await websocket.send_json({"type": "ack", "message": "received"})
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client disconnected from incidents WebSocket")

@app.websocket("/ws/metrics")
async def websocket_metrics(websocket: WebSocket):
    """WebSocket for real-time metrics streaming"""
    await manager.connect(websocket)
    
    try:
        import asyncio
        
        while True:
            # Simulate metrics updates every 5 seconds
            metrics = await orchestrator.monitoring_agent._collect_metrics_from_azure()
            
            await websocket.send_json({
                "type": "metrics_update",
                "metrics": metrics,
                "timestamp": __import__('datetime').datetime.now().isoformat()
            })
            
            await asyncio.sleep(5)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client disconnected from metrics WebSocket")

# ==================== Root Endpoint ====================

@app.get("/")
async def root():
    """Root endpoint with API documentation"""
    return {
        "name": "CloudGuard AI",
        "description": "Intelligent Multi-Agent DevOps Orchestrator",
        "version": "0.1.0",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "api_docs": "/docs",
            "incidents": "/api/incidents",
            "system_status": "/api/system/status",
            "agents_status": "/api/agents/status",
            "deployments": "/api/deployments",
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
