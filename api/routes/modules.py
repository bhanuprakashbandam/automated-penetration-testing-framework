from fastapi import APIRouter
from core.assessment_manager import AssessmentManager

router = APIRouter(
    prefix="/api/modules",
    tags=["Modules"]
)

manager = AssessmentManager()


@router.get("")
def get_modules():
    module_ids = manager.module_registry.list_modules()

    modules = []

    for module_id in module_ids:
        module = manager.module_registry.get(module_id)

        if module is None:
            continue

        modules.append({
            "module_id": module.module_id,
            "name": module.name,
            "description": module.description,
            "version": module.version,
            "supported_targets": module.supported_targets,
            "capabilities": module.capabilities,
            "available": module.available
        })

    return {
        "status": "success",
        "count": len(modules),
        "modules": modules
    }