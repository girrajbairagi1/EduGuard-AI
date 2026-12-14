
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey,
)
from sqlalchemy.sql import func

from backend.database import Base


class MentorNote(Base):
    """
    Faculty mentoring and student follow-up records.

    Used by:
    - Faculty Dashboard
    - Student Support System
    - Mentor Follow-up Tracking
    - Academic Intervention Monitoring
    """

    __tablename__ = "mentor_notes"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False,
        index=True,
    )

    faculty_name = Column(
        String(100),
        nullable=False,
    )

    note = Column(
        Text,
        nullable=False,
    )

    status = Column(
        String(20),
        nullable=False,
        default="Pending",
        server_default="Pending",
    )

    follow_up_date = Column(
        Date,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<MentorNote("
            f"id={self.id}, "
            f"student_id={self.student_id}, "
            f"status='{self.status}'"
            f")>"
        )
