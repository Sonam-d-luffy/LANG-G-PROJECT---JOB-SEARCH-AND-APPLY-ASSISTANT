from app.graph.workflow import job_graph

from app.services.resume_parser import extract_resume_text
from app.services.resume_extractor import extract_resume_profile
from app.services.resume_service import save_resume, get_saved_resume

from app.agents.supervisor import llm

import os


USER_ID = "local_user"


# ==========================================
# LOAD SAVED RESUME
# ==========================================

def load_user_resume():

    saved_resume = get_saved_resume(USER_ID)

    if saved_resume:

        # Supports tuple or dictionary response
        if isinstance(saved_resume, dict):
            resume_text = saved_resume.get("resume_text", "")
            resume_profile = saved_resume.get("resume_profile", {})
        else:
            resume_text, resume_profile = saved_resume

        print("\nSaved resume found! Using resume-based matching.")

        return resume_text, resume_profile

    print("\nNo saved resume found. Using role-based search.")

    return "", {}


# ==========================================
# SEARCH JOBS
# ==========================================

def search_jobs(
    user_message,
    resume_text="",
    resume_profile=None,
    chat_history=None,
    stream_response=False
):

    initial_state = {
        "user_query": user_message,
        "user_intent": "",
        "job_role": "",
        "location": "",
        "jobs": [],
        "recommendations": [],
        "selected_job": None,
        "resume_text": resume_text,
        "resume_profile": resume_profile or {},
        "match_score": 0.0,
        "final_response": "",
        "chat_history": chat_history or [],
        "approved": False,
        "application_status": "PENDING",
        "stream_response": stream_response
    }

    result = job_graph.invoke(initial_state)

    if not stream_response:

        response = result.get("final_response", "")

        if response:
            print(f"\nApplyMate: {response}")

    return result


# ==========================================
# CONTINUOUS CHAT
# ==========================================

def start_chat():

    print("\n========== APPLYMATE AI CHAT ==========")

    resume_text, resume_profile = load_user_resume()

    print("\nApplyMate: Hello! I'm your personal AI job assistant.")
    print("I can help you find jobs and analyze your resume.")
    print("\nType 'exit' to end the conversation.")

    chat_history = []

    while True:

        user_message = input("\nYou: ").strip()

        if user_message.lower() in ["exit", "quit", "bye"]:

            print("\nApplyMate: Goodbye! Happy job hunting!")

            break

        if not user_message:
            continue

        try:

            result = search_jobs(
                user_message,
                resume_text,
                resume_profile,
                chat_history
            )

            response = result.get("final_response", "")

            # Store conversation
            chat_history.append({
                "user": user_message,
                "assistant": response
            })

        except Exception as e:

            print(f"\nApplyMate: Something went wrong: {e}")


# ==========================================
# MANUAL SEARCH
# ==========================================

def manual_search():

    job_role = input("\nEnter job role: ").strip()

    location = input("Enter location: ").strip()

    user_message = f"Find {job_role} jobs in {location}"

    print("\nSearching without resume matching...")

    search_jobs(user_message)


# ==========================================
# UPLOAD AND ANALYZE RESUME
# ==========================================

def upload_resume():

    file_path = input("\nEnter resume path: ").strip().strip('"').strip("'")

    if not os.path.exists(file_path):

        print("\nResume file not found.")

        return

    resume_text = extract_resume_text(file_path)

    profile = extract_resume_profile(resume_text, llm)

    save_resume(
        USER_ID,
        resume_text,
        profile.model_dump()
    )

    print("\n========== Resume Profile ==========")

    print(profile.model_dump_json(indent=4))

    print("\nResume successfully saved to PostgreSQL!")


# ==========================================
# MAIN MENU
# ==========================================

def main():

    while True:

        print("\n========== APPLYMATE ==========")

        print("1. AI Job Search + Chat")
        print("2. Search Jobs Manually")
        print("3. Upload and Analyze Resume")
        print("4. Exit")

        choice = input("\nChoose option: ").strip()

        if choice == "1":

            start_chat()

        elif choice == "2":

            manual_search()

        elif choice == "3":

            upload_resume()

        elif choice == "4":

            print("\nThank you for using ApplyMate!")

            break

        else:

            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":

    main()