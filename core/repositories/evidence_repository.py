import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from database.connection import DatabaseConnection


class EvidenceRepository:
    """
    Repository for persisting and retrieving structured technical Evidence records.
    Uses ON CONFLICT DO UPDATE for safe upserts.
    """

    def __init__(self, connection_manager: DatabaseConnection):
        self.conn_mgr = connection_manager

    def save(self, evidence_item: Union[Dict[str, Any], Any]):
        """Persist a technical evidence observation safely."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = evidence_item.to_dict() if hasattr(evidence_item, "to_dict") else evidence_item

        evid_id = str(data.get("evidence_id") or data.get("id", ""))
        assessment_id = str(data.get("assessment_id", "ASSESSMENT-DEFAULT"))
        asset_id = data.get("asset_id")
        finding_id = data.get("finding_id")
        module = str(data.get("module", "network_recon"))
        evid_type = str(data.get("type") or data.get("evidence_type", "banner"))
        source = str(data.get("source", "probe"))
        description = str(data.get("description", ""))
        raw_val = str(data.get("raw_value") if data.get("raw_value") is not None else data.get("data", ""))
        timestamp = str(data.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        meta = data.get("structured_value") if data.get("structured_value") is not None else data.get("metadata", {})
        metadata_json = json.dumps(meta) if isinstance(meta, dict) else str(meta)

        # Ensure parent assessment stub exists for foreign key satisfaction
        if assessment_id:
            cursor.execute("""
            INSERT INTO assessments (id, target, status, created_at)
            VALUES (?, ?, 'RUNNING', ?)
            ON CONFLICT(id) DO NOTHING
            """, (assessment_id, "127.0.0.1", timestamp))

        cursor.execute("""
        INSERT INTO evidence
        (id, assessment_id, asset_id, finding_id, module, evidence_type, source, description, data, timestamp, metadata_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            assessment_id=excluded.assessment_id,
            asset_id=COALESCE(excluded.asset_id, evidence.asset_id),
            finding_id=COALESCE(excluded.finding_id, evidence.finding_id),
            module=excluded.module,
            evidence_type=excluded.evidence_type,
            source=excluded.source,
            description=excluded.description,
            data=excluded.data,
            timestamp=excluded.timestamp,
            metadata_json=excluded.metadata_json
        """, (
            evid_id, assessment_id, asset_id, finding_id, module, evid_type, source, description, raw_val, timestamp, metadata_json
        ))
        conn.commit()

    def save_many(self, evidence_items: List[Union[Dict[str, Any], Any]]):
        """Batch persist technical evidence items."""
        for e in evidence_items:
            self.save(e)

    def get_by_id(self, evidence_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve evidence record by ID."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, assessment_id, asset_id, finding_id, module, evidence_type, source, description, data, timestamp, metadata_json
        FROM evidence
        WHERE id = ?
        """, (str(evidence_id),))

        row = cursor.fetchone()
        if not row:
            return None
        return self._row_to_evidence_dict(row)

    def get_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all evidence linked to an assessment."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, assessment_id, asset_id, finding_id, module, evidence_type, source, description, data, timestamp, metadata_json
        FROM evidence
        WHERE assessment_id = ?
        ORDER BY timestamp ASC
        """, (str(assessment_id),))

        rows = cursor.fetchall()
        return [self._row_to_evidence_dict(r) for r in rows]

    def get_by_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Retrieve all evidence linked to a specific finding."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, assessment_id, asset_id, finding_id, module, evidence_type, source, description, data, timestamp, metadata_json
        FROM evidence
        WHERE finding_id = ?
        ORDER BY timestamp ASC
        """, (str(finding_id),))

        rows = cursor.fetchall()
        return [self._row_to_evidence_dict(r) for r in rows]

    def _row_to_evidence_dict(self, row: tuple) -> Dict[str, Any]:
        """Maps SQL row to complete evidence dictionary with backward-compatible aliases."""
        meta_raw = row[10]
        try:
            meta = json.loads(meta_raw) if meta_raw else {}
        except Exception:
            meta = {}

        return {
            "evidence_id": row[0],
            "id": row[0],  # backward compatibility alias
            "assessment_id": row[1],
            "asset_id": row[2],
            "finding_id": row[3],
            "module": row[4],
            "type": row[5],
            "evidence_type": row[5],  # backward compatibility alias
            "source": row[6],
            "description": row[7],
            "raw_value": row[8],
            "data": row[8],  # backward compatibility alias
            "timestamp": row[9],
            "structured_value": meta,
            "metadata": meta  # backward compatibility alias
        }


__all__ = ["EvidenceRepository"]
