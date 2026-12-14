from typing import Dict, Any, Optional
from core.interfaces import BaseAdapter
from modules.password_assessment.password_assessment import PasswordAssessment
from core.logger_adapter import LoggerAdapter


class PasswordAdapter(BaseAdapter):
    """
    Adapter integrating safe Password Security & Policy Assessment into Core architecture.
    """

    def __init__(self):
        self.assessment = PasswordAssessment()
        self.logger = LoggerAdapter()

    def name(self) -> str:
        return "password_assessment"

    def is_available(self) -> bool:
        return True

    def execute(
        self,
        target: str = "127.0.0.1",
        policy: Optional[Dict[str, Any]] = None,
        password: str = "",
        service: str = "ssh",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes safe offline password policy, strength, and default credential evaluation.
        """
        if policy is None:
            policy = {
                "minimum_length": 8,
                "uppercase_required": True,
                "lowercase_required": True,
                "numbers_required": True,
                "special_characters_required": False,
                "password_expiration_days": 180,
                "account_lockout_threshold": 10
            }

        self.logger.info(f"Initiating Password Security Assessment for {target} ({service})")
        try:
            results = self.assessment.assess(
                target=target,
                policy=policy,
                password=password,
                service=service
            )
            return {
                "status": "success",
                "target": target,
                "service": service,
                "assets": [],
                "findings": [],
                "evidence": [],
                "errors": [],
                "metadata": {"service": service, "target": target},
                "results": results
            }
        except Exception as err:
            self.logger.error(f"Error in Password Security Assessment: {err}")
            return {
                "status": "error",
                "target": target,
                "error": str(err),
                "errors": [str(err)],
                "assets": [],
                "findings": [],
                "evidence": [],
                "metadata": {"service": service, "target": target}
            }


__all__ = ["PasswordAdapter"]
