
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field

from backend.database import get_db
from backend.models.student import Student
from backend.routes.auth_routes import require_roles

router = APIRouter(prefix="/students", tags=["Students"])


class StudentCreate(BaseModel):
    student_id: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)
    semester: int = Field(ge=1, le=12)


@router.post("/register")
def register_student(
    student: StudentCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_roles("admin"))
):
    existing = (
        db.query(Student)
        .filter(
            (Student.student_id == student.student_id)
            | (Student.email == student.email)
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409, detail="Student ID or email already exists"
        )

    new_student = Student(**student.model_dump())

    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return {
            "message": "Student registered successfully",
            "student_id": new_student.student_id,
            "name": new_student.name,
        }

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student registration failed")


@router.get("/")
def get_all_students(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty"))
):
    students = db.query(Student).all()

    return {
        "total_students": len(students),
        "students": [
            {
                "id": student.id,
                "student_id": student.student_id,
                "name": student.name,
                "email": student.email,
                "department": student.department,
                "semester": student.semester,
            }
            for student in students
        ],
    }


@router.get("/{student_id}")
def get_student_by_id(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty"))
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return {
        "id": student.id,
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "department": student.department,
        "semester": student.semester,
    }


class StudentUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(min_length=1, max_length=100)
    semester: int = Field(ge=1, le=12)


@router.put("/{student_id}")
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_roles("admin"))
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    existing_email = (
        db.query(Student)
        .filter(Student.email == student_data.email, Student.id != student_id)
        .first()
    )

    if existing_email:
        raise HTTPException(status_code=409, detail="Email already exists")

    student.name = student_data.name
    student.email = student_data.email
    student.department = student_data.department
    student.semester = student_data.semester

    try:
        db.commit()
        db.refresh(student)

        return {
            "message": "Student updated successfully",
            "student": {
                "id": student.id,
                "student_id": student.student_id,
                "name": student.name,
                "email": student.email,
                "department": student.department,
                "semester": student.semester,
            },
        }

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student update failed")


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_roles("admin"))
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    try:
        db.delete(student)
        db.commit()

        return {
            "message": "Student deleted successfully",
            "student_id": student.student_id,
        }

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Student deletion failed")
