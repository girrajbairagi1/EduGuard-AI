
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from backend.database import get_db
from backend.models.student import Student
from backend.models.student_ml_profile import StudentMLProfile
from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/ml/profile",
    tags=["ML Student Profile"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)


class MLProfileCreate(BaseModel):
    course: int = Field(ge=0)
    application_mode: int = Field(ge=0)
    previous_qualification: int = Field(ge=0)
    previous_qualification_grade: float = Field(ge=0)
    admission_grade: float = Field(ge=0)
    daytime_evening_attendance: int = Field(ge=0, le=1)

    debtor: int = Field(ge=0, le=1)
    tuition_fees_up_to_date: int = Field(ge=0, le=1)
    scholarship_holder: int = Field(ge=0, le=1)
    age_at_enrollment: int = Field(ge=0)

    curricular_units_1st_sem_enrolled: int = Field(ge=0)
    curricular_units_1st_sem_evaluations: int = Field(ge=0)
    curricular_units_1st_sem_approved: int = Field(ge=0)
    curricular_units_1st_sem_grade: float = Field(ge=0)
    curricular_units_1st_sem_without_evaluations: int = Field(ge=0)


def profile_to_dict(profile):
    return {
        "id": profile.id,
        "student_id": profile.student_id,
        "course": profile.course,
        "application_mode": profile.application_mode,
        "previous_qualification": profile.previous_qualification,
        "previous_qualification_grade": profile.previous_qualification_grade,
        "admission_grade": profile.admission_grade,
        "daytime_evening_attendance": profile.daytime_evening_attendance,
        "debtor": profile.debtor,
        "tuition_fees_up_to_date": profile.tuition_fees_up_to_date,
        "scholarship_holder": profile.scholarship_holder,
        "age_at_enrollment": profile.age_at_enrollment,
        "curricular_units_1st_sem_enrolled": profile.curricular_units_1st_sem_enrolled,
        "curricular_units_1st_sem_evaluations": profile.curricular_units_1st_sem_evaluations,
        "curricular_units_1st_sem_approved": profile.curricular_units_1st_sem_approved,
        "curricular_units_1st_sem_grade": profile.curricular_units_1st_sem_grade,
        "curricular_units_1st_sem_without_evaluations": profile.curricular_units_1st_sem_without_evaluations,
    }


@router.post("/{student_id}")
def save_ml_profile(
    student_id: int,
    data: MLProfileCreate,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    profile = (
        db.query(StudentMLProfile)
        .filter(StudentMLProfile.student_id == student_id)
        .first()
    )

    try:
        if profile:
            for key, value in data.model_dump().items():
                setattr(profile, key, value)
            message = "ML profile updated successfully"
        else:
            profile = StudentMLProfile(
                student_id=student_id,
                **data.model_dump()
            )
            db.add(profile)
            message = "ML profile saved successfully"

        db.commit()
        db.refresh(profile)

        return {
            "message": message,
            "profile": profile_to_dict(profile)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save ML profile"
        )


@router.get("/{student_id}")
def get_ml_profile(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    profile = (
        db.query(StudentMLProfile)
        .filter(StudentMLProfile.student_id == student_id)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="ML profile not found for this student"
        )

    return {
        "student_name": student.name,
        "profile": profile_to_dict(profile)
    }
