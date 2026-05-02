from fastapi import APIRouter
from app.agents import AgentRegistry

router = APIRouter(prefix="/agents", tags=["Agent管理"])

@router.get("/")
async def list_agents():
    agents = AgentRegistry.list_agents()
    return {
        "total": len(agents),
        "agents": agents
    }

@router.get("/{agent_type}")
async def get_agent_info(agent_type: str):
    agent = AgentRegistry.get_agent(agent_type)
    if not agent:
        return {
            "error": f"Agent {agent_type} not found"
        }

    return {
        "name": agent.name,
        "type": agent.agent_type,
        "stats": agent.get_stats(),
        "required_fields": agent.get_required_fields()
    }
