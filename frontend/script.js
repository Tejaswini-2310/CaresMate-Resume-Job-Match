
// ================================================
// CAREERMATE AI - FRONTEND JAVASCRIPT
// Connects the dashboard with FastAPI
// ================================================

const API_BASE = "http://127.0.0.1:8000";


// ================================================
// COMMON FUNCTIONS
// ================================================

function getElement(id) {
    return document.getElementById(id);
}

function showStatus(id, message, type = "") {
    const element = getElement(id);

    if (!element) return;

    element.textContent = message;
    element.className = "status " + type;
}

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}

function refreshIcons() {
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

async function readApiResponse(response) {
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.detail || "Something went wrong. Please try again."
        );
    }

    return data;
}


// ================================================
// 1. BACKEND CONNECTION CHECK
// ================================================

async function checkBackend() {
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await readApiResponse(response);

        console.log("CareerMate backend connected:", data);

    } catch (error) {
        console.error("Backend connection failed:", error);

        showStatus(
            "matchStatus",
            "Backend is not connected. Please start your FastAPI server.",
            "error"
        );
    }
}

checkBackend();


// ================================================
// 2. RESUME FILE SELECTION
// ================================================

const resumeFile = getElement("resumeFile");
const fileName = getElement("fileName");
const uploadArea = getElement("uploadArea");

if (resumeFile) {

    resumeFile.addEventListener("change", function () {

        const file = this.files[0];

        if (!file) {
            fileName.textContent = "";
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {

            showStatus(
                "matchStatus",
                "Please select a PDF file.",
                "error"
            );

            this.value = "";
            fileName.textContent = "";
            return;
        }

        fileName.textContent = "Selected: " + file.name;

        showStatus(
            "matchStatus",
            "Resume selected successfully.",
            "success"
        );
    });
}


// ================================================
// 3. RESUME MATCH ANALYZER
// ================================================

const matchForm = getElement("matchForm");

if (matchForm) {

    matchForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const file = getElement("resumeFile").files[0];

        const jobDescription =
            getElement("jobDescription").value.trim();

        const analyzeButton = getElement("analyzeButton");

        if (!file) {
            showStatus(
                "matchStatus",
                "Please upload your resume PDF.",
                "error"
            );
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {
            showStatus(
                "matchStatus",
                "Only PDF files are accepted.",
                "error"
            );
            return;
        }

        if (!jobDescription) {
            showStatus(
                "matchStatus",
                "Please enter a job description.",
                "error"
            );
            return;
        }

        const formData = new FormData();

        formData.append("resume", file);
        formData.append("job_description", jobDescription);

        analyzeButton.disabled = true;
        analyzeButton.textContent = "Analyzing...";

        showStatus(
            "matchStatus",
            "Analyzing your resume. Please wait..."
        );

        try {

            const response = await fetch(
                `${API_BASE}/api/resume/match`,
                {
                    method: "POST",
                    body: formData
                }
            );

            const data = await readApiResponse(response);

            displayMatchResults(data);

            const previousCount = Number(
                sessionStorage.getItem("resumeCount") || 0
            );

            sessionStorage.setItem(
                "resumeCount",
                previousCount + 1
            );

            updateStatistics();

            showStatus(
                "matchStatus",
                "Resume analysis completed successfully!",
                "success"
            );

        } catch (error) {

            console.error("Resume analysis error:", error);

            showStatus(
                "matchStatus",
                error.message,
                "error"
            );

        } finally {

            analyzeButton.disabled = false;
            analyzeButton.innerHTML =
                'Analyze Match <i data-lucide="arrow-right"></i>';

            refreshIcons();
        }
    });
}


// ================================================
// 4. DISPLAY RESUME MATCH RESULTS
// ================================================

