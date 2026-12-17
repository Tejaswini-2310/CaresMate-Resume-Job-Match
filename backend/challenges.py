
from typing import Any

from pydantic import BaseModel, Field

from backend.safe_runner import (
    run_function_challenge,
    EvaluationError,
)


# =====================================================
# Challenge definitions
# =====================================================

CHALLENGES: list[dict[str, Any]] = [
    {
        "id": "python_sum",
        "type": "coding",
        "title": "Sum of a List",
        "skill": "python",
        "difficulty": "Beginner",
        "description": (
            "Write list_sum(numbers) to return the sum "
            "of all numbers in a list."
        ),
        "function_name": "list_sum",
        "test_cases": [
            {"input": [1, 2, 3], "expected": 6},
            {"input": [], "expected": 0},
            {"input": [-2, 5], "expected": 3},
        ],
    },
    {
        "id": "python_even",
        "type": "coding",
        "title": "Check Even Number",
        "skill": "python",
        "difficulty": "Beginner",
        "description": (
            "Write is_even(number) to return True if "
            "the number is even and False otherwise."
        ),
        "function_name": "is_even",
        "test_cases": [
            {"input": 4, "expected": True},
            {"input": 7, "expected": False},
            {"input": 0, "expected": True},
        ],
    },
    {
        "id": "project_student_tracker",
        "type": "project",
        "title": "Student Marks Analyzer",
        "skill": "python",
        "difficulty": "Beginner",
        "description": (
            "Build a small Python program that analyzes "
            "student marks."
        ),
        "requirements": [
            "Accept at least three marks",
            "Calculate the average correctly",
            "Display the highest mark",
            "Handle invalid or empty input",
        ],
    },
]


# =====================================================
# Request models
# =====================================================

class CodingSubmission(BaseModel):
    challenge_id: str
    code: str = Field(max_length=10000)


class ProjectSubmission(BaseModel):
    challenge_id: str
    completed_requirements: list[str] = Field(
        default_factory=list,
        max_length=20,
    )
    project_description: str = Field(
        default="",
        max_length=5000,
    )
    project_link: str = Field(
        default="",
        max_length=500,
    )


# =====================================================
# Challenge lookup and listing
# =====================================================

def get_challenge(challenge_id: str) -> dict[str, Any] | None:
    """Find a challenge by its ID."""
    for challenge in CHALLENGES:
        if challenge["id"] == challenge_id:
            return challenge
    return None


def list_challenges(
    skill: str | None = None,
) -> list[dict[str, Any]]:
    """Return public challenge details without hidden test answers."""
    results = []

    for challenge in CHALLENGES:
        if skill and challenge["skill"].casefold() != skill.casefold():
            continue

        public_challenge = {
            key: value
            for key, value in challenge.items()
            if key != "test_cases"
        }

        results.append(public_challenge)

    return results


# =====================================================
# Coding challenge evaluation
# =====================================================

def evaluate_coding_submission(
    submission: CodingSubmission,
) -> dict[str, Any]:
    """Evaluate a supported function against predefined test cases."""

    challenge = get_challenge(submission.challenge_id)

    if not challenge or challenge["type"] != "coding":
        return {
            "success": False,
            "message": "Coding challenge not found.",
            "verified": False,
        }

    source = submission.code.strip()

    if not source:
        return {
            "success": False,
            "message": "Please enter your Python solution.",
            "verified": False,
        }

    try:
        result = run_function_challenge(
            source=source,
            function_name=challenge["function_name"],
            test_cases=challenge["test_cases"],
        )

    except EvaluationError as exc:
        return {
            "success": False,
            "challenge_id": challenge["id"],
            "skill": challenge["skill"],
            "score": 0,
            "test_cases_passed": 0,
            "test_cases_total": len(challenge["test_cases"]),
            "feedback": str(exc),
            "verified": False,
        }

    except Exception:
        return {
            "success": False,
            "challenge_id": challenge["id"],
            "skill": challenge["skill"],
            "score": 0,
            "feedback": (
                "Evaluation failed. Check the function name "
                "and supported expression syntax."
            ),
            "verified": False,
        }

    passed = result["test_cases_passed"]
    total = result["test_cases_total"]

    if total and passed == total:
        feedback = "Excellent! All test cases passed."
    elif passed:
        feedback = (
            f"Good attempt! {passed} of {total} tests passed. "
            "Review the failed cases."
        )
    else:
        feedback = (
            "No test cases passed. Check your logic and "
            "the function requirements."
        )

    return {
        "success": True,
        "challenge_id": challenge["id"],
        "skill": challenge["skill"],
        "score": result["score"],
        "test_cases_passed": passed,
        "test_cases_total": total,
        "results": result["results"],
        "feedback": feedback,
        "verified": bool(total and passed == total),
        "evaluation_type": "restricted_expression_evaluator",
        "execution_enabled": True,
    }


# =====================================================
# Project challenge evaluation
# =====================================================

def evaluate_project(
    submission: ProjectSubmission,
) -> dict[str, Any]:
    """Score the project checklist against known requirements."""

    challenge = get_challenge(submission.challenge_id)

    if not challenge or challenge["type"] != "project":
        return {
            "success": False,
            "message": "Project challenge not found.",
            "verified": False,
        }

    requirements = challenge["requirements"]

    # Count only exact, recognized checklist items.
    completed_set = set(submission.completed_requirements)
    valid_completed = [
        requirement
        for requirement in requirements
        if requirement in completed_set
    ]

    missing = [
        requirement
        for requirement in requirements
        if requirement not in valid_completed
    ]

    total = len(requirements)
    completed_count = len(valid_completed)
    score = round(completed_count / total * 100) if total else 0

    if not missing:
        feedback = (
            "All checklist requirements are marked complete. "
            "Review or automated testing is still needed to verify "
            "that the project works correctly."
        )
    elif completed_count:
        feedback = "Good progress! Continue working on the remaining requirements."
    else:
        feedback = "Start with the first requirement and build your project step by step."

    return {
        "success": True,
        "challenge_id": challenge["id"],
        "skill": challenge["skill"],
        "score": score,
        "completed_requirements": valid_completed,
        "missing_requirements": missing,
        "feedback": feedback,
        "verified": False,
        "message": (
            "Checklist progress does not prove that the project "
            "works correctly. Independent review or automated "
            "tests are needed for verification."
        ),
        "project_description": submission.project_description,
        "project_link": submission.project_link,
    }
