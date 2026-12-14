
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.student_services import (
    StudentApplication,
    ApplicationDocument,
    StudentNotification,
    FeeSupportRequest
)
from backend.routes.auth_routes import require_roles


router = APIRouter(
    prefix="/student-portal",
    tags=["Student Portal"]
)


def get_linked_student(current_user: User, db: Session):
    student = db.query(Student).filter(
        Student.user_id == current_user.id
    ).first()

    if not student:
        raise HTTPException(
            status_code=403,
            detail="No student profile is linked to this account."
        )

    return student


class ApplicationCreate(BaseModel):
    opportunity_title: str = Field(min_length=2, max_length=200)
    opportunity_type: str = Field(min_length=2, max_length=30)
    organization: Optional[str] = None
    source_url: Optional[str] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None


class FeeRequestCreate(BaseModel):
    request_type: str = Field(min_length=2, max_length=80)
    amount_requested: Optional[int] = Field(default=None, ge=1)
    reason: str = Field(min_length=10)


@router.get("/me")
def student_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    academic = db.query(AcademicPerformance).filter(
        AcademicPerformance.student_id == student.id
    ).order_by(
        AcademicPerformance.semester.desc()
    ).first()

    application_count = db.query(StudentApplication).filter(
        StudentApplication.student_id == student.id
    ).count()

    unread_notifications = db.query(StudentNotification).filter(
        StudentNotification.student_id == student.id,
        StudentNotification.is_read.is_(False)
    ).count()

    fee_requests = db.query(FeeSupportRequest).filter(
        FeeSupportRequest.student_id == student.id
    ).count()

    return {
        "student": {
            "id": student.id,
            "student_id": student.student_id,
            "name": student.name,
            "email": student.email,
            "department": student.department,
            "semester": student.semester
        },
        "academic": {
            "semester": academic.semester,
            "attendance": academic.attendance_percentage,
            "internal_marks": academic.internal_marks,
            "backlogs": academic.backlogs
        } if academic else None,
        "summary": {
            "applications": application_count,
            "unread_notifications": unread_notifications,
            "fee_support_requests": fee_requests
        }
    }


@router.get("/applications")
def my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    applications = db.query(StudentApplication).filter(
        StudentApplication.student_id == student.id
    ).order_by(StudentApplication.created_at.desc()).all()

    return [
        {
            "id": item.id,
            "title": item.opportunity_title,
            "type": item.opportunity_type,
            "organization": item.organization,
            "source_url": item.source_url,
            "deadline": item.deadline,
            "status": item.status,
            "notes": item.notes,
            "created_at": item.created_at
        }
        for item in applications
    ]


@router.post("/applications")
def create_my_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    application = StudentApplication(
        student_id=student.id,
        opportunity_title=payload.opportunity_title,
        opportunity_type=payload.opportunity_type,
        organization=payload.organization,
        source_url=payload.source_url,
        deadline=payload.deadline,
        notes=payload.notes,
        status="Interested"
    )

    try:
        db.add(application)
        db.commit()
        db.refresh(application)
    except Exception:
        db.rollback()
        raise HTTPException(500, "Could not create application.")

    return {
        "message": "Application added successfully.",
        "application_id": application.id
    }


@router.get("/applications/{application_id}/documents")
def my_application_documents(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    application = db.query(StudentApplication).filter(
        StudentApplication.id == application_id,
        StudentApplication.student_id == student.id
    ).first()

    if not application:
        raise HTTPException(404, "Application not found.")

    documents = db.query(ApplicationDocument).filter(
        ApplicationDocument.application_id == application.id
    ).all()

    return [
        {
            "id": item.id,
            "document_name": item.document_name,
            "is_submitted": item.is_submitted,
            "notes": item.notes
        }
        for item in documents
    ]


@router.get("/notifications")
def my_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    notifications = db.query(StudentNotification).filter(
        StudentNotification.student_id == student.id
    ).order_by(StudentNotification.created_at.desc()).all()

    return [
        {
            "id": item.id,
            "title": item.title,
            "message": item.message,
            "type": item.notification_type,
            "is_read": item.is_read,
            "due_date": item.due_date,
            "created_at": item.created_at
        }
        for item in notifications
    ]


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    notification = db.query(StudentNotification).filter(
        StudentNotification.id == notification_id,
        StudentNotification.student_id == student.id
    ).first()

    if not notification:
        raise HTTPException(404, "Notification not found.")

    notification.is_read = True
    db.commit()

    return {"message": "Notification marked as read."}


@router.post("/fee-support")
def submit_fee_support_request(
    payload: FeeRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    request = FeeSupportRequest(
        student_id=student.id,
        request_type=payload.request_type,
        amount_requested=payload.amount_requested,
        reason=payload.reason,
        status="Pending"
    )

    try:
        db.add(request)
        db.commit()
        db.refresh(request)
    except Exception:
        db.rollback()
        raise HTTPException(500, "Could not submit fee support request.")

    return {
        "message": "Fee support request submitted.",
        "request_id": request.id,
        "status": request.status
    }


@router.get("/fee-support")
def my_fee_support_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student"))
):
    student = get_linked_student(current_user, db)

    requests = db.query(FeeSupportRequest).filter(
        FeeSupportRequest.student_id == student.id
    ).order_by(FeeSupportRequest.created_at.desc()).all()

    return [
        {
            "id": item.id,
            "request_type": item.request_type,
            "amount_requested": item.amount_requested,
            "reason": item.reason,
            "status": item.status,
            "faculty_remarks": item.faculty_remarks,
            "created_at": item.created_at
        }
        for item in requests
    ]
