import gradio as gr
import pdfplumber
import re

# ---------------------------------------------------
# DATABASES
# ---------------------------------------------------

core_subject_skills = [
    "Python", "Java", "C++", "Data Structures",
    "Algorithms", "SQL", "Machine Learning",
    "Deep Learning", "Operating Systems",
    "Database Management", "Computer Networks",
    "Artificial Intelligence", "NLP"
]

soft_skills_db = [
    "Communication", "Leadership", "Teamwork",
    "Problem Solving", "Critical Thinking",
    "Time Management", "Adaptability"
]

certifications_db = [
    "Coursera", "NPTEL", "Udemy",
    "AWS Certified", "Google Certification",
    "Microsoft Certification"
]

# ---------------------------------------------------
# TEXT EXTRACTION
# ---------------------------------------------------

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file.name) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted
    return text

# ---------------------------------------------------
# SMART GRADE EXTRACTION
# ---------------------------------------------------

def extract_grades(text):
    cgpa_pattern = re.findall(r'(CGPA|GPA)[^\d]*(\d\.\d{1,2})', text, re.IGNORECASE)
    percentage_pattern = re.findall(r'(\d{2,3})%', text)

    cgpa = None
    percentage = None

    if cgpa_pattern:
        cgpa_values = [float(match[1]) for match in cgpa_pattern]
        cgpa = max(cgpa_values)

    if percentage_pattern:
        percentage_values = [float(p) for p in percentage_pattern]
        percentage = max(percentage_values)

    return cgpa, percentage

# ---------------------------------------------------
# DETECTION
# ---------------------------------------------------

def detect_items(text, database):
    return [item for item in database if item.lower() in text.lower()]

# ---------------------------------------------------
# SCORING SYSTEM
# ---------------------------------------------------

def calculate_academic_score(core, soft, certs, cgpa, percentage):
    core_score = min(len(core) * 5, 35)
    soft_score = min(len(soft) * 3, 10)
    cert_score = min(len(certs) * 5, 15)

    grade_score = 0
    if cgpa:
        grade_score = (cgpa / 10) * 40
    elif percentage:
        grade_score = (percentage / 100) * 40

    total_score = core_score + soft_score + cert_score + grade_score

    return round(total_score, 2)

# ---------------------------------------------------
# LEVEL CLASSIFICATION
# ---------------------------------------------------

def academic_level(score):
    if score >= 85:
        return "🌟 Excellent Academic Profile"
    elif score >= 70:
        return "✅ Strong Academic Foundation"
    elif score >= 55:
        return "⚠ Moderate Academic Profile"
    else:
        return "❗ Academic Improvement Required"

# ---------------------------------------------------
# IMPROVEMENT SUGGESTIONS
# ---------------------------------------------------

def improvement_suggestions(score, cgpa):
    suggestions = []

    if score < 70:
        suggestions.append("• Strengthen missing core academic subjects.")
        suggestions.append("• Revise fundamental engineering concepts.")
        suggestions.append("• Practice previous university exam papers.")

    if cgpa and cgpa < 7.0:
        suggestions.append("• Improve semester GPA through structured study plan.")
        suggestions.append("• Focus on weak scoring subjects.")

    suggestions.append("• Complete advanced certifications in your domain.")
    suggestions.append("• Participate in research projects or hackathons.")
    suggestions.append("• Build strong academic mini-projects.")

    return suggestions

# ---------------------------------------------------
# MAIN FUNCTION
# ---------------------------------------------------

def analyze_profile(file):

    if file is None:
        return "Please upload a PDF file."

    text = extract_text_from_pdf(file)

    core = detect_items(text, core_subject_skills)
    soft = detect_items(text, soft_skills_db)
    certs = detect_items(text, certifications_db)
    cgpa, percentage = extract_grades(text)

    score = calculate_academic_score(core, soft, certs, cgpa, percentage)
    level = academic_level(score)
    suggestions = improvement_suggestions(score, cgpa)

    result = f"""
🎓 AI-POWERED ACADEMIC PROFILE ANALYSIS
====================================================

📊 Academic Strength Index: {score} / 100
🏆 Academic Level: {level}

🎓 CGPA Detected: {cgpa if cgpa else "Not Found"}
📈 Percentage Detected: {percentage if percentage else "Not Found"}

----------------------------------------------------
📘 Core Skills Identified:
{core}

🤝 Soft Skills Identified:
{soft}

📜 Certifications Identified:
{certs}

----------------------------------------------------
🚀 Academic Improvement Suggestions:
{suggestions}
"""

    return result

# ---------------------------------------------------
# CLEAN UI
# ---------------------------------------------------

with gr.Blocks(theme=gr.themes.Soft()) as demo:

    gr.Markdown("# 🎓 Academic Profile Strength Analyzer")
    gr.Markdown("Upload your academic resume (PDF) to evaluate academic strength and readiness.")

    file_input = gr.File(label="Upload PDF")
    analyze_btn = gr.Button("Analyze")

    output_text = gr.Textbox(label="Analysis Report", lines=25)

    analyze_btn.click(
        analyze_profile,
        inputs=file_input,
        outputs=output_text
    )

demo.launch()
