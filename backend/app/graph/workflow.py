from langgraph.graph import StateGraph, START, END

from app.graph.state import JobState

from app.graph.nodes import (
    supervisor_node,
    load_resume_node,
    search_jobs_node,
    response_node
)

from app.graph.edges import route_user


builder = StateGraph(JobState)

builder.add_node("supervisor", supervisor_node)

builder.add_node("load_resume", load_resume_node)

builder.add_node("search_jobs", search_jobs_node)

builder.add_node("response", response_node)


builder.add_edge(START, "supervisor")


builder.add_conditional_edges(
    "supervisor",
    route_user,
    {
        "search_jobs": "load_resume",
        "track_application": END,
        "update_profile": END,
        "apply_job": END,
        "end": END
    }
)


builder.add_edge("load_resume", "search_jobs")

builder.add_edge("search_jobs", "response")

builder.add_edge("response", END)


job_graph = builder.compile()