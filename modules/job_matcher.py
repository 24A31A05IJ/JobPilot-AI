
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_text(text):

    text = text.lower()

    text = re.sub(r"[^a-z0-9+#. ]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def calculate_similarity(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        return 0

    documents = [
        clean_text(resume_text),
        clean_text(job_description)
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        vectors = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return round(float(similarity) * 100, 2)

    except ValueError:

        return 0


def match_job(resume_data, job):

    resume_text = resume_data.get("resume_text", "")

    job_description = job.get("description", "")

    score = calculate_similarity(
        resume_text,
        job_description
    )

    resume_skills = set(
        skill.lower()
        for skill in resume_data.get("skills", [])
    )

    from modules.resume_parser import extract_skills

    job_skills = set(
        skill.lower()
        for skill in extract_skills(job_description)
    )

    matched_skills = sorted(
        resume_skills.intersection(job_skills)
    )

    missing_skills = sorted(
        job_skills.difference(resume_skills)
    )

    return {
        "match_score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_matched_skills": len(matched_skills)
    }


def rank_jobs(resume_data, jobs):

    ranked_jobs = []

    for job in jobs:

        result = match_job(resume_data, job)

        updated_job = job.copy()

        updated_job.update(result)

        ranked_jobs.append(updated_job)

    ranked_jobs.sort(
        key=lambda job: job["match_score"],
        reverse=True
    )

    return ranked_jobs
