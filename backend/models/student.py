
from sqlalchemy import Column, Integer, String, ForeignKey
from backend.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        String(20),
        unique=True,
        nullable=False
    )

    name = Column(String(100), nullable=False)

    email = Column(
        String(100),
        unique=True,
        nullable=False
    )

    department = Column(String(100), nullable=False)
    semester = Column(Integer, nullable=False)

    # Optional linked login account
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    def __repr__(self):
        return (
            f"<Student(id={self.id}, "
            f"student_id='{self.student_id}', "
            f"name='{self.name}')>"
        )
