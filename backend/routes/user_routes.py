
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pwdlib import PasswordHash

from backend.database import get_db
from backend.models.user import User
from backend.models.student import Student
from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)

password_hash = PasswordHash.recommended()


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role: str = "faculty"


class StudentAccountCreate(BaseModel):
    student_record_id: int
    password: str = Field(min_length=12, max_length=128)


@router.post("/create")
def create_faculty(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    if payload.role != "faculty":
        raise HTTPException(400, "Only faculty accounts can be created here.")

    email = str(payload.email).strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "Email already registered.")

    user = User(
        name=payload.name.strip(),
        email=email,
        hashed_password=password_hash.hash(payload.password),
        role="faculty",
        is_active=True
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered.")

    return {
        "message": "Faculty account created successfully.",
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }


@router.post("/create-student")
def create_student_account(
    payload: StudentAccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    student = db.query(Student).filter(
        Student.id == payload.student_record_id
    ).first()

    if not student:
        raise HTTPException(404, "Student record not found.")

    if student.user_id is not None:
        raise HTTPException(409, "This student already has a login account.")

    email = student.email.strip().lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(
            409,
            "This email already belongs to another user account."
        )

    user = User(
        name=student.name,
        email=email,
        hashed_password=password_hash.hash(payload.password),
        role="student",
        is_active=True
    )

    try:
        db.add(user)
        db.flush()

        student.user_id = user.id

        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Could not link student account.")

    except Exception:
        db.rollback()
        raise HTTPException(500, "Student account creation failed.")

    return {
        "message": "Student login account created and linked successfully.",
        "user_id": user.id,
        "student_record_id": student.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }
