from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class ActivityType(str, Enum):
    LECTURE = "lecture"
    COMPETITION = "competition"
    MEETING = "meeting"
    GALA = "gala"
    EXHIBITION = "exhibition"
    OTHER = "other"

class ActivityStatus(str, Enum):
    PLANNING = "planning"
    PREPARING = "preparing"
    EXECUTING = "executing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class RiskSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ActivityCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    type: ActivityType
    description: Optional[str] = None
    target_audience: Optional[str] = None
    scale: Optional[int] = Field(None, ge=1)
    budget: Optional[float] = Field(None, ge=0)
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    special_requirements: Optional[str] = None

class ActivityUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    target_audience: Optional[str] = None
    scale: Optional[int] = Field(None, ge=1)
    budget: Optional[float] = Field(None, ge=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    special_requirements: Optional[str] = None
    status: Optional[ActivityStatus] = None

class TaskCreate(BaseModel):
    activity_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[str] = None
    assignee_name: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: int = Field(3, ge=1, le=5)
    dependencies: Optional[List[int]] = []
    resources: Optional[Dict[str, Any]] = {}

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[str] = None
    assignee_name: Optional[str] = None
    deadline: Optional[datetime] = None
    status: Optional[TaskStatus] = None
    priority: Optional[int] = Field(None, ge=1, le=5)

class RiskPointCreate(BaseModel):
    activity_id: int
    type: str
    description: str
    severity: RiskSeverity = RiskSeverity.MEDIUM
    mitigation_plan: Optional[str] = None

class AgentExecutionCreate(BaseModel):
    activity_id: int
    agent_type: str
    input_context: Dict[str, Any]
    output_result: Dict[str, Any]
    tokens_used: int = 0
    status: str = "success"
    feedback: Optional[str] = None

class ExperienceCreate(BaseModel):
    activity_id: Optional[int] = None
    activity_type: ActivityType
    title: str = Field(..., min_length=1, max_length=200)
    content: str
    tags: Optional[List[str]] = []
    templates: Optional[Dict[str, Any]] = {}

class ProjectContextCreate(BaseModel):
    activity_id: int
    context_type: str
    content: str
    metadata: Optional[Dict[str, Any]] = {}

class PromotionalContentCreate(BaseModel):
    activity_id: int
    content_type: str
    platform: Optional[str] = None
    content: str

class AgentRequest(BaseModel):
    activity_id: int
    agent_type: str
    input_data: Dict[str, Any]
    context_window: Optional[int] = Field(100000, description="Context window size in tokens")

class ActivityResponse(BaseModel):
    id: int
    title: str
    type: ActivityType
    description: Optional[str]
    target_audience: Optional[str]
    scale: Optional[int]
    budget: Optional[float]
    start_time: datetime
    end_time: datetime
    location: Optional[str]
    special_requirements: Optional[str]
    status: ActivityStatus
    created_by: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TaskResponse(BaseModel):
    id: int
    activity_id: int
    title: str
    description: Optional[str]
    assignee_id: Optional[str]
    assignee_name: Optional[str]
    deadline: Optional[datetime]
    status: TaskStatus
    priority: int
    dependencies: Optional[List[int]]
    resources: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class RiskPointResponse(BaseModel):
    id: int
    activity_id: int
    type: str
    description: str
    severity: RiskSeverity
    mitigation_plan: Optional[str]
    status: str
    detected_by_agent: Optional[str]
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

class AgentExecutionResponse(BaseModel):
    id: int
    activity_id: int
    agent_type: str
    input_context: Dict[str, Any]
    output_result: Dict[str, Any]
    execution_time: datetime
    tokens_used: int
    status: str
    feedback: Optional[str]

    class Config:
        from_attributes = True

class ExperienceResponse(BaseModel):
    id: int
    activity_id: Optional[int]
    activity_type: ActivityType
    title: str
    content: str
    tags: Optional[List[str]]
    templates: Optional[Dict[str, Any]]
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True

class WorkflowState(BaseModel):
    activity_id: int
    current_phase: str
    completed_agents: List[str] = []
    current_agent: Optional[str] = None
    context: Dict[str, Any] = {}
    results: Dict[str, Any] = {}
    errors: List[str] = []
    started_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
