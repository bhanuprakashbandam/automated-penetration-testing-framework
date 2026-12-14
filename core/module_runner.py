from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from core.module_registry import ModuleRegistry
from core.result_normalizer import ResultNormalizer


@dataclass
class ModuleExecutionResult:
    module_id: str
    status: str
    started_at: str
    completed_at: str
    result: Dict[str, Any]
    error: Optional[str] = None


class ModuleRunner:

    def __init__(self, registry: ModuleRegistry):
        self.registry = registry

    def run(
        self,
        module_id: str,
        target: str,
        options: Optional[Dict[str, Any]] = None,
    ) -> ModuleExecutionResult:

        started_at = datetime.utcnow().isoformat()
        options = options or {}

        module = self.registry.get(module_id)

        if module is None:
            return ModuleExecutionResult(
                module_id=module_id,
                status="FAILED",
                started_at=started_at,
                completed_at=datetime.utcnow().isoformat(),
                result=ResultNormalizer.normalize(None),
                error=f"Module not found: {module_id}",
            )

        if not module.available:
            return ModuleExecutionResult(
                module_id=module_id,
                status="FAILED",
                started_at=started_at,
                completed_at=datetime.utcnow().isoformat(),
                result=ResultNormalizer.normalize(None),
                error=f"Module unavailable: {module_id}",
            )

        try:
            adapter = module.adapter

            result = adapter.execute(
                target=target,
                **options,
            )

            normalized = ResultNormalizer.normalize(result)

            return ModuleExecutionResult(
                module_id=module_id,
                status="COMPLETED",
                started_at=started_at,
                completed_at=datetime.utcnow().isoformat(),
                result=normalized,
            )

        except Exception as exc:
            return ModuleExecutionResult(
                module_id=module_id,
                status="FAILED",
                started_at=started_at,
                completed_at=datetime.utcnow().isoformat(),
                result=ResultNormalizer.normalize(None),
                error=str(exc),
            )

    def run_many(
        self,
        module_ids: List[str],
        target: str,
        options: Optional[Dict[str, Any]] = None,
    ) -> List[ModuleExecutionResult]:

        results = []

        for module_id in module_ids:
            result = self.run(
                module_id=module_id,
                target=target,
                options=options,
            )
            results.append(result)

        return results