
from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime,
    ForeignKey, Boolean, JSON, Index
)
from sqlalchemy.sql import func

from backend.database import Base


class StudentApplication(Base):
    __tablename__ = "student_applications"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer, ForeignKey("students.id"), nullable=False
    )

    opportunity_title = Column(String(200), nullable=False)
    opportunity_type = Column(String(30), nullable=False)
    organization = Column(String(200), nullable=True)
    source_url = Column(String(1000), nullable=True)
    deadline = Column(Date, nullable=True)

    status = Column(String(30), nullable=False, default="Interested")
    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        Index("ix_student_applications_student_status", "student_id", "status"),
    )


class ApplicationDocument(Base):
    __tablename__ = "application_documents"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(
        Integer,
        ForeignKey("student_applications.id", ondelete="CASCADE"),
        nullable=False
    )

    document_name = Column(String(150), nullable=False)
    is_submitted = Column(Boolean, nullable=False, default=False)
    notes = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class StudentNotification(Base):
    __tablename__ = "student_notifications"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer, ForeignKey("students.id"), nullable=False
    )

    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(40), nullable=False, default="General")
    is_read = Column(Boolean, nullable=False, default=False)
    due_date = Column(Date, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_student_notifications_student_read", "student_id", "is_read"),
    )


class FeeSupportRequest(Base):
    __tablename__ = "fee_support_requests"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer, ForeignKey("students.id"), nullable=False
    )

    request_type = Column(String(80), nullable=False)
    amount_requested = Column(Integer, nullable=True)
    reason = Column(Text, nullable=False)
    supporting_documents = Column(JSON, nullable=True)

    status = Column(String(30), nullable=False, default="Pending")
    faculty_remarks = Column(Text, nullable=True)
    reviewed_by = Column(String(100), nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    reviewed_at = Column(DateTime(timezone=True), nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=True)
    entity_id = Column(String(100), nullable=True)
    details = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
