
class AcademicAgent:

    def analyze_student(
        self,
        attendance,
        internal_marks,
        backlogs,
        predicted_outcome=None,
        dropout_probability=None,
        important_features=None
    ):

        recommendations = []
        mentor_alerts = []

        # Attendance analysis
        if attendance < 75:
            recommendations.append(
                "Attendance is below 75%. "
                "Create a regular attendance improvement plan."
            )
            mentor_alerts.append(
                "Faculty mentor should review attendance."
            )

        # Internal marks analysis
        if internal_marks < 40:
            recommendations.append(
                "Internal marks are low. "
                "Provide subject-wise revision and practice support."
            )
            mentor_alerts.append(
                "Consider additional academic guidance."
            )

        # Backlog analysis
        if backlogs > 0:
            recommendations.append(
                f"Student has {backlogs} backlog(s). "
                "Prepare a subject-wise backlog clearance plan."
            )
            mentor_alerts.append(
                "Mentor should discuss backlog clearance."
            )

        # ML prediction information
        if predicted_outcome is not None:
            recommendations.append(
                f"ML model predicted outcome: {predicted_outcome}. "
                "Treat this as a research estimate, not a final decision."
            )

        if dropout_probability is not None:
            if dropout_probability >= 50:
                mentor_alerts.append(
                    "Review the student's academic situation "
                    "and offer supportive mentoring."
                )

        if not recommendations:
            recommendations.append(
                "No immediate academic concern detected "
                "from the supplied indicators. Continue regular monitoring."
            )

        return {
            "agent": "Academic Agent",
            "recommendations": recommendations,
            "mentor_alerts": mentor_alerts,
            "important_features": important_features or [],
            "notice": (
                "Recommendations are supportive suggestions, "
                "not automatic decisions about students."
            )
        }


# Basic test
if __name__ == "__main__":

    agent = AcademicAgent()

    result = agent.analyze_student(
        attendance=65.5,
        internal_marks=42,
        backlogs=2,
        predicted_outcome="Enrolled",
        dropout_probability=13.91,
        important_features=[
            "Tuition fees up to date",
            "1st semester approved units"
        ]
    )

    print("\n===== EDUGUARD ACADEMIC AGENT =====")

    for key, value in result.items():
        print(f"\n{key}: {value}")
