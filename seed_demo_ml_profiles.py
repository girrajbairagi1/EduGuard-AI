"""Create clearly synthetic ML demo profiles for EduGuard AI demo students.

This script only inserts missing profiles for student IDs beginning DEMO26-.
It never updates or deletes existing student records or ML profiles.
The generated feature values are sampled from the project's historical
Portuguese higher-education dataset and are NOT real Indian student data.
"""

from pathlib import Path
import pandas as pd

from backend.database import SessionLocal
from backend.models.student import Student
from backend.models.student_ml_profile import StudentMLProfile

PROJECT_DIR = Path(__file__).resolve().parent
DATASET_PATH = PROJECT_DIR / "ml" / "dataset" / "data.csv"
DEMO_PREFIX = "DEMO26-"
RANDOM_SEED = 20261209

# Dataset column -> StudentMLProfile field
FIELD_MAP = {
    "Course": ("course", int),
    "Application mode": ("application_mode", int),
    "Previous qualification": ("previous_qualification", int),
    "Previous qualification (grade)": ("previous_qualification_grade", float),
    "Admission grade": ("admission_grade", float),
    "Daytime/evening attendance\t": ("daytime_evening_attendance", int),
    "Debtor": ("debtor", int),
    "Tuition fees up to date": ("tuition_fees_up_to_date", int),
    "Scholarship holder": ("scholarship_holder", int),
    "Age at enrollment": ("age_at_enrollment", int),
    "Curricular units 1st sem (enrolled)": ("curricular_units_1st_sem_enrolled", int),
    "Curricular units 1st sem (evaluations)": ("curricular_units_1st_sem_evaluations", int),
    "Curricular units 1st sem (approved)": ("curricular_units_1st_sem_approved", int),
    "Curricular units 1st sem (grade)": ("curricular_units_1st_sem_grade", float),
    "Curricular units 1st sem (without evaluations)": ("curricular_units_1st_sem_without_evaluations", int),
}


def main():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}\n"
            "Make sure ml/dataset/data.csv exists in the project."
        )

    dataset = pd.read_csv(DATASET_PATH, sep=";", encoding="utf-8-sig")
    missing_columns = [name for name in FIELD_MAP if name not in dataset.columns]
    if missing_columns:
        raise ValueError(f"Dataset is missing expected columns: {missing_columns}")

    # Sample with replacement only if the dataset ever contains fewer rows.
    sampled = dataset.sample(
        n=200,
        replace=len(dataset) < 200,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    db = SessionLocal()
    created = 0
    skipped_existing_profile = 0
    try:
        demo_students = (
            db.query(Student)
            .filter(Student.student_id.like(f"{DEMO_PREFIX}%"))
            .order_by(Student.student_id.asc())
            .all()
        )

        if not demo_students:
            print("No DEMO26 students found. Run seed_demo_students.py first.")
            return

        for index, student in enumerate(demo_students):
            existing = (
                db.query(StudentMLProfile)
                .filter(StudentMLProfile.student_id == student.id)
                .first()
            )
            if existing:
                skipped_existing_profile += 1
                continue

            row = sampled.iloc[index % len(sampled)]
            profile_values = {}
            for dataset_column, (model_field, converter) in FIELD_MAP.items():
                value = row[dataset_column]
                profile_values[model_field] = converter(value)

            db.add(
                StudentMLProfile(
                    student_id=student.id,
                    **profile_values,
                )
            )
            created += 1

        db.commit()
        print("\nEduGuard AI demo ML profile seeding completed.")
        print(f"Demo students found: {len(demo_students)}")
        print(f"New ML profiles created: {created}")
        print(f"Existing ML profiles safely skipped: {skipped_existing_profile}")
        print("\nIMPORTANT: These are synthetic demo profiles sampled from the")
        print("historical Portuguese dataset, not the students' real academic data.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
