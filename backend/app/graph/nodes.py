from app.graph.state import JobState
from app.agents.supervisor import supervisor_agent
from app.agents.job_search_agent import job_search_agent
from app.services.job_matcher import JobMatcher
from app.services.resume_service import get_saved_resume
from app.agents.response_agent import generate_job_response


USER_ID = "local_user"


def supervisor_node(state: JobState):
    res = supervisor_agent(state["user_query"])

    return {
        "user_intent": res.intent,
        "job_role": res.job_role,
        "location": res.location
    }


def load_resume_node(state: JobState):

    print("\n[Resume Agent] Checking saved resume...")

    saved_resume = get_saved_resume(USER_ID)

    if not saved_resume:
        print("No saved resume found. Continuing normal search.")

        return {
            "resume_text": "",
            "resume_profile": {}
        }

    print("Saved resume found!")

    return {
        "resume_text": saved_resume["resume_text"],
        "resume_profile": saved_resume["resume_profile"]
    }


def search_jobs_node(state: JobState):
    return job_search_agent(state)


def match_jobs_node(state: JobState):

    print("\nAnalyzing jobs against your resume...")

    resume = {
        "resume_text": state.get("resume_text", ""),
        "skills": state.get("resume_profile", {}).get("skills", [])
    }

    jobs = state.get("jobs", [])

    if not resume["resume_text"] or not jobs:
        return {"recommendations": jobs}

    matcher = JobMatcher()

    recommendations = matcher.recommend_jobs(resume, jobs)

    print(f"Found {len(recommendations)} matching jobs.")

    return {
        "recommendations": recommendations[:10],
        "match_score": (
            recommendations[0]["match_score"]
            if recommendations else 0
        )
    }



def response_node(state):

    # Streamlit will generate the response separately.
    if state.get("stream_response", False):
        return {"final_response": ""}

    jobs = state.get("recommendations") or state.get("jobs", [])

    response = generate_job_response(
        state.get("user_query", ""),
        jobs,
        state.get("resume_profile", {}),
        state.get("chat_history", [])
    )

    return {
        "final_response": response
    }