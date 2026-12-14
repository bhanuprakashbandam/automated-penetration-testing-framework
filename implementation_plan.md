# Phase 1 Implementation Plan: Core Architecture & SQLite Persistence Layer Standardization

This plan establishes a clean, unified, and consistent foundation for **SurakshaNetra – Unified Security Assessment Framework** without rewriting existing working functionality or redesigning the project.

---

## 1. Current Architecture & Identified Architectural Debt

Based on thorough codebase inspection:
1. **Direct Database Coupling**:
   - `core/adapters/vulnerability_adapter.py`, `core/adapters/wifi_adapter.py`, and `core/adapters/mobile_adapter.py` directly instantiate `modules.network_recon.database.Database` and call database methods, closing the connection in `finally` blocks.
   - `core/persistence.py` imports `from modules.network_recon.database import Database`, causing an architectural inversion where `core` depends on a specific module (`network_recon`).
2. **Inconsistent Core Models**:
   - `Finding` lacks `finding_id` alias, `asset_id`, `confidence`, optional `cvss_score` (currently mixed or absent), `evidence_ids` list, `status`, and `created_at`.
   - `Evidence` lacks `evidence_id` alias, `asset_id`, `module`, and explicit `type` / `raw_value` / `structured_value`.
   - `Assessment` lacks `assessment_id` alias, `scope`, explicit `modules` list, `asset_count`, `finding_count`, `overall_risk`, and standard statuses (`PENDING`, `RUNNING`, `COMPLETED`, `PARTIAL`, `FAILED`).
   - `Remediation` is currently only generated as text inside recommendations without a standardized entity structure (`remediation_id`, `finding_id`, `recommendation`, `priority`, `verification_method`, `status`).
3. **Database Schema Gaps**:
   - Current database (`database/pentest.db`) has 4 tables: `scan_results`, `vulnerability_findings`, `assessments`, `evidence`.
   - Required standard tables missing: `assets`, `services`, `findings`, `vulnerabilities`, `remediations`, `verification_results`, `assessment_modules`.
4. **Adapter Inconsistencies**:
   - Network adapter returns recon dictionary; Vulnerability adapter returns findings dicts; Web adapter returns raw dict; WiFi/Mobile adapters return multi-key dicts and manage DB connections internally.

---

## User Review Required

> [!IMPORTANT]
> **Backward Compatibility Guarantee**: Existing databases (like `database/pentest.db` which contains 64 scan results, 65 findings, 4 assessments, and 64 evidence items) and legacy tests calling `Database` or accessing legacy table names (`scan_results`, `vulnerability_findings`) will be preserved. The new SQLite schema introduces safe migrations and backward-compatible views/sync so no existing data is deleted.

> [!NOTE]
> **CVSS vs. SurakshaNetra Risk Score**: We will strictly enforce separation:
> - `cvss_score`: Nullable float representing external standard CVSS (None when not matched/unavailable; never fabricated).
> - `risk_score`: SurakshaNetra's contextual risk score (0.0 to 10.0 calculated by `RiskScore`).

---

## Proposed Changes

### Component 1: Core Domain Models

Standardize data models with property aliases for existing field names to ensure 100% backward compatibility with existing tests, report generators, and module analyzers.

#### [MODIFY] [core/finding.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/finding.py)
- Support fields:
  - `finding_id` (with `id` alias/property)
  - `assessment_id`
  - `asset_id` (optional, links to Asset)
  - `module`
  - `title`
  - `description`
  - `severity` ("Info", "Low", "Medium", "High", "Critical")
  - `confidence` ("Confirmed", "High", "Medium", "Low", "Tentative")
  - `risk_score` (SurakshaNetra contextual risk score)
  - `cve_id` (optional str)
  - `cvss_score` (optional float, default `None`)
  - `evidence_ids` (List[str], links to Evidence items)
  - `remediation` (recommendation text or link)
  - `status` ("open", "verified", "mitigated", "accepted")
  - `created_at` (with `timestamp` alias)
  - Retain legacy helper fields (`host`, `port`, `protocol`, `category`, `evidence`, `references`, `metadata`) for seamless compatibility.
- Implement robust `to_dict()` and `from_dict()`.

