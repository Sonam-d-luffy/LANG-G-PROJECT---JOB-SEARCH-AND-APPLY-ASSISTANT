from app.agents.supervisor import llm


def create_response_prompt(
    user_query,
    jobs,
    resume_profile,
    chat_history=None
):

    job_details = ""

    for i, job in enumerate(jobs, 1):

        job_details += f"""
        Job {i}:
        Title: {job.get('title')}
        Company: {job.get('company')}
        Location: {job.get('location')}
        Match Score: {job.get('overall_score', 0)}%
        Reason: {job.get('reason', 'Not available')}
        Apply URL: {job.get('url')}
        """

    prompt = f"""
    You are ApplyMate, an intelligent AI job recommendation assistant.

    User Query:
    {user_query}

    Resume Skills:
    {resume_profile.get('technical_skills', [])}

    Previous Conversation:
    {chat_history or []}

    Recommended Jobs:
    {job_details}

    Instructions:
    1. Explain the recommendations naturally.
    2. Highlight the best matching jobs.
    3. Explain why they match the user's skills.
    4. Do not invent information.
    5. Keep the response professional and conversational.
    6. Format the response using Markdown.
    """

    return prompt


def generate_job_response(
    user_query,
    jobs,
    resume_profile,
    chat_history=None
):

    if not jobs:
        return "I couldn't find relevant jobs matching your criteria."

    prompt = create_response_prompt(
        user_query,
        jobs,
        resume_profile,
        chat_history
    )

    response = llm.invoke(prompt)

    return response.content

def stream_job_response(
    user_query,
    jobs,
    resume_profile,
    chat_history=None
):

    if not jobs:
        yield "I couldn't find relevant jobs matching your criteria."
        return

    prompt = create_response_prompt(
        user_query,
        jobs,
        resume_profile,
        chat_history
    )

    for chunk in llm.stream(prompt):

        content = chunk.content

        # Gemini may return content as a list of blocks
        if isinstance(content, list):

            for block in content:

                if isinstance(block, dict):

                    text = block.get("text", "")

                    if text:
                        yield text

                elif isinstance(block, str):
                    yield block

        # Some models return content directly as a string
        elif isinstance(content, str):

            if content:
                yield content