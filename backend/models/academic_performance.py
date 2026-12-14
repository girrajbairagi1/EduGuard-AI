
from sqlalchemy import Column, Integer, Float, ForeignKey
from backend.database import Base


class AcademicPerformance(Base):
    """
    Stores semester-wise academic performance.

    Used by:
    - Academic Alerts
    - AI Risk Analysis
    - Student Success Plan
    - Faculty Dashboard
    - Academic Support Recommendations
    """

    __tablename__ = "academic_performance"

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

    semester = Column(
        Integer,
        nullable=False,
    )

    attendance_percentage = Column(
        Float,
        nullable=False,
    )

    internal_marks = Column(
        Float,
        nullable=False,
    )

    backlogs = Column(
        Integer,
        default=0,
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<AcademicPerformance("
            f"student_id={self.student_id}, "
            f"semester={self.semester}, "
            f"attendance={self.attendance_percentage}, "
            f"backlogs={self.backlogs}"
            f")>"
        )