#### [MODIFY] [core/evidence.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/evidence.py)
- Support fields:
  - `evidence_id` (with `id` alias)
  - `assessment_id`
  - `asset_id` (optional str)
  - `finding_id` (optional str)
  - `module` (e.g. "network_recon", "vulnerability_assessment", "wifi_assessment", "mobile_assessment")
  - `type` (with `evidence_type` alias)
  - `source` (e.g. "tcp_syn_connect", "banner_grabber", "http_headers", "cve_matcher")
  - `description`
  - `raw_value` (raw string observation; aliases `data`)
  - `structured_value` (dict/json object for complex observations; aliases `metadata`)
  - `timestamp`
- Implement robust `to_dict()` and `from_dict()`.

#### [MODIFY] [core/assessment.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/assessment.py)
- Support fields:
  - `assessment_id` (with `id` alias)
  - `target`
  - `scope` (List[str] or str)
  - `status` (`PENDING`, `RUNNING`, `COMPLETED`, `PARTIAL`, `FAILED`)
  - `started_at`
  - `completed_at`
  - `modules` (List[str])
  - `duration_seconds`
  - `asset_count` (property / field)
  - `finding_count` (property / field)
  - `overall_risk` (property / field)
  - `error` / `error_info` (in summary and explicit attribute)
- Retain `assets`, `findings`, `evidence`, `summary`, `risk_summary`, `recommendations`, `reports`.
- Enhance lifecycle methods: `start()`, `complete(status="COMPLETED")`, `fail(error_message)`.

#### [MODIFY] [core/remediation.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/remediation.py)
- Define a standardized `Remediation` dataclass:
  - `remediation_id`
  - `finding_id`
  - `recommendation`
  - `priority` ("Immediate Action (P1)", "Short-term Hardening (P2)", "Hygiene & Best Practice (P3)", "Informational (P4)")
  - `verification_method`
  - `status` ("open", "in_progress", "resolved")
  - `created_at`
- Update `RemediationEngine.generate_recommendations()` to return structured dicts and `Remediation` entities without altering the prioritization algorithm.

---

### Component 2: Central SQLite Database & Schema Standardization

#### [NEW] [database/schema.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/database/schema.py)
- Establish canonical SQLite DDL for all 9 tables:
  1. `assessments` (id, target, scope, status, started_at, completed_at, duration_seconds, total_assets, total_findings, max_risk_score, overall_risk_level, summary_json, risk_summary_json, error_info, created_at)
  2. `assets` (asset_id PRIMARY KEY, assessment_id, target, host, ip_address, hostname, mac_address, operating_system, status, created_at, FOREIGN KEY -> assessments)
  3. `services` (service_id PRIMARY KEY, asset_id, assessment_id, port, protocol, service_name, product, version, banner, state, FOREIGN KEY -> assets)
  4. `findings` (finding_id PRIMARY KEY, assessment_id, asset_id, module, category, title, description, severity, confidence, risk_score, cve_id, cvss_score, evidence_ids_json, remediation, status, created_at, metadata_json, FOREIGN KEY -> assessments)
  5. `evidence` (evidence_id PRIMARY KEY, assessment_id, asset_id, finding_id, module, evidence_type, source, description, raw_value, structured_value_json, timestamp, FOREIGN KEY -> assessments)
  6. `vulnerabilities` (cve_id PRIMARY KEY, title, description, severity, cvss_score, cwe_id, references_json)
  7. `remediations` (remediation_id PRIMARY KEY, finding_id, assessment_id, recommendation, priority, verification_method, status, created_at, FOREIGN KEY -> findings)
  8. `verification_results` (verification_id PRIMARY KEY, finding_id, assessment_id, verified_at, status, details, verifier, FOREIGN KEY -> findings)
  9. `assessment_modules` (id INTEGER PRIMARY KEY AUTOINCREMENT, assessment_id, module_name, status, started_at, completed_at, error_message, FOREIGN KEY -> assessments)
- Create indexes:
  - `idx_findings_assessment` on `findings(assessment_id)`
  - `idx_findings_asset` on `findings(asset_id)`
  - `idx_evidence_assessment` on `evidence(assessment_id)`
  - `idx_evidence_finding` on `evidence(finding_id)`
  - `idx_services_asset` on `services(asset_id)`
  - `idx_remediations_finding` on `remediations(finding_id)`
  - `idx_assessment_modules_asm` on `assessment_modules(assessment_id)`
- Safe migration strategy:
  - If existing tables `scan_results` and `vulnerability_findings` exist, keep them intact and create views or synchronization logic so legacy code and tests querying them continue to work seamlessly.

