from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class BaseAdapter(ABC):
    """
    Abstract Base Adapter for assessment modules.
    """

    @abstractmethod
    def name(self) -> str:
        """Return module adapter name."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if adapter dependencies are available."""
        pass

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the assessment module with provided parameters."""
        pass


class BaseScanner(ABC):
    """
    Abstract Base Scanner.
    """

    @abstractmethod
    def scan(self, target: str, **kwargs) -> List[Any]:
        """Perform scan on the target."""
        pass
