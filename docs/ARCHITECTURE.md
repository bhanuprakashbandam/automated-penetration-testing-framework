# SurakshaNetra – Unified Security Assessment Framework
## Architecture Specification & Engineering Reference

---

## 1. System Overview & Architecture

**SurakshaNetra** is a modular, multi-domain defensive security assessment framework designed for authorized penetration testing, vulnerability discovery, and security posture audits.

The framework enforces strict layer separation between user interfaces, orchestration, domain-specific scanning modules, data models, and persistence.

```
+-------------------------------------------------------------------------+
|                           User / CLI / API                              |
|                   (app.py / utils/cli.py / interfaces)                  |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                          AssessmentManager                              |
|  - Lifecycle Management (PENDING -> RUNNING -> COMPLETED/PARTIAL/FAILED)|
|  - Target & Scope Validation                                            |
|  - Module Execution Tracking (assessment_modules)                       |
|  - Fault-Tolerant Multi-Domain Orchestration                            |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         Module Adapter Layer                            |
|             (Network, Vulnerability, Web, Password, Wi-Fi, Mobile)      |
|  - Standard Uniform Interface: run(target, context) -> Dict             |
|  - Normalized Outputs: {assets, findings, evidence, errors, metadata}   |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         Core Domain Models                              |
|           Assessment  |  Finding  |  Evidence  |  Remediation           |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         Persistence Layer                               |
|                       (PersistenceManager)                              |
|  - AssessmentRepository  |  AssetRepository  |  FindingRepository       |
|  - EvidenceRepository    |  RemediationRepo  |  VulnerabilityRepo       |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
|                         Central SQLite Storage                          |
|                          (database/pentest.db)                          |
+-------------------------------------------------------------------------+
```

---

## 2. Assessment Lifecycle Flow

Every assessment execution follows a deterministic, unidirectional pipeline:

```
[Start Assessment]
        |
        v
[Validate Target & Scope] --------(Invalid)-----> [Status: FAILED] -> [Persist]
        | (Valid)
        v
[Status: RUNNING] -> [Persist Initial State]
        |
        +-----> [Module: Network Reconnaissance]
        |           |-- Host Discovery
        |           |-- Port Scanning
        |           |-- Service Fingerprint & Banners
        |           \-- Ingest Assets -> Generate Technical Evidence
        |
        +-----> [Module: Vulnerability & Configuration Assessment]
        |           |-- CVE Signature Match
        |           |-- Security Configuration Checks
        |           \-- Generate Findings -> Link Evidence IDs
        |
        +-----> [Module: Contextual Risk Calculation]
        |           |-- SurakshaNetra Risk Score (0.0 - 10.0)
        |           \-- Severity Distribution & Overall Posture
        |
        +-----> [Module: Remediation Prioritization]
        |           \-- Tiered Defensive Remediation (P1 - P4)
        |
        v
[Assess Stage Outcomes]
        |-- All Modules Succeeded  -------> [Status: COMPLETED]
        |-- Partial Module Failure -------> [Status: PARTIAL]
        \-- Critical Failure       -------> [Status: FAILED]
        |
        v
[Central Persistence]
        |-- assessments
        |-- assets & services
        |-- evidence
        |-- findings
        \-- remediations
        |
        v
[Unified Multi-Format Reporting] (JSON, CSV, Responsive HTML)
```

---

## 3. Core Entities & Data Models

### 3.1 Finding (`core/finding.py`)
Standardized representation of an identified security vulnerability, misconfiguration, or exposure:
- `finding_id` (`str`): Unique identifier (e.g. `FIND-A1B2C3D4`), aliases `id`.
- `assessment_id` (`str`): Associated assessment identifier.
- `asset_id` (`Optional[str]`): Discovered host asset identifier.
- `module` (`str`): Assessment domain module source (e.g., `vulnerability_assessment`, `network_recon`, `wifi_assessment`, `mobile_assessment`).
- `category` (`str`): Taxonomic classification (e.g., `Known CVE Vulnerability`, `Configuration Weakness`).
- `title` (`str`): Concise finding summary.
- `description` (`str`): Detailed technical explanation.
- `severity` (`str`): `Critical`, `High`, `Medium`, `Low`, `Info`.
- `confidence` (`str`): Observation certainty (`Confirmed`, `High`, `Medium`, `Low`, `Tentative`).
- `risk_score` (`float`): Contextual internal risk score (0.0 to 10.0 calculated by `RiskScore`).
- `cve_id` (`Optional[str]`): Associated CVE identifier (if confirmed).
- `cvss_score` (`Optional[float]`): External standard CVSS base score. Strictly `None` when unavailable; never fabricated or confused with contextual score.
- `evidence_ids` (`List[str]`): References to observable technical `Evidence` records.
- `remediation` (`str`): Hardening or mitigation advice.
- `status` (`str`): Lifecycle state (`open`, `verified`, `mitigated`, `accepted`, `false_positive`).
- `created_at` (`str`): ISO timestamp, aliases `timestamp`.