#### [NEW] [database/connection.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/database/connection.py)
- Thread-safe / reconnecting SQLite connection manager supporting custom database path and default `Config.DATABASE_FILE`.

---

### Component 3: Lightweight Repository Layer

Create dedicated, clean repositories under `core/repositories/` to separate domain/assessment logic from raw SQL operations:

#### [NEW] [core/repositories/__init__.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/__init__.py)
#### [NEW] [core/repositories/assessment_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/assessment_repository.py)
- Methods: `save(assessment)`, `get_by_id(assessment_id)`, `get_history(target=None)`, `update_status(assessment_id, status, error=None)`, `save_module_run(module_data)`.
#### [NEW] [core/repositories/asset_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/asset_repository.py)
- Methods: `save_asset(asset)`, `save_service(service)`, `get_by_target(target)`, `get_by_assessment(assessment_id)`.
#### [NEW] [core/repositories/finding_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/finding_repository.py)
- Methods: `save(finding)`, `save_many(findings)`, `get_by_id(finding_id)`, `get_by_target(target)`, `get_by_assessment(assessment_id)`, `get_all()`.
#### [NEW] [core/repositories/evidence_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/evidence_repository.py)
- Methods: `save(evidence)`, `save_many(evidence_list)`, `get_by_id(evidence_id)`, `get_by_assessment(assessment_id)`, `get_by_finding(finding_id)`.
#### [NEW] [core/repositories/remediation_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/remediation_repository.py)
- Methods: `save(remediation)`, `save_many(remediations)`, `get_by_finding(finding_id)`, `get_by_assessment(assessment_id)`.
#### [NEW] [core/repositories/vulnerability_repository.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/repositories/vulnerability_repository.py)
- Methods: `save(vuln)`, `get_by_cve(cve_id)`.

---

### Component 4: Persistence Layer Standardization & Decoupling

#### [MODIFY] [core/persistence.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/persistence.py)
- Refactor `PersistenceManager` to use the central repository layer and connection manager instead of importing from `modules.network_recon.database`.
- Expose all existing methods:
  - `save_network_result(target, result)` (saves to both legacy `scan_results` and normalized `assets`/`services`)
  - `get_network_results(target)`
  - `save_finding(finding)` (saves to `findings` and `vulnerability_findings`)
  - `get_findings(target)`
  - `get_all_findings()`
  - `save_assessment(assessment)`
  - `get_assessment(assessment_id)`
  - `get_assessment_history(target=None)`
  - `save_evidence(evidence_item)`
  - `get_evidence(assessment_id)`
  - `get_evidence_for_finding(finding_id)`
  - `close()`
- Add new methods for full entity support:
  - `save_asset(asset)`, `save_service(service)`, `save_remediation(remediation)`, `record_module_execution(assessment_id, module_name, status, error=None)`.

#### [MODIFY] [modules/network_recon/database.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/modules/network_recon/database.py)
- Keep `Database` class in `modules/network_recon/database.py` as a wrapper delegating to `PersistenceManager` / connection manager, maintaining 100% backward compatibility for any existing code or tests that import it directly.

---

### Component 5: Adapter Standardization

Refactor adapters in `core/adapters/` so they:
1. Do not directly manipulate SQLite or close connections.
2. Return a standardized dictionary structure:
   ```python
   {
       "status": "success" | "error",
       "target": target,
       "assets": [...],
       "findings": [...],
       "evidence": [...],
       "reports": {...},
       "summary": {...},
       "error": Optional[str],
       "metadata": {...}
   }
   ```

#### [MODIFY] [core/adapters/network_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/network_adapter.py)
- Standardize return structure while retaining backward-compatible properties (`results`, `total_open_ports`).
#### [MODIFY] [core/adapters/vulnerability_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/vulnerability_adapter.py)
- Remove direct `Database` instantiation/closing. Accept optional `persistence` parameter or return finding objects for `AssessmentManager` to persist.
#### [MODIFY] [core/adapters/wifi_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/wifi_adapter.py)
- Remove direct `Database` instantiation/closing. Return findings and evidence cleanly; persistence managed centrally.
#### [MODIFY] [core/adapters/mobile_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/mobile_adapter.py)
- Remove direct `Database` instantiation/closing. Return findings and evidence cleanly; persistence managed centrally.
#### [MODIFY] [core/adapters/web_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/web_adapter.py)
- Expose standard keys (`findings`, `evidence`, `assets`).
#### [MODIFY] [core/adapters/password_adapter.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/adapters/password_adapter.py)
- Expose standard keys (`findings`, `evidence`, `assets`).

