from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.routes.auth_routes import require_roles

router = APIRouter(prefix="/academic", tags=["Academic Performance"])


class AcademicCreate(BaseModel):
    student_id: int = Field(gt=0)
    semester: int = Field(ge=1, le=12)
    attendance_percentage: float = Field(ge=0, le=100)
    internal_marks: float = Field(ge=0, le=100)
    backlogs: int = Field(ge=0)


@router.post("/add")
def add_academic_performance(
    data: AcademicCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty")),
):
    student = db.query(Student).filter(Student.id == data.student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    performance = AcademicPerformance(**data.model_dump())

    try:
        db.add(performance)
        db.commit()
        db.refresh(performance)

        return {
            "message": "Academic performance added successfully",
            "data": {
                "id": performance.id,
                "student_id": performance.student_id,
                "semester": performance.semester,
                "attendance_percentage": performance.attendance_percentage,
                "internal_marks": performance.internal_marks,
                "backlogs": performance.backlogs,
            },
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500, detail="Could not save academic performance"
        )


@router.get("/{student_id}")
def get_academic_performance(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty")),
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    records = (
        db.query(AcademicPerformance)
        .filter(AcademicPerformance.student_id == student_id)
        .all()
    )

    return {
        "student_id": student_id,
        "student_name": student.name,
        "total_records": len(records),
        "academic_records": [
            {
                "id": record.id,
                "semester": record.semester,
                "attendance_percentage": record.attendance_percentage,
                "internal_marks": record.internal_marks,
                "backlogs": record.backlogs,
            }
            for record in records
        ],
    }
