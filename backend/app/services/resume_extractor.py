from pydantic import BaseModel, Field
from typing import List


class ResumeProfile(BaseModel):

    technical_skills: List[str] = Field(
        description="Programming languages, frameworks, databases and technical tools"
    )

    projects: List[str] = Field(
        description="Names and descriptions of projects"
    )

    experience: List[str] = Field(
        description="Internships and professional experience"
    )

    education: List[str] = Field(
        description="Educational qualifications"
    )

    certifications: List[str] = Field(
        description="Certifications and achievements"
    )

    relevant_keywords: List[str] = Field(
        description="Important technical and domain-specific keywords"
    )


def extract_resume_profile(resume_text, llm):

    structured_llm = llm.with_structured_output(ResumeProfile)

    prompt = f"""
    You are an expert resume information extraction system.

    Extract information from the following resume.

    Instructions:
    1. Extract technical skills accurately.
    2. Identify programming languages and frameworks.
    3. Extract project names.
    4. Extract internship and work experience.
    5. Extract educational qualifications.
    6. Extract certifications and achievements.
    7. Identify relevant technical keywords.
    8. Never invent information.
    9. If information is unavailable, return an empty list.

    Resume:

    {resume_text}
    """

    profile = structured_llm.invoke(prompt)

    return profile