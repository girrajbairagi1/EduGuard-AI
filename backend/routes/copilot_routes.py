from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.user import User
from backend.routes.auth_routes import get_current_user


router = APIRouter(
    prefix="/copilot",
    tags=["EduGuard AI Copilot"]
)


class ChatHistoryMessage(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    text: str = Field(min_length=1, max_length=1000)


class CopilotMessage(BaseModel):
    student_id: int | None = Field(default=None, gt=0)
    message: str = Field(min_length=1, max_length=1000)
    history: list[ChatHistoryMessage] = Field(default_factory=list, max_length=12)


def get_student_for_user(current_user: User, data: CopilotMessage, db: Session):
    if current_user.role == "student":
        student = db.query(Student).filter(
            Student.user_id == current_user.id
        ).first()

        if not student:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your student profile is not linked. Contact the administrator."
            )

        if data.student_id is not None and data.student_id != student.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access your own academic profile."
            )

        return student

    if current_user.role in ("admin", "faculty"):
        if data.student_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please select a student profile."
            )

        student = db.query(Student).filter(
            Student.id == data.student_id
        ).first()

        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found."
            )

        return student

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to use this assistant."
    )


def build_reply(message: str, history: list, student, academic):
    text = message.lower().strip()

    # Basic follow-up support: use the previous user topic when
    # the current question is a short continuation.
    if len(text.split()) <= 5 and history:
        previous_user_messages = [
            item.text.lower()
            for item in history
            if item.role == "user"
        ]
        if previous_user_messages and any(
            word in text for word in [
                "more", "how", "what", "then", "and", "why",
                "explain", "details", "next", "it", "that"
            ]
        ):
            text = previous_user_messages[-1] + " " + text

    attendance = academic.attendance_percentage if academic else None
    marks = academic.internal_marks if academic else None
    backlogs = academic.backlogs if academic else None
    semester = academic.semester if academic else student.semester

    if any(word in text for word in ["attendance", "attend", "present"]):
        if attendance is None:
            reply = (
                "Your latest attendance record is not available. "
                "Please ask your faculty to update your academic record."
            )
        elif attendance < 75:
            reply = (
                f"Your latest recorded attendance is {attendance}%. "
                "This is below the 75% reference threshold. "
                "Discuss your attendance situation with your faculty, "
                "check your institution's attendance rules, and plan "
                "regular class participation."
            )
        else:
            reply = (
                f"Your latest recorded attendance is {attendance}%. "
                "Continue attending classes regularly and keep tracking "
                "your semester progress."
            )

    elif any(word in text for word in ["backlog", "backlogs", "arrear", "kt"]):
        if backlogs is None:
            reply = "Your backlog information is not available in the latest academic record."
        elif backlogs > 0:
            reply = (
                f"Your latest record shows {backlogs} backlog(s). "
                "Start by listing the pending subjects, checking their "
                "syllabus and exam dates, and making a realistic weekly "
                "revision plan. Discuss difficult topics with your faculty."
            )
        else:
            reply = (
                "Your latest academic record shows zero backlogs. "
                "Keep revising regularly and stay consistent."
            )

    elif any(word in text for word in ["marks", "internal", "score", "exam"]):
        if marks is None:
            reply = "Your internal marks are not available in the latest academic record."
        else:
            reply = (
                f"Your latest recorded internal marks are {marks}/100. "
                "Review the topics where you lost marks, practise questions, "
                "and ask your faculty for feedback."
            )

    elif any(word in text for word in [
        "career", "python", "developer", "job", "skill", "resume", "roadmap"
    ]):
        reply = (
            "For a Python Developer path, build skills in Python, SQL, "
            "Data Structures, Git, REST APIs and FastAPI. Create practical "
            "projects, document them on GitHub, and prepare a focused resume. "
            "You can also explore the Career Guidance section for skill-gap support."
        )

    elif any(word in text for word in [
        "internship", "intern", "training", "placement"
    ]):
        reply = (
            "Open the Internships section to search the available catalogue "
            "and official opportunity directories. Check each organisation's "
            "official notice for eligibility, deadline, stipend and application "
            "requirements before applying."
        )

    elif any(word in text for word in [
        "scholarship", "fee", "fees", "financial", "funding"
    ]):
        reply = (
            "Open the Scholarships section to explore available schemes. "
            "Check the official scheme portal for current eligibility, income "
            "criteria, documents and deadlines. Do not rely on an unverified "
            "listing when submitting an application."
        )

    elif any(word in text for word in [
        "plan", "improve", "improvement", "help", "guide", "progress"
    ]):
        reply = (
            "A useful starting point is to review your latest attendance, "
            "internal marks and backlogs. Then create a weekly study plan, "
            "prioritise the subjects needing attention, and discuss your "
            "progress with your mentor. The Student Success Plan section "
            "can help track your next steps."
        )

    elif any(word in text for word in ["hello", "hi", "hey", "namaste"]):
        reply = (
            f"Hello {student.name}! I can help you understand your academic "
            "progress and explore career guidance, internships and scholarships. "
            "What would you like to work on?"
        )

    else:
        reply = (
            f"I can help with your academic progress, {student.name}. "
            "Try asking about attendance, internal marks, backlogs, "
            "career roadmaps, internships, scholarships or your success plan. "
            "For questions requiring current official information, check "
            "the relevant section and verify details with the source."
        )

    return reply, {
        "semester": semester,
        "attendance": attendance,
        "internal_marks": marks,
        "backlogs": backlogs
    }


@router.post("/chat")
def copilot_chat(
    data: CopilotMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = get_student_for_user(current_user, data, db)

    record = (
        db.query(AcademicPerformance)
        .filter(AcademicPerformance.student_id == student.id)
        .order_by(
            AcademicPerformance.semester.desc(),
            AcademicPerformance.id.desc()
        )
        .first()
    )

    reply, academic_context = build_reply(
        data.message,
        data.history,
        student,
        record
    )

    return {
        "student": student.name,
        "student_id": student.student_id,
        "reply": reply,
        "academic_context": academic_context,
        "response_type": "rule_based_student_support",
        "assistant_name": "EduGuard AI Copilot",
        "role": current_user.role
    }
