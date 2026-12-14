from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.web_assessment.web_assessment import WebAssessment
from core.logger_adapter import LoggerAdapter


class WebAdapter(BaseAdapter):
    """
    Adapter integrating safe Web Application Assessment into Core architecture.
    """

    def __init__(self):
        self.web_scanner = WebAssessment()
        self.logger = LoggerAdapter()

    def name(self) -> str:
        return "web_assessment"

    def is_available(self) -> bool:
        return True

    def execute(self, target: str = "127.0.0.1", port: int = 80, **kwargs) -> Dict[str, Any]:
        """
        Executes safe, non-destructive web security checks and returns standardized result.
        """
        self.logger.info(f"Initiating Web Security Assessment on {target}:{port}")
        try:
            results = self.web_scanner.scan(target, port=port)
            return {
                "status": "success",
                "target": target,
                "port": port,
                "assets": [{"target": target, "port": port, "service": "HTTP"}],
                "findings": [],
                "evidence": [],
                "errors": [],
                "metadata": {"port": port, "target": target},
                "results": results
            }
        except Exception as err:
            self.logger.error(f"Error in Web Security Assessment on {target}:{port}: {err}")
            return {
                "status": "error",
                "target": target,
                "port": port,
                "error": str(err),
                "errors": [str(err)],
                "assets": [],
                "findings": [],
                "evidence": [],
                "metadata": {"port": port, "target": target}
            }


__all__ = ["WebAdapter"]
