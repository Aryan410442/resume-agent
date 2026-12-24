
from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    id: int
    filename: str
    target_role: str
    content_type: str
    file_size: int

    model_config = ConfigDict(from_attributes=True)
