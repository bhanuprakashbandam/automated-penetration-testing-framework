from fastapi import APIRouter
from core.assessment_manager import AssessmentManager

router = APIRouter(
    prefix="/api/evidence",
    tags=["Evidence"]
)

manager = AssessmentManager()


@router.get("")
def get_evidence():

    history = manager.get_assessment_history()

    evidence = []

    for assessment in history:
        assessment_evidence = assessment.get("evidence", [])

        for item in assessment_evidence:
            evidence.append({
                "assessment_id": assessment.get("id"),
                **item
            })

    return {
        "status": "success",
        "count": len(evidence),
        "evidence": evidence
    }