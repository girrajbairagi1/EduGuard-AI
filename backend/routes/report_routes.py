from io import BytesIO
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

from backend.database import get_db
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance
from backend.models.student_ml_profile import StudentMLProfile
from backend.models.mentor_note import MentorNote
from backend.models.action_plan import ActionPlan, ActionPlanTask
from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/reports",
    tags=["Student Reports"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)


def safe(value):
    return "—" if value is None or value == "" else str(value)


@router.get("/student/{student_id}/pdf")
def download_student_report(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    academics = (db.query(AcademicPerformance)
                 .filter(AcademicPerformance.student_id == student_id)
                 .order_by(AcademicPerformance.semester.asc()).all())
    notes = (db.query(MentorNote)
             .filter(MentorNote.student_id == student_id)
             .order_by(MentorNote.created_at.desc()).all())
    profile = (db.query(StudentMLProfile)
               .filter(StudentMLProfile.student_id == student_id).first())
    plans = (db.query(ActionPlan)
             .filter(ActionPlan.student_id == student_id)
             .order_by(ActionPlan.created_at.desc()).all())

    tasks = []
    for plan in plans:
        tasks.extend(db.query(ActionPlanTask).filter(ActionPlanTask.plan_id == plan.id).all())

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=42, leftMargin=42,
        topMargin=42, bottomMargin=42,
        title=f"EduGuard AI Student Report - {student.student_id}"
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"],
                              textColor=colors.HexColor("#17365D"),
                              alignment=TA_CENTER, fontSize=20, leading=25, spaceAfter=6))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"],
                              textColor=colors.HexColor("#176B87"), spaceBefore=14, spaceAfter=7))
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"],
                              fontSize=8, leading=11, textColor=colors.HexColor("#555555")))
    story = [
        Paragraph("EduGuard AI", styles["ReportTitle"]),
        Paragraph("STUDENT SUPPORT & PROGRESS REPORT", styles["Heading3"]),
        Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}", styles["SmallNote"]),
        Spacer(1, 12),
        Paragraph("1. Student Profile", styles["Section"])
    ]
    profile_data = [
        ["Student ID", safe(student.student_id), "Name", safe(student.name)],
        ["Email", safe(student.email), "Department", safe(student.department)],
        ["Current Semester", safe(student.semester), "ML Profile", "Available" if profile else "Not saved"]
    ]
    t = Table(profile_data, colWidths=[88, 145, 88, 145])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#EAF1F8")),
        ("BACKGROUND", (2,0), (2,-1), colors.HexColor("#EAF1F8")),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#D4DCE5")),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME", (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7)
    ]))
    story.append(t)

    story.append(Paragraph("2. Academic Performance", styles["Section"]))
    if academics:
        data = [["Semester", "Attendance", "Internal Marks", "Backlogs"]]
        for a in academics:
            data.append([safe(a.semester), f"{safe(a.attendance_percentage)}%",
                         safe(a.internal_marks), safe(a.backlogs)])
        at = Table(data, repeatRows=1, colWidths=[90, 110, 110, 110])
        at.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#D4DCE5")),
            ("FONTSIZE", (0,0), (-1,-1), 8), ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7)
        ]))
        story.append(at)
    else:
        story.append(Paragraph("No academic performance records are available.", styles["BodyText"]))

    story.append(Paragraph("3. Student Success Plan", styles["Section"]))
    if tasks:
        task_data = [["Task", "Category", "Priority", "Status"]]
        for task in tasks:
            task_data.append([Paragraph(safe(task.title), styles["BodyText"]),
                              safe(task.category), safe(task.priority), safe(task.status)])
        tt = Table(task_data, repeatRows=1, colWidths=[210, 90, 70, 80])
        tt.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#176B87")),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#D4DCE5")),
            ("FONTSIZE", (0,0), (-1,-1), 8), ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)
        ]))
        story.append(tt)
    else:
        story.append(Paragraph("No success-plan tasks have been generated yet.", styles["BodyText"]))

    story.append(Paragraph("4. Mentor Follow-up Notes", styles["Section"]))
    if notes:
        for n in notes:
            note_block = [
                Paragraph(f"<b>{safe(n.faculty_name)}</b> · {safe(n.status)} · Follow-up: {safe(n.follow_up_date)}", styles["BodyText"]),
                Paragraph(safe(n.note).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), styles["BodyText"]),
                Spacer(1, 6)
            ]
            story.append(KeepTogether(note_block))
    else:
        story.append(Paragraph("No mentor notes are recorded.", styles["BodyText"]))

    story.extend([
        Spacer(1, 14),
        Paragraph("Important: This report is a support and review document generated from records currently stored in EduGuard AI. A saved ML profile only indicates profile availability; this report does not claim a confirmed dropout outcome. Review information with the student before making support decisions.", styles["SmallNote"])
    ])
    doc.build(story)
    buffer.seek(0)
    filename = f"EduGuard_Report_{student.student_id}.pdf"
    return StreamingResponse(
        buffer, media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
