
import re
from pypdf import PdfReader
from io import BytesIO


# Skills database
SKILLS_DATABASE = [
    "Python",
    "Java",
    "JavaScript",
    "C",
    "C++",
    "HTML",
    "CSS",
    "React",
    "Node.js",
    "SQL",
    "MySQL",
    "MongoDB",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Data Science",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Flask",
    "Django",
    "Streamlit",
    "Git",
    "GitHub",
    "Docker",
    "AWS",
    "Google Cloud",
    "Azure",
    "Linux",
    "REST API",
    "Data Structures",
    "Algorithms"
]


def extract_text_from_pdf(uploaded_file):

    try:
        pdf = PdfReader(BytesIO(uploaded_file.getvalue()))

        text = ""

        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text

    except Exception as error:
        raise ValueError(f"Unable to read PDF: {error}")


def extract_skills(resume_text):

    found_skills = []

    resume_text = resume_text.lower()

    for skill in SKILLS_DATABASE:

        pattern = r"(?<![a-z0-9+#.])" + re.escape(skill.lower()) + r"(?![a-z0-9+#.])"

        if re.search(pattern, resume_text):
            found_skills.append(skill)

    return found_skills


def analyze_resume(uploaded_file):

    resume_text = extract_text_from_pdf(uploaded_file)

    if not resume_text.strip():
        raise ValueError(
            "No readable text found. Please upload a text-based PDF resume."
        )

    skills = extract_skills(resume_text)

    return {
        "resume_text": resume_text,
        "skills": skills,
        "total_skills": len(skills)
    }