### 3.2 Evidence (`core/evidence.py`)
Empirical observation captured directly by active probes or passive sniffers:
- `evidence_id` (`str`): Unique identifier (e.g. `EVID-12AB34CD`), aliases `id`.
- `assessment_id` (`str`): Associated assessment.
- `asset_id` (`Optional[str]`): Associated asset.
- `finding_id` (`Optional[str]`): Specific finding this evidence supports.
- `module` (`str`): Originating assessment module.
- `type` (`str`): Observable type (`port_open`, `service_banner`, `http_headers`, `wireless_observation`, `mobile_device_profile`), aliases `evidence_type`.
- `source` (`str`): Probe mechanism (`tcp_syn_connect`, `banner_grabber`, `adb_device_inspection`, `wifi_scanner`).
- `description` (`str`): Human-readable summary.
- `raw_value` (`str`): Raw observed bytes/string (aliases `data`).
- `structured_value` (`Dict[str, Any]`): Parsed JSON metadata (aliases `metadata`).
- `timestamp` (`str`): Capture timestamp.

### 3.3 Assessment (`core/assessment.py`)
Root container encapsulating the complete security testing engagement:
- `assessment_id` (`str`): Unique identifier (e.g. `ASM-906D7090`), aliases `id`.
- `target` (`str`): Target IP, subnet CIDR, or hostname.
- `scope` (`List[str]`): Authorized target boundaries.
- `status` (`str`): State machine: `PENDING` -> `RUNNING` -> `COMPLETED` | `PARTIAL` | `FAILED`.
- `started_at` (`str`): Engagement start timestamp.
- `completed_at` (`Optional[str]`): Engagement completion timestamp.
- `duration_seconds` (`float`): Execution duration in seconds.
- `modules` (`List[str]`): Modules executed.
- `assets` (`List[NetworkAsset]`): Discovered targets and interfaces.
- `findings` (`List[Finding]`): Identified vulnerabilities.
- `evidence` (`List[Evidence]`): Supporting empirical data.
- `asset_count` (`int`): Count property.
- `finding_count` (`int`): Count property.
- `overall_risk` (`str`): Computed posture (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `CLEAN / INFORMATIONAL`).
- `error_info` (`Optional[str]`): Failure context if ungracefully interrupted.

### 3.4 Remediation (`core/remediation.py`)
Prioritized defensive countermeasure:
- `remediation_id` (`str`): Unique identifier (e.g. `REM-5E6F7A8B`).
- `finding_id` (`str`): Linked finding.
- `assessment_id` (`Optional[str]`): Linked assessment.
- `recommendation` (`str`): Actionable defensive guidance.
- `priority` (`str`): Action urgency:
  - `Immediate Action (P1)`: Critical / High findings (Risk Score >= 7.0)
  - `Short-term Hardening (P2)`: Medium findings (Risk Score >= 4.0)
  - `Hygiene & Best Practice (P3)`: Low findings (Risk Score >= 1.0)
  - `Informational (P4)`: Informational findings
- `verification_method` (`str`): Non-destructive re-test instructions.
- `status` (`str`): Implementation tracking (`open`, `in_progress`, `resolved`).
- `created_at` (`str`): Timestamp.

---

## 4. SQLite Database Schema (`database/schema.py`)

All assessment data is centrally stored in a single SQLite database (`database/pentest.db`), initialized with `PRAGMA foreign_keys = ON;`.

### 4.1 Schema Tables

1. **`assessments`**
   - `id` (TEXT PRIMARY KEY)
   - `target`, `scope`, `status`, `started_at`, `completed_at`, `duration_seconds`
   - `total_assets`, `total_findings`, `max_risk_score`, `overall_risk_level`
   - `summary_json`, `risk_summary_json`, `error_info`, `created_at`

2. **`assets`**
   - `asset_id` (TEXT PRIMARY KEY)
   - `assessment_id` (TEXT REFERENCES assessments(id) ON DELETE CASCADE)
   - `target`, `host`, `ip_address`, `hostname`, `mac_address`, `operating_system`, `status`, `created_at`

3. **`services`**
   - `service_id` (TEXT PRIMARY KEY)
   - `asset_id` (TEXT REFERENCES assets(asset_id) ON DELETE CASCADE)
   - `assessment_id` (TEXT REFERENCES assessments(id) ON DELETE CASCADE)
   - `port`, `protocol`, `service_name`, `product`, `version`, `banner`, `state`, `created_at`

4. **`findings`**
   - `finding_id` (TEXT PRIMARY KEY)
   - `assessment_id` (TEXT REFERENCES assessments(id) ON DELETE CASCADE)
   - `asset_id` (TEXT)
   - `module`, `category`, `title`, `description`, `severity`, `confidence`, `risk_score`
   - `cve_id`, `cvss_score`, `evidence_ids_json`, `remediation`, `status`
   - `target`, `host`, `port`, `protocol`, `evidence_text`, `references_json`, `metadata_json`, `created_at`

5. **`evidence`**
   - `id` (TEXT PRIMARY KEY)
   - `assessment_id` (TEXT REFERENCES assessments(id) ON DELETE CASCADE)
   - `asset_id` (TEXT)
   - `finding_id` (TEXT)
   - `module`, `evidence_type`, `source`, `description`, `data`, `timestamp`, `metadata_json`

