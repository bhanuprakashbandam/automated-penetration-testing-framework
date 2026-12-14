import sqlite3
import os
import json
from typing import Optional
from config import Config


SCHEMA_SQL = """
-- 1. Assessments
CREATE TABLE IF NOT EXISTS assessments (
    id TEXT PRIMARY KEY,
    target TEXT,
    scope TEXT,
    status TEXT,
    started_at TEXT,
    completed_at TEXT,
    duration_seconds REAL,
    total_assets INTEGER DEFAULT 0,
    total_findings INTEGER DEFAULT 0,
    max_risk_score REAL DEFAULT 0.0,
    overall_risk_level TEXT DEFAULT 'CLEAN / INFORMATIONAL',
    summary_json TEXT,
    risk_summary_json TEXT,
    error_info TEXT,
    created_at TEXT
);

-- 2. Assets
CREATE TABLE IF NOT EXISTS assets (
    asset_id TEXT PRIMARY KEY,
    assessment_id TEXT,
    target TEXT,
    host TEXT,
    ip_address TEXT,
    hostname TEXT,
    mac_address TEXT,
    operating_system TEXT,
    status TEXT DEFAULT 'discovered',
    created_at TEXT,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);

-- 3. Services
CREATE TABLE IF NOT EXISTS services (
    service_id TEXT PRIMARY KEY,
    asset_id TEXT,
    assessment_id TEXT,
    port INTEGER,
    protocol TEXT DEFAULT 'tcp',
    service_name TEXT,
    product TEXT,
    version TEXT,
    banner TEXT,
    state TEXT DEFAULT 'open',
    created_at TEXT,
    FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);

-- 4. Findings
CREATE TABLE IF NOT EXISTS findings (
    finding_id TEXT PRIMARY KEY,
    assessment_id TEXT,
    asset_id TEXT,
    module TEXT,
    category TEXT,
    title TEXT,
    description TEXT,
    severity TEXT,
    confidence TEXT DEFAULT 'Confirmed',
    risk_score REAL DEFAULT 0.0,
    cve_id TEXT,
    cvss_score REAL,
    evidence_ids_json TEXT,
    remediation TEXT,
    status TEXT DEFAULT 'open',
    target TEXT,
    host TEXT,
    port INTEGER,
    protocol TEXT DEFAULT 'tcp',
    evidence_text TEXT,
    references_json TEXT,
    metadata_json TEXT,
    created_at TEXT,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);

-- 5. Evidence
CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    assessment_id TEXT,
    asset_id TEXT,
    finding_id TEXT,
    module TEXT,
    evidence_type TEXT,
    source TEXT,
    description TEXT,
    data TEXT,
    timestamp TEXT,
    metadata_json TEXT,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);

-- 6. Vulnerabilities Catalog
CREATE TABLE IF NOT EXISTS vulnerabilities (
    cve_id TEXT PRIMARY KEY,
    title TEXT,
    description TEXT,
    severity TEXT,
    cvss_score REAL,
    cwe_id TEXT,
    references_json TEXT
);

-- 7. Remediations
CREATE TABLE IF NOT EXISTS remediations (
    remediation_id TEXT PRIMARY KEY,
    finding_id TEXT,
    assessment_id TEXT,
    recommendation TEXT,
    priority TEXT,
    verification_method TEXT,
    status TEXT DEFAULT 'open',
    created_at TEXT,
    FOREIGN KEY (finding_id) REFERENCES findings(finding_id) ON DELETE CASCADE
);

-- 8. Verification Results
CREATE TABLE IF NOT EXISTS verification_results (
    verification_id TEXT PRIMARY KEY,
    finding_id TEXT,
    assessment_id TEXT,
    verified_at TEXT,
    status TEXT,
    details TEXT,
    verifier TEXT,
    FOREIGN KEY (finding_id) REFERENCES findings(finding_id) ON DELETE CASCADE
);

-- 9. Assessment Modules
CREATE TABLE IF NOT EXISTS assessment_modules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_id TEXT,
    module_name TEXT,
    status TEXT,
    started_at TEXT,
    completed_at TEXT,
    error_message TEXT,
    FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
);

-- Legacy Tables for 100% Backward Compatibility
CREATE TABLE IF NOT EXISTS scan_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_ip TEXT,
    port INTEGER,
    service TEXT,
    version TEXT,
    operating_system TEXT,
    banner TEXT
);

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
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_assets_assessment ON assets (assessment_id);
CREATE INDEX IF NOT EXISTS idx_services_asset ON services (asset_id);
CREATE INDEX IF NOT EXISTS idx_services_assessment ON services (assessment_id);
CREATE INDEX IF NOT EXISTS idx_findings_assessment ON findings (assessment_id);
CREATE INDEX IF NOT EXISTS idx_findings_asset ON findings (asset_id);
CREATE INDEX IF NOT EXISTS idx_evidence_assessment ON evidence (assessment_id);
CREATE INDEX IF NOT EXISTS idx_evidence_finding ON evidence (finding_id);
CREATE INDEX IF NOT EXISTS idx_remediations_finding ON remediations (finding_id);
CREATE INDEX IF NOT EXISTS idx_remediations_assessment ON remediations (assessment_id);
CREATE INDEX IF NOT EXISTS idx_verification_finding ON verification_results (finding_id);
CREATE INDEX IF NOT EXISTS idx_assessment_modules_asm ON assessment_modules (assessment_id);
"""


def init_database(connection: sqlite3.Connection):
    """
    Initializes database schema, creating tables and indexes if not already present.
    Enables SQLite foreign key constraints and runs safe migrations.
    """
    connection.execute("PRAGMA foreign_keys = ON;")
    cursor = connection.cursor()
    cursor.executescript(SCHEMA_SQL)

    # Safe column migrations on existing legacy tables if columns don't exist
    _safe_add_column(cursor, "assessments", "scope", "TEXT")
    _safe_add_column(cursor, "assessments", "error_info", "TEXT")
    _safe_add_column(cursor, "evidence", "asset_id", "TEXT")
    _safe_add_column(cursor, "evidence", "module", "TEXT")

    connection.commit()


def _safe_add_column(cursor: sqlite3.Cursor, table_name: str, column_name: str, col_type: str):
    """Safely adds a column to an existing table if it does not already exist."""
    try:
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = [row[1] for row in cursor.fetchall()]
        if column_name not in columns:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {col_type};")
    except Exception:
        pass