---

### Component 6: AssessmentManager Lifecycle Orchestration

#### [MODIFY] [core/assessment_manager.py](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/core/assessment_manager.py)
- Improve orchestration pipeline:
  1. Initialize Assessment (status: `PENDING`).
  2. Validate target and scope. Set status to `RUNNING`.
  3. Execute registered / requested modules. Track start/completion in `assessment_modules` table.
  4. Collect assets, services, evidence, and findings from each module.
  5. Correlate technical evidence with findings.
  6. Compute risk summary using `RiskSummaryCalculator` (SurakshaNetra contextual risk score; preserve null CVSS).
  7. Generate and persist structured `Remediation` items via `RemediationEngine`.
  8. Save all entities centrally via `self.persistence`:
     - Assessment record
     - Discovered assets and services
     - Observable evidence
     - Validated findings
     - Prioritized remediations
  9. Graceful partial failure handling:
     - If one module fails (e.g. Wi-Fi has no interface or vuln check fails), record module error, but continue assessment.
     - If at least one module succeeded: set assessment status to `PARTIAL`.
     - If all modules failed: set status to `FAILED`.
     - If all succeeded: set status to `COMPLETED`.
  10. Generate Unified Reports (JSON, CSV, HTML).

---

### Component 7: Documentation

#### [NEW] [docs/ARCHITECTURE.md](file:///c:/Users/Bhanuprakash/OneDrive/Documents/pentest-framework/docs/ARCHITECTURE.md)
Document:
1. Current architecture & design philosophy
2. Assessment pipeline flow
3. Core domain entities (`Assessment`, `Finding`, `Evidence`, `Remediation`, `Asset`, `Service`)
4. SQLite schema design (all 9 tables, relations, indexes)
5. Central persistence flow (`AssessmentManager` -> `PersistenceManager` -> `Repositories` -> SQLite)
6. Adapter interface rules & standardized outputs
7. Module integration guidelines
8. Partial failure and error handling semantics
9. Future extension points for Phase 2+

---

## Verification Plan

### Automated Tests
1. **Existing Test Suite**:
   Run `pytest` to guarantee all 120 existing tests pass without regression.
2. **New Core Architecture Tests**:
   - `tests/test_standardized_models.py`:
     - Test `Finding` with all fields (`finding_id`, `cvss_score=None`, `confidence`, `evidence_ids`, `status`, `created_at`, aliases).
     - Test `Evidence` with all fields (`evidence_id`, `raw_value`, `structured_value`, `asset_id`, `module`, `type`).
     - Test `Assessment` with all fields (`assessment_id`, `scope`, `modules`, `asset_count`, `finding_count`, `overall_risk`, statuses `PENDING`, `RUNNING`, `COMPLETED`, `PARTIAL`, `FAILED`).
     - Test `Remediation` model and prioritization.
   - `tests/test_database_standardization.py`:
     - Test creation of all 9 tables in a temporary database.
     - Test foreign keys, indexes, and duplicate-safe persistence.
     - Test backwards compatibility with legacy `scan_results` and `vulnerability_findings`.
   - `tests/test_repositories.py`:
     - Test CRUD on each repository: `AssessmentRepository`, `AssetRepository`, `FindingRepository`, `EvidenceRepository`, `RemediationRepository`.
   - `tests/test_partial_failure.py`:
     - Test assessment behavior when one module raises an exception: verify status is `PARTIAL`, module error is tracked in `assessment_modules`, and succeeding modules persist findings.
   - `tests/test_adapter_decoupling.py`:
     - Verify adapters do not directly open/close standalone database connections when driven by AssessmentManager.

### Local Lab Validation (127.0.0.1)
Run end-to-end integration scan against `127.0.0.1`:
```powershell
python app.py -t 127.0.0.1 -p 80-85 --complete
```
Verify:
1. Target validated.
2. Network module executes safely without exploits.
3. Assets & services ingested.
4. Technical evidence collected.
5. Findings generated and correlated with evidence.
6. Contextual risk score and prioritized remediations generated.
7. Assessment, assets, services, evidence, findings, and remediations persisted to SQLite `database/pentest.db`.
8. JSON, CSV, and HTML reports generated in `reports/`.
