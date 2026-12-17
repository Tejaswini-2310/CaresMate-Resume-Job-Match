import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)
from backend.challenges import (
    list_challenges,
    CodingSubmission,
    ProjectSubmission,
    evaluate_coding_submission,
    evaluate_project,
)

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field

from time import perf_counter

# --------------------------------------------------
# Backend imports
# --------------------------------------------------

from backend.chatbot import generate_reply

from backend.matcher import calculate_match

from backend.resume_parser import extract_resume_text


# --------------------------------------------------
# Initialize FastAPI
# --------------------------------------------------

app = FastAPI(
    title="CareerMate",
    description="Resume–Job Match Chatbot",
    version="1.0.0",
)


# --------------------------------------------------
# CORS Configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Temporary Conversation Memory
# --------------------------------------------------

sessions = {}


# --------------------------------------------------
# Chat Request Model
# --------------------------------------------------

class ChatRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=100
    )

    message: str = Field(
        min_length=1,
        max_length=4000
    )


# --------------------------------------------------
# Resume Match Request Model
# --------------------------------------------------

class MatchRequest(BaseModel):

    resume_text: str = Field(
        min_length=1,
        max_length=20000
    )

    job_description: str = Field(
        min_length=1,
        max_length=10000
    )


# --------------------------------------------------
# Home Endpoint
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "CareerMate API is running!",
        "project": "CareerMate",
        "version": "1.0.0"
    }


# --------------------------------------------------
# Health Check Endpoint
# --------------------------------------------------

@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "project": "CareerMate"
    }


# --------------------------------------------------
# Chat Endpoint
# --------------------------------------------------

@app.post("/api/chat")
def chat(request: ChatRequest):

    # Validate message
    message = request.message.strip()

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    # Get conversation history
    history = sessions.get(
        request.session_id,
        []
    )

    # Start timer
    start = perf_counter()

    try:

        # Generate chatbot response
        reply = generate_reply(
            message,
            history
        )

    except Exception as error:

        print(
            f"Chat error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "AI request failed. "
                "Check your API configuration and credits."
            )
        )

    # Calculate latency
    latency_ms = round(
        (perf_counter() - start) * 1000
    )

    # Update conversation history
    history.extend([
        {
            "role": "user",
            "content": message
        },
        {
            "role": "assistant",
            "content": reply
        }
    ])

    # Keep latest 10 exchanges
    sessions[request.session_id] = history[-20:]

    # Return response
    return {
        "project": "CareerMate",
        "reply": reply,
        "latency_ms": latency_ms
    }


# --------------------------------------------------
# Resume Matching Endpoint
# Accepts resume text and job description
# --------------------------------------------------

@app.post("/api/match")
def match_resume(request: MatchRequest):

    # Get resume text
    resume_text = request.resume_text.strip()

    # Get job description
    job_description = request.job_description.strip()

    # Validate resume
    if not resume_text:

        raise HTTPException(
            status_code=400,
            detail="Please provide resume text."
        )

    # Validate job description
    if not job_description:

        raise HTTPException(
            status_code=400,
            detail="Please provide a job description."
        )

    # Start timer
    start = perf_counter()

    try:

        # Local matching algorithm
        result = calculate_match(
            resume_text,
            job_description
        )

    except Exception as error:

        print(
            f"Matching error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail="Resume matching failed."
        )

    # Calculate latency
    latency_ms = round(
        (perf_counter() - start) * 1000
    )

    # Return matching results
    return {
        "project": "CareerMate",
        "match_score": result["match_score"],
        "resume_skills": result["resume_skills"],
        "job_skills": result["job_skills"],
        "matching_skills": result["matching_skills"],
        "missing_skills": result["missing_skills"],
        "suggestions": result["suggestions"],
        "latency_ms": latency_ms
    }


# --------------------------------------------------
# Resume Upload Endpoint
# Extract text from uploaded PDF
# --------------------------------------------------

@app.post("/api/resume/upload")
async def upload_resume(
    file: UploadFile = File(...)
):

    # Validate filename
    if (
        not file.filename
        or not file.filename.lower().endswith(".pdf")
    ):

        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    # Read uploaded PDF
    pdf_bytes = await file.read()

    # Validate uploaded file
    if not pdf_bytes:

        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    # Extract resume text
    try:

        resume_text = extract_resume_text(
            pdf_bytes
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print(
            f"PDF error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=400,
            detail="Could not extract text from the PDF."
        )

    finally:

        await file.close()

    # Return extracted text
    return {
        "project": "CareerMate",
        "filename": file.filename,
        "resume_text": resume_text
    }


# --------------------------------------------------
# Resume Upload + Job Matching Endpoint
# Accepts PDF and job description
# --------------------------------------------------

@app.post("/api/resume/match")
async def match_uploaded_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...)
):

    # Validate PDF filename
    if (
        not resume.filename
        or not resume.filename.lower().endswith(".pdf")
    ):

        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF resume."
        )

    # Read uploaded PDF
    pdf_bytes = await resume.read()

    # Validate uploaded file
    if not pdf_bytes:

        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty."
        )

    # Extract resume text
    try:

        resume_text = extract_resume_text(
            pdf_bytes
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print(
            f"PDF error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=400,
            detail="Could not extract text from the PDF."
        )

    finally:

        await resume.close()

    # Validate job description
    job_description = job_description.strip()

    if not job_description:

        raise HTTPException(
            status_code=400,
            detail="Please enter a job description."
        )

    # Start timer
    start = perf_counter()

    try:

        # Calculate matching results
        result = calculate_match(
            resume_text,
            job_description
        )

    except Exception as error:

        print(
            f"Matching error: {type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail="Resume matching failed."
        )

    # Calculate latency
    latency_ms = round(
        (perf_counter() - start) * 1000
    )

    # Return complete matching results
    
    return {
        "project": "CareerMate",
        "filename": resume.filename,
        "match_score": result["match_score"],
        "resume_skills": result["resume_skills"],
        "job_skills": result["job_skills"],
        "matching_skills": result["matching_skills"],
        "missing_skills": result["missing_skills"],
        "suggestions": result["suggestions"],
        "skill_evidence": result["skill_evidence"],
        "latency_ms": latency_ms
    }
    
# =====================================================
# Phase 4: Skill Proof Challenge API
# =====================================================

@app.get("/api/challenges")
def get_challenges(skill: str | None = None):
    """Return available challenges, optionally filtered by skill."""
    return {
        "success": True,
        "challenges": list_challenges(skill),
    }


@app.post("/api/challenges/coding/evaluate")
def submit_coding_challenge(submission: CodingSubmission):
    """Receive a coding submission."""
    return evaluate_coding_submission(submission)


@app.post("/api/challenges/project/evaluate")
def submit_project_challenge(submission: ProjectSubmission):
    """Evaluate project checklist progress."""
    return evaluate_project(submission)


