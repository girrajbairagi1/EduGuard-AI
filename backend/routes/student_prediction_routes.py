
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.student import Student
from backend.models.student_ml_profile import StudentMLProfile
from backend.routes.auth_routes import require_roles


router = APIRouter(
    prefix="/ml/student",
    tags=["Student ML Prediction"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)

MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "ml"
    / "models"
    / "dropout_model.pkl"
)

FEATURE_COLUMNS = [
    "Course",
    "Application mode",
    "Previous qualification",
    "Previous qualification (grade)",
    "Admission grade",
    "Daytime/evening attendance\t",
    "Debtor",
    "Tuition fees up to date",
    "Scholarship holder",
    "Age at enrollment",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (without evaluations)"
]


def load_model():
    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail="ML model file not found"
        )

    try:
        return joblib.load(MODEL_PATH)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not load ML model"
        )


def build_profile_input(profile):
    values = {
        "Course": profile.course,
        "Application mode": profile.application_mode,
        "Previous qualification": profile.previous_qualification,
        "Previous qualification (grade)": profile.previous_qualification_grade,
        "Admission grade": profile.admission_grade,
        "Daytime/evening attendance\t": profile.daytime_evening_attendance,
        "Debtor": profile.debtor,
        "Tuition fees up to date": profile.tuition_fees_up_to_date,
        "Scholarship holder": profile.scholarship_holder,
        "Age at enrollment": profile.age_at_enrollment,
        "Curricular units 1st sem (enrolled)": profile.curricular_units_1st_sem_enrolled,
        "Curricular units 1st sem (evaluations)": profile.curricular_units_1st_sem_evaluations,
        "Curricular units 1st sem (approved)": profile.curricular_units_1st_sem_approved,
        "Curricular units 1st sem (grade)": profile.curricular_units_1st_sem_grade,
        "Curricular units 1st sem (without evaluations)": profile.curricular_units_1st_sem_without_evaluations
    }

    return pd.DataFrame(
        [[values[column] for column in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )


def get_dropout_shap_features(model, input_df):
    """Return local SHAP contributions for the Dropout class."""
    try:
        class_names = [str(label) for label in model.classes_]

        if "Dropout" not in class_names:
            return []

        dropout_index = class_names.index("Dropout")
        explainer = shap.TreeExplainer(model)
        raw_values = explainer.shap_values(input_df)

        if isinstance(raw_values, list):
            class_values = np.asarray(raw_values[dropout_index])[0]
        else:
            values = np.asarray(raw_values)

            if values.ndim == 3:
                class_values = values[0, :, dropout_index]
            elif values.ndim == 2:
                class_values = values[0, :]
            else:
                return []

        ranked = sorted(
            zip(FEATURE_COLUMNS, class_values),
            key=lambda item: abs(float(item[1])),
            reverse=True
        )[:5]

        return [
            {
                "feature": feature,
                "contribution": round(float(value), 5)
            }
            for feature, value in ranked
        ]

    except Exception:
        return []


# -------------------------------------------------
# SINGLE STUDENT PREDICTION
# Existing endpoint preserved
# -------------------------------------------------

@router.get("/predict/{student_id}")
def predict_student_dropout(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    profile = (
        db.query(StudentMLProfile)
        .filter(StudentMLProfile.student_id == student_id)
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="ML profile not found. Please create the profile first."
        )

    try:
        model = load_model()
        input_df = build_profile_input(profile)

        probabilities = model.predict_proba(input_df)[0]
        predicted_class = model.predict(input_df)[0]

        probability_result = {
            str(label): round(float(probability) * 100, 2)
            for label, probability in zip(
                model.classes_,
                probabilities
            )
        }

        important_features = get_dropout_shap_features(
            model,
            input_df
        )

        return {
            "student_id": student.id,
            "student_name": student.name,
            "predicted_outcome": str(predicted_class),
            "probabilities": probability_result,
            "important_features": important_features,
            "explanation_note": (
                "SHAP values explain model output contributions; "
                "they do not establish causation."
            ),
            "notice": (
                "Research prototype estimate based on a historical "
                "Portuguese higher-education dataset. It is not validated "
                "for Indian students and must not be used for high-stakes decisions."
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


# -------------------------------------------------
# BULK PREDICTION FOR 200 DEMO STUDENTS
# Does not modify database records
# -------------------------------------------------

@router.get("/bulk-demo")
def predict_all_demo_students(
    db: Session = Depends(get_db)
):
    try:
        model = load_model()

        records = (
            db.query(Student, StudentMLProfile)
            .outerjoin(
                StudentMLProfile,
                Student.id == StudentMLProfile.student_id
            )
            .filter(Student.student_id.like("DEMO26-%"))
            .order_by(Student.student_id.asc())
            .all()
        )

        if not records:
            return {
                "total_demo_students": 0,
                "predicted_count": 0,
                "missing_profile_count": 0,
                "outcome_summary": {},
                "students": [],
                "missing_profiles": [],
                "notice": "No demo students found."
            }

        input_frames = []
        student_records = []
        missing_profiles = []

        for student, profile in records:

            if profile is None:
                missing_profiles.append({
                    "student_id": student.student_id,
                    "student_name": student.name
                })
                continue

            input_frames.append(
                build_profile_input(profile)
            )

            student_records.append(student)

        if not input_frames:
            return {
                "total_demo_students": len(records),
                "predicted_count": 0,
                "missing_profile_count": len(missing_profiles),
                "outcome_summary": {},
                "students": [],
                "missing_profiles": missing_profiles,
                "notice": "No usable ML profiles found."
            }

        # Combine all profiles into one DataFrame.
        # One batch prediction is faster than 200 separate model calls.
        batch_df = pd.concat(
            input_frames,
            ignore_index=True
        )

        predictions = model.predict(batch_df)
        probabilities = model.predict_proba(batch_df)

        students_result = []

        outcome_summary = {
            str(label): 0
            for label in model.classes_
        }

        for index, student in enumerate(student_records):

            predicted_class = str(predictions[index])

            outcome_summary[predicted_class] = (
                outcome_summary.get(predicted_class, 0) + 1
            )

            probability_result = {
                str(label): round(
                    float(probability) * 100,
                    2
                )
                for label, probability in zip(
                    model.classes_,
                    probabilities[index]
                )
            }

            students_result.append({
                "database_id": student.id,
                "student_id": student.student_id,
                "student_name": student.name,
                "department": student.department,
                "semester": student.semester,
                "predicted_outcome": predicted_class,
                "probabilities": probability_result
            })

        return {
            "total_demo_students": len(records),
            "predicted_count": len(students_result),
            "missing_profile_count": len(missing_profiles),
            "outcome_summary": outcome_summary,
            "students": students_result,
            "missing_profiles": missing_profiles,
            "notice": (
                "Synthetic demo profiles are used for this batch. "
                "Predictions are research prototype estimates based on "
                "a historical Portuguese higher-education dataset. "
                "The model is not validated for Indian students and "
                "must not be used for high-stakes decisions."
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Bulk prediction failed: {str(error)}"
        )
