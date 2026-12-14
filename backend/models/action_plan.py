
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
)
from sqlalchemy.sql import func

from backend.database import Base


class ActionPlan(Base):
    """
    Stores student-specific academic and career support plans.
    """

    __tablename__ = "action_plans"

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

    title = Column(
        String(200),
        nullable=False,
    )

    summary = Column(
        Text,
        nullable=True,
    )

    status = Column(
        String(30),
        default="Active",
        nullable=False,
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<ActionPlan("
            f"id={self.id}, "
            f"student_id={self.student_id}, "
            f"status='{self.status}'"
            f")>"
        )


class ActionPlanTask(Base):
    """
    Stores individual tasks belonging to a student action plan.
    """

    __tablename__ = "action_plan_tasks"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    plan_id = Column(
        Integer,
        ForeignKey("action_plans.id"),
        nullable=False,
        index=True,
    )

    title = Column(
        String(200),
        nullable=False,
    )

    description = Column(
        Text,
        nullable=True,
    )

    category = Column(
        String(50),
        nullable=False,
    )

    priority = Column(
        String(20),
        default="Medium",
        nullable=False,
    )

    status = Column(
        String(30),
        default="Pending",
        nullable=False,
    )

    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<ActionPlanTask("
            f"id={self.id}, "
            f"plan_id={self.plan_id}, "
            f"status='{self.status}'"
            f")>"
        )
