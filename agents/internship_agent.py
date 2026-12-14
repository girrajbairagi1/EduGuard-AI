
class InternshipAgent:

    def __init__(self):

        # Sample internship catalogue for prototype testing
        self.internships = [
            {
                "title": "Python Developer Intern",
                "company": "Tech Solutions",
                "required_skills": ["Python", "SQL", "Git"],
                "duration": "3 Months",
                "mode": "Remote",
                "apply_url": "https://example.com/python-internship"
            },
            {
                "title": "Frontend Developer Intern",
                "company": "Web Innovations",
                "required_skills": ["HTML", "CSS", "JavaScript", "React"],
                "duration": "6 Months",
                "mode": "Hybrid",
                "apply_url": "https://example.com/frontend-internship"
            },
            {
                "title": "Machine Learning Intern",
                "company": "AI Research Lab",
                "required_skills": ["Python", "Pandas", "Machine Learning"],
                "duration": "3 Months",
                "mode": "Remote",
                "apply_url": "https://example.com/ml-internship"
            }
        ]

    def find_internships(self, student_skills):

        student_skills = {
            skill.strip().lower() for skill in student_skills
        }

        matched_internships = []

        for internship in self.internships:

            required = {
                skill.lower()
                for skill in internship["required_skills"]
            }

            matched = student_skills.intersection(required)

            if matched:
                matched_internships.append({
                    "title": internship["title"],
                    "company": internship["company"],
                    "matched_skills": sorted(matched),
                    "missing_skills": sorted(required - student_skills),
                    "duration": internship["duration"],
                    "mode": internship["mode"],
                    "apply_url": internship["apply_url"],
                    "match_percentage": round(
                        len(matched) / len(required) * 100, 2
                    )
                })

        matched_internships.sort(
            key=lambda item: item["match_percentage"],
            reverse=True
        )

        return {
            "agent": "Internship Agent",
            "total_matches": len(matched_internships),
            "internships": matched_internships,
            "notice": "Prototype sample listings only. Verify opportunities before applying."
        }


# Basic test
if __name__ == "__main__":

    agent = InternshipAgent()

    result = agent.find_internships(
        student_skills=["Python", "SQL", "Git", "Pandas"]
    )

    print("\n===== EDUGUARD INTERNSHIP AGENT =====")

    for key, value in result.items():
        print(f"\n{key}: {value}")
