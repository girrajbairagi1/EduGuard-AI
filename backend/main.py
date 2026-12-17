from fastapi import FastAPI
from sqlalchemy import text
from backend.database import engine
from backend.routes.student_routes import router as student_router
from backend.routes.academic_routes import router as academic_router
from backend.ml_routes import router as ml_router
from backend.agent_routes import router as agent_router
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.ml_profile_routes import router as ml_profile_router
from backend.routes.student_prediction_routes import (
    router as student_prediction_router
)
from backend.routes.faculty_routes import router as faculty_router
from backend.routes.action_plan_routes import router as action_plan_router
from backend.routes.report_routes import router as report_router
from backend.routes.copilot_routes import router as copilot_router
from backend.routes.auth_routes import router as auth_router
from backend.routes.user_routes import router as user_router
from backend.routes.opportunities_routes import router as opportunities_router
from backend.routes.student_services_routes import router as student_services_router
from backend.routes.student_portal_routes import router as student_portal_router
from backend.routes.anonymous_support_routes import router as anonymous_support_router

app = FastAPI(
    title="EduGuard AI",
    description="AI Powered Student Support and Career Platform",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "https://edu-guard-ai-alpha.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(student_router)
app.include_router(academic_router)
app.include_router(ml_router)
app.include_router(agent_router)
app.include_router(ml_profile_router)
app.include_router(student_prediction_router)
app.include_router(faculty_router)
app.include_router(action_plan_router)
app.include_router(report_router)
app.include_router(copilot_router)
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(opportunities_router)
app.include_router(student_services_router)
app.include_router(student_portal_router)
app.include_router(anonymous_support_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to EduGuard AI",
        "status": "Backend Running Successfully",
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"status": "Healthy", "database": "Connected"}

    except Exception as e:
        return {"status": "Unhealthy", "database": "Disconnected", "error": str(e)}




