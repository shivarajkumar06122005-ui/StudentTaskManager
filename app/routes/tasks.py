
from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from datetime import date, datetime, time, timedelta

from app.schemas.task import TaskCreate, TaskResponse
from app.models.task import Task
from app.models.category import Category
from app.models.user import User
from app.database.connection import get_db
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
    responses={
        401: {"description": "Not authenticated"},
        404: {"description": "Task not found"}
    }
)


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a task for the currently authenticated user."
)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if task.category_id is not None:
        category = db.query(Category).filter(
            Category.id == task.category_id,
            Category.user_id == current_user.id
        ).first()

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    new_task = Task(
        title=task.title,
        description=task.description,
        completed=task.completed,
        priority=task.priority,
        category_id=task.category_id,
        user_id=current_user.id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

@router.get(
    "/",
    response_model=list[TaskResponse],
    summary="Get all tasks",
    description="Retrieve paginated tasks belonging to the authenticated user."
)
def get_tasks(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(
        default="id",
        pattern="^(id|title|completed|priority)$"
    ),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    completed: bool | None = Query(default=None),
    priority: str | None = Query(
        default=None,
        pattern="^(low|medium|high)$"
   ),
    search: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date cannot be later than end_date"
    )

    sort_column = {
        "id": Task.id,
        "title": Task.title,
        "completed": Task.completed,
        "priority": Task.priority
    }[sort_by]

    if order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    query = db.query(Task).filter(
        Task.user_id == current_user.id
    )

    if completed is not None:
        query = query.filter(Task.completed == completed)

    if priority is not None:
        query = query.filter(Task.priority == priority)


    if start_date is not None:
        start_datetime = datetime.combine(start_date, time.min)
        query = query.filter(Task.created_at >= start_datetime)

    if end_date is not None:
        end_datetime = datetime.combine(
            end_date + timedelta(days=1),
            time.min
        )
        query = query.filter(Task.created_at < end_datetime)


    if search is not None:
        query = query.filter(
            or_(
                Task.title.ilike(f"%{search}%"),
                Task.description.ilike(f"%{search}%")
            )
        )

    return query.order_by(sort_column).offset(skip).limit(limit).all()

@router.get(
    "/stats",
    summary="Get task statistics",
    description="Get task statistics for the authenticated user."
)
def get_task_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_tasks = db.query(func.count(Task.id)).filter(
        Task.user_id == current_user.id
    ).scalar()

    completed_tasks = db.query(func.count(Task.id)).filter(
        Task.user_id == current_user.id,
        Task.completed.is_(True)
    ).scalar()

    pending_tasks = db.query(func.count(Task.id)).filter(
        Task.user_id == current_user.id,
        Task.completed.is_(False)
    ).scalar()

    completion_percentage = (
        (completed_tasks / total_tasks) * 100
        if total_tasks > 0
        else 0
    )

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_percentage": round(completion_percentage, 2)
    }

@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
    description="Retrieve a task owned by the authenticated user."
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task



@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    description="Update an existing task owned by the authenticated user."
)
def update_task(
    task_id: int,
    updated_task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    task.title = updated_task.title
    task.description = updated_task.description
    task.completed = updated_task.completed
    task.priority = updated_task.priority

    db.commit()
    db.refresh(task)

    return task


@router.delete(
    "/{task_id}",
    summary="Delete a task",
    description="Delete a task owned by the authenticated user."
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}
