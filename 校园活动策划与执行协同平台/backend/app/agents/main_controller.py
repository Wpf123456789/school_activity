from typing import Dict, Any, Optional, List
from datetime import datetime
from app.agents import (
    AgentRegistry,
    PlannerAgent,
    FlowAgent,
    TaskAssignmentAgent,
    RiskAnalysisAgent,
    PromotionalAgent,
    ReviewAgent
)
from app.core.context_manager import ProjectContextManager

class MainControllerAgent:
    def __init__(self):
        self.context_manager = ProjectContextManager()
        self.register_sub_agents()
        self.workflow_phases = [
            "planning",
            "flow_breakdown",
            "task_assignment",
            "risk_analysis",
            "promotion",
            "execution",
            "review"
        ]

    def register_sub_agents(self):
        self.agents = {
            "planner": PlannerAgent(),
            "flow": FlowAgent(),
            "task": TaskAssignmentAgent(),
            "risk": RiskAnalysisAgent(),
            "promo": PromotionalAgent(),
            "review": ReviewAgent()
        }

        for agent in self.agents.values():
            AgentRegistry.register(agent)

    async def execute_full_workflow(
        self,
        activity_input: Dict[str, Any],
        activity_id: Optional[int] = None
    ) -> Dict[str, Any]:
        workflow_state = {
            "activity_id": activity_id,
            "current_phase": "initializing",
            "completed_agents": [],
            "results": {},
            "errors": [],
            "started_at": datetime.utcnow(),
            "activity_input": activity_input
        }

        try:
            workflow_state = await self._phase_planning(workflow_state)
            workflow_state = await self._phase_flow_breakdown(workflow_state)
            workflow_state = await self._phase_task_assignment(workflow_state)
            workflow_state = await self._phase_risk_analysis(workflow_state)
            workflow_state = await self._phase_promotion(workflow_state)

            workflow_state["current_phase"] = "completed"
            workflow_state["status"] = "success"
            workflow_state["completed_at"] = datetime.utcnow()

        except Exception as e:
            workflow_state["current_phase"] = "failed"
            workflow_state["status"] = "failed"
            workflow_state["errors"].append(str(e))

        return workflow_state

    async def execute_single_phase(
        self,
        phase: str,
        activity_input: Dict[str, Any],
        previous_results: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        phase_methods = {
            "planning": self._phase_planning,
            "flow_breakdown": self._phase_flow_breakdown,
            "task_assignment": self._phase_task_assignment,
            "risk_analysis": self._phase_risk_analysis,
            "promotion": self._phase_promotion,
            "review": self._phase_review
        }

        if phase not in phase_methods:
            raise ValueError(f"Unknown phase: {phase}")

        workflow_state = {
            "activity_input": activity_input,
            "results": previous_results or {},
            "current_phase": phase
        }

        return await phase_methods[phase](workflow_state)

    async def _phase_planning(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "planning"

        planner = self.agents["planner"]
        activity_input = workflow_state["activity_input"]

        result = await planner.execute(activity_input)

        workflow_state["results"]["planning"] = result
        workflow_state["completed_agents"].append("planner")

        self.context_manager.add_to_layer(
            "current",
            "plan",
            result["plan"]
        )

        return workflow_state

    async def _phase_flow_breakdown(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "flow_breakdown"

        flow_agent = self.agents["flow"]
        flow_input = {
            "activity_id": workflow_state.get("activity_id", 0),
            "plan": workflow_state["results"]["planning"]["plan"],
            **workflow_state["activity_input"]
        }

        result = await flow_agent.execute(flow_input)

        workflow_state["results"]["flow"] = result
        workflow_state["completed_agents"].append("flow")

        self.context_manager.add_to_layer(
            "current",
            "timeline",
            result["timeline"]
        )

        return workflow_state

    async def _phase_task_assignment(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "task_assignment"

        task_agent = self.agents["task"]
        task_input = {
            "activity_id": workflow_state.get("activity_id", 0),
            "timeline": workflow_state["results"]["flow"]["timeline"],
            "activity_type": workflow_state["activity_input"].get("type", "other")
        }

        result = await task_agent.execute(task_input)

        workflow_state["results"]["task_assignment"] = result
        workflow_state["completed_agents"].append("task")

        self.context_manager.add_to_layer(
            "current",
            "tasks",
            result["task_assignments"]
        )

        return workflow_state

    async def _phase_risk_analysis(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "risk_analysis"

        risk_agent = self.agents["risk"]
        risk_input = {
            "activity_id": workflow_state.get("activity_id", 0),
            "tasks": workflow_state["results"]["task_assignment"]["task_assignments"],
            "timeline": workflow_state["results"]["flow"]["timeline"],
            "activity_type": workflow_state["activity_input"].get("type", "other")
        }

        result = await risk_agent.execute(risk_input)

        workflow_state["results"]["risk_analysis"] = result
        workflow_state["completed_agents"].append("risk")

        self.context_manager.add_to_layer(
            "current",
            "risks",
            result["identified_risks"]
        )

        return workflow_state

    async def _phase_promotion(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "promotion"

        promo_agent = self.agents["promo"]
        promo_input = {
            "activity_id": workflow_state.get("activity_id", 0),
            "activity_info": {
                **workflow_state["activity_input"],
                "plan": workflow_state["results"]["planning"]["plan"]
            }
        }

        result = await promo_agent.execute(promo_input)

        workflow_state["results"]["promotion"] = result
        workflow_state["completed_agents"].append("promo")

        self.context_manager.add_to_layer(
            "current",
            "promotion",
            result["promotional_materials"]
        )

        return workflow_state

    async def _phase_review(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        workflow_state["current_phase"] = "review"

        review_agent = self.agents["review"]
        review_input = {
            "activity_id": workflow_state.get("activity_id", 0),
            "execution_records": workflow_state.get("execution_records", []),
            "activity_type": workflow_state["activity_input"].get("type", "other"),
            "title": workflow_state["activity_input"].get("title", "")
        }

        result = await review_agent.execute(review_input)

        workflow_state["results"]["review"] = result
        workflow_state["completed_agents"].append("review")

        self.context_manager.add_to_layer(
            "historical",
            f"review_{workflow_state.get('activity_id', 'new')}",
            result["review_report"]
        )

        return workflow_state

    def get_context(self) -> str:
        return self.context_manager.get_context()

    def reset_context(self):
        self.context_manager.reset()

    def get_workflow_status(self, workflow_state: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "current_phase": workflow_state.get("current_phase"),
            "completed_agents": workflow_state.get("completed_agents", []),
            "progress": len(workflow_state.get("completed_agents", [])) / len(self.workflow_phases) * 100,
            "errors": workflow_state.get("errors", [])
        }
