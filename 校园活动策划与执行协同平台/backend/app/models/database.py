from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class ActivityType(str, enum.Enum):
    LECTURE = "lecture"
    COMPETITION = "competition"
    MEETING = "meeting"
    GALA = "gala"
    EXHIBITION = "exhibition"
    OTHER = "other"

class ActivityStatus(str, enum.Enum):
    PLANNING = "planning"
    PREPARING = "preparing"
    EXECUTING = "executing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class RiskSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    type = Column(Enum(ActivityType), nullable=False)
    description = Column(Text)
    target_audience = Column(String(200))
    scale = Column(Integer)  # 参与人数
    budget = Column(Float, default=0)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String(200))
    special_requirements = Column(Text)
    status = Column(Enum(ActivityStatus), default=ActivityStatus.PLANNING)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tasks = relationship("Task", back_populates="activity", cascade="all, delete-orphan")
    risks = relationship("RiskPoint", back_populates="activity", cascade="all, delete-orphan")
    executions = relationship("AgentExecution", back_populates="activity", cascade="all, delete-orphan")
    experiences = relationship("Experience", back_populates="activity", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    assignee_id = Column(String(100))
    assignee_name = Column(String(100))
    deadline = Column(DateTime)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING)
    priority = Column(Integer, default=3)  # 1-5, 1 is highest
    dependencies = Column(JSON)  # List of task IDs this task depends on
    resources = Column(JSON)  # Required resources
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    activity = relationship("Activity", back_populates="tasks")

class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    agent_type = Column(String(50), nullable=False)  # planner, flow, task, risk, promo, review
    input_context = Column(JSON)
    output_result = Column(JSON)
    execution_time = Column(DateTime, default=datetime.utcnow)
    tokens_used = Column(Integer, default=0)
    status = Column(String(20), default="success")  # success, failed, timeout
    feedback = Column(Text)

    activity = relationship("Activity", back_populates="executions")

class RiskPoint(Base):
    __tablename__ = "risk_points"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    type = Column(String(50), nullable=False)  # timing, resource, personnel, process
    description = Column(Text, nullable=False)
    severity = Column(Enum(RiskSeverity), default=RiskSeverity.MEDIUM)
    mitigation_plan = Column(Text)
    status = Column(String(20), default="identified")  # identified, mitigated, resolved
    detected_by_agent = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

    activity = relationship("Activity", back_populates="risks")

class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=True)  # Can be null for general templates
    activity_type = Column(Enum(ActivityType), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(JSON)  # List of tags for categorization
    templates = Column(JSON)  # Reusable templates extracted
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    activity = relationship("Activity", back_populates="experiences")

class ProjectContext(Base):
    __tablename__ = "project_contexts"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    context_type = Column(String(50), nullable=False)  # meeting_notes, task_updates, collaboration
    content = Column(Text, nullable=False)
    metadata = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class PromotionalContent(Base):
    __tablename__ = "promotional_contents"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activities.id"), nullable=False)
    content_type = Column(String(50), nullable=False)  # announcement, reminder, social_media
    platform = Column(String(50))  # wechat, qq, email, etc.
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
