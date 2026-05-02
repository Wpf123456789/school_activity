from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.models.database import Activity
from app.models.schemas import (
    ActivityCreate,
    ActivityUpdate,
    ActivityResponse,
    ActivityStatus
)

router = APIRouter(prefix="/activities", tags=["活动管理"])

@router.post("/", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
async def create_activity(
    activity: ActivityCreate,
    db: AsyncSession = Depends(get_db)
):
    db_activity = Activity(
        title=activity.title,
        type=activity.type.value,
        description=activity.description,
        target_audience=activity.target_audience,
        scale=activity.scale,
        budget=activity.budget,
        start_time=activity.start_time,
        end_time=activity.end_time,
        location=activity.location,
        special_requirements=activity.special_requirements,
        status=ActivityStatus.PLANNING.value
    )

    db.add(db_activity)
    await db.commit()
    await db.refresh(db_activity)

    return db_activity

@router.get("/", response_model=List[ActivityResponse])
async def list_activities(
    skip: int = 0,
    limit: int = 100,
    status_filter: ActivityStatus = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Activity)

    if status_filter:
        query = query.where(Activity.status == status_filter.value)

    query = query.offset(skip).limit(limit).order_by(Activity.created_at.desc())

    result = await db.execute(query)
    activities = result.scalars().all()

    return activities

@router.get("/{activity_id}", response_model=ActivityResponse)
async def get_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    return activity

@router.put("/{activity_id}", response_model=ActivityResponse)
async def update_activity(
    activity_id: int,
    activity_update: ActivityUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    update_data = activity_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(value, 'value'):
            setattr(activity, key, value.value)
        else:
            setattr(activity, key, value)

    await db.commit()
    await db.refresh(activity)

    return activity

@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    await db.delete(activity)
    await db.commit()

    return None
