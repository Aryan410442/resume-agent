
from pydantic import BaseModel, Field
from typing import Literal


class ExtractedSkill(BaseModel):
    name: str
    category: Literal[
        "programming_language",
        "framework",
        "database",
        "tool",
        "concept",
        "soft_skill",
        "other"
    ]
    evidence: str = Field(
        description="A short excerpt or description of where this skill appears in the resume."
    )


class ResumeStrength(BaseModel):
    title: str
    explanation: str
    evidence: str


class ImprovementArea(BaseModel):
    title: str
    explanation: str
    evidence: str | None

class ResumeRecommendation(BaseModel):
    recommendation: str
    reason: str
    priority: Literal["high", "medium", "low"]


class ResumeScoreBreakdown(BaseModel):
    role_relevance: int = Field(ge=0, le=100)
    technical_skills: int = Field(ge=0, le=100)
    project_quality: int = Field(ge=0, le=100)
    experience_achievements: int = Field(ge=0, le=100)
    clarity_organization: int = Field(ge=0, le=100)


class ResumeAnalysisResponse(BaseModel):
    overall_score: int = Field(ge=0, le=100)

    target_role: str

    summary: str

    skills: list[ExtractedSkill]

    strengths: list[ResumeStrength]

    improvement_areas: list[ImprovementArea]

    recommendations: list[ResumeRecommendation]

    skills_not_demonstrated: list[str]

    score_breakdown: ResumeScoreBreakdown

