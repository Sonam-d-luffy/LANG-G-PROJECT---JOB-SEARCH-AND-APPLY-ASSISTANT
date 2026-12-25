import re


class JobMatcher:

    def __init__(self):
        self.weights = {
            "skills": 0.50,
            "title": 0.20,
            "experience": 0.15,
            "description": 0.15
        }

    def normalize(self, text):
        if not text:
            return ""

        return re.sub(r'[^a-z0-9+#.]', ' ', str(text).lower())

    def extract_skills(self, text, known_skills):
        text = self.normalize(text)

        matched = []

        for skill in known_skills:
            normalized_skill = self.normalize(skill)

            pattern = r'(?<!\w)' + re.escape(normalized_skill) + r'(?!\w)'

            if re.search(pattern, text):
                matched.append(skill)

        return matched

    def calculate_skill_score(self, resume_skills, job_skills):
        if not job_skills:
            return 0

        matched = set(s.lower() for s in resume_skills) & \
                  set(s.lower() for s in job_skills)

        return (len(matched) / len(set(s.lower() for s in job_skills))) * 100

    def calculate_title_score(self, resume_text, job_title):
        title = self.normalize(job_title)
        resume = self.normalize(resume_text)

        words = [word for word in title.split() if len(word) > 2]

        if not words:
            return 0

        matched = sum(1 for word in words if word in resume)

        return (matched / len(words)) * 100

    def calculate_description_score(self, resume_text, description):
        resume_words = set(self.normalize(resume_text).split())
        job_words = set(self.normalize(description).split())

        if not job_words:
            return 0

        common = resume_words.intersection(job_words)

        return min((len(common) / len(job_words)) * 100, 100)

    def match_job(self, resume, job):

        resume_text = resume.get("resume_text", "")

        resume_skills = resume.get("skills", [])

        job_title = job.get("title", "")

        description = job.get("description", "")

        job_skills = self.extract_skills(
            description + " " + job_title,
            resume_skills
        )

        # Extract skills from resume and job description
        all_resume_skills = resume_skills

        matched_skills = [
            skill for skill in all_resume_skills
            if skill.lower() in [s.lower() for s in job_skills]
        ]

        # Calculate individual scores
        skill_score = self.calculate_skill_score(
            resume_skills,
            job_skills
        )

        title_score = self.calculate_title_score(
            resume_text,
            job_title
        )

        description_score = self.calculate_description_score(
            resume_text,
            description
        )

        experience_score = 50  # Placeholder until experience extraction

        # Weighted final score
        final_score = (
            skill_score * self.weights["skills"] +
            title_score * self.weights["title"] +
            experience_score * self.weights["experience"] +
            description_score * self.weights["description"]
        )

        missing_skills = [
            skill for skill in resume_skills
            if skill.lower() not in [s.lower() for s in job_skills]
        ]

        return {
            **job,
            "match_score": round(final_score, 2),
            "matching_skills": matched_skills,
            "missing_skills": missing_skills,
            "recommendation": (
                "Highly Recommended" if final_score >= 80
                else "Recommended" if final_score >= 60
                else "Moderate Match" if final_score >= 40
                else "Low Match"
            )
        }

    def recommend_jobs(self, resume, jobs):

        recommendations = []

        for job in jobs:
            result = self.match_job(resume, job)
            recommendations.append(result)

        recommendations.sort(
            key=lambda x: x["match_score"],
            reverse=True
        )

        return recommendations