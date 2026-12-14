import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from database.connection import DatabaseConnection


class FindingRepository:
    """
    Repository for persisting and querying standardized Findings,
    while synchronizing with legacy vulnerability_findings table for backwards compatibility.
    Uses ON CONFLICT DO UPDATE for safe upserts.
    """

    def __init__(self, connection_manager: DatabaseConnection):
        self.conn_mgr = connection_manager

    def save(self, finding: Union[Dict[str, Any], Any]):
        """Persist a single finding to both findings and legacy vulnerability_findings tables."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = finding.to_dict() if hasattr(finding, "to_dict") else finding

        finding_id = str(data.get("finding_id") or data.get("id", ""))
        assessment_id = str(data.get("assessment_id", "ASSESSMENT-DEFAULT"))
        asset_id = data.get("asset_id")
        module = str(data.get("module", "vulnerability_assessment"))
        category = str(data.get("category", "Vulnerability"))
        title = str(data.get("title", ""))
        description = str(data.get("description", ""))
        severity = str(data.get("severity", "Info"))
        confidence = str(data.get("confidence", "Confirmed"))
        risk_score = float(data.get("risk_score", 0.0))
        cve_id = data.get("cve_id")
        cvss_score = float(data["cvss_score"]) if data.get("cvss_score") is not None else None
        
        evidence_ids = data.get("evidence_ids", [])
        evidence_ids_json = json.dumps(evidence_ids) if isinstance(evidence_ids, (list, tuple)) else str(evidence_ids)

        remediation = str(data.get("remediation", ""))
        status = str(data.get("status", "open"))
        
        target = str(data.get("target", "127.0.0.1"))
        host = str(data.get("host", target))
        port = int(data.get("port", 0))
        protocol = str(data.get("protocol", "tcp"))
        evidence_text = str(data.get("evidence", ""))
        
        refs = data.get("references", [])
        references_json = json.dumps(refs) if isinstance(refs, (list, tuple)) else str(refs)

        meta = data.get("metadata", {})
        metadata_json = json.dumps(meta) if isinstance(meta, dict) else str(meta)
        
        created_at = str(data.get("created_at") or data.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        # Ensure parent assessment stub exists to satisfy foreign key constraint in standalone execution
        if assessment_id:
            cursor.execute("""
            INSERT INTO assessments (id, target, status, created_at)
            VALUES (?, ?, 'PENDING', ?)
            ON CONFLICT(id) DO NOTHING
            """, (assessment_id, target, created_at))

        # 1. Insert into standardized findings table with safe ON CONFLICT UPDATE
        cursor.execute("""
        INSERT INTO findings
        (finding_id, assessment_id, asset_id, module, category, title, description,
         severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
         remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(finding_id) DO UPDATE SET
            assessment_id=excluded.assessment_id,
            asset_id=excluded.asset_id,
            module=excluded.module,
            category=excluded.category,
            title=excluded.title,
            description=excluded.description,
            severity=excluded.severity,
            confidence=excluded.confidence,
            risk_score=excluded.risk_score,
            cve_id=excluded.cve_id,
            cvss_score=excluded.cvss_score,
            evidence_ids_json=excluded.evidence_ids_json,
            remediation=excluded.remediation,
            status=excluded.status,
            target=excluded.target,
            host=excluded.host,
            port=excluded.port,
            protocol=excluded.protocol,
            evidence_text=excluded.evidence_text,
            references_json=excluded.references_json,
            metadata_json=excluded.metadata_json,
            created_at=excluded.created_at
        """, (
            finding_id, assessment_id, asset_id, module, category, title, description,
            severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
            remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at
        ))

        # 2. Insert into legacy vulnerability_findings table for compatibility
        cursor.execute("""
        INSERT INTO vulnerability_findings
        (finding_id, target_ip, host, port, protocol, module, category, title,
         description, severity, risk_score, evidence, remediation, cve_id, references_list, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(finding_id) DO UPDATE SET
            target_ip=excluded.target_ip,
            host=excluded.host,
            port=excluded.port,
            protocol=excluded.protocol,
            module=excluded.module,
            category=excluded.category,
            title=excluded.title,
            description=excluded.description,
            severity=excluded.severity,
            risk_score=excluded.risk_score,
            evidence=excluded.evidence,
            remediation=excluded.remediation,
            cve_id=excluded.cve_id,
            references_list=excluded.references_list,
            timestamp=excluded.timestamp
        """, (
            finding_id, target, host, port, protocol, module, category, title,
            description, severity, risk_score, evidence_text, remediation, cve_id or "", references_json, created_at
        ))

        conn.commit()

    def save_many(self, findings: List[Union[Dict[str, Any], Any]]):
        """Batch persist findings."""
        for f in findings:
            self.save(f)

    def get_by_id(self, finding_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve finding by ID."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT finding_id, assessment_id, asset_id, module, category, title, description,
               severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
               remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at
        FROM findings
        WHERE finding_id = ?
        """, (str(finding_id),))

        row = cursor.fetchone()
        if not row:
            return None

        return self._row_to_finding_dict(row)

    def get_by_target(self, target_ip: str) -> List[Dict[str, Any]]:
        """Retrieve findings for a target IP ordered by risk score descending."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT finding_id, assessment_id, asset_id, module, category, title, description,
               severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
               remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at
        FROM findings
        WHERE target = ? OR host = ?
        ORDER BY risk_score DESC, port ASC
        """, (str(target_ip), str(target_ip)))

        rows = cursor.fetchall()
        return [self._row_to_finding_dict(r) for r in rows]

    def get_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all findings linked to an assessment."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT finding_id, assessment_id, asset_id, module, category, title, description,
               severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
               remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at
        FROM findings
        WHERE assessment_id = ?
        ORDER BY risk_score DESC, port ASC
        """, (str(assessment_id),))

        rows = cursor.fetchall()
        return [self._row_to_finding_dict(r) for r in rows]

    def get_all(self) -> List[Dict[str, Any]]:
        """Retrieve all findings across all assessments."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT finding_id, assessment_id, asset_id, module, category, title, description,
               severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json,
               remediation, status, target, host, port, protocol, evidence_text, references_json, metadata_json, created_at
        FROM findings
        ORDER BY risk_score DESC
        """)

        rows = cursor.fetchall()
        return [self._row_to_finding_dict(r) for r in rows]

    def _row_to_finding_dict(self, row: tuple) -> Dict[str, Any]:
        """Maps SQL row to complete finding dictionary."""
        evid_ids_raw = row[12]
        try:
            evid_ids = json.loads(evid_ids_raw) if evid_ids_raw else []
        except Exception:
            evid_ids = []

        refs_raw = row[20]
        try:
            refs = json.loads(refs_raw) if refs_raw else []
        except Exception:
            refs = [refs_raw] if refs_raw else []

        meta_raw = row[21]
        try:
            meta = json.loads(meta_raw) if meta_raw else {}
        except Exception:
            meta = {}

        return {
            "finding_id": row[0],
            "id": row[0],  # backward compatibility alias
            "assessment_id": row[1],
            "asset_id": row[2],
            "module": row[3],
            "category": row[4],
            "title": row[5],
            "description": row[6],
            "severity": row[7],
            "confidence": row[8],
            "risk_score": float(row[9]),
            "cve_id": row[10] if row[10] else None,
            "cvss_score": float(row[11]) if row[11] is not None else None,
            "evidence_ids": evid_ids,
            "remediation": row[13],
            "status": row[14],
            "target": row[15],
            "host": row[16],
            "port": int(row[17]),
            "protocol": row[18],
            "evidence": row[19],
            "references": refs,
            "metadata": meta,
            "created_at": row[22],
            "timestamp": row[22]  # backward compatibility alias
        }


__all__ = ["FindingRepository"]
