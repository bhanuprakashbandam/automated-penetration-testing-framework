import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from database.connection import DatabaseConnection


class AssessmentRepository:
    """
    Repository for persisting and querying Assessment entities and module executions.
    Uses ON CONFLICT DO UPDATE to preserve foreign-key child relationships.
    """

    def __init__(self, connection_manager: DatabaseConnection):
        self.conn_mgr = connection_manager

    def save(self, assessment: Union[Dict[str, Any], Any]):
        """Persist or update an assessment record safely without deleting cascaded child records."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = assessment.to_dict() if hasattr(assessment, "to_dict") else assessment

        asm_id = str(data.get("assessment_id") or data.get("id", ""))
        target = str(data.get("target", ""))
        
        scope_val = data.get("scope", [target])
        scope_str = json.dumps(scope_val) if isinstance(scope_val, (list, tuple, dict)) else str(scope_val)

        status = str(data.get("status", "COMPLETED"))
        started_at = str(data.get("started_at", ""))
        completed_at = str(data.get("completed_at", "") or "")
        duration = float(data.get("duration_seconds", 0.0))

        summary = data.get("summary", {})
        risk_summary = data.get("risk_summary", {})

        total_assets = int(summary.get("total_assets", len(data.get("assets", []))))
        total_findings = int(summary.get("total_findings", len(data.get("findings", []))))
        max_risk = float(risk_summary.get("max_risk_score", 0.0))
        overall_risk = str(risk_summary.get("overall_risk_level", "CLEAN / INFORMATIONAL"))

        summary_json = json.dumps(summary)
        risk_summary_json = json.dumps(risk_summary)
        error_info = str(data.get("error_info") or summary.get("error") or "")
        created_at = started_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("""
        INSERT INTO assessments
        (id, target, scope, status, started_at, completed_at, duration_seconds, total_assets,
         total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json, error_info, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            target=excluded.target,
            scope=excluded.scope,
            status=excluded.status,
            started_at=excluded.started_at,
            completed_at=excluded.completed_at,
            duration_seconds=excluded.duration_seconds,
            total_assets=excluded.total_assets,
            total_findings=excluded.total_findings,
            max_risk_score=excluded.max_risk_score,
            overall_risk_level=excluded.overall_risk_level,
            summary_json=excluded.summary_json,
            risk_summary_json=excluded.risk_summary_json,
            error_info=excluded.error_info,
            created_at=excluded.created_at
        """, (
            asm_id, target, scope_str, status, started_at, completed_at, duration, total_assets,
            total_findings, max_risk, overall_risk, summary_json, risk_summary_json, error_info, created_at
        ))
        conn.commit()

    def get_by_id(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve assessment by ID."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, target, scope, status, started_at, completed_at, duration_seconds, total_assets,
               total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json, error_info, created_at
        FROM assessments
        WHERE id = ?
        """, (str(assessment_id),))

        row = cursor.fetchone()
        if not row:
            return None

        scope_raw = row[2]
        try:
            scope = json.loads(scope_raw) if scope_raw else []
        except Exception:
            scope = [scope_raw] if scope_raw else []

        return {
            "id": row[0],
            "assessment_id": row[0],
            "target": row[1],
            "scope": scope,
            "status": row[3],
            "started_at": row[4],
            "completed_at": row[5],
            "duration_seconds": row[6],
            "total_assets": row[7],
            "total_findings": row[8],
            "max_risk_score": row[9],
            "overall_risk_level": row[10],
            "summary": json.loads(row[11]) if row[11] else {},
            "risk_summary": json.loads(row[12]) if row[12] else {},
            "error_info": row[13] if row[13] else None,
            "created_at": row[14]
        }

    def get_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve assessment history, optionally filtered by target."""
        cursor = self.conn_mgr.cursor()
        if target:
            cursor.execute("""
            SELECT id, target, status, started_at, completed_at, duration_seconds, total_assets,
                   total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json
            FROM assessments
            WHERE target = ?
            ORDER BY started_at DESC
            """, (str(target),))
        else:
            cursor.execute("""
            SELECT id, target, status, started_at, completed_at, duration_seconds, total_assets,
                   total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json
            FROM assessments
            ORDER BY started_at DESC
            """)

        rows = cursor.fetchall()
        history = []
        for row in rows:
            history.append({
                "id": row[0],
                "assessment_id": row[0],
                "target": row[1],
                "status": row[2],
                "started_at": row[3],
                "completed_at": row[4],
                "duration_seconds": row[5],
                "total_assets": row[6],
                "total_findings": row[7],
                "max_risk_score": row[8],
                "overall_risk_level": row[9],
                "summary": json.loads(row[10]) if row[10] else {},
                "risk_summary": json.loads(row[11]) if row[11] else {}
            })
        return history

    def save_module_execution(
        self,
        assessment_id: str,
        module_name: str,
        status: str,
        started_at: Optional[str] = None,
        completed_at: Optional[str] = None,
        error_message: Optional[str] = None
    ):
        """Record module execution status within an assessment."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        # Ensure parent assessment stub exists to satisfy foreign key constraint
        if assessment_id:
            cursor.execute("""
            INSERT INTO assessments (id, status, created_at)
            VALUES (?, 'RUNNING', ?)
            ON CONFLICT(id) DO NOTHING
            """, (str(assessment_id), started_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        cursor.execute("""
        INSERT INTO assessment_modules
        (assessment_id, module_name, status, started_at, completed_at, error_message)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(assessment_id),
            str(module_name),
            str(status),
            started_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            completed_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            error_message
        ))
        conn.commit()

    def get_module_executions(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all module execution logs for an assessment."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, assessment_id, module_name, status, started_at, completed_at, error_message
        FROM assessment_modules
        WHERE assessment_id = ?
        ORDER BY id ASC
        """, (str(assessment_id),))

        rows = cursor.fetchall()
        return [
            {
                "id": r[0],
                "assessment_id": r[1],
                "module_name": r[2],
                "status": r[3],
                "started_at": r[4],
                "completed_at": r[5],
                "error_message": r[6]
            }
            for r in rows
        ]


__all__ = ["AssessmentRepository"]
