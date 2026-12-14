
from backend.database import engine, Base

# Existing models
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.student_ml_profile import StudentMLProfile
from backend.models.mentor_note import MentorNote
from backend.models.action_plan import ActionPlan, ActionPlanTask
from backend.models.user import User

# New student service models
from backend.models.student_services import (
    StudentApplication,
    ApplicationDocument,
    StudentNotification,
    FeeSupportRequest,
    AuditLog
)


def create_all_tables():
    Base.metadata.create_all(bind=engine)

    print("====================================")
    print("EDUGUARD AI DATABASE INITIALIZED")
    print("====================================")
    print("Existing models registered.")
    print("Student applications registered.")
    print("Application documents registered.")
    print("Student notifications registered.")
    print("Fee support requests registered.")
    print("Audit logs registered.")
    print("====================================")


if __name__ == "__main__":
    create_all_tables()
