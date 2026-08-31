from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.web_assessment.web_assessment import WebAssessment
from modules.network_recon.logger import Logger


class WebAdapter(BaseAdapter):
    """
    Adapter integrating safe Web Application Assessment into Core architecture.
    """

    def __init__(self):
        self.web_scanner = WebAssessment()
        self.logger = Logger()

    def name(self) -> str:
        return "web_assessment"

    def is_available(self) -> bool:
        return True

    def execute(self, target: str = "127.0.0.1", port: int = 80, **kwargs) -> Dict[str, Any]:
        """
        Executes safe, non-destructive web security checks.
        """
        self.logger.info(f"Initiating Web Security Assessment on {target}:{port}")
        try:
            results = self.web_scanner.scan(target, port=port)
            return {
                "status": "success",
                "target": target,
                "port": port,
                "results": results
            }
        except Exception as err:
            self.logger.error(f"Error in Web Security Assessment on {target}:{port}: {err}")
            return {
                "status": "error",
                "target": target,
                "port": port,
                "error": str(err)
            }
