
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from agents.coordinator import CoordinatorAgent
from fastapi import Depends
from backend.routes.auth_routes import require_roles

router = APIRouter(
    prefix="/agents",
    tags=["AI Agents"],
    dependencies=[Depends(require_roles("admin", "faculty"))]
)

coordinator = CoordinatorAgent()


class StudentAnalysisInput(BaseModel):
    attendance: float = Field(ge=0, le=100)
    internal_marks: float = Field(ge=0, le=100)
    backlogs: int = Field(ge=0)

    predicted_outcome: Optional[str] = None
    dropout_probability: Optional[float] = Field(default=None, ge=0, le=100)
    important_features: list[str] = []

    skills: list[str]
    career_interest: str

    percentage: float = Field(ge=0, le=100)
    category: str
    annual_income: float = Field(ge=0)


@router.post("/analyze")
def analyze_student(data: StudentAnalysisInput):
    try:
        result = coordinator.analyze_student(
            data.model_dump()
        )
        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )