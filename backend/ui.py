import streamlit as st
import tempfile
import os

from app.main import search_jobs, load_user_resume, USER_ID

from app.services.resume_parser import extract_resume_text
from app.services.resume_extractor import extract_resume_profile
from app.services.resume_service import save_resume

from app.agents.supervisor import llm
from app.agents.response_agent import stream_job_response


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="ApplyMate",
    page_icon="💼",
    layout="wide"
)


# ---------------- SESSION STATE ----------------

if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


if "resume_text" not in st.session_state:

    st.session_state.resume_text, st.session_state.resume_profile = (
        load_user_resume()
    )


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("💼 ApplyMate")

    st.markdown("---")

    st.subheader("📄 Resume")

    uploaded_file = st.file_uploader(
        "Upload your resume",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Analyze Resume"):

            with st.spinner("Analyzing your resume..."):

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as temp_file:

                    temp_file.write(uploaded_file.getvalue())

                    temp_path = temp_file.name

                try:

                    resume_text = extract_resume_text(temp_path)

                    profile = extract_resume_profile(
                        resume_text,
                        llm
                    )

                    profile_data = profile.model_dump()

                    save_resume(
                        USER_ID,
                        resume_text,
                        profile_data
                    )

                    st.session_state.resume_text = resume_text

                    st.session_state.resume_profile = profile_data

                    st.success("Resume analyzed successfully!")

                finally:

                    if os.path.exists(temp_path):
                        os.remove(temp_path)

    st.markdown("---")

    if st.session_state.resume_text:

        st.success("Resume connected")

    else:

        st.warning("No resume uploaded")

    if st.button("Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()


# ---------------- MAIN PAGE ----------------

st.title("💼 ApplyMate")

st.caption(
    "Your AI-powered job search and recommendation assistant."
)

st.divider()


# ---------------- WELCOME MESSAGE ----------------

if not st.session_state.chat_history:

    st.markdown(
        """
        ### Hello! Welcome to ApplyMate 👋

        I can help you:

        - 🔍 Find relevant job opportunities.
        - 📄 Analyze your resume.
        - 🎯 Find jobs matching your skills.
        - 💼 Explore internship and SDE opportunities.

        **What kind of job are you looking for?**
        """
    )


# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ---------------- CHAT INPUT ----------------

user_message = st.chat_input(
    "Ask ApplyMate anything..."
)


if user_message:

    # Display user message

    with st.chat_message("user"):

        st.markdown(user_message)

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_message
    })

    # Previous conversation

    backend_history = st.session_state.chat_history[:-1]

    # Assistant response

    with st.chat_message("assistant"):

        try:

            # Step 1: Search jobs

            with st.spinner("Searching and matching jobs..."):

                result = search_jobs(
                    user_message,
                    st.session_state.resume_text,
                    st.session_state.resume_profile,
                    backend_history,
                    stream_response=True
                )

            jobs = (
                result.get("recommendations")
                or result.get("jobs", [])
            )

            # Step 2: Stream AI response

            response = st.write_stream(
                stream_job_response(
                    user_message,
                    jobs,
                    st.session_state.resume_profile,
                    backend_history
                )
            )

            # Save assistant response

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })

            # Step 3: Display job cards

            if jobs:

                st.markdown("## 🎯 Recommended Jobs")

                for index, job in enumerate(jobs, 1):

                    with st.container(border=True):

                        st.markdown(
                            f"### {index}. {job.get('title', 'Unknown Role')}"
                        )

                        st.write(
                            f"**Company:** {job.get('company', 'N/A')}"
                        )

                        st.write(
                            f"**Location:** {job.get('location', 'N/A')}"
                        )

                        score = job.get("overall_score", 0)

                        st.write(f"**Match Score:** {score}%")

                        st.progress(
                            max(0, min(100, int(score)))
                        )

                        st.write(
                            job.get("reason", "")
                        )

                        if job.get("url"):

                            st.link_button(
                                "Apply Now ↗",
                                job["url"]
                            )

        except Exception as e:

            st.error(f"Something went wrong: {str(e)}")