6. **`vulnerabilities`**
   - `cve_id` (TEXT PRIMARY KEY)
   - `title`, `description`, `severity`, `cvss_score`, `cwe_id`, `references_json`

7. **`remediations`**
   - `remediation_id` (TEXT PRIMARY KEY)
   - `finding_id` (TEXT REFERENCES findings(finding_id) ON DELETE CASCADE)
   - `assessment_id` (TEXT)
   - `recommendation`, `priority`, `verification_method`, `status`, `created_at`

8. **`verification_results`**
   - `verification_id` (TEXT PRIMARY KEY)
   - `finding_id` (TEXT REFERENCES findings(finding_id) ON DELETE CASCADE)
   - `assessment_id` (TEXT)
   - `verified_at`, `status`, `details`, `verifier`

9. **`assessment_modules`**
   - `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
   - `assessment_id` (TEXT REFERENCES assessments(id) ON DELETE CASCADE)
   - `module_name`, `status`, `started_at`, `completed_at`, `error_message`

### 4.2 Legacy Compatibility Tables
- **`scan_results`**: Preserved for Part 1 legacy tests and callers. Automatically synchronized when `save_network_result` is called.
- **`vulnerability_findings`**: Preserved for Part 2 legacy tests and callers. Automatically synchronized when `save_finding` is called.

### 4.3 Performance Indexes
- `idx_findings_assessment` on `findings(assessment_id)`
- `idx_findings_asset` on `findings(asset_id)`
- `idx_evidence_assessment` on `evidence(assessment_id)`
- `idx_evidence_finding` on `evidence(finding_id)`
- `idx_services_asset` on `services(asset_id)`
- `idx_services_assessment` on `services(assessment_id)`
- `idx_assets_assessment` on `assets(assessment_id)`
- `idx_remediations_finding` on `remediations(finding_id)`
- `idx_remediations_assessment` on `remediations(assessment_id)`
- `idx_verification_finding` on `verification_results(finding_id)`
- `idx_assessment_modules_asm` on `assessment_modules(assessment_id)`

---

## 5. Persistence Flow & Repository Layer

To separate SQL operations from scanning and assessment logic, the persistence layer utilizes dedicated lightweight repositories under `core/repositories/`:

- `AssessmentRepository`: Handles assessment state transitions, history, and module run logs.
- `AssetRepository`: Handles asset inventory, port services, and scan results.
- `FindingRepository`: Handles standardized finding persistence with `ON CONFLICT DO UPDATE` semantics.
- `EvidenceRepository`: Handles empirical technical evidence records.
- `RemediationRepository`: Handles prioritized remediation actions.
- `VulnerabilityRepository`: Handles CVE catalog lookup and curation.

`PersistenceManager` (`core/persistence.py`) serves as the single facade coordinating these repositories. Modules and adapters interact exclusively through `PersistenceManager` and never execute raw SQL statements directly.

---

## 6. Adapter Flow & Standardization

All domain adapters implement `BaseAdapter` (`core/interfaces.py`):
```python
class BaseAdapter(ABC):
    def name(self) -> str: ...
    def is_available(self) -> bool: ...
    def execute(self, **kwargs) -> Dict[str, Any]: ...
    def run(self, target: str, context: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]: ...
```

Adapters return a predictable result structure:
```json
{
    "status": "success | error",
    "target": "127.0.0.1",
    "assets": [...],
    "findings": [...],
    "evidence": [...],
    "errors": [],
    "summary": {...},
    "reports": {...},
    "metadata": {...}
}
```

### Decoupling Guarantee:
- Adapters do not open their own direct `sqlite3` database connections.
- Adapters do not close shared database connections in `finally` blocks.
- When run within `AssessmentManager`, persistence is managed centrally.
- Standalone execution is supported by passing an optional `persistence` manager.

---

## 7. Error Handling & Fault Tolerance

SurakshaNetra treats multi-domain security assessments as fault-tolerant workflows:

1. **Target Validation Guard**: Invalid targets or port ranges fail immediately at the boundary with `status="FAILED"`, logging actionable validation error details without executing probes.
2. **Graceful Partial Failure**: If one module raises an unhandled exception or encounters an unavailable device (e.g., no Wi-Fi interface or Android device offline), the failure is recorded in `assessment_modules` and `assessment.summary`. Succeeded modules are preserved, and the assessment completes with `status="PARTIAL"`.
3. **Foreign Key Integrity**: Repositories use `ON CONFLICT DO UPDATE` to prevent cascaded row deletion and automatically instantiate stub records when entities are evaluated in standalone test harnesses.

---

## 8. Extension Points for Future Phases

The standardized architecture provides clean hooks for subsequent phases:
- **Phase 2 (FastAPI REST API)**: `AssessmentManager` can be directly wrapped by asynchronous endpoints, returning `assessment.to_dict()` and querying `manager.get_assessment_history()`.
- **Phase 3 (WebSockets)**: `assessment_modules` execution hooks allow streaming real-time stage updates to UI clients.
- **Phase 4 (Web Dashboard)**: REST and report endpoints consume the unified database without schema modifications.
