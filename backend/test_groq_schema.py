import json
from app.schemas.resume_analysis import ResumeAnalysisResponse

schema = ResumeAnalysisResponse.model_json_schema()

print(json.dumps(schema, indent=4))