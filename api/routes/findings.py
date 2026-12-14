from fastapi import APIRouter
from core.assessment_manager import AssessmentManager

router = APIRouter(
    prefix="/api/findings",
    tags=["Findings"]
)

manager = AssessmentManager()


@router.get("")
def get_findings():
    history = manager.get_assessment_history()

    findings = []

    for assessment in history:
        assessment_findings = assessment.get("findings", [])

        for finding in assessment_findings:
            findings.append({
                "assessment_id": assessment.get("id"),
                **finding
            })

    return {
        "status": "success",
        "count": len(findings),
        "findings": findings
    }