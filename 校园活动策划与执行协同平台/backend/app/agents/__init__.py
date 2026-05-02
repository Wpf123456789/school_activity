from .base_agent import BaseAgent, AgentRegistry
from .planner_agent import PlannerAgent
from .flow_agent import FlowAgent
from .task_agent import TaskAssignmentAgent
from .risk_agent import RiskAnalysisAgent
from .promo_agent import PromotionalAgent
from .review_agent import ReviewAgent

def register_all_agents():
    agents = [
        PlannerAgent(),
        FlowAgent(),
        TaskAssignmentAgent(),
        RiskAnalysisAgent(),
        PromotionalAgent(),
        ReviewAgent()
    ]

    for agent in agents:
        AgentRegistry.register(agent)

    return agents

__all__ = [
    "BaseAgent",
    "AgentRegistry",
    "PlannerAgent",
    "FlowAgent",
    "TaskAssignmentAgent",
    "RiskAnalysisAgent",
    "PromotionalAgent",
    "ReviewAgent",
    "register_all_agents"
]
