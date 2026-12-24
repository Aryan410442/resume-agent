from app.services.resume_parser import extract_text_from_pdf
from app.services.resume_analysis_service import analyze_resume


file_path = "storage/resumes/24227821-be21-490a-a406-28e5de329c45.pdf"

# Step 1: Extract resume text
extracted = extract_text_from_pdf(file_path)

# Step 2: Analyze resume
result = analyze_resume(
    resume_text=extracted["text"],
    target_role="AI Engineer"
)

# Step 3: Display structured result
print(result.model_dump_json(indent=4))