
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.action_plan import ActionPlan, ActionPlanTask
from backend.routes.auth_routes import require_roles


router = APIRouter(
    prefix="/action-plans",
    tags=["Student Success Action Plans"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)


class TaskStatusUpdate(BaseModel):
    status: Literal["Pending", "In Progress", "Completed"]


def create_task(title, description, category, priority="Medium"):
    return {
        "title": title,
        "description": description,
        "category": category,
        "priority": priority
    }


def generate_recommendations(academic):
    tasks = []

    if academic is None:
        tasks.extend([
            create_task(
                "Complete academic profile",
                "Add attendance, internal marks and backlog details "
                "to receive personalized recommendations.",
                "Academic",
                "High"
            ),
            create_task(
                "Meet your faculty mentor",
                "Discuss your academic progress and prepare "
                "a study improvement plan.",
                "Mentoring",
                "Medium"
            )
        ])

    else:
        attendance = academic.attendance_percentage or 0
        marks = academic.internal_marks or 0
        backlogs = academic.backlogs or 0

        if attendance < 75:
            tasks.append(
                create_task(
                    "Improve class attendance",
                    f"Your recorded attendance is {attendance}%. "
                    "Discuss an achievable improvement plan "
                    "with your faculty.",
                    "Academic",
                    "High"
                )
            )
        else:
            tasks.append(
                create_task(
                    "Maintain consistent attendance",
                    f"Your recorded attendance is {attendance}%. "
                    "Continue attending classes regularly.",
                    "Academic",
                    "Low"
                )
            )

        if marks < 50:
            tasks.append(
                create_task(
                    "Strengthen subject fundamentals",
                    f"Your recorded internal marks are {marks}. "
                    "Identify difficult topics and follow a "
                    "weekly revision schedule.",
                    "Study",
                    "High"
                )
            )
        else:
            tasks.append(
                create_task(
                    "Continue regular revision",
                    f"Your recorded internal marks are {marks}. "
                    "Practice questions regularly to maintain progress.",
                    "Study",
                    "Medium"
                )
            )

        if backlogs > 0:
            tasks.append(
                create_task(
                    "Prepare a backlog clearance plan",
                    f"You have {backlogs} recorded backlog(s). "
                    "List the subjects and prepare a revision "
                    "schedule with faculty guidance.",
                    "Backlog",
                    "High"
                )
            )
        else:
            tasks.append(
                create_task(
                    "Maintain academic consistency",
                    "No backlogs are currently recorded. "
                    "Keep up with assignments and assessments.",
                    "Academic",
                    "Low"
                )
            )

        tasks.append(
            create_task(
                "Schedule a faculty mentoring discussion",
                "Discuss your academic progress and ask for "
                "guidance on areas where you need support.",
                "Mentoring",
                "Medium"
            )
        )

    tasks.append(
        create_task(
            "Build career-related skills",
            "Practice Python, SQL and Git through small practical "
            "projects and maintain a record of your progress.",
            "Career",
            "Medium"
        )
    )

    return tasks


def serialize_task(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "priority": task.priority,
        "status": task.status
    }


@router.post("/generate/{student_id}")
def generate_action_plan(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    academic = (
        db.query(AcademicPerformance)
        .filter(AcademicPerformance.student_id == student_id)
        .order_by(
            AcademicPerformance.semester.desc(),
            AcademicPerformance.id.desc()
        )
        .first()
    )

    recommendations = generate_recommendations(academic)

    plan = ActionPlan(
        student_id=student_id,
        title="Personalized Student Success Action Plan",
        summary=(
            "A personalized support plan generated from the "
            "student's available academic information. "
            "Recommendations should be reviewed with faculty."
        ),
        status="Active"
    )

    try:
        db.add(plan)
        db.flush()

        saved_tasks = []

        for item in recommendations:
            task = ActionPlanTask(
                plan_id=plan.id,
                title=item["title"],
                description=item["description"],
                category=item["category"],
                priority=item["priority"],
                status="Pending"
            )

            db.add(task)
            saved_tasks.append(task)

        db.commit()
        db.refresh(plan)

        for task in saved_tasks:
            db.refresh(task)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate action plan"
        )

    return {
        "message": "Student success action plan generated successfully",
        "student_id": student_id,
        "student_name": student.name,
        "plan_id": plan.id,
        "summary": plan.summary,
        "total_tasks": len(saved_tasks),
        "tasks": [
            serialize_task(task)
            for task in saved_tasks
        ]
    }


@router.get("/student/{student_id}")
def get_student_action_plans(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    plans = (
        db.query(ActionPlan)
        .filter(ActionPlan.student_id == student_id)
        .order_by(ActionPlan.id.desc())
        .all()
    )

    plan_ids = [plan.id for plan in plans]

    tasks = []

    if plan_ids:
        tasks = (
            db.query(ActionPlanTask)
            .filter(ActionPlanTask.plan_id.in_(plan_ids))
            .order_by(ActionPlanTask.id.asc())
            .all()
        )

    tasks_by_plan = {}

    for task in tasks:
        tasks_by_plan.setdefault(task.plan_id, []).append(task)

    result = []

    for plan in plans:
        plan_tasks = tasks_by_plan.get(plan.id, [])

        result.append({
            "plan_id": plan.id,
            "title": plan.title,
            "summary": plan.summary,
            "status": plan.status,
            "created_at": plan.created_at,
            "total_tasks": len(plan_tasks),
            "completed_tasks": sum(
                1 for task in plan_tasks
                if task.status == "Completed"
            ),
            "tasks": [
                serialize_task(task)
                for task in plan_tasks
            ]
        })

    return {
        "student_id": student_id,
        "student_name": student.name,
        "total_plans": len(result),
        "action_plans": result
    }


@router.patch("/tasks/{task_id}")
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    db: Session = Depends(get_db)
):
    task = db.query(ActionPlanTask).filter(
        ActionPlanTask.id == task_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan task not found"
        )

    task.status = payload.status

    try:
        db.commit()
        db.refresh(task)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update task status"
        )

    return {
        "message": "Task status updated successfully",
        "task_id": task.id,
        "status": task.status
    }
