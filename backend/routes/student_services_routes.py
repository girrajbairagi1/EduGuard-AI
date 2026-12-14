
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.database import get_db
from backend.models.student import Student
from backend.models.user import User
from backend.models.student_services import (
    StudentApplication,
    ApplicationDocument,
    StudentNotification,
    FeeSupportRequest,
    AuditLog,
)
from backend.routes.auth_routes import get_current_user, require_roles


router = APIRouter(
    prefix="/student-services",
    tags=["Student Services"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)


# -------------------- SCHEMAS --------------------

class ApplicationCreate(BaseModel):
    student_id: int = Field(gt=0)
    opportunity_title: str = Field(min_length=2, max_length=200)
    opportunity_type: Literal["Internship", "Scholarship"]
    organization: str | None = Field(default=None, max_length=200)
    source_url: str | None = Field(default=None, max_length=1000)
    deadline: date | None = None
    notes: str | None = Field(default=None, max_length=3000)


class ApplicationUpdate(BaseModel):
    status: Literal[
        "Interested", "Applied", "Under Review",
        "Shortlisted", "Selected", "Rejected", "Withdrawn"
    ]
    notes: str | None = Field(default=None, max_length=3000)


class DocumentCreate(BaseModel):
    document_name: str = Field(min_length=2, max_length=150)
    notes: str | None = Field(default=None, max_length=500)


class DocumentUpdate(BaseModel):
    is_submitted: bool
    notes: str | None = Field(default=None, max_length=500)


class NotificationCreate(BaseModel):
    student_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=200)
    message: str = Field(min_length=2, max_length=3000)
    notification_type: Literal[
        "General", "Academic", "Internship",
        "Scholarship", "Fee Support", "Deadline"
    ] = "General"
    due_date: date | None = None


class FeeRequestCreate(BaseModel):
    student_id: int = Field(gt=0)
    request_type: str = Field(min_length=2, max_length=80)
    amount_requested: int | None = Field(default=None, gt=0)
    reason: str = Field(min_length=10, max_length=3000)


class FeeRequestReview(BaseModel):
    status: Literal["Under Review", "Approved", "Rejected"]
    faculty_remarks: str | None = Field(default=None, max_length=3000)


# -------------------- HELPERS --------------------

def get_student_or_404(db: Session, student_id: int):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


def write_audit(
    db: Session,
    user: User,
    action: str,
    entity_type: str,
    entity_id,
    details=None
):
    db.add(AuditLog(
        user_id=user.id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        details=details or {}
    ))


def commit_or_rollback(db: Session):
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


