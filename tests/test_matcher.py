import unittest

from backend.matcher import calculate_match


class TestMatcher(unittest.TestCase):

    def test_match(self):

        resume = "Python, HTML, CSS, SQL"

        job = "Python, Java, SQL"

        result = calculate_match(
            resume,
            job
        )

        self.assertAlmostEqual(
            result["match_score"],
            66.67,
            places=2
        )


if __name__ == "__main__":
    unittest.main()
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "backend"))

from backend.matcher import calculate_match


resume = """
I am a student with knowledge of Python,
SQL, HTML and CSS.
I have completed a Python project.
"""

job_description = """
We are looking for a Python developer.

Required skills:
Python, Java, SQL, HTML, Machine Learning.
"""

result = calculate_match(resume, job_description)

print("\nCAREERMATE MATCH RESULTS")
print("----------------------")

print("Match Score:", result["match_score"], "%")

print("Resume Skills:", result["resume_skills"])

print("Job Skills:", result["job_skills"])

print("Matching Skills:", result["matching_skills"])

print("Missing Skills:", result["missing_skills"])

print("Suggestions:", result["suggestions"])
