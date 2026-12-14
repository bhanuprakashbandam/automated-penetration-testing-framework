from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from database.connection import DatabaseConnection


class RemediationRepository:
    """
    Repository for storing and querying prioritized defensive remediation guidance.
    Uses ON CONFLICT DO UPDATE for safe upserts.
    """

    def __init__(self, connection_manager: DatabaseConnection):
        self.conn_mgr = connection_manager

    def save(self, remediation: Union[Dict[str, Any], Any]):
        """Persist a remediation action safely."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = remediation.to_dict() if hasattr(remediation, "to_dict") else remediation

        rem_id = str(data.get("remediation_id") or data.get("id", ""))
        finding_id = str(data.get("finding_id", ""))
        assessment_id = data.get("assessment_id")
        rec_text = str(data.get("recommendation") or data.get("remediation", ""))
        priority = str(data.get("priority", "Hygiene & Best Practice (P3)"))
        verif_method = str(data.get("verification_method", "Re-scan affected port / host"))
        status = str(data.get("status", "open"))
        created_at = str(data.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        if finding_id:
            cursor.execute("""
            INSERT INTO findings (finding_id, title, created_at)
            VALUES (?, 'Linked Finding', ?)
            ON CONFLICT(finding_id) DO NOTHING
            """, (finding_id, created_at))

        cursor.execute("""
        INSERT INTO remediations
        (remediation_id, finding_id, assessment_id, recommendation, priority, verification_method, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(remediation_id) DO UPDATE SET
            finding_id=excluded.finding_id,
            assessment_id=COALESCE(excluded.assessment_id, remediations.assessment_id),
            recommendation=excluded.recommendation,
            priority=excluded.priority,
            verification_method=excluded.verification_method,
            status=excluded.status,
            created_at=excluded.created_at
        """, (
            rem_id, finding_id, assessment_id, rec_text, priority, verif_method, status, created_at
        ))
        conn.commit()

    def save_many(self, remediations: List[Union[Dict[str, Any], Any]]):
        """Batch persist remediation actions."""
        for r in remediations:
            self.save(r)

    def get_by_id(self, remediation_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific remediation by ID."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT remediation_id, finding_id, assessment_id, recommendation, priority, verification_method, status, created_at
        FROM remediations
        WHERE remediation_id = ?
        """, (str(remediation_id),))

        row = cursor.fetchone()
        if not row:
            return None
        return {
            "remediation_id": row[0],
            "id": row[0],
            "finding_id": row[1],
            "assessment_id": row[2],
            "recommendation": row[3],
            "priority": row[4],
            "verification_method": row[5],
            "status": row[6],
            "created_at": row[7]
        }

    def get_by_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Retrieve remediations linked to a finding."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT remediation_id, finding_id, assessment_id, recommendation, priority, verification_method, status, created_at
        FROM remediations
        WHERE finding_id = ?
        ORDER BY created_at ASC
        """, (str(finding_id),))

        rows = cursor.fetchall()
        return [
            {
                "remediation_id": r[0],
                "id": r[0],
                "finding_id": r[1],
                "assessment_id": r[2],
                "recommendation": r[3],
                "priority": r[4],
                "verification_method": r[5],
                "status": r[6],
                "created_at": r[7]
            }
            for r in rows
        ]

    def get_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all remediations linked to an assessment."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT remediation_id, finding_id, assessment_id, recommendation, priority, verification_method, status, created_at
        FROM remediations
        WHERE assessment_id = ?
        ORDER BY priority ASC, created_at ASC
        """, (str(assessment_id),))

        rows = cursor.fetchall()
        return [
            {
                "remediation_id": r[0],
                "id": r[0],
                "finding_id": r[1],
                "assessment_id": r[2],
                "recommendation": r[3],
                "priority": r[4],
                "verification_method": r[5],
                "status": r[6],
                "created_at": r[7]
            }
            for r in rows
        ]


__all__ = ["RemediationRepository"]
