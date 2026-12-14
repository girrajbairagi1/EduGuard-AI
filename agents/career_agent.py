
class CareerAgent:

    def analyze_career(self, skills, career_interest):

        recommendations = []
        skill_gaps = []

        # Career-specific skill requirements
        career_skills = {
            "Python Developer": [
                "Python",
                "SQL",
                "Data Structures",
                "FastAPI",
                "Git"
            ],
            "Web Developer": [
                "HTML",
                "CSS",
                "JavaScript",
                "React",
                "Node.js"
            ],
            "Data Analyst": [
                "Python",
                "SQL",
                "Statistics",
                "Excel",
                "Power BI"
            ],
            "Machine Learning Engineer": [
                "Python",
                "Statistics",
                "Machine Learning",
                "Pandas",
                "Scikit-learn"
            ]
        }

        required_skills = career_skills.get(career_interest)

        if required_skills is None:
            return {
                "agent": "Career Agent",
                "message": "Career interest not found. Please select a supported career.",
                "supported_careers": list(career_skills.keys())
            }

        # Identify missing skills
        student_skills = {
            skill.strip().lower() for skill in skills
        }

        for skill in required_skills:
            if skill.lower() not in student_skills:
                skill_gaps.append(skill)

        if skill_gaps:
            recommendations.append(
                "Focus on learning the missing skills: "
                + ", ".join(skill_gaps)
            )
        else:
            recommendations.append(
                "You have listed all the basic skills "
                "required for this career. Continue building projects."
            )

        recommendations.append(
            "Build practical projects and maintain a GitHub portfolio."
        )

        recommendations.append(
            "Prepare a resume highlighting your skills and projects."
        )

        return {
            "agent": "Career Agent",
            "career_interest": career_interest,
            "existing_skills": skills,
            "skill_gaps": skill_gaps,
            "recommendations": recommendations
        }


# Basic test
if __name__ == "__main__":

    agent = CareerAgent()

    result = agent.analyze_career(
        skills=["Python", "SQL", "Git"],
        career_interest="Python Developer"
    )

    print("\n===== EDUGUARD CAREER AGENT =====")

    for key, value in result.items():
        print(f"\n{key}: {value}")
