from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.db.database import get_db
from app.models.task import Task
from app.models.user import User
from app.permissions.roles import get_current_user, manager_only
from app.schemas.task import TaskAssign, TaskCreate, TaskOut, TaskStatusUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(manager_only),
):
    """Managers only: create a new task (status defaults to 'Not Assigned')."""
    task = Task(
        title=payload.title,
        description=payload.description,
        created_by_id=int(user["sub"]),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return db.query(Task).options(joinedload(Task.assigned_to)).filter(Task.id == task.id).one()


@router.post("/assign", response_model=TaskOut)
def assign_task(
    payload: TaskAssign,
    db: Session = Depends(get_db),
    user: dict = Depends(manager_only),
):
    """Managers only: assign a task to a developer and move it to 'In Progress'."""
    task = db.query(Task).filter(Task.id == payload.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    developer = (
        db.query(User)
        .filter(User.id == payload.developer_id, User.role == "developer")
        .first()
    )
    if not developer:
        raise HTTPException(status_code=404, detail="Developer not found")

    task.assigned_to_id = developer.id
    task.status = "In Progress"
    task.updated_at = datetime.now(timezone.utc)
    db.commit()

    return (
        db.query(Task)
        .options(joinedload(Task.assigned_to))
        .filter(Task.id == task.id)
        .one()
    )


@router.get("/", response_model=list[TaskOut])
def view_tasks(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """
    Managers: see all tasks.
    Developers: see only their assigned tasks.
    Uses joinedload to avoid N+1 queries on the assigned_to relationship.
    """
    query = db.query(Task).options(
        joinedload(Task.assigned_to),
        joinedload(Task.created_by),
    )

    if user["role"] == "developer":
        query = query.filter(Task.assigned_to_id == int(user["sub"]))

    return query.all()


@router.put("/{task_id}", response_model=TaskOut)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """
    Managers: update any task's status.
    Developers: update only their own assigned task's status.
    """
    task = (
        db.query(Task)
        .options(joinedload(Task.assigned_to))
        .filter(Task.id == task_id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if user["role"] == "developer" and task.assigned_to_id != int(user["sub"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update tasks assigned to you",
        )

    task.status = payload.status
    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task
