
from agents.academic_agent import AcademicAgent
from agents.career_agent import CareerAgent
from agents.internship_agent import InternshipAgent
from agents.scholarship_agent import ScholarshipAgent


class CoordinatorAgent:

    def __init__(self):
        self.academic_agent = AcademicAgent()
        self.career_agent = CareerAgent()
        self.internship_agent = InternshipAgent()
        self.scholarship_agent = ScholarshipAgent()

    def analyze_student(self, student_data):

        results = {}

        # 1. Academic Agent
        results["academic_analysis"] = (
            self.academic_agent.analyze_student(
                attendance=student_data["attendance"],
                internal_marks=student_data["internal_marks"],
                backlogs=student_data["backlogs"],
                predicted_outcome=student_data.get("predicted_outcome"),
                dropout_probability=student_data.get("dropout_probability"),
                important_features=student_data.get("important_features", [])
            )
        )

        # 2. Career Agent
        results["career_analysis"] = (
            self.career_agent.analyze_career(
                skills=student_data["skills"],
                career_interest=student_data["career_interest"]
            )
        )

        # 3. Internship Agent
        results["internship_matches"] = (
            self.internship_agent.find_internships(
                student_skills=student_data["skills"]
            )
        )

        # 4. Scholarship Agent
        results["scholarship_matches"] = (
            self.scholarship_agent.find_scholarships(
                percentage=student_data["percentage"],
                category=student_data["category"],
                annual_income=student_data["annual_income"]
            )
        )

        return {
            "system": "EduGuard AI",
            "coordinator": "Coordinator Agent",
            "student_analysis": results,
            "status": "All agents executed successfully"
        }


if __name__ == "__main__":

    coordinator = CoordinatorAgent()

    student = {
        "attendance": 65.5,
        "internal_marks": 42,
        "backlogs": 2,
        "predicted_outcome": "Enrolled",
        "dropout_probability": 13.91,
        "important_features": [
            "Tuition fees up to date",
            "1st semester approved units"
        ],
        "skills": ["Python", "SQL", "Git", "Pandas"],
        "career_interest": "Python Developer",
        "percentage": 72,
        "category": "OBC",
        "annual_income": 200000
    }

    output = coordinator.analyze_student(student)

    print("\n===== EDUGUARD AI COMPLETE ANALYSIS =====")

    for section, result in output["student_analysis"].items():
        print(f"\n--- {section.upper()} ---")
        print(result)

    print("\nStatus:", output["status"])
