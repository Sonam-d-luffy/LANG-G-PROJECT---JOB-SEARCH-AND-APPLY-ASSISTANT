from typing import Literal
from pydantic import BaseModel, Field
from app.config.settings import GOOGLE_API_KEY
from langchain_google_genai import ChatGoogleGenerativeAI

class SupervisorResponse(BaseModel):
    intent: Literal[
        "SEARCH_JOBS",
        "TRACK_APPLICATION",
        "UPDATE_PROFILE",
        "APPLY_JOB"
    ]

    job_role: str = Field(
        description="Job role requested. Return an empty string if not specified."
    )

    location: str = Field(
        description="Preferred job location. Return an empty string if not specified."
    )

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=GOOGLE_API_KEY
)

supervisor_llm = llm.with_structured_output(
    SupervisorResponse
)

def supervisor_agent(user_message:str):
    prompt=  f"""
    You are the Supervisor Agent of ApplyMate,
    an AI-powered job application assistant.

    Understand the user's request and classify it
    into one of these intents:

    SEARCH_JOBS
    TRACK_APPLICATION
    UPDATE_PROFILE
    APPLY_JOB

    Extract the job role and location if available.

    User message: {user_message}
    """
    response = supervisor_llm.invoke(prompt)
    return response

