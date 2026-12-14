
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/copilot",
    tags=["EduGuard AI Copilot"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)

class CopilotMessage(BaseModel):
    student_id: int = Field(gt=0)
    message: str = Field(min_length=1, max_length=1000)


@router.post("/chat")
def copilot_chat(
    data: CopilotMessage,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.id == data.student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    record = (
        db.query(AcademicPerformance)
        .filter(
            AcademicPerformance.student_id == data.student_id
        )
        .order_by(AcademicPerformance.semester.desc())
        .first()
    )

    message = data.message.lower().strip()

    if record:
        attendance = record.attendance_percentage
        marks = record.internal_marks
        backlogs = record.backlogs
        semester = record.semester
    else:
        attendance = None
        marks = None
        backlogs = None
        semester = None

    if any(word in message for word in [
        "attendance", "attend", "present"
    ]):
        if attendance is None:
            reply = (
                "Your academic attendance record is not available yet. "
                "Please ask your faculty to add your academic details."
            )
        elif attendance < 75:
            reply = (
                f"Your latest recorded attendance is {attendance}%. "
                "It is below the 75% reference threshold. "
                "Discuss an attendance improvement plan with your faculty "
                "and attend upcoming classes regularly."
            )
        else:
            reply = (
                f"Your latest recorded attendance is {attendance}%. "
                "Keep attending classes regularly and maintain your progress."
            )

    elif any(word in message for word in [
        "backlog", "backlogs", "arrear", "kt"
    ]):
        if backlogs is None:
            reply = "No academic record is available. Please update your semester details first."
        elif backlogs > 0:
            reply = (
                f"You currently have {backlogs} recorded backlog(s). "
                "Make a subject-wise revision timetable, prioritise difficult "
                "subjects, and discuss exam preparation with your faculty."
            )
        else:
            reply = (
                "Your latest academic record shows zero backlogs. "
                "Keep revising regularly and stay consistent."
            )

    elif any(word in message for word in [
        "marks", "internal", "score", "exam"
    ]):
        if marks is None:
            reply = "Your internal marks are not available yet. Please update your academic record."
        else:
            reply = (
                f"Your latest recorded internal marks are {marks}/100. "
                "Identify topics where you lost marks, practise questions, "
                "and ask faculty for feedback."
            )

    elif any(word in message for word in [
        "career", "python", "developer", "job", "skill", "internship"
    ]):
        reply = (
            "For a Python Developer career, focus on Python fundamentals, "
            "SQL, Data Structures, Git, REST APIs and FastAPI. "
            "Build 2-3 practical projects and prepare a resume. "
            "Check the Career Guidance and Internships sections for more support."
        )

    elif any(word in message for word in [
        "scholarship", "fee", "fees", "financial"
    ]):
        reply = (
            "You can explore the Scholarships section for available "
            "scholarship information. Verify eligibility, deadlines and "
            "application details on the official scholarship portal "
            "before applying."
        )

    elif any(word in message for word in [
        "plan", "improve", "improvement", "help", "guide"
    ]):
        reply = (
            "You can start with three steps: review your latest academic "
            "performance, generate your Student Success Plan, and discuss "
            "priority tasks with your mentor. Track each task as you complete it."
        )

    else:
        reply = (
            "I can help with attendance, internal marks, backlogs, career "
            "guidance, internships, scholarships and your Student Success Plan. "
            "Please ask me about one of these topics."
        )

    return {
        "student": student.name,
        "student_id": student.student_id,
        "message": data.message,
        "reply": reply,
        "academic_context": {
            "semester": semester,
            "attendance": attendance,
            "internal_marks": marks,
            "backlogs": backlogs
        },
        "response_type": "rule_based_student_support"
    }
