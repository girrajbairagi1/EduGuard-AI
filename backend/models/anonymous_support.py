from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.sql import func

from backend.database import Base


class AnonymousSupportMessage(Base):
    __tablename__ = "anonymous_support_messages"

    id = Column(Integer, primary_key=True, index=True)
    ticket_hash = Column(String(64), unique=True, nullable=False, index=True)
    student_name = Column(String(100), nullable=True)

    category = Column(String(40), nullable=False)
    message = Column(Text, nullable=False)

    status = Column(
        String(30), nullable=False, default="New", server_default="New"
    )
    admin_reply = Column(Text, nullable=True)
    admin_private_note = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class AnonymousSupportForwarding(Base):
    __tablename__ = "anonymous_support_forwardings"

    id = Column(Integer, primary_key=True, index=True)

    support_message_id = Column(
        Integer,
        ForeignKey("anonymous_support_messages.id", ondelete="CASCADE"),
        nullable=False
    )

    faculty_user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    forwarded_message = Column(Text, nullable=False)
    faculty_reply = Column(Text, nullable=True)

    status = Column(
        String(30), nullable=False, default="Forwarded",
        server_default="Forwarded"
    )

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
        Index(
            "ix_support_forward_faculty_status",
            "faculty_user_id", "status"
        ),
    )
