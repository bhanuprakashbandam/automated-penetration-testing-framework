from .assessment import Assessment
from .evidence import Evidence
from .finding import Finding
from .remediation import RemediationEngine, Remediation
from .risk_summary import RiskSummaryCalculator
from .unified_report import UnifiedReportGenerator
from .persistence import PersistenceManager
from .logger_adapter import LoggerAdapter

__all__ = [
    "Assessment",
    "Evidence",
    "Finding",
    "Remediation",
    "RemediationEngine",
    "RiskSummaryCalculator",
    "UnifiedReportGenerator",
    "PersistenceManager",
    "LoggerAdapter",
    "AssessmentManager"
]


def __getattr__(name: str):
    """
    Lazy import for AssessmentManager to avoid circular dependencies when submodules
    import low-level core abstractions.
    """
    if name == "AssessmentManager":
        from .assessment_manager import AssessmentManager
        return AssessmentManager
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
