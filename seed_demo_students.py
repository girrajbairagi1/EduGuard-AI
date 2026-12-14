"""Seed 200 clearly-labelled synthetic students into EduGuard AI.

Run from the project root after taking a database backup:
    python seed_demo_students.py

Safe to re-run: existing matching demo students and their semester records
are skipped. Existing non-demo records are never updated or deleted.
"""

from __future__ import annotations

import random
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from backend.database import SessionLocal
from backend.models.student import Student
from backend.models.academic_performance import AcademicPerformance

TOTAL_DEMO_STUDENTS = 200
SEED = 2026

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun",
    "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Ananya", "Diya", "Aadhya", "Saanvi", "Pari",
    "Myra", "Anika", "Ira", "Kavya", "Meera",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Gupta", "Jain",
    "Yadav", "Singh", "Bansal", "Joshi", "Mishra",
    "Rathore", "Chouhan", "Saxena", "Tiwari", "Mehta",
    "Shah", "Kulkarni", "Pawar", "Reddy", "Nair",
]

DEPARTMENTS = [
    "Computer Science",
    "Computer Science",
    "Computer Science",
    "Information Technology",
    "Information Technology",
    "Electronics",
    "Mechanical Engineering",
    "Civil Engineering",
]


def make_academic_values(index: int, rng: random.Random) -> tuple[float, float, int]:
    """Return varied, plausible demo values; these are not real student results."""
    group = index % 10

    if group in (0, 1):  # academic support scenario
        attendance = rng.uniform(48, 68)
        marks = rng.uniform(28, 49)
        backlogs = rng.randint(2, 4)
    elif group in (2, 3):  # needs monitoring scenario
        attendance = rng.uniform(69, 77)
        marks = rng.uniform(45, 60)
        backlogs = rng.randint(1, 2)
    elif group in (4, 5, 6, 7):  # stable scenario
        attendance = rng.uniform(78, 90)
        marks = rng.uniform(58, 79)
        backlogs = rng.choice([0, 0, 0, 1])
    else:  # strong academic scenario
        attendance = rng.uniform(91, 98)
        marks = rng.uniform(78, 96)
        backlogs = 0

    return round(attendance, 1), round(marks, 1), backlogs


def main() -> None:
    rng = random.Random(SEED)
    db = SessionLocal()

    students_created = 0
    students_reused = 0
    academic_created = 0
    academic_skipped = 0
    conflicts = 0

    try:
        for index in range(1, TOTAL_DEMO_STUDENTS + 1):
            student_code = f"DEMO26-{index:04d}"
            email = f"demo.eg{index:04d}@example.com"
            first_name = FIRST_NAMES[(index - 1) % len(FIRST_NAMES)]
            last_name = LAST_NAMES[((index - 1) // len(FIRST_NAMES)) % len(LAST_NAMES)]
            name = f"{first_name} {last_name}"
            department = DEPARTMENTS[(index - 1) % len(DEPARTMENTS)]
            semester = ((index - 1) % 8) + 1

            by_code = db.query(Student).filter(Student.student_id == student_code).first()
            by_email = db.query(Student).filter(Student.email == email).first()

            if by_code:
                # Reuse only if both unique identifiers match this seed record.
                if by_code.email != email:
                    conflicts += 1
                    print(f"SKIP {student_code}: student ID already belongs to another email")
                    continue
                student = by_code
                students_reused += 1
            elif by_email:
                conflicts += 1
                print(f"SKIP {student_code}: demo email is already used by another student")
                continue
            else:
                student = Student(
                    student_id=student_code,
                    name=name,
                    email=email,
                    department=department,
                    semester=semester,
                )
                db.add(student)
                db.flush()  # obtain the database-generated student.id
                students_created += 1

            # Add exactly one current-semester demo record per seeded student.
            existing_academic = (
                db.query(AcademicPerformance)
                .filter(
                    AcademicPerformance.student_id == student.id,
                    AcademicPerformance.semester == student.semester,
                )
                .first()
            )

            if existing_academic:
                academic_skipped += 1
                continue

            attendance, marks, backlogs = make_academic_values(index, rng)
            db.add(
                AcademicPerformance(
                    student_id=student.id,
                    semester=student.semester,
                    attendance_percentage=attendance,
                    internal_marks=marks,
                    backlogs=backlogs,
                )
            )
            academic_created += 1

        db.commit()

        print("\n========== EDUGUARD AI DEMO DATA SUMMARY ==========")
        print(f"Target synthetic student IDs : {TOTAL_DEMO_STUDENTS}")
        print(f"New students inserted        : {students_created}")
        print(f"Existing demo students reused: {students_reused}")
        print(f"Academic records inserted    : {academic_created}")
        print(f"Academic records already set : {academic_skipped}")
        print(f"Identifier conflicts skipped : {conflicts}")
        print("===================================================")
        print("Done. Existing student records were not updated or deleted.")
        print("All generated records are synthetic demo data, not real student data.")

    except SQLAlchemyError as exc:
        db.rollback()
        print("Database error: all changes from this run were rolled back.")
        raise SystemExit(f"Seed operation failed: {exc}") from exc
    except Exception:
        db.rollback()
        print("Unexpected error: all changes from this run were rolled back.")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
