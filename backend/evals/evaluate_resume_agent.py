import json
from pathlib import Path

from app.services.resume_analysis_service import analyze_resume


BASE_DIR = Path(__file__).resolve().parents[1]
CASES_FILE = BASE_DIR / "evals" / "resume_cases.json"


def normalize_skill(skill: str) -> str:
    return skill.lower().strip()

def evaluate_evidence(skill, resume_text: str) -> bool:
    evidence = skill.evidence.strip().lower()
    resume = resume_text.lower()

    return bool(evidence) and evidence in resume

def evaluate_case(case: dict) -> dict:
    print(f"\nEvaluating: {case['case_id']}")

    result = analyze_resume(
        resume_text=case["resume_text"],
        target_role=case["target_role"]
    )

    extracted_skills = {
        normalize_skill(skill.name)
        for skill in result.skills
    }

    expected_skills = {
    normalize_skill(skill)
    for skill in (
        case["expected_skills"]
        + case.get("expected_additional_skills", [])
    )
}

    forbidden_skills = {
        normalize_skill(skill)
        for skill in case["skills_not_present"]
    }

    correctly_extracted = extracted_skills & expected_skills
    missed_skills = expected_skills - extracted_skills
    unexpected_skills = extracted_skills & forbidden_skills

    precision = (
        len(correctly_extracted) / len(extracted_skills)
        if extracted_skills else 0
    )

    recall = (
        len(correctly_extracted) / len(expected_skills)
        if expected_skills else 0
    )

    evidence_coverage = (
        sum(
            1 for skill in result.skills
            if skill.evidence and skill.evidence.strip()
        ) / len(result.skills)
        if result.skills else 0
    )
    evidence_supported = sum(
    1 for skill in result.skills
    if evaluate_evidence(skill, case["resume_text"])
    )

    evidence_grounding = (
    evidence_supported / len(result.skills)
    if result.skills else 0
    )

    all_extracted_skills = [
    {
        "name": skill.name,
        "category": skill.category,
        "evidence": skill.evidence
    }
    for skill in result.skills
    ]

    unsupported_evidence = [
    {
        "skill": skill.name,
        "evidence": skill.evidence
    }
    for skill in result.skills
    if not evaluate_evidence(skill, case["resume_text"])
    ]

    return {
        "case_id": case["case_id"],
        "score": result.overall_score,
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "evidence_coverage": round(evidence_coverage, 2),
        "correctly_extracted": sorted(correctly_extracted),
        "missed_skills": sorted(missed_skills),
        "unexpected_skills": sorted(unexpected_skills),
        "schema_valid": True,
        "evidence_supported": evidence_supported,
        "evidence_grounding": round(evidence_grounding, 2),
        "all_extracted_skills": all_extracted_skills,
        "unsupported_evidence": unsupported_evidence,
        "score_breakdown": result.score_breakdown.model_dump(),
    }


def main():
    with open(CASES_FILE, "r", encoding="utf-8") as file:
        cases = json.load(file)

    results = []

    for case in cases:
        evaluation = evaluate_case(case)
        results.append(evaluation)

        print(json.dumps(evaluation, indent=4))

    print("\n========== EVALUATION SUMMARY ==========")

    average_precision = sum(
        item["precision"] for item in results
    ) / len(results)

    average_recall = sum(
        item["recall"] for item in results
    ) / len(results)

    average_evidence = sum(
        item["evidence_coverage"] for item in results
    ) / len(results)

    print(f"Average Precision: {average_precision:.2f}")
    print(f"Average Recall: {average_recall:.2f}")
    print(f"Average Evidence Coverage: {average_evidence:.2f}")
    average_grounding = sum(
    item["evidence_grounding"] for item in results
    ) / len(results)
    print(f"Average Evidence Grounding: {average_grounding:.2f}")


if __name__ == "__main__":
    main()