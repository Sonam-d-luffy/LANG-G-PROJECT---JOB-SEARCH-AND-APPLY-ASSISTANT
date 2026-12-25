from app.services.resume_parser import extract_resume_text
from app.services.resume_extractor import extract_resume_profile

# Import the same LLM configuration used by your supervisor
from app.agents.supervisor import llm


file_path = input("Enter resume path: ")

# Step 1: Extract resume text
resume_text = extract_resume_text(file_path)

# Step 2: Extract structured information
profile = extract_resume_profile(resume_text, llm)

# Step 3: Display extracted information
print("\n========== RESUME PROFILE ==========")

print(profile.model_dump_json(indent=4))