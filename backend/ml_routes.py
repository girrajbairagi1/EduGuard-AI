
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
import pandas as pd
import joblib
from pathlib import Path
import shap

from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)

# Load trained ML model
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "models" / "dropout_model.pkl"

model = joblib.load(MODEL_PATH)
explainer = shap.TreeExplainer(model)


class StudentPredictionInput(BaseModel):
    Course: int
    application_mode: int = Field(alias="Application mode")
    previous_qualification: int = Field(alias="Previous qualification")
    previous_qualification_grade: float = Field(alias="Previous qualification (grade)")
    admission_grade: float = Field(alias="Admission grade")
    attendance_type: int = Field(alias="Daytime/evening attendance\t")
    debtor: int = Field(alias="Debtor")
    tuition_fees_up_to_date: int = Field(alias="Tuition fees up to date")
    scholarship_holder: int = Field(alias="Scholarship holder")
    age_at_enrollment: int = Field(alias="Age at enrollment")
    units_enrolled: int = Field(alias="Curricular units 1st sem (enrolled)")
    units_evaluations: int = Field(alias="Curricular units 1st sem (evaluations)")
    units_approved: int = Field(alias="Curricular units 1st sem (approved)")
    units_grade: float = Field(alias="Curricular units 1st sem (grade)")
    units_without_evaluations: int = Field(alias="Curricular units 1st sem (without evaluations)")

    model_config = {"populate_by_name": True}


@router.post("/predict")
def predict_student(data: StudentPredictionInput):
    try:
        input_data = pd.DataFrame(
            [data.model_dump(by_alias=True)]
        )

        input_data = input_data[list(model.feature_names_in_)]

        prediction = model.predict(input_data)[0]
        probabilities = model.predict_proba(input_data)[0]

        probability_result = {
            str(class_name): round(float(probability) * 100, 2)
            for class_name, probability in zip(
                model.classes_, probabilities
            )
        }

        return {
            "predicted_outcome": str(prediction),
            "probabilities": probability_result,
            "notice": "Research prototype prediction. Not a definitive student outcome."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )


@router.post("/explain")
def explain_student(data: StudentPredictionInput):
    try:
        input_data = pd.DataFrame(
            [data.model_dump(by_alias=True)]
        )

        input_data = input_data[list(model.feature_names_in_)]

        shap_values = explainer.shap_values(input_data)

        # Multi-class model: Dropout class is index 0
        if isinstance(shap_values, list):
            values = shap_values[0][0]
        else:
            values = shap_values[0, :, 0]

        explanation = [
            {
                "feature": str(feature),
                "contribution": round(float(value), 4)
            }
            for feature, value in zip(input_data.columns, values)
        ]

        explanation.sort(
            key=lambda item: abs(item["contribution"]),
            reverse=True
        )

        return {
            "explained_class": "Dropout",
            "important_features": explanation[:5],
            "notice": "SHAP values explain model output contributions, not real-world causes."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Explanation failed: {str(e)}"
        )
