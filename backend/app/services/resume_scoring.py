def calculate_overall_score(score_breakdown) -> int:

    score = (
        0.30 * score_breakdown.role_relevance
        + 0.25 * score_breakdown.technical_skills
        + 0.20 * score_breakdown.project_quality
        + 0.15 * score_breakdown.experience_achievements
        + 0.10 * score_breakdown.clarity_organization
    )

    return round(score)