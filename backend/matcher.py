
import re


# Skills that CareerMate can recognize
SKILLS = {
    "python": ["python", "python programming"],
    "java": ["java", "java programming"],
    "c": ["c programming", " c language"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript", "js"],
    "sql": ["sql", "mysql"],
    "machine learning": ["machine learning", "ml"],
    "artificial intelligence": ["artificial intelligence", "ai"],
    "data analysis": ["data analysis", "data analytics"],
    "communication": ["communication", "communication skills"],
    "problem solving": ["problem solving", "problem-solving"],
    "git": ["git", "github"],
    "react": ["react", "reactjs"],
    "flask": ["flask"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "spring boot": ["spring boot"],
    "rest api": ["rest api", "restful api"],
    "dbms": ["dbms", "database management"],
    "excel": ["excel", "microsoft excel"],
    "cloud computing": ["cloud computing"],
    "aws": ["aws", "amazon web services"],
    "testing": ["software testing", "testing"],
    "data structures": ["data structures", "dsa"],
    "algorithms": ["algorithms"],
    "teamwork": ["teamwork", "team work"],
}


def normalize_text(text):
    """Convert text into lowercase and normalize spaces."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def skill_pattern(keyword):
    """Create a pattern that matches a skill keyword."""
    return (
        r"(?<!\w)"
        + re.escape(keyword.strip())
        + r"(?!\w)"
    )


def extract_skills(text):
    """Identify recognized skills in a resume or job description."""
    text = normalize_text(text)

    found_skills = []

    for skill, keywords in SKILLS.items():

        for keyword in keywords:

            pattern = skill_pattern(keyword)

            if re.search(pattern, text):

                found_skills.append(skill)
                break

    return sorted(set(found_skills))


def extract_skill_evidence(resume_text, skill):
    """
    Find resume sentences that contain evidence
    for a particular skill.
    """

    # Split resume into sentences and lines
    parts = re.split(
        r"[\n\r]+|(?<=[.!?])\s+",
        resume_text
    )

    evidence = []

    keywords = SKILLS.get(skill, [skill])

    for part in parts:

        sentence = part.strip()

        if not sentence:
            continue

        normalized_sentence = normalize_text(sentence)

        for keyword in keywords:

            pattern = skill_pattern(keyword)

            if re.search(pattern, normalized_sentence):

                evidence.append(sentence)
                break

    # Remove duplicate evidence
    return list(dict.fromkeys(evidence))[:5]


def calculate_match(resume_text, job_description):

    resume_skills = extract_skills(resume_text)

    job_skills = extract_skills(job_description)

    matching_skills = [
        skill
        for skill in job_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill
        for skill in job_skills
        if skill not in resume_skills
    ]

    # Existing match score calculation
    if len(job_skills) == 0:

        match_score = 0

    else:

        match_score = round(
            (len(matching_skills) / len(job_skills)) * 100,
            2
        )

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Improve or learn these skills: "
            + ", ".join(missing_skills)
        )

    if not resume_skills:

        suggestions.append(
            "Add technical skills to your resume."
        )

    if matching_skills:

        suggestions.append(
            "Highlight your matching skills in your resume."
        )

    if not suggestions:

        suggestions.append(
            "Add projects and relevant experience "
            "to strengthen your resume."
        )

    # NEW: Skill evidence intelligence
    skill_evidence = []

    for skill in job_skills:

        evidence = extract_skill_evidence(
            resume_text,
            skill
        )

        if skill in missing_skills:

            status = "Needs proof"

        elif evidence:

            status = "Evidence found"

        else:

            status = "Skill detected"

        skill_evidence.append({

            "skill": skill,

            "evidence": evidence,

            "status": status

        })
    return {
        "match_score": match_score,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
        "skill_evidence": skill_evidence
    }
    

