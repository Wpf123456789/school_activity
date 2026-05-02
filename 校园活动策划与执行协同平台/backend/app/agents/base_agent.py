from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio

class BaseAgent(ABC):
    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type
        self.execution_count = 0
        self.total_tokens = 0

    @abstractmethod
    async def execute(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        pass

    async def run_with_retry(
        self,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
        retry_delay: int = 5
    ) -> Dict[str, Any]:
        last_error = None
        for attempt in range(max_retries):
            try:
                result = await self.execute(input_data, context)
                self.execution_count += 1
                if "tokens_used" in result:
                    self.total_tokens += result["tokens_used"]
                return result
            except Exception as e:
                last_error = e
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                    continue
        raise last_error

    def get_stats(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "type": self.agent_type,
            "execution_count": self.execution_count,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": (
                self.total_tokens / self.execution_count if self.execution_count > 0 else 0
            )
        }

    async def validate_input(self, input_data: Dict[str, Any]) -> bool:
        required_fields = self.get_required_fields()
        return all(field in input_data for field in required_fields)

    @abstractmethod
    def get_required_fields(self) -> list:
        pass

    async def preprocess_input(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        return input_data

    async def postprocess_output(self, output: Dict[str, Any]) -> Dict[str, Any]:
        output["agent_type"] = self.agent_type
        output["execution_time"] = datetime.utcnow().isoformat()
        output["status"] = "success"
        return output

class AgentRegistry:
    _agents: Dict[str, BaseAgent] = {}

    @classmethod
    def register(cls, agent: BaseAgent):
        cls._agents[agent.agent_type] = agent

    @classmethod
    def get_agent(cls, agent_type: str) -> Optional[BaseAgent]:
        return cls._agents.get(agent_type)

    @classmethod
    def list_agents(cls) -> list:
        return [
            {
                "type": agent.agent_type,
                "name": agent.name,
                "stats": agent.get_stats()
            }
            for agent in cls._agents.values()
        ]

    @classmethod
    def clear(cls):
        cls._agents.clear()