function displayMatchResults(data) {

    const score = Number(data.match_score);

    if (!Number.isFinite(score)) {
        showStatus(
            "matchStatus",
            "The backend returned an invalid match score.",
            "error"
        );
        return;
    }

    const safeScore = Math.max(0, Math.min(100, score));

    getElement("matchScore").textContent =
        safeScore.toFixed(1) + "%";

    getElement("scoreRing").style.setProperty(
        "--score",
        safeScore + "%"
    );

    let message = "";

    if (safeScore >= 80) {
        message = "Excellent match!";
    } else if (safeScore >= 60) {
        message = "Good progress!";
    } else if (safeScore >= 40) {
        message = "Room for improvement";
    } else {
        message = "Let's build your skills!";
    }

    getElement("scoreMessage").textContent = message;

    renderSkillTags(
        "matchingSkills",
        data.matching_skills || [],
        false
    );

    renderSkillTags(
        "missingSkills",
        data.missing_skills || [],
        true
    );

    displaySuggestions(data.suggestions || []);

    generateRoadmap(data.missing_skills || []);

    getElement("scoreRing").scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}


// ================================================
// 5. DISPLAY MATCHING AND MISSING SKILLS
// ================================================

function renderSkillTags(containerId, skills, isMissing) {

    const container = getElement(containerId);

    container.replaceChildren();

    if (!skills.length) {

        container.appendChild(
            createElement(
                "span",
                "empty-text",
                "No skills found."
            )
        );

        return;
    }

    skills.forEach(skill => {

        const tag = createElement(
            "span",
            isMissing ? "skill-tag missing" : "skill-tag",
            skill
        );

        container.appendChild(tag);
    });
}


// ================================================
// 6. LEARNING RECOMMENDATIONS
// ================================================

function displaySuggestions(suggestions) {

    const container = getElement("studyResourcesList");
    const summary = getElement("studySummary");

    container.replaceChildren();

    if (!suggestions.length) {

        summary.textContent =
            "No additional recommendations were returned.";

        container.appendChild(
            createElement(
                "p",
                "empty-text",
                "Continue improving your existing skills."
            )
        );

        return;
    }

    summary.textContent =
        "Recommendations based on your resume and job description.";

    suggestions.forEach((suggestion, index) => {

        const card = createElement(
            "article",
            "learning-card"
        );

        const icon = createElement(
            "div",
            "learning-icon purple"
        );

        const iconElement = document.createElement("i");
        iconElement.setAttribute("data-lucide", "book-open");
        icon.appendChild(iconElement);

        const heading = createElement(
            "h3",
            "",
            "Recommendation " + (index + 1)
        );

        const description = createElement(
            "p",
            "",
            suggestion
        );

        card.append(icon, heading, description);
        container.appendChild(card);
    });

    refreshIcons();
}


// ================================================
// 7. CAREER ROADMAP
// ================================================

function generateRoadmap(missingSkills) {

    const roadmapList = getElement("roadmapList");
    const roadmapSummary = getElement("roadmapSummary");

    roadmapList.replaceChildren();

    const steps = [];

    steps.push({
        title: "Review your current skills",
        description: "Understand your matching skills and strengths."
    });

    if (missingSkills.length > 0) {

        missingSkills.forEach(skill => {

            steps.push({
                title: "Learn " + skill,
                description:
                    "Study the fundamentals of " + skill +
                    " and practice with examples."
            });

        });

    } else {

        steps.push({
            title: "Strengthen your existing skills",
            description:
                "Work on practical exercises and advanced concepts."
        });
    }

    steps.push({
        title: "Build practical projects",
        description:
            "Create projects that demonstrate your technical abilities."
    });

    steps.push({
        title: "Prepare for interviews",
        description:
            "Practice technical questions and explain your projects."
    });

    roadmapSummary.textContent =
        "Your roadmap is based on the missing skills identified by your resume analysis.";

    steps.forEach((step, index) => {

        const item = createElement(
            "div",
            "roadmap-step"
        );

        const number = createElement(
            "div",
            "step-number",
            String(index + 1).padStart(2, "0")
        );

        const content = document.createElement("div");

        const heading = createElement(
            "h3",
            "",
            step.title
        );

        const description = createElement(
            "p",
            "",
            step.description
        );

        content.append(heading, description);
        item.append(number, content);

        roadmapList.appendChild(item);
    });
}


// ================================================
// 8. AI CHATBOT
// ================================================

const chatForm = getElement("chatForm");

let sessionId =
    sessionStorage.getItem("careermate_session_id");

if (!sessionId) {

    sessionId =
        "session-" +
        Date.now() +
        "-" +
        Math.random().toString(36).slice(2, 10);

    sessionStorage.setItem(
        "careermate_session_id",
        sessionId
    );
}