def serialize_application(item):
    return {
        "id": item.id,
        "student_id": item.student_id,
        "opportunity_title": item.opportunity_title,
        "opportunity_type": item.opportunity_type,
        "organization": item.organization,
        "source_url": item.source_url,
        "deadline": item.deadline.isoformat() if item.deadline else None,
        "status": item.status,
        "notes": item.notes,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


def serialize_document(item):
    return {
        "id": item.id,
        "application_id": item.application_id,
        "document_name": item.document_name,
        "is_submitted": item.is_submitted,
        "notes": item.notes,
    }


# -------------------- APPLICATION TRACKER --------------------

@router.post("/applications", status_code=status.HTTP_201_CREATED)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    get_student_or_404(db, data.student_id)

    item = StudentApplication(
        student_id=data.student_id,
        opportunity_title=data.opportunity_title.strip(),
        opportunity_type=data.opportunity_type,
        organization=data.organization,
        source_url=data.source_url,
        deadline=data.deadline,
        status="Interested",
        notes=data.notes,
    )

    db.add(item)
    db.flush()

    write_audit(
        db, user, "APPLICATION_CREATED",
        "StudentApplication", item.id,
        {"opportunity_title": item.opportunity_title}
    )

    commit_or_rollback(db)
    db.refresh(item)

    return {
        "message": "Application added to tracker",
        "application": serialize_application(item)
    }


@router.get("/applications")
def list_applications(
    student_id: int | None = Query(default=None, gt=0),
    application_status: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(StudentApplication)

    if student_id is not None:
        query = query.filter(
            StudentApplication.student_id == student_id
        )

    if application_status:
        query = query.filter(
            StudentApplication.status == application_status
        )

    total = query.count()

    items = (
        query.order_by(StudentApplication.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "applications": [
            serialize_application(item) for item in items
        ]
    }



@router.patch("/applications/{application_id}")
def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    item = db.query(StudentApplication).filter(
        StudentApplication.id == application_id
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    old_status = item.status
    new_status = data.status

    item.status = new_status
    item.notes = data.notes

    # Notify the student only when the application status changes.
    if old_status != new_status:
        notification_type = (
            "Internship"
            if item.opportunity_type.lower() == "internship"
            else "Scholarship"
        )

        notification = StudentNotification(
            student_id=item.student_id,
            title="Application Status Updated",
            message=(
                f"Your {item.opportunity_type.lower()} application "
                f"'{item.opportunity_title}' status has changed "
                f"from {old_status} to {new_status}."
            ),
            notification_type=notification_type,
            is_read=False
        )

        db.add(notification)

    write_audit(
        db,
        user,
        "APPLICATION_UPDATED",
        "StudentApplication",
        item.id,
        {
            "old_status": old_status,
            "new_status": new_status
        }
    )

    commit_or_rollback(db)
    db.refresh(item)

    return {
        "message": "Application updated successfully.",
        "application": serialize_application(item),
        "notification_created": old_status != new_status
    }



# -------------------- DOCUMENT CHECKLIST --------------------

@router.post(
    "/applications/{application_id}/documents",
    status_code=status.HTTP_201_CREATED
)
def add_document(
    application_id: int,
    data: DocumentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    application = db.query(StudentApplication).filter(
        StudentApplication.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    document = ApplicationDocument(
        application_id=application_id,
        document_name=data.document_name.strip(),
        notes=data.notes,
        is_submitted=False
    )

    db.add(document)
    db.flush()

    write_audit(
        db, user, "DOCUMENT_ADDED",
        "ApplicationDocument", document.id
    )

    commit_or_rollback(db)
    db.refresh(document)

    return {
        "message": "Checklist document added",
        "document": serialize_document(document)
    }


@router.get("/applications/{application_id}/documents")
def list_documents(
    application_id: int,
    db: Session = Depends(get_db)
):
    application = db.query(StudentApplication).filter(
        StudentApplication.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    documents = db.query(ApplicationDocument).filter(
        ApplicationDocument.application_id == application_id
    ).order_by(ApplicationDocument.id.asc()).all()

    submitted = sum(1 for item in documents if item.is_submitted)

    return {
        "application_id": application_id,
        "total_documents": len(documents),
        "submitted_documents": submitted,
        "pending_documents": len(documents) - submitted,
        "documents": [serialize_document(item) for item in documents]
    }


@router.patch("/documents/{document_id}")
def update_document(
    document_id: int,
    data: DocumentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    document = db.query(ApplicationDocument).filter(
        ApplicationDocument.id == document_id
    ).first()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    document.is_submitted = data.is_submitted
    document.notes = data.notes

    write_audit(
        db, user, "DOCUMENT_CHECKLIST_UPDATED",
        "ApplicationDocument", document.id,
        {"is_submitted": data.is_submitted}
    )

    commit_or_rollback(db)
    db.refresh(document)

    return {
        "message": "Document checklist updated",
        "document": serialize_document(document)
    }


# -------------------- NOTIFICATIONS --------------------

@router.post("/notifications", status_code=status.HTTP_201_CREATED)
def create_notification(
    data: NotificationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    get_student_or_404(db, data.student_id)

    notification = StudentNotification(
        student_id=data.student_id,
        title=data.title.strip(),
        message=data.message.strip(),
        notification_type=data.notification_type,
        due_date=data.due_date,
        is_read=False
    )

    db.add(notification)
    db.flush()

    write_audit(
        db, user, "NOTIFICATION_CREATED",
        "StudentNotification", notification.id
    )

    commit_or_rollback(db)
    db.refresh(notification)

    return {
        "message": "Notification created",
        "notification_id": notification.id
    }


@router.get("/notifications/{student_id}")
def list_notifications(
    student_id: int,
    unread_only: bool = False,
    db: Session = Depends(get_db)
):
    get_student_or_404(db, student_id)

    query = db.query(StudentNotification).filter(
        StudentNotification.student_id == student_id
    )

    if unread_only:
        query = query.filter(StudentNotification.is_read.is_(False))

    items = query.order_by(
        StudentNotification.created_at.desc()
    ).all()

    return {
        "total": len(items),
        "unread": sum(1 for item in items if not item.is_read),
        "notifications": [
            {
                "id": item.id,
                "title": item.title,
                "message": item.message,
                "notification_type": item.notification_type,
                "is_read": item.is_read,
                "due_date": item.due_date.isoformat() if item.due_date else None,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in items
        ]
    }


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    item = db.query(StudentNotification).filter(
        StudentNotification.id == notification_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Notification not found")

    item.is_read = True

    write_audit(
        db, user, "NOTIFICATION_READ",
        "StudentNotification", item.id
    )

    commit_or_rollback(db)

    return {"message": "Notification marked as read"}


# -------------------- FEE SUPPORT --------------------

@router.post("/fee-support", status_code=status.HTTP_201_CREATED)
def create_fee_request(
    data: FeeRequestCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    get_student_or_404(db, data.student_id)

    request_item = FeeSupportRequest(
        student_id=data.student_id,
        request_type=data.request_type.strip(),
        amount_requested=data.amount_requested,
        reason=data.reason.strip(),
        status="Pending"
    )

    db.add(request_item)
    db.flush()

    write_audit(
        db, user, "FEE_SUPPORT_REQUEST_CREATED",
        "FeeSupportRequest", request_item.id
    )

    commit_or_rollback(db)
    db.refresh(request_item)

    return {
        "message": "Fee support request submitted",
        "request_id": request_item.id,
        "status": request_item.status
    }


@router.get("/fee-support")
def list_fee_requests(
    request_status: str | None = None,
    student_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db)
):
    query = db.query(FeeSupportRequest)

    if request_status:
        query = query.filter(FeeSupportRequest.status == request_status)

    if student_id is not None:
        query = query.filter(FeeSupportRequest.student_id == student_id)

    items = query.order_by(FeeSupportRequest.created_at.desc()).all()

    return {
        "total": len(items),
        "requests": [
            {
                "id": item.id,
                "student_id": item.student_id,
                "request_type": item.request_type,
                "amount_requested": item.amount_requested,
                "reason": item.reason,
                "status": item.status,
                "faculty_remarks": item.faculty_remarks,
                "reviewed_by": item.reviewed_by,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "reviewed_at": item.reviewed_at.isoformat() if item.reviewed_at else None,
            }
            for item in items
        ]
    }


@router.patch("/fee-support/{request_id}/review")
def review_fee_request(
    request_id: int,
    data: FeeRequestReview,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin", "faculty"))
):
    item = db.query(FeeSupportRequest).filter(
        FeeSupportRequest.id == request_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Fee support request not found")

    from datetime import datetime, timezone

    item.status = data.status
    item.faculty_remarks = data.faculty_remarks
    item.reviewed_by = user.name
    item.reviewed_at = datetime.now(timezone.utc)

    write_audit(
        db, user, "FEE_SUPPORT_REQUEST_REVIEWED",
        "FeeSupportRequest", item.id,
        {"status": data.status}
    )

    commit_or_rollback(db)

    return {
        "message": "Fee support request reviewed",
        "request_id": item.id,
        "status": item.status
    }


# -------------------- AUDIT LOGS --------------------

@router.get("/audit-logs")
def list_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    query = db.query(AuditLog)
    total = query.count()

    items = (
        query.order_by(AuditLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "logs": [
            {
                "id": item.id,
                "user_id": item.user_id,
                "action": item.action,
                "entity_type": item.entity_type,
                "entity_id": item.entity_id,
                "details": item.details,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in items
        ]
    }
