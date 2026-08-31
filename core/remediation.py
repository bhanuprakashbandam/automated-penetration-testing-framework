from typing import List, Dict, Any, Union


class RemediationEngine:
    """
    Analyzes assessment findings and generates prioritized defensive recommendations.
    Never produces offensive or exploit instructions.
    """

    @classmethod
    def generate_recommendations(cls, findings: List[Union[Dict[str, Any], Any]]) -> List[Dict[str, Any]]:
        """
        Groups and ranks defensive remediation guidance by priority.
        """
        recommendations = []
        seen_remediations = set()

        # Sort findings by risk score descending
        sorted_findings = sorted(
            findings,
            key=lambda x: x.get("risk_score", 0.0) if isinstance(x, dict) else getattr(x, "risk_score", 0.0),
            reverse=True
        )

        for item in sorted_findings:
            if hasattr(item, "to_dict"):
                data = item.to_dict()
            elif isinstance(item, dict):
                data = item
            else:
                continue

            remediation_text = data.get("remediation", "").strip()
            if not remediation_text or remediation_text in seen_remediations:
                continue

            seen_remediations.add(remediation_text)

            severity = str(data.get("severity", "Info")).capitalize()
            score = float(data.get("risk_score", 0.0))

            if severity in ("Critical", "High") or score >= 7.0:
                priority = "Immediate Action (P1)"
            elif severity == "Medium" or score >= 4.0:
                priority = "Short-term Hardening (P2)"
            elif severity == "Low" or score >= 1.0:
                priority = "Hygiene & Best Practice (P3)"
            else:
                priority = "Informational (P4)"

            recommendations.append({
                "priority": priority,
                "finding_title": data.get("title", ""),
                "affected_port": data.get("port", 0),
                "severity": severity,
                "risk_score": score,
                "remediation": remediation_text,
                "references": data.get("references", [])
            })

        return recommendations
