import hashlib
import secrets
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User
from backend.models.student import Student
from backend.models.anonymous_support import (
    AnonymousSupportMessage,
    AnonymousSupportForwarding,
)
from backend.routes.auth_routes import get_current_user, require_roles


router = APIRouter(
    prefix="/confidential-support",
    tags=["Confidential Student Support"]
)


def hash_ticket(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


class SupportCreate(BaseModel):
    category: Literal[
        "Academic", "Faculty Concern", "Fees",
        "Scholarship", "Harassment", "Personal Support", "Other"
    ]
    message: str = Field(min_length=20, max_length=4000)


class AdminReply(BaseModel):
    status: Literal["Under Review", "Resolved"]
    admin_reply: str | None = Field(default=None, max_length=3000)
    private_note: str | None = Field(default=None, max_length=3000)


class ForwardCreate(BaseModel):
    faculty_user_id: int = Field(gt=0)
    forwarded_message: str = Field(min_length=10, max_length=4000)


class FacultyReply(BaseModel):
    faculty_reply: str = Field(min_length=2, max_length=3000)
    status: Literal["In Progress", "Completed"] = "Completed"


def serialize_admin_message(item):
    return {
        "id": item.id,
        "student_name": item.student_name,
        "category": item.category,
        "message": item.message,
        "status": item.status,
        "admin_reply": item.admin_reply,
        "private_note": item.admin_private_note,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


# STUDENT: Submit without storing student identity.

@router.post("/submit", status_code=201)
def submit_anonymous_message(
    data: SupportCreate,
    db: Session = Depends(get_db),
    student: User = Depends(require_roles("student"))
):
    # Resolve the authenticated student's real profile name.
    student_record = db.query(Student).filter(
        Student.user_id == student.id
    ).first()
    verified_student_name = (
        student_record.name if student_record else student.name
    )

    ticket_code = secrets.token_urlsafe(32)

    item = AnonymousSupportMessage(
        ticket_hash=hash_ticket(ticket_code),
        student_name=verified_student_name,
        category=data.category,
        message=data.message.strip(),
        status="New"
    )

    db.add(item)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Message could not be submitted.")

    return {
        "message": "Your confidential message has been submitted.",
        "ticket_code": ticket_code,
        "notice": "Save this code securely. It cannot be recovered if lost."
    }


# STUDENT: Ticket lookup. Possession of the secret ticket code grants access.

@router.get("/track/{ticket_code}")
def track_anonymous_message(
    ticket_code: str,
    db: Session = Depends(get_db)
):
    item = db.query(AnonymousSupportMessage).filter(
        AnonymousSupportMessage.ticket_hash == hash_ticket(ticket_code)
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Invalid ticket code.")

    return {
        "category": item.category,
        "status": item.status,
        "admin_reply": item.admin_reply,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


# ADMIN: Original anonymous inbox.

@router.get("/admin/inbox")
def admin_inbox(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    query = db.query(AnonymousSupportMessage)
    total = query.count()

    items = (
        query.order_by(AnonymousSupportMessage.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "messages": [serialize_admin_message(item) for item in items]
    }


# ADMIN: Update status, send student reply, and save private note.

@router.patch("/admin/{message_id}/reply")
def admin_reply(
    message_id: int,
    data: AdminReply,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    item = db.query(AnonymousSupportMessage).filter(
        AnonymousSupportMessage.id == message_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Message not found.")

    item.status = data.status
    item.admin_reply = data.admin_reply.strip() if data.admin_reply else None
    item.admin_private_note = (
        data.private_note.strip() if data.private_note else None
    )

    db.commit()
    db.refresh(item)

    return {
        "message": "Support record updated.",
        "support": serialize_admin_message(item)
    }


# ADMIN: Forward only the content selected/redacted by admin.

@router.post("/admin/{message_id}/forward", status_code=201)
def forward_to_faculty(
    message_id: int,
    data: ForwardCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    original = db.query(AnonymousSupportMessage).filter(
        AnonymousSupportMessage.id == message_id
    ).first()

    if not original:
        raise HTTPException(status_code=404, detail="Message not found.")

    faculty = db.query(User).filter(
        User.id == data.faculty_user_id,
        User.role == "faculty",
        User.is_active.is_(True)
    ).first()

    if not faculty:
        raise HTTPException(status_code=404, detail="Active faculty account not found.")

    forwarded = AnonymousSupportForwarding(
        support_message_id=original.id,
        faculty_user_id=faculty.id,
        forwarded_message=data.forwarded_message.strip(),
        status="Forwarded"
    )

    original.status = "Forwarded to Faculty"

    db.add(forwarded)
    db.commit()
    db.refresh(forwarded)

    return {
        "message": "Selected message forwarded to faculty.",
        "forwarding_id": forwarded.id
    }


# ADMIN: View forwarding history.

@router.get("/admin/forwardings")
def admin_forwardings(
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin"))
):
    items = db.query(AnonymousSupportForwarding).order_by(
        AnonymousSupportForwarding.created_at.desc()
    ).all()

    return [
        {
            "id": item.id,
            "support_message_id": item.support_message_id,
            "faculty_user_id": item.faculty_user_id,
            "forwarded_message": item.forwarded_message,
            "faculty_reply": item.faculty_reply,
            "status": item.status,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in items
    ]


# FACULTY: Only assigned forwarded messages. Never the original inbox.

@router.get("/faculty/inbox")
def faculty_inbox(
    db: Session = Depends(get_db),
    faculty: User = Depends(require_roles("faculty"))
):
    items = db.query(AnonymousSupportForwarding).filter(
        AnonymousSupportForwarding.faculty_user_id == faculty.id
    ).order_by(
        AnonymousSupportForwarding.created_at.desc()
    ).all()

    return [
        {
            "id": item.id,
            "forwarded_message": item.forwarded_message,
            "faculty_reply": item.faculty_reply,
            "status": item.status,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in items
    ]


# FACULTY: Reply to the forwarded copy only.

@router.patch("/faculty/{forwarding_id}/reply")
def faculty_reply(
    forwarding_id: int,
    data: FacultyReply,
    db: Session = Depends(get_db),
    faculty: User = Depends(require_roles("faculty"))
):
    item = db.query(AnonymousSupportForwarding).filter(
        AnonymousSupportForwarding.id == forwarding_id,
        AnonymousSupportForwarding.faculty_user_id == faculty.id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Forwarded message not found.")

    item.faculty_reply = data.faculty_reply.strip()
    item.status = data.status

    db.commit()
    db.refresh(item)

    return {
        "message": "Faculty response saved.",
        "forwarding_id": item.id,
        "status": item.status
    }
