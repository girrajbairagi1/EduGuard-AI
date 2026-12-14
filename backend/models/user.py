
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from backend.database import Base


# Supported platform roles
ADMIN_ROLE = "admin"
FACULTY_ROLE = "faculty"


class User(Base):
    """
    EduGuard AI authentication and user account model.

    Roles:
    - admin
    - faculty
    """

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(100),
        nullable=False,
    )

    email = Column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )

    hashed_password = Column(
        String(255),
        nullable=False,
    )

    role = Column(
        String(20),
        nullable=False,
        default=FACULTY_ROLE,
    )

    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        server_default="1",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self):
        return (
            f"<User("
            f"id={self.id}, "
            f"email='{self.email}', "
            f"role='{self.role}', "
            f"active={self.is_active}"
            f")>"
        )
