import os
import re
import fitz  # PyMuPDF
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
from PIL import Image
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# If Tesseract is not added to Windows PATH, set its full path here
# Example:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSERACT_CMD = os.getenv("TESSERACT_CMD")
if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

SKILLS = [
    "python", "java", "c++", "c", "javascript", "html", "css",
    "sql", "mongodb", "mysql", "flask", "django", "react",
    "machine learning", "deep learning", "artificial intelligence",
    "data analysis", "pandas", "numpy", "scikit-learn", "git",
    "github", "communication", "teamwork", "problem solving",
    "cloud computing", "aws", "azure", "docker", "linux",
    "computer networks", "cybersecurity", "php", "power bi",
    "excel", "rest api"
]

def extract_text(pdf_path):
    """Read selectable PDF text first; use OCR if the PDF is scanned."""
    doc = fitz.open(pdf_path)
    extracted_pages = []

    for page in doc:
        extracted_pages.append(page.get_text("text") or "")

    text = "\n".join(extracted_pages).strip()

    # A scanned PDF usually has no selectable text. Also OCR sparse-text pages.
    if len(text) < 40:
        ocr_pages = []
        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ocr_pages.append(pytesseract.image_to_string(image, config="--psm 6"))
        ocr_text = "\n".join(ocr_pages).strip()
        if len(ocr_text) > len(text):
            text = ocr_text

    doc.close()

    if not text:
        raise ValueError(
            "Could not read text from this PDF. Check that Tesseract OCR is installed "
            "and that the PDF is clear and readable."
        )
    return text

def find_skills(text):
    lower_text = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, lower_text):
            found.append(skill.upper() if skill in ["c++", "c"] else skill.title())
    return sorted(set(found), key=str.lower)

def calculate_similarity(resume_text, job_description):
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform([resume_text, job_description])
        return round(float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0]) * 100)
    except ValueError:
        return 0

def analyze_resume(pdf_path, job_description):
    resume_text = extract_text(pdf_path)
    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_description)

    matched = sorted(set(resume_skills) & set(job_skills), key=str.lower)
    missing = sorted(set(job_skills) - set(resume_skills), key=str.lower)

    if job_skills:
        skill_score = round((len(matched) / len(job_skills)) * 100)
        score = round((skill_score * 0.7) + (calculate_similarity(resume_text, job_description) * 0.3))
    else:
        score = calculate_similarity(resume_text, job_description)

    suggestions = []
    if not re.search(r"\b(project|projects)\b", resume_text, re.I):
        suggestions.append("Add a Projects section with your work and contributions.")
    if not re.search(r"\b(education|qualification|academic)\b", resume_text, re.I):
        suggestions.append("Add a clear Education or Qualification section.")
    if not re.search(r"\b(experience|internship)\b", resume_text, re.I):
        suggestions.append("Add internship, training, or practical experience if applicable.")
    if missing:
        suggestions.append("If you genuinely have these skills, include relevant evidence: " + ", ".join(missing[:8]) + ".")
    if not suggestions:
        suggestions.append("Keep your resume concise, updated, and supported by measurable project details.")

    return {
        "score": max(0, min(100, score)),
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "suggestions": suggestions,
        "word_count": len(resume_text.split())
    }
