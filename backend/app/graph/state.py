from typing import TypedDict, List, Optional


class JobState(TypedDict, total=False):

    user_query: str
    user_intent: str

    job_role: str
    location: str
    jobs: List[dict]

    selected_job: Optional[dict]
    resume_text: str
    resume_profile: dict
    resume_available: bool

    match_score: float
    recommendations: List[dict]

    approved: bool
    application_status: str
    final_response: str
    stream_response: bool