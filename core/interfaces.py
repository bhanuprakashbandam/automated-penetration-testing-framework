from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class BaseAdapter(ABC):
    """
    Abstract Base Adapter for assessment modules.
    Exposes a standardized interface for module execution, capability checks,
    and structured assessment results.
    """

    @abstractmethod
    def name(self) -> str:
        """Return module adapter name."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if adapter dependencies and system tools are available."""
        pass

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the assessment module with provided parameters."""
        pass

    def run(self, target: str, context: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        """
        Standard conceptual interface for assessment execution.
        Delegates to execute() while providing uniform target and context handling.
        """
        params: Dict[str, Any] = {"target": target}
        if context:
            params.update(context)
        params.update(kwargs)
        return self.execute(**params)


class BaseScanner(ABC):
    """
    Abstract Base Scanner.
    """

    @abstractmethod
    def scan(self, target: str, **kwargs) -> List[Any]:
        """Perform scan on the target."""
        pass


__all__ = ["BaseAdapter", "BaseScanner"]
