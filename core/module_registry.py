from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

from core.interfaces import BaseAdapter


@dataclass
class ModuleDefinition:
    module_id: str
    name: str
    description: str
    adapter: BaseAdapter
    version: str = "1.0.0"
    supported_targets: List[str] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)

    @property
    def available(self) -> bool:
        try:
            return bool(self.adapter.is_available())
        except Exception:
            return False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "module_id": self.module_id,
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "supported_targets": list(self.supported_targets),
            "capabilities": list(self.capabilities),
            "available": self.available,
        }


class ModuleRegistry:
    """
    Central registry for all SurakshaNetra assessment modules.
    """

    def __init__(self):
        self._modules: Dict[str, ModuleDefinition] = {}

    def register(
        self,
        adapter: BaseAdapter,
        module_id: Optional[str] = None,
        description: str = "",
        version: str = "1.0.0",
        supported_targets: Optional[List[str]] = None,
        capabilities: Optional[List[str]] = None,
    ) -> ModuleDefinition:

        if not isinstance(adapter, BaseAdapter):
            raise TypeError("adapter must implement BaseAdapter")

        name = adapter.name()

        if not name:
            raise ValueError("Adapter name cannot be empty")

        module_id = module_id or name

        if module_id in self._modules:
            raise ValueError(
                f"Module already registered: {module_id}"
            )

        definition = ModuleDefinition(
            module_id=module_id,
            name=name,
            description=description or f"{name} security assessment module",
            adapter=adapter,
            version=version,
            supported_targets=supported_targets or [],
            capabilities=capabilities or [],
        )

        self._modules[module_id] = definition

        return definition

    def unregister(self, module_id: str) -> bool:
        return self._modules.pop(module_id, None) is not None

    def get(self, module_id: str) -> Optional[ModuleDefinition]:
        return self._modules.get(module_id)

    def get_adapter(self, module_id: str) -> Optional[BaseAdapter]:
        module = self.get(module_id)
        return module.adapter if module else None

    def get_all(self) -> List[ModuleDefinition]:
        return list(self._modules.values())

    def get_available(self) -> List[ModuleDefinition]:
        return [
            module
            for module in self._modules.values()
            if module.available
        ]

    def list_modules(self) -> List[str]:
        return list(self._modules.keys())

    def is_registered(self, module_id: str) -> bool:
        return module_id in self._modules

    def is_available(self, module_id: str) -> bool:
        module = self.get(module_id)

        if module is None:
            return False

        return module.available

    def validate_selection(
        self,
        module_ids: List[str],
        require_available: bool = True,
    ) -> Dict[str, Any]:

        valid: List[str] = []
        invalid: List[str] = []
        unavailable: List[str] = []

        for module_id in module_ids:
            module = self.get(module_id)

            if module is None:
                invalid.append(module_id)
                continue

            if require_available and not module.available:
                unavailable.append(module_id)
                continue

            valid.append(module_id)

        return {
            "valid": len(invalid) == 0 and len(unavailable) == 0,
            "selected": list(module_ids),
            "valid_modules": valid,
            "invalid_modules": invalid,
            "unavailable_modules": unavailable,
        }

    def metadata(self) -> List[Dict[str, Any]]:
        return [
            module.to_dict()
            for module in self._modules.values()
        ]

    def clear(self):
        self._modules.clear()

    def __len__(self) -> int:
        return len(self._modules)

    def __contains__(self, module_id: str) -> bool:
        return module_id in self._modules


__all__ = [
    "ModuleDefinition",
    "ModuleRegistry",
]