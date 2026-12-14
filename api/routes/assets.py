from fastapi import APIRouter
from core.assessment_manager import AssessmentManager

router = APIRouter(
    prefix="/api/assets",
    tags=["Assets"]
)

manager = AssessmentManager()


@router.get("")
def get_assets():

    history = manager.get_assessment_history()

    assets = []

    for assessment in history:
        assessment_assets = assessment.get("assets", [])

        for asset in assessment_assets:
            assets.append({
                "assessment_id": assessment.get("id"),
                **asset
            })

    return {
        "status": "success",
        "count": len(assets),
        "assets": assets
    }