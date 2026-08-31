import sqlite3
import os
import json
from typing import List, Dict, Any, Union, Optional
from config import Config


class Database:
    """
    SQLite persistence layer for network reconnaissance, vulnerability scan results,
    unified assessments, and structured technical evidence.
    Preserves existing scan_results and vulnerability_findings tables.
    Auto-reconnects if connection was closed.
    """

    def __init__(self, db_file: str = None):
        target_file = db_file if db_file is not None else Config.DATABASE_FILE

        # Create database folder if it doesn't exist
        db_dir = os.path.dirname(target_file)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        self.db_file = target_file
        self.connection = None
        self.cursor = None
        self._is_closed = True

        self._ensure_connection()
        self.create_tables()

    def _ensure_connection(self):
        """Ensures an active connection is open."""
        try:
            if self._is_closed or self.connection is None:
                self.connection = sqlite3.connect(self.db_file)
                self.cursor = self.connection.cursor()
                self._is_closed = False
        except Exception:
            pass

    def create_tables(self):
        """Creates scan_results, vulnerability_findings, assessments, and evidence tables."""
        self._ensure_connection()

        # Part 1 Table: scan_results
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_ip TEXT,
            port INTEGER,
            service TEXT,
            version TEXT,
            operating_system TEXT,
            banner TEXT
        )
        """)

        # Part 2 Table: vulnerability_findings
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS vulnerability_findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            finding_id TEXT UNIQUE,
            target_ip TEXT,
            host TEXT,
            port INTEGER,
            protocol TEXT,
            module TEXT,
            category TEXT,
            title TEXT,
            description TEXT,
            severity TEXT,
            risk_score REAL,
            evidence TEXT,
            remediation TEXT,
            cve_id TEXT,
            references_list TEXT,
            timestamp TEXT
        )
        """)

        # Part 3 Table: assessments
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id TEXT PRIMARY KEY,
            target TEXT,
            status TEXT,
            started_at TEXT,
            completed_at TEXT,
            duration_seconds REAL,
            total_assets INTEGER,
            total_findings INTEGER,
            max_risk_score REAL,
            overall_risk_level TEXT,
            summary_json TEXT,
            risk_summary_json TEXT,
            created_at TEXT
        )
        """)

        # Part 3 Table: evidence
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence (
            id TEXT PRIMARY KEY,
            assessment_id TEXT,
            finding_id TEXT,
            evidence_type TEXT,
            source TEXT,
            description TEXT,
            data TEXT,
            timestamp TEXT,
            metadata_json TEXT
        )
        """)

        self.connection.commit()

    def create_table(self):
        """Backward-compatible alias for create_tables()."""
        self.create_tables()

    # -------------------------------------------------------------
    # Part 1 Methods: Reconnaissance Assets
    # -------------------------------------------------------------

    def save(self, ip: str, result: Union[Dict[str, Any], Any]):
        """
        Saves a reconnaissance scan result dictionary or NetworkAsset into scan_results table.
        """
        self._ensure_connection()
        if hasattr(result, "to_dict"):
            data = result.to_dict()
        else:
            data = result

        port = data.get("port", 0)
        service = data.get("service", "unknown")
        version = data.get("version", "unknown")
        operating_system = data.get("operating_system", "unknown")
        banner = data.get("banner", "Not Available")

        self.cursor.execute("""
        INSERT INTO scan_results
        (target_ip, port, service, version, operating_system, banner)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(ip),
            int(port),
            str(service),
            str(version),
            str(operating_system),
            str(banner)
        ))

        self.connection.commit()

    def get_results_by_target(self, ip: str) -> List[Dict[str, Any]]:
        """Query all stored scan results for a specific target IP."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, target_ip, port, service, version, operating_system, banner
        FROM scan_results
        WHERE target_ip = ?
        ORDER BY port ASC
        """, (str(ip),))

        rows = self.cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "target_ip": row[1],
                "port": row[2],
                "service": row[3],
                "version": row[4],
                "operating_system": row[5],
                "banner": row[6]
            })
        return results

    def get_all_results(self) -> List[Dict[str, Any]]:
        """Query all stored scan results across all targets."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, target_ip, port, service, version, operating_system, banner
        FROM scan_results
        ORDER BY id ASC
        """)

        rows = self.cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "target_ip": row[1],
                "port": row[2],
                "service": row[3],
                "version": row[4],
                "operating_system": row[5],
                "banner": row[6]
            })
        return results

    # -------------------------------------------------------------
    # Part 2 Methods: Vulnerability Findings
    # -------------------------------------------------------------

    def save_finding(self, finding: Union[Dict[str, Any], Any]):
        """
        Saves a vulnerability finding into the vulnerability_findings table.
        """
        self._ensure_connection()
        if hasattr(finding, "to_dict"):
            data = finding.to_dict()
        else:
            data = finding

        finding_id = str(data.get("id", ""))
        target_ip = str(data.get("target", "127.0.0.1"))
        host = str(data.get("host", target_ip))
        port = int(data.get("port", 0))
        protocol = str(data.get("protocol", "tcp"))
        module = str(data.get("module", "vulnerability_assessment"))
        category = str(data.get("category", "Vulnerability"))
        title = str(data.get("title", ""))
        description = str(data.get("description", ""))
        severity = str(data.get("severity", "Info"))
        risk_score = float(data.get("risk_score", 0.0))
        evidence = str(data.get("evidence", ""))
        remediation = str(data.get("remediation", ""))
        cve_id = str(data.get("cve_id", "") or "")
        
        refs = data.get("references", [])
        references_list = json.dumps(refs) if isinstance(refs, (list, tuple)) else str(refs)
        timestamp = str(data.get("timestamp", ""))

        self.cursor.execute("""
        INSERT OR REPLACE INTO vulnerability_findings
        (finding_id, target_ip, host, port, protocol, module, category, title,
         description, severity, risk_score, evidence, remediation, cve_id, references_list, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            finding_id, target_ip, host, port, protocol, module, category, title,
            description, severity, risk_score, evidence, remediation, cve_id, references_list, timestamp
        ))

        self.connection.commit()

    def get_findings_by_target(self, ip: str) -> List[Dict[str, Any]]:
        """Query all vulnerability findings for a specific target IP."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, finding_id, target_ip, host, port, protocol, module, category, title,
               description, severity, risk_score, evidence, remediation, cve_id, references_list, timestamp
        FROM vulnerability_findings
        WHERE target_ip = ?
        ORDER BY risk_score DESC, port ASC
        """, (str(ip),))

        rows = self.cursor.fetchall()
        findings = []
        for row in rows:
            refs_raw = row[15]
            try:
                refs = json.loads(refs_raw) if refs_raw else []
            except Exception:
                refs = [refs_raw] if refs_raw else []

            findings.append({
                "id": row[1],
                "target": row[2],
                "host": row[3],
                "port": row[4],
                "protocol": row[5],
                "module": row[6],
                "category": row[7],
                "title": row[8],
                "description": row[9],
                "severity": row[10],
                "risk_score": row[11],
                "evidence": row[12],
                "remediation": row[13],
                "cve_id": row[14] if row[14] else None,
                "references": refs,
                "timestamp": row[16]
            })
        return findings

    def get_all_findings(self) -> List[Dict[str, Any]]:
        """Query all vulnerability findings in the database."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, finding_id, target_ip, host, port, protocol, module, category, title,
               description, severity, risk_score, evidence, remediation, cve_id, references_list, timestamp
        FROM vulnerability_findings
        ORDER BY risk_score DESC
        """)

        rows = self.cursor.fetchall()
        findings = []
        for row in rows:
            refs_raw = row[15]
            try:
                refs = json.loads(refs_raw) if refs_raw else []
            except Exception:
                refs = [refs_raw] if refs_raw else []

            findings.append({
                "id": row[1],
                "target": row[2],
                "host": row[3],
                "port": row[4],
                "protocol": row[5],
                "module": row[6],
                "category": row[7],
                "title": row[8],
                "description": row[9],
                "severity": row[10],
                "risk_score": row[11],
                "evidence": row[12],
                "remediation": row[13],
                "cve_id": row[14] if row[14] else None,
                "references": refs,
                "timestamp": row[16]
            })
        return findings

    # -------------------------------------------------------------
    # Part 3 Methods: Assessments & Evidence
    # -------------------------------------------------------------

    def save_assessment(self, assessment: Union[Dict[str, Any], Any]):
        """
        Saves or updates an Assessment record in the assessments table.
        """
        self._ensure_connection()
        if hasattr(assessment, "to_dict"):
            data = assessment.to_dict()
        else:
            data = assessment

        asm_id = str(data.get("id", ""))
        target = str(data.get("target", ""))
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
        created_at = started_at

        self.cursor.execute("""
        INSERT OR REPLACE INTO assessments
        (id, target, status, started_at, completed_at, duration_seconds, total_assets,
         total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            asm_id, target, status, started_at, completed_at, duration, total_assets,
            total_findings, max_risk, overall_risk, summary_json, risk_summary_json, created_at
        ))

        self.connection.commit()

    def get_assessment(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Query a single assessment by ID."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, target, status, started_at, completed_at, duration_seconds, total_assets,
               total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json, created_at
        FROM assessments
        WHERE id = ?
        """, (str(assessment_id),))

        row = self.cursor.fetchone()
        if not row:
            return None

        return {
            "id": row[0],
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
        }

    def get_assessment_history(self, target: Optional[str] = None) -> List[Dict[str, Any]]:
        """Query assessment history, optionally filtered by target."""
        self._ensure_connection()
        if target:
            self.cursor.execute("""
            SELECT id, target, status, started_at, completed_at, duration_seconds, total_assets,
                   total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json
            FROM assessments
            WHERE target = ?
            ORDER BY started_at DESC
            """, (str(target),))
        else:
            self.cursor.execute("""
            SELECT id, target, status, started_at, completed_at, duration_seconds, total_assets,
                   total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json
            FROM assessments
            ORDER BY started_at DESC
            """)

        rows = self.cursor.fetchall()
        history = []
        for row in rows:
            history.append({
                "id": row[0],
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

    def save_evidence(self, evidence_item: Union[Dict[str, Any], Any]):
        """
        Saves a technical evidence record in the evidence table.
        """
        self._ensure_connection()
        if hasattr(evidence_item, "to_dict"):
            data = evidence_item.to_dict()
        else:
            data = evidence_item

        evid_id = str(data.get("id", ""))
        assessment_id = str(data.get("assessment_id", ""))
        finding_id = str(data.get("finding_id", "") or "")
        evid_type = str(data.get("evidence_type", "banner"))
        source = str(data.get("source", "probe"))
        description = str(data.get("description", ""))
        evid_data = str(data.get("data", ""))
        timestamp = str(data.get("timestamp", ""))
        metadata = data.get("metadata", {})
        metadata_json = json.dumps(metadata) if isinstance(metadata, dict) else str(metadata)

        self.cursor.execute("""
        INSERT OR REPLACE INTO evidence
        (id, assessment_id, finding_id, evidence_type, source, description, data, timestamp, metadata_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            evid_id, assessment_id, finding_id, evid_type, source, description, evid_data, timestamp, metadata_json
        ))

        self.connection.commit()

    def get_evidence_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Query all evidence records for a given assessment."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, assessment_id, finding_id, evidence_type, source, description, data, timestamp, metadata_json
        FROM evidence
        WHERE assessment_id = ?
        ORDER BY timestamp ASC
        """, (str(assessment_id),))

        rows = self.cursor.fetchall()
        evidence_list = []
        for row in rows:
            evidence_list.append({
                "id": row[0],
                "assessment_id": row[1],
                "finding_id": row[2] if row[2] else None,
                "evidence_type": row[3],
                "source": row[4],
                "description": row[5],
                "data": row[6],
                "timestamp": row[7],
                "metadata": json.loads(row[8]) if row[8] else {}
            })
        return evidence_list

    def get_evidence_by_finding(self, finding_id: str) -> List[Dict[str, Any]]:
        """Query all evidence linked to a specific finding."""
        self._ensure_connection()
        self.cursor.execute("""
        SELECT id, assessment_id, finding_id, evidence_type, source, description, data, timestamp, metadata_json
        FROM evidence
        WHERE finding_id = ?
        ORDER BY timestamp ASC
        """, (str(finding_id),))

        rows = self.cursor.fetchall()
        evidence_list = []
        for row in rows:
            evidence_list.append({
                "id": row[0],
                "assessment_id": row[1],
                "finding_id": row[2],
                "evidence_type": row[3],
                "source": row[4],
                "description": row[5],
                "data": row[6],
                "timestamp": row[7],
                "metadata": json.loads(row[8]) if row[8] else {}
            })
        return evidence_list

    def close(self):
        """Closes the database connection safely."""
        try:
            if self.connection:
                self.connection.close()
                self._is_closed = True
        except Exception:
            pass