function addChatMessage(message, sender) {

    const chatMessages = getElement("chatMessages");

    const bubble = createElement(
        "div",
        "chat-bubble " + sender,
        message
    );

    chatMessages.appendChild(bubble);

    chatMessages.scrollTop =
        chatMessages.scrollHeight;
}


if (chatForm) {

    chatForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const input = getElement("chatInput");
        const sendButton = getElement("sendChat");

        const message = input.value.trim();

        if (!message) return;

        addChatMessage(message, "user");

        input.value = "";

        sendButton.disabled = true;
        sendButton.textContent = "Sending...";

        showStatus(
            "chatStatus",
            "CareerMate is preparing a response..."
        );

        try {

            const response = await fetch(
                `${API_BASE}/api/chat`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        session_id: sessionId,
                        message: message
                    })
                }
            );

            const data = await readApiResponse(response);

            addChatMessage(
                data.reply || "No response received.",
                "assistant"
            );

            showStatus(
                "chatStatus",
                "Response received.",
                "success"
            );

        } catch (error) {

            console.error("Chat error:", error);

            addChatMessage(
                "Sorry, I could not connect to the AI assistant. " +
                error.message,
                "assistant"
            );

            showStatus(
                "chatStatus",
                error.message,
                "error"
            );

        } finally {

            sendButton.disabled = false;
            sendButton.innerHTML =
                'Send <i data-lucide="send"></i>';

            refreshIcons();
        }
    });
}


// ================================================
// 9. INTERACTIVE KNOWLEDGE QUIZ
// ================================================

const quizQuestions = {

    Python: [
        {
            question: "Which keyword defines a function in Python?",
            options: ["function", "def", "fun", "define"],
            answer: 1
        },
        {
            question: "Which data type stores multiple values in order?",
            options: ["int", "bool", "list", "float"],
            answer: 2
        },
        {
            question: "Which symbol is used for comments in Python?",
            options: ["//", "#", "/*", "<!--"],
            answer: 1
        }
    ],

    Java: [
        {
            question: "Which keyword creates an object in Java?",
            options: ["class", "new", "this", "static"],
            answer: 1
        },
        {
            question: "Which method is the entry point of a Java program?",
            options: ["start()", "run()", "main()", "init()"],
            answer: 2
        },
        {
            question: "Which keyword is used for inheritance?",
            options: ["extends", "inherits", "implements", "super"],
            answer: 0
        }
    ],

    SQL: [
        {
            question: "Which command retrieves data from a table?",
            options: ["GET", "SELECT", "FETCH ALL", "OPEN"],
            answer: 1
        },
        {
            question: "Which clause filters records?",
            options: ["ORDER BY", "GROUP BY", "WHERE", "JOIN"],
            answer: 2
        },
        {
            question: "Which command adds a new row?",
            options: ["INSERT", "UPDATE", "ALTER", "DELETE"],
            answer: 0
        }
    ],

    HTML: [
        {
            question: "What does HTML stand for?",
            options: [
                "Hyper Text Markup Language",
                "High Text Machine Language",
                "Hyper Transfer Markup Language",
                "Home Tool Markup Language"
            ],
            answer: 0
        },
        {
            question: "Which tag creates a hyperlink?",
            options: ["<link>", "<a>", "<href>", "<url>"],
            answer: 1
        },
        {
            question: "Which tag creates the largest heading?",
            options: ["<h6>", "<head>", "<h1>", "<heading>"],
            answer: 2
        }
    ],

    CSS: [
        {
            question: "Which property changes text color?",
            options: ["font", "text-style", "color", "background"],
            answer: 2
        },
        {
            question: "Which property creates space inside an element?",
            options: ["margin", "padding", "border", "gap"],
            answer: 1
        },
        {
            question: "Which CSS property controls layout with flexbox?",
            options: ["display", "position", "float", "overflow"],
            answer: 0
        }
    ],

    JavaScript: [
        {
            question: "Which keyword declares a block-scoped variable?",
            options: ["var", "let", "define", "dim"],
            answer: 1
        },
        {
            question: "Which method selects an element by its ID?",
            options: [
                "getElementById()",
                "queryAll()",
                "selectId()",
                "getClass()"
            ],
            answer: 0
        },
        {
            question: "Which symbol is used for strict equality?",
            options: ["=", "==", "===", "!="],
            answer: 2
        }
    ]
};


