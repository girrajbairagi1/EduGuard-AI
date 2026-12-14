
from sqlalchemy import Column, Integer, Float, ForeignKey, Index
from backend.database import Base


class StudentMLProfile(Base):
    """
    Stores ML input features for each student.

    One ML profile per student.
    Used by dropout prediction, bulk prediction
    and explainability modules.
    """

    __tablename__ = "student_ml_profiles"

    __table_args__ = (
        Index(
            "ix_student_ml_profiles_student_id",
            "student_id",
        ),
    )

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    # One ML profile for each student
    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        unique=True,
        nullable=False,
    )

    # Admission and background features
    course = Column(Integer, nullable=False)
    application_mode = Column(Integer, nullable=False)
    previous_qualification = Column(Integer, nullable=False)
    previous_qualification_grade = Column(Float, nullable=False)
    admission_grade = Column(Float, nullable=False)
    daytime_evening_attendance = Column(Integer, nullable=False)

    # Financial and support features
    debtor = Column(Integer, nullable=False)
    tuition_fees_up_to_date = Column(Integer, nullable=False)
    scholarship_holder = Column(Integer, nullable=False)
    age_at_enrollment = Column(Integer, nullable=False)

    # First semester academic features
    curricular_units_1st_sem_enrolled = Column(
        Integer,
        nullable=False,
    )

    curricular_units_1st_sem_evaluations = Column(
        Integer,
        nullable=False,
    )

    curricular_units_1st_sem_approved = Column(
        Integer,
        nullable=False,
    )

    curricular_units_1st_sem_grade = Column(
        Float,
        nullable=False,
    )

    curricular_units_1st_sem_without_evaluations = Column(
        Integer,
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<StudentMLProfile("
            f"id={self.id}, "
            f"student_id={self.student_id}, "
            f"course={self.course}"
            f")>"
        )
