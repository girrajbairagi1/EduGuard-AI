import os
from io import BytesIO

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from PIL import Image

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field

from backend.database import get_db
from backend.models.student import Student
from backend.routes.auth_routes import require_roles

load_dotenv()

router = APIRouter(prefix="/students", tags=["Students"])

MAX_PHOTO_SIZE = 5 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


def configure_cloudinary():
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        raise HTTPException(
            status_code=503,
            detail="Photo storage is not configured. Contact administrator."
        )

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True
    )


def student_response(student):
    return {
        "id": student.id,
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "department": student.department,
        "semester": student.semester,
        "photo_url": student.photo_url,
    }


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
            status_code=409,
            detail="Student ID or email already exists"
        )

    new_student = Student(**student.model_dump())

    try:
        db.add(new_student)
        db.commit()
        db.refresh(new_student)

        return {
            "message": "Student registered successfully",
            **student_response(new_student)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Student registration failed"
        )


@router.get("/")
def get_all_students(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty"))
):
    students = db.query(Student).all()

    return {
        "total_students": len(students),
        "students": [student_response(student) for student in students],
    }


@router.post("/{student_id}/photo")
async def upload_student_photo(
    student_id: int,
    photo: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin=Depends(require_roles("admin"))
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if photo.content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp"
    }:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    image_bytes = await photo.read(MAX_PHOTO_SIZE + 1)

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image file")

    if len(image_bytes) > MAX_PHOTO_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Photo must be 5 MB or smaller"
        )

    try:
        image = Image.open(BytesIO(image_bytes))
        image.verify()

        if image.format not in ALLOWED_IMAGE_FORMATS:
            raise ValueError("Unsupported image format")

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid image. Please select a valid JPG, PNG or WEBP photo."
        )

    configure_cloudinary()

    try:
        result = cloudinary.uploader.upload(
            BytesIO(image_bytes),
            folder="eduguard/student_profiles",
            public_id=f"student_{student.id}",
            overwrite=True,
            resource_type="image"
        )

        student.photo_url = result["secure_url"]
        db.commit()
        db.refresh(student)

        return {
            "message": "Student photo uploaded successfully",
            "student": student_response(student)
        }

    except HTTPException:
        raise
    except Exception as exc:
        import logging
        logging.exception("EduGuard student photo upload failed")
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail="Photo upload failed. Check Cloudinary configuration."
        )


@router.get("/{student_id}")
def get_student_by_id(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "faculty"))
):
    student = db.query(Student).filter(Student.id == student_id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student_response(student)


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
            "student": student_response(student)
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Student update failed"
        )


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
        raise HTTPException(
            status_code=500,
            detail="Student deletion failed"
        )

