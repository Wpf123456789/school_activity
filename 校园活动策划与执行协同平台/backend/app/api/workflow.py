from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Dict, Any
from app.core.database import get_db
from app.agents.main_controller import MainControllerAgent
from app.agents import register_all_agents
from app.models.database import Activity, Task, RiskPoint, AgentExecution
from app.models.schemas import AgentRequest
from datetime import datetime

router = APIRouter(prefix="/workflow", tags=["工作流"])

controller = MainControllerAgent()
register_all_agents()

@router.post("/execute")
async def execute_full_workflow(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity_input = {
        "title": activity.title,
        "type": activity.type.value if hasattr(activity.type, 'value') else activity.type,
        "description": activity.description,
        "target_audience": activity.target_audience,
        "scale": activity.scale,
        "budget": activity.budget,
        "start_time": activity.start_time.isoformat() if activity.start_time else None,
        "end_time": activity.end_time.isoformat() if activity.end_time else None,
        "location": activity.location,
        "special_requirements": activity.special_requirements
    }

    workflow_result = await controller.execute_full_workflow(activity_input, activity_id)

    for agent_type, result in workflow_result.get("results", {}).items():
        execution = AgentExecution(
            activity_id=activity_id,
            agent_type=agent_type,
            input_context=activity_input,
            output_result=result,
            tokens_used=result.get("tokens_used", 0),
            status="success"
        )
        db.add(execution)

    await db.commit()

    if workflow_result.get("status") == "failed":
        raise HTTPException(status_code=500, detail=workflow_result.get("errors", ["Workflow execution failed"]))

    return {
        "status": "success",
        "activity_id": activity_id,
        "workflow_result": workflow_result,
        "message": "Workflow completed successfully"
    }

@router.post("/execute-phase")
async def execute_single_phase(
    phase: str,
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    previous_results = {}

    task_result = await db.execute(
        select(AgentExecution)
        .where(AgentExecution.activity_id == activity_id)
        .order_by(AgentExecution.execution_time.desc())
    )
    previous_executions = task_result.scalars().all()

    for execution in previous_executions:
        if execution.output_result:
            previous_results[execution.agent_type] = execution.output_result

    activity_input = {
        "title": activity.title,
        "type": activity.type.value if hasattr(activity.type, 'value') else activity.type,
        "description": activity.description,
        "target_audience": activity.target_audience,
        "scale": activity.scale,
        "budget": activity.budget,
        "start_time": activity.start_time.isoformat() if activity.start_time else None,
        "end_time": activity.end_time.isoformat() if activity.end_time else None,
        "location": activity.location,
        "special_requirements": activity.special_requirements
    }

    try:
        phase_result = await controller.execute_single_phase(
            phase,
            activity_input,
            previous_results
        )

        execution = AgentExecution(
            activity_id=activity_id,
            agent_type=phase,
            input_context=activity_input,
            output_result=phase_result,
            tokens_used=phase_result.get("tokens_used", 0),
            status="success"
        )
        db.add(execution)
        await db.commit()

        return {
            "status": "success",
            "phase": phase,
            "result": phase_result
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{activity_id}")
async def get_workflow_status(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    task_result = await db.execute(
        select(AgentExecution)
        .where(AgentExecution.activity_id == activity_id)
        .order_by(AgentExecution.execution_time.desc())
    )
    executions = task_result.scalars().all()

    completed_agents = list(set(ex.agent_type for ex in executions))
    workflow_phases = ["planning", "flow_breakdown", "task_assignment", "risk_analysis", "promotion", "review"]

    return {
        "activity_id": activity_id,
        "completed_agents": completed_agents,
        "progress": len(completed_agents) / len(workflow_phases) * 100,
        "executions": [
            {
                "agent_type": ex.agent_type,
                "execution_time": ex.execution_time.isoformat() if ex.execution_time else None,
                "status": ex.status,
                "tokens_used": ex.tokens_used
            }
            for ex in executions
        ]
    }

@router.post("/tasks/sync")
async def sync_tasks_from_workflow(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    task_result = await db.execute(
        select(AgentExecution)
        .where(AgentExecution.activity_id == activity_id)
        .where(AgentExecution.agent_type == "task")
    )
    task_execution = task_result.scalar_one_or_none()

    if not task_execution or not task_execution.output_result:
        raise HTTPException(status_code=404, detail="Task assignment not found")

    task_assignments = task_execution.output_result.get("task_assignments", [])

    for task_data in task_assignments:
        task = Task(
            activity_id=activity_id,
            title=task_data.get("name", "Untitled Task"),
            description=task_data.get("description", ""),
            assignee_id=task_data.get("assignee", ""),
            assignee_name=task_data.get("assignee_role", ""),
            priority=task_data.get("priority", 3),
            dependencies=task_data.get("dependencies", [])
        )
        db.add(task)

    await db.commit()

    return {
        "status": "success",
        "tasks_created": len(task_assignments),
        "message": f"Successfully synced {len(task_assignments)} tasks"
    }

@router.post("/risks/sync")
async def sync_risks_from_workflow(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    risk_result = await db.execute(
        select(AgentExecution)
        .where(AgentExecution.activity_id == activity_id)
        .where(AgentExecution.agent_type == "risk")
    )
    risk_execution = risk_result.scalar_one_or_none()

    if not risk_execution or not risk_execution.output_result:
        raise HTTPException(status_code=404, detail="Risk analysis not found")

    identified_risks = risk_execution.output_result.get("identified_risks", [])

    for risk_data in identified_risks:
        risk = RiskPoint(
            activity_id=activity_id,
            type=risk_data.get("type", "unknown"),
            description=risk_data.get("description", ""),
            severity=risk_data.get("severity", "medium"),
            mitigation_plan=risk_data.get("mitigation_plan", ""),
            detected_by_agent="risk"
        )
        db.add(risk)

    await db.commit()

    return {
        "status": "success",
        "risks_created": len(identified_risks),
        "message": f"Successfully synced {len(identified_risks)} risks"
    }
