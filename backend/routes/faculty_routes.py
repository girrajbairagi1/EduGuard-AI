
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.student_ml_profile import StudentMLProfile
from backend.models.mentor_note import MentorNote
from backend.models.user import User
from backend.routes.auth_routes import get_current_user, require_roles


router = APIRouter(
    prefix="/faculty",
    tags=["Faculty Dashboard"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)


class MentorNoteCreate(BaseModel):
    student_id: int = Field(gt=0)
    # Accepted for compatibility with the existing frontend.
    # The server does not trust this value; authenticated user name is used.
    faculty_name: str | None = Field(default=None, max_length=100)
    note: str = Field(min_length=1, max_length=2000)
    follow_up_date: date | None = None


class MentorNoteUpdate(BaseModel):
    status: str = Field(
        pattern="^(Pending|In Progress|Completed)$"
    )


def serialize_note(item: MentorNote):
    return {
        "id": item.id,
        "student_id": item.student_id,
        "faculty_name": item.faculty_name,
        "note": item.note,
        "status": item.status,
        "follow_up_date": (
            item.follow_up_date.isoformat()
            if item.follow_up_date else None
        ),
        "created_at": (
            item.created_at.isoformat()
            if item.created_at else None
        )
    }


@router.get("/students")
def get_faculty_students(
    db: Session = Depends(get_db)
):
    students = db.query(Student).order_by(Student.id).all()

    result = []

    for student in students:
        latest_academic = (
            db.query(AcademicPerformance)
            .filter(
                AcademicPerformance.student_id == student.id
            )
            .order_by(
                AcademicPerformance.semester.desc(),
                AcademicPerformance.id.desc()
            )
            .first()
        )

        profile = (
            db.query(StudentMLProfile)
            .filter(
                StudentMLProfile.student_id == student.id
            )
            .first()
        )

        pending_notes = (
            db.query(MentorNote)
            .filter(
                MentorNote.student_id == student.id,
                MentorNote.status != "Completed"
            )
            .count()
        )

        result.append({
            "id": student.id,
            "student_id": student.student_id,
            "name": student.name,
            "email": student.email,
            "department": student.department,
            "semester": student.semester,
            "academic_record_available": latest_academic is not None,
            "attendance": (
                latest_academic.attendance_percentage
                if latest_academic else None
            ),
            "internal_marks": (
                latest_academic.internal_marks
                if latest_academic else None
            ),
            "backlogs": (
                latest_academic.backlogs
                if latest_academic else None
            ),
            "ml_profile_available": profile is not None,
            "open_mentor_notes": pending_notes
        })

    return {
        "total_students": len(result),
        "students": result
    }


@router.get("/students/{student_id}/overview")
def get_student_overview(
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

    records = (
        db.query(AcademicPerformance)
        .filter(
            AcademicPerformance.student_id == student_id
        )
        .order_by(
            AcademicPerformance.semester.desc(),
            AcademicPerformance.id.desc()
        )
        .all()
    )

    notes = (
        db.query(MentorNote)
        .filter(
            MentorNote.student_id == student_id
        )
        .order_by(MentorNote.created_at.desc())
        .all()
    )

    profile = (
        db.query(StudentMLProfile)
        .filter(
            StudentMLProfile.student_id == student_id
        )
        .first()
    )

    return {
        "student": {
            "id": student.id,
            "student_id": student.student_id,
            "name": student.name,
            "email": student.email,
            "department": student.department,
            "semester": student.semester
        },
        "academic_records": [
            {
                "semester": record.semester,
                "attendance": record.attendance_percentage,
                "internal_marks": record.internal_marks,
                "backlogs": record.backlogs
            }
            for record in records
        ],
        "ml_profile_available": profile is not None,
        "mentor_notes": [
            serialize_note(note)
            for note in notes
        ]
    }


@router.post("/mentor-notes", status_code=status.HTTP_201_CREATED)
def create_mentor_note(
    data: MentorNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = db.query(Student).filter(
        Student.id == data.student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    note = MentorNote(
        student_id=data.student_id,
        faculty_name=current_user.name,
        note=data.note.strip(),
        follow_up_date=data.follow_up_date
    )

    if not note.note:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mentor note cannot be empty"
        )

    try:
        db.add(note)
        db.commit()
        db.refresh(note)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create mentor note"
        )

    return {
        "message": "Mentor note created successfully",
        "mentor_note": serialize_note(note)
    }


@router.get("/mentor-notes")
def get_all_mentor_notes(
    db: Session = Depends(get_db)
):
    notes = (
        db.query(MentorNote)
        .order_by(MentorNote.created_at.desc())
        .all()
    )

    return {
        "total_notes": len(notes),
        "mentor_notes": [
            serialize_note(note)
            for note in notes
        ]
    }


@router.patch("/mentor-notes/{note_id}")
def update_mentor_note_status(
    note_id: int,
    data: MentorNoteUpdate,
    db: Session = Depends(get_db)
):
    note = db.query(MentorNote).filter(
        MentorNote.id == note_id
    ).first()

    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor note not found"
        )

    note.status = data.status

    try:
        db.commit()
        db.refresh(note)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update mentor note"
        )

    return {
        "message": "Mentor note status updated",
        "mentor_note": serialize_note(note)
    }