function loadQuiz() {

    const skill = getElement("quizSkill").value;

    const container = getElement("quizContainer");

    const questions = quizQuestions[skill] || [];

    container.replaceChildren();

    questions.forEach((question, index) => {

        const card = createElement(
            "div",
            "quiz-question"
        );

        const heading = createElement(
            "p",
            "",
            (index + 1) + ". " + question.question
        );

        card.appendChild(heading);

        question.options.forEach((option, optionIndex) => {

            const label = document.createElement("label");

            const radio = document.createElement("input");

            radio.type = "radio";
            radio.name = "question-" + index;
            radio.value = optionIndex;

            const text = document.createTextNode(option);

            label.append(radio, text);

            card.appendChild(label);
        });

        container.appendChild(card);
    });

    showStatus("quizResult", "");
}


getElement("quizSkill").addEventListener(
    "change",
    loadQuiz
);


getElement("checkQuiz").addEventListener(
    "click",
    function () {

        const skill = getElement("quizSkill").value;

        const questions = quizQuestions[skill] || [];

        let score = 0;

        let answered = 0;

        questions.forEach((question, index) => {

            const selected = document.querySelector(
                `input[name="question-${index}"]:checked`
            );

            if (selected) {

                answered++;

                if (Number(selected.value) === question.answer) {
                    score++;
                }
            }
        });

        if (answered !== questions.length) {

            showStatus(
                "quizResult",
                "Please answer all questions before checking.",
                "error"
            );

            return;
        }

        showStatus(
            "quizResult",
            `Your score: ${score} / ${questions.length}`,
            "success"
        );

        const previousCount = Number(
            sessionStorage.getItem("practiceCount") || 0
        );

        sessionStorage.setItem(
            "practiceCount",
            previousCount + 1
        );

        updateStatistics();
    }
);


getElement("resetQuiz").addEventListener(
    "click",
    loadQuiz
);


// ================================================
// 10. PROJECT CHECKLIST
// ================================================

// This tracks the checklist in the browser.
// It does not claim that the project code itself
// has been tested or verified.

const projectForm = getElement("projectForm");

if (projectForm) {

    projectForm.addEventListener("submit", function (event) {

        event.preventDefault();

        const checkboxes = projectForm.querySelectorAll(
            'input[type="checkbox"]'
        );

        const completed = Array.from(checkboxes).filter(
            checkbox => checkbox.checked
        ).length;

        const total = checkboxes.length;

        const description =
            getElement("projectDescription").value.trim();

        const result = getElement("projectResult");

        result.replaceChildren();

        const heading = createElement(
            "h3",
            "",
            "Checklist Progress"
        );

        const progress = createElement(
            "p",
            "",
            `${completed} out of ${total} requirements marked complete.`
        );

        const note = createElement(
            "p",
            "",
            description
                ? "Your project description has been entered. Checklist progress is self-reported and does not verify your implementation."
                : "Add a project description to explain your work."
        );

        result.append(heading, progress, note);

        showStatus(
            "projectStatus",
            "Checklist updated.",
            "success"
        );

        const previousCount = Number(
            sessionStorage.getItem("projectCount") || 0
        );

        sessionStorage.setItem(
            "projectCount",
            previousCount + 1
        );

        updateStatistics();
    });
}


// ================================================
// 11. DASHBOARD STATISTICS
// ================================================

function updateStatistics() {

    getElement("resumeCount").textContent =
        sessionStorage.getItem("resumeCount") || "0";

    getElement("practiceCount").textContent =
        sessionStorage.getItem("practiceCount") || "0";

    getElement("projectCount").textContent =
        sessionStorage.getItem("projectCount") || "0";
}

updateStatistics();


// ================================================
// 12. SIDEBAR NAVIGATION ACTIVE STATE
// ================================================

const navigationLinks = document.querySelectorAll(
    ".sidebar-nav .nav-item"
);

navigationLinks.forEach(link => {

    link.addEventListener("click", function () {

        navigationLinks.forEach(item => {
            item.classList.remove("active");
        });

        this.classList.add("active");
    });
});


// ================================================
// 13. INITIALIZE DASHBOARD
// ================================================

loadQuiz();

updateStatistics();

refreshIcons();

console.log("CareerMate AI frontend initialized successfully.");
