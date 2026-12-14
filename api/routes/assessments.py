from fastapi import APIRouter, HTTPException

from api.schemas import AssessmentCreate, AssessmentRunResponse
from core.assessment_manager import AssessmentManager


router = APIRouter(
    prefix="/api/assessments",
    tags=["Assessments"]
)

manager = AssessmentManager()


@router.post("")
def create_assessment(
    request: AssessmentCreate
):
    if not request.modules:
        raise HTTPException(
            status_code=400,
            detail="At least one module is required."
        )

    for module_id in request.modules:
        if not manager.module_registry.is_registered(
            module_id
        ):
            raise HTTPException(
                status_code=400,
                detail=f"Unknown module: {module_id}"
            )

    assessment = manager.create_assessment(
        target=request.target
    )

    return {
        "status": "success",
        "assessment_id": assessment.id,
        "target": request.target,
        "modules": request.modules,
        "message": "Assessment created successfully."
    }


@router.get("")
def get_assessments():

    history = manager.get_assessment_history()

    return {
        "status": "success",
        "count": len(history),
        "assessments": history
    }


@router.post(
    "/{assessment_id}/run",
    response_model=AssessmentRunResponse
)
def run_assessment(
    assessment_id: str,
    target: str,
    module: str = "network_recon",
    start_port: int = 1,
    end_port: int = 1000
):

    assessment = manager.get_assessment(
        assessment_id
    )

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail=f"Assessment not found: {assessment_id}"
        )

    if assessment.target != target:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Target mismatch. "
                f"Assessment target is {assessment.target}"
            )
        )

    if module == "network_recon":

        result = manager.run_complete_network_assessment(
            target=target,
            start_port=start_port,
            end_port=end_port,
            assessment=assessment
        )

        return {
            "status": "success",
            "assessment_id": result.id,
            "module": module,
            "result": result
        }

    elif module == "web_assessment":

        result = manager.run_web_assessment(
            target=target,
            port=80
        )

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "module": module,
            "result": result
        }

    elif module == "wifi_assessment":

        result = manager.run_wifi_assessment(
            target=target
        )

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "module": module,
            "result": result
        }

    elif module == "mobile_assessment":

        result = manager.run_mobile_assessment(
            target=target
        )

        return {
            "status": "success",
            "assessment_id": assessment_id,
            "module": module,
            "result": result
        }

    else:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Module execution not yet configured: "
                f"{module}"
            )
        )


@router.get("/{assessment_id}")
def get_assessment(
    assessment_id: str
):

    assessment = manager.get_assessment(
        assessment_id
    )

    if assessment is None:
        raise HTTPException(
            status_code=404,
            detail=f"Assessment not found: {assessment_id}"
        )

    return {
        "status": "success",
        "assessment": assessment
    }