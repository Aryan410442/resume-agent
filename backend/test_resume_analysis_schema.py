
from app.schemas.resume_analysis import (
    ResumeAnalysisResponse
)


sample_analysis = {
    "overall_score": 82,
    "target_role": "AI Engineer",
    "summary": "The resume demonstrates a foundation in Python and machine learning.",
    "score_breakdown": {
    "role_relevance": 85,
    "technical_skills": 90,
    "project_quality": 80,
    "experience_achievements": 70,
    "clarity_organization": 85
    },
    "skills": [
        {
            "name": "Python",
            "category": "programming_language",
            "evidence": "Python is listed in the technical skills section."
        },
        {
            "name": "PyTorch",
            "category": "framework",
            "evidence": "A project description mentions implementation using PyTorch."
        }
    ],
    "strengths": [
        {
            "title": "Relevant technical projects",
            "explanation": "The resume includes a machine learning project.",
            "evidence": "Image classification project listed under Projects."
        }
    ],
    "improvement_areas": [
        {
            "title": "Project impact",
            "explanation": "The project description could include measurable results.",
            "evidence": "No quantitative project outcome is provided."
        }
    ],
    "recommendations": [
        {
            "recommendation": "Include model evaluation metrics.",
            "reason": "Metrics help demonstrate project performance.",
            "priority": "high"
        }
    ],
    "skills_not_demonstrated": [
        "MLflow",
        "Kubernetes"
    ]
    
}


# Validate the dictionary using Pydantic
analysis = ResumeAnalysisResponse.model_validate(
    sample_analysis
)

print("Schema validation successful!")
print("\nValidated analysis:")
print(analysis.model_dump_json(indent=4))
