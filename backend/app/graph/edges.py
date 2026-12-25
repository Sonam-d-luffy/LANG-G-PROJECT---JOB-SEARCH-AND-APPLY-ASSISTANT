def route_user(state):
    intent = state["user_intent"]
    
    if intent =="SEARCH_JOBS":
        return "search_jobs"
    elif intent=="TRACK_APPLICATION":
        return "track_application"
    elif intent == "UPDATE_PROFILE":
        return "update_profile"
    elif intent == "APPLY_JOB":
        return "apply_job"
    
    return "end"