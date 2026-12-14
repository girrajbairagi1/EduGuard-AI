
class ScholarshipAgent:

    def __init__(self):

        # Sample scholarship rules for prototype testing
        self.scholarships = [
            {
                "name": "Merit Based Scholarship",
                "min_percentage": 75,
                "category": "All",
                "income_limit": 500000
            },
            {
                "name": "Need Based Scholarship",
                "min_percentage": 50,
                "category": "All",
                "income_limit": 250000
            },
            {
                "name": "OBC Education Support",
                "min_percentage": 50,
                "category": "OBC",
                "income_limit": 250000
            }
        ]

    def find_scholarships(
        self,
        percentage,
        category,
        annual_income
    ):

        matched = []

        for scholarship in self.scholarships:

            percentage_ok = (
                percentage >= scholarship["min_percentage"]
            )

            category_ok = (
                scholarship["category"] == "All"
                or scholarship["category"].lower()
                == category.lower()
            )

            income_ok = (
                annual_income <= scholarship["income_limit"]
            )

            if percentage_ok and category_ok and income_ok:
                matched.append({
                    "name": scholarship["name"],
                    "minimum_percentage": scholarship["min_percentage"],
                    "income_limit": scholarship["income_limit"],
                    "status": "Potentially eligible"
                })

        return {
            "agent": "Scholarship Agent",
            "matched_scholarships": matched,
            "total_matches": len(matched),
            "notice": (
                "Prototype eligibility screening only. "
                "Verify official scheme rules and deadlines "
                "before applying."
            )
        }


# Basic test
if __name__ == "__main__":

    agent = ScholarshipAgent()

    result = agent.find_scholarships(
        percentage=72,
        category="OBC",
        annual_income=200000
    )

    print("\n===== EDUGUARD SCHOLARSHIP AGENT =====")

    for key, value in result.items():
        print(f"\n{key}: {value}")
