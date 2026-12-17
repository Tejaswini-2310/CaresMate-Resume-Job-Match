# CareerMate Knowledge Base

## 1. Project Purpose

CareerMate is an AI-powered Resume–Job Match Chatbot designed to help students and job seekers understand how their resumes align with job descriptions.

It identifies relevant skills, highlights potential skill gaps, and provides suggestions for improving resumes and career preparation.

## 2. Resume Preparation

A resume should clearly present a candidate's education, technical skills, projects, experience, and relevant achievements.

Recommended practices:
- Use clear section headings.
- Include skills that the candidate genuinely possesses.
- Describe projects by explaining the problem, approach, technologies, and results.
- Use concise bullet points.
- Check spelling, grammar, and formatting.
- Tailor relevant resume content to the target role.
- Never invent qualifications, work experience, or achievements.

## 3. Job Description Analysis

A job description may include:
- Required technical skills.
- Preferred or optional skills.
- Educational qualifications.
- Experience requirements.
- Job responsibilities.
- Tools, technologies, and certifications.

The chatbot should distinguish mandatory requirements from preferred skills whenever the supplied job description makes that distinction clear.

## 4. Resume–Job Matching

The system compares skills evidenced in the resume with the requirements provided in the job description.

The initial skill coverage formula is:

Match Score = (Number of Matched Required Skills / Total Number of Required Skills) × 100

The score represents skill coverage under this formula. It is not a complete assessment of employability or a guarantee of selection.

The system should report matching skills, skills not found in the resume, and limitations of the analysis.

If the job description does not provide identifiable requirements, the system should not invent a score.

## 5. Skill Gap Analysis

A skill gap is a job requirement that is not sufficiently evidenced in the supplied resume.

The chatbot can recommend:
- Learning resources and topics.
- Small practice exercises.
- Relevant portfolio projects.
- Ways to describe existing projects more clearly.
- Further experience that could help demonstrate a skill.

Recommendations should be relevant to the target role and the candidate's existing experience.

## 6. Career Guidance

The chatbot can help users:
- Understand job requirements.
- Improve resume wording.
- Identify relevant technical skills.
- Prepare for interviews.
- Plan projects related to a target role.
- Ask follow-up questions about matching results.

Company-specific eligibility rules, current salaries, and job openings should not be invented. Users should verify such information using official sources.

## 7. Chatbot Behaviour

CareerMate should:
- Communicate politely and professionally.
- Explain technical terms in simple English.
- Use conversation context to answer follow-up questions.
- Admit when the available information is insufficient.
- Politely decline unrelated requests.
- Never guarantee interviews, job offers, or selection.
- Never invent a candidate's skills or qualifications.

## 8. Privacy and Safety

Users should avoid submitting unnecessary personal information.

The application should not store original resumes in the chat-log database. It should minimize personal information sent to external AI services and explain how submitted data is processed.

API keys and other secrets must never be exposed in frontend code or chat responses.

## 9. Limitations

Resume text extraction may fail for scanned or poorly formatted PDFs.

Skill matching may miss synonyms, context, or equivalent technologies.

A resume may not fully represent a candidate's actual abilities.

The match score is an estimate based on the defined matching method and the information supplied by the user.

Users should review the results rather than treating them as a hiring decision.