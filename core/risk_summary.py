from typing import List, Dict, Any, Union


class RiskSummaryCalculator:
    """
    Computes deterministic assessment-level risk aggregation and overall posture.
    """

    @classmethod
    def calculate(cls, findings: List[Union[Dict[str, Any], Any]]) -> Dict[str, Any]:
        """
        Calculates severity counts, maximum score, average score, and overall risk level.
        """
        counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0
        }

        scores = []
        max_score = 0.0

        for item in findings:
            if hasattr(item, "to_dict"):
                data = item.to_dict()
            elif isinstance(item, dict):
                data = item
            else:
                continue

            sev = str(data.get("severity", "Info")).lower().strip()
            score = float(data.get("risk_score", 0.0))

            if sev == "critical":
                counts["critical"] += 1
            elif sev == "high":
                counts["high"] += 1
            elif sev == "medium":
                counts["medium"] += 1
            elif sev == "low":
                counts["low"] += 1
            else:
                counts["info"] += 1

            if score > 0:
                scores.append(score)
            if score > max_score:
                max_score = score

        max_score = round(max_score, 1)
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

        # Deterministic Overall Risk Level Calculation
        if counts["critical"] > 0 or max_score >= 9.0:
            overall_level = "CRITICAL"
        elif counts["high"] > 0 or max_score >= 7.0:
            overall_level = "HIGH"
        elif counts["medium"] > 0 or max_score >= 4.0:
            overall_level = "MEDIUM"
        elif counts["low"] > 0 or max_score >= 1.0:
            overall_level = "LOW"
        else:
            overall_level = "CLEAN / INFORMATIONAL"

        return {
            "total_findings": len(findings),
            "severity_distribution": counts,
            "max_risk_score": max_score,
            "average_risk_score": avg_score,
            "overall_risk_level": overall_level
        }
