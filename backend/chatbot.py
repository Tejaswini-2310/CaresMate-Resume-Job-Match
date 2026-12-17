
import re

CAREER_KNOWLEDGE = {
    "resume": {
        "keywords": ["resume", "cv"],
        "reply": (
            "A good resume should include:\n"
            "1. Contact information\n"
            "2. Career objective\n"
            "3. Education\n"
            "4. Technical skills\n"
            "5. Projects\n"
            "6. Internships and certifications\n"
            "Keep your resume clear, concise and preferably "
            "one page as a student."
        )
    },

    "interview": {
        "keywords": ["interview", "hr round"],
        "reply": (
            "Here are some interview preparation tips:\n"
            "1. Learn your core technical subjects.\n"
            "2. Practise common programming questions.\n"
            "3. Understand your projects thoroughly.\n"
            "4. Prepare your self-introduction.\n"
            "5. Practise explaining your strengths and weaknesses."
        )
    },

    "python": {
        "keywords": ["python"],
        "reply": (
            "Python is a beginner-friendly programming language.\n"
            "Start learning variables, data types, conditions, "
            "loops, functions, lists, dictionaries and OOP.\n"
            "Practise small programs regularly."
        )
    },

    "java": {
        "keywords": ["java"],
        "reply": (
            "To improve your Java skills, learn:\n"
            "1. Variables and data types\n"
            "2. Conditions and loops\n"
            "3. Classes and objects\n"
            "4. Inheritance and polymorphism\n"
            "5. Exception handling\n"
            "6. Collections and JDBC."
        )
    },

    "placement": {
        "keywords": ["placement", "placements", "job"],
        "reply": (
            "To prepare for placements:\n"
            "1. Practise aptitude questions.\n"
            "2. Improve DSA and problem-solving.\n"
            "3. Learn one programming language well.\n"
            "4. Build practical projects.\n"
            "5. Prepare your resume and interview skills."
        )
    },

    "skills": {
        "keywords": ["skills", "technical skills"],
        "reply": (
            "Important skills for software development roles include "
            "Python, Java, SQL, HTML, CSS, JavaScript, data structures, "
            "problem-solving and database management. "
            "Choose skills according to your target job."
        )
    },

    "projects": {
        "keywords": ["project", "projects", "mini project"],
        "reply": (
            "Useful student project ideas include:\n"
            "1. Student Placement Tracker\n"
            "2. Resume–Job Matching System\n"
            "3. Library Management System\n"
            "4. Online Quiz Application\n"
            "5. Expense Tracker.\n"
            "Choose a project that solves a practical problem."
        )
    },

    "internship": {
        "keywords": ["internship", "internships"],
        "reply": (
            "To prepare for internships:\n"
            "1. Create a professional resume.\n"
            "2. Build projects related to your skills.\n"
            "3. Maintain a GitHub profile.\n"
            "4. Practise coding questions.\n"
            "5. Apply through verified internship platforms."
        )
    }
}


def generate_reply(message: str, history: list) -> str:

    if not message or not message.strip():
        return "Please enter a question so I can help you."

    message = message.lower().strip()

    # Find matching career topics.
    for topic, details in CAREER_KNOWLEDGE.items():
        for keyword in details["keywords"]:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, message):
                return details["reply"]

    return (
        "I'm CareerMate, your rule-based career guidance chatbot.\n\n"
        "I can help with these topics:\n"
        "1. Resume preparation\n"
        "2. Interview preparation\n"
        "3. Python and Java\n"
        "4. Placement preparation\n"
        "5. Technical skills\n"
        "6. Project ideas\n"
        "7. Internship preparation\n\n"
        "Please ask a question related to one of these topics."
    )
