from fastapi import APIRouter
from core.assessment_manager import AssessmentManager

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)

manager = AssessmentManager()


@router.get("")
def get_reports():

    history = manager.get_assessment_history()

    reports = []

    for assessment in history:
        reports_data = assessment.get("reports", {})

        reports.append({
            "assessment_id": assessment.get("id"),
            "reports": reports_data
        })

    return {
        "status": "success",
        "count": len(reports),
        "reports": reports
    }