from typing import List, Dict, Any, Tuple, Optional
from core.finding import Finding
from core.evidence import Evidence
from modules.vulnerability_assessment.risk_score import RiskScore
from .models import MobileDevice, MobileApp
from .permission_analyzer import PermissionAnalyzer



class MobileSecurityAnalyzer:
    """
    Synthesizes Android device properties, firmware security indicators, and application
    permissions to identify configuration weaknesses, exposure risks, and legacy software.
    Strictly defensive and non-intrusive.
    """

    def __init__(self, perm_analyzer: Optional[PermissionAnalyzer] = None):
        self.risk_scorer = RiskScore()
        self.perm_analyzer = perm_analyzer or PermissionAnalyzer()

    def analyze(
        self,
        device: MobileDevice,
        apps: List[MobileApp],
        target_scope: str = "Local Android Device"
    ) -> Tuple[List[Finding], List[Evidence]]:
        """
        Executes complete mobile security posture analysis on the device and installed applications.
        Returns a tuple of (findings, evidence_items).
        """
        findings: List[Finding] = []
        evidence_items: List[Evidence] = []

        device_id = device.device_id
        sec = device.security

        # -------------------------------------------------------------
        # Baseline Device Evidence Records
        # -------------------------------------------------------------
        evid_dev = Evidence(
            evidence_type="mobile_device_profile",
            source="adb_device_inspection",
            description=f"Android Device: {device.manufacturer} {device.model} (Android {device.android_version}, SDK {device.sdk_version or 'N/A'})",
            data=(
                f"Device ID: {device.device_id} | Model: {device.manufacturer} {device.model} | "
                f"OS: Android {device.android_version} (SDK {device.sdk_version}) | "
                f"Patch: {sec.security_patch_level} | Encryption: {sec.storage_encryption} | "
                f"Verified Boot: {sec.verified_boot_state} | SELinux: {sec.selinux_mode}"
            ),
            metadata={
                "device_id": device.device_id,
                "model": device.model,
                "android_version": device.android_version,
                "sdk_version": device.sdk_version,
                "security_patch": sec.security_patch_level
            }
        )
        evidence_items.append(evid_dev)

        # -------------------------------------------------------------
        # Check 1: Unauthorized ADB State
        # -------------------------------------------------------------
        if device.state == "unauthorized":
            f_unauth = Finding(
                target=target_scope,
                host=device_id,
                port=5555,
                protocol="adb",
                module="mobile_assessment",
                category="Device Access Control",
                title=f"ADB Device State Unauthorized ({device_id})",
                description=(
                    f"The attached Android device '{device_id}' has not authorized the host workstation's ADB RSA key. "
                    "In-depth security posture, package inventory, and permission auditing cannot be completed until the user authorizes the connection on the device screen."
                ),
                severity="Low",
                risk_score=2.0,
                evidence=f"Device ID: {device_id}, State: unauthorized",
                remediation="Unlock the device display and confirm the 'Allow USB Debugging' prompt with this computer's RSA key fingerprint.",
                references=["Android Developer USB Debugging Authorization Documentation"],
                metadata={"device_id": device_id, "state": "unauthorized"}
            )
            findings.append(f_unauth)
            return findings, evidence_items

        # -------------------------------------------------------------
        # Check 2: Outdated Android Security Patch Level
        # -------------------------------------------------------------
        if sec.is_patch_outdated:
            score = self.risk_scorer.calculate(severity="High", base_override=7.5)
            f_patch = Finding(
                target=target_scope,
                host=device_id,
                port=0,
                protocol="android",
                module="mobile_assessment",
                category="Firmware & Patch Management",
                title=f"Outdated Android Security Patch Level ({sec.security_patch_level})",
                description=(
                    f"The device firmware security patch level is dated '{sec.security_patch_level}' "
                    f"({sec.patch_age_months} months old). Devices with outdated patch levels remain susceptible "
                    "to known Android Framework, MediaServer, System, and Kernel vulnerabilities disclosed in monthly Google Security Bulletins."
                ),
                severity="High",
                risk_score=score,
                evidence=f"Property 'ro.build.version.security_patch' = '{sec.security_patch_level}', Age: ~{sec.patch_age_months} months",
                remediation="Check for and apply vendor Over-The-Air (OTA) system security updates (Settings -> System -> System update).",
                references=[
                    "Google Android Security Bulletins (source.android.com/security/bulletin)",
                    "NIST SP 800-124: Guidelines for Managing the Security of Mobile Devices"
                ],
                metadata={"security_patch": sec.security_patch_level, "age_months": sec.patch_age_months}
            )
            findings.append(f_patch)

        # -------------------------------------------------------------
        # Check 3: Active USB Debugging Interface
        # -------------------------------------------------------------
        if sec.usb_debugging_enabled and device.state == "device":
            score = self.risk_scorer.calculate(severity="Low", base_override=2.5)
            f_adb = Finding(
                target=target_scope,
                host=device_id,
                port=5555,
                protocol="adb",
                module="mobile_assessment",
                category="Configuration Review",
                title=f"Active USB Debugging Configuration ({device_id})",
                description=(
                    f"USB debugging (ADB) interface is enabled on device '{device_id}'. "
                    "Communicating via ADB requires a physical USB/network connection and explicit cryptographic RSA "
                    "host authorization confirmed on the device screen. When assessment or development is complete, "
                    "USB debugging should be disabled in Developer Options to prevent unauthorized physical workstation interaction."
                ),
                severity="Low",
                risk_score=score,
                evidence=f"Active ADB connection established with serial '{device_id}'. adbd daemon is running with RSA authorization.",
                remediation="Disable USB debugging when not conducting authorized security testing (Settings -> Developer options -> USB debugging).",
                references=[
                    "OWASP Mobile Top 10 - M8: Security Misconfiguration",
                    "Android Developer Options Hardening Guide"
                ],
                metadata={"device_id": device_id, "usb_debugging": True}
            )
            findings.append(f_adb)

        # -------------------------------------------------------------
        # Check 4: Storage Encryption Status
        # -------------------------------------------------------------
        if not sec.is_encrypted and sec.storage_encryption != "Unknown":
            score = self.risk_scorer.calculate(severity="High", base_override=8.0)
            f_enc = Finding(
                target=target_scope,
                host=device_id,
                port=0,
                protocol="android",
                module="mobile_assessment",
                category="Data Protection & Cryptography",
                title=f"Device Storage Encryption Inactive or Unconfirmed ({sec.storage_encryption})",
                description=(
                    f"Device storage encryption status is '{sec.storage_encryption}'. Without active file-based "
                    "or full-disk encryption, local device storage can be accessed directly if physical hardware is acquired."
                ),
                severity="High",
                risk_score=score,
                evidence=f"Property 'ro.crypto.state' = '{sec.storage_encryption}'",
                remediation="Enable hardware-backed device encryption in Settings -> Security -> Encryption & credentials.",
                references=[
                    "Android Source: File-Based Encryption Architecture",
                    "NIST SP 800-124 Section 4.2"
                ],
                metadata={"crypto_state": sec.storage_encryption}
            )
            findings.append(f_enc)

        # -------------------------------------------------------------
        # Check 5: Tampered / Unlocked Verified Boot State
        # -------------------------------------------------------------
        vboot_norm = sec.verified_boot_state.lower()
        if vboot_norm in ("orange", "yellow", "red"):
            score = self.risk_scorer.calculate(severity="High", base_override=8.5)
            f_boot = Finding(
                target=target_scope,
                host=device_id,
                port=0,
                protocol="android",
                module="mobile_assessment",
                category="System Integrity & Verified Boot",
                title=f"Unlocked Bootloader / Modified Verified Boot State ({sec.verified_boot_state})",
                description=(
                    f"Android Verified Boot state is '{sec.verified_boot_state}' (Orange=Unlocked, Yellow=Custom Key, Red=Corrupted). "
                    "An unlocked bootloader disables kernel signature verification, allowing unauthorized rootkits or unsigned kernel modifications."
                ),
                severity="High",
                risk_score=score,
                evidence=f"Property 'ro.boot.verifiedbootstate' = '{sec.verified_boot_state}'",
                remediation="Restore factory OEM firmware and re-lock the bootloader using fastboot to reinstate hardware-backed integrity verification.",
                references=["Android Verified Boot (AVB) 2.0 Security Specification"],
                metadata={"verified_boot_state": sec.verified_boot_state}
            )
            findings.append(f_boot)

        # -------------------------------------------------------------
        # Check 6: SELinux Permissive / Disabled Mode
        # -------------------------------------------------------------
        if not sec.is_selinux_enforcing and sec.selinux_mode.lower() in ("permissive", "disabled"):
            score = self.risk_scorer.calculate(severity="Critical", base_override=9.5)
            f_selinux = Finding(
                target=target_scope,
                host=device_id,
                port=0,
                protocol="android",
                module="mobile_assessment",
                category="Access Control & Kernel Hardening",
                title=f"SELinux Running in Insecure Mode ({sec.selinux_mode})",
                description=(
                    f"SELinux is currently configured as '{sec.selinux_mode}' rather than 'Enforcing'. "
                    "Disabling SELinux removes mandatory access control boundaries between untrusted applications and privileged system daemons."
                ),
                severity="Critical",
                risk_score=score,
                evidence=f"Output of 'getenforce' = '{sec.selinux_mode}'",
                remediation="Re-enable SELinux Enforcing mode. Avoid rooted custom firmware that permanently forces Permissive kernel policies.",
                references=["Android SELinux Architecture (source.android.com/security/selinux)"],
                metadata={"selinux_mode": sec.selinux_mode}
            )
            findings.append(f_selinux)

        # -------------------------------------------------------------
        # Check 7: Application Permission & Capability Audit
        # -------------------------------------------------------------
        known_store_installers = {
            "com.android.vending",
            "com.google.android.feedback",
            "com.sec.android.app.samsungapps",
            "com.huawei.appmarket",
            "com.amazon.venezia",
            "com.xiaomi.mipicks"
        }

        for app in apps:
            if app.is_system_app:
                continue

            # Only flag broad permissions if genuinely excessive (>=12) or unsanctioned sideload with >=8 dangerous permissions
            is_store_app = app.installer in known_store_installers
            dang_count = len(app.dangerous_permissions)

            if dang_count >= 12 or (dang_count >= 8 and not is_store_app):
                score = self.risk_scorer.calculate(severity="Low", base_override=2.0)
                f_app_perm = Finding(
                    target=target_scope,
                    host=app.package_name,
                    port=0,
                    protocol="android_app",
                    module="mobile_assessment",
                    category="Application Capability Review",
                    title=f"Broad Declared Runtime Permissions: {app.package_name}",
                    description=(
                        f"Third-party package '{app.package_name}' declares {dang_count} dangerous runtime permissions "
                        f"(Installer: '{app.installer}'): {', '.join(app.dangerous_permissions[:6])}{'...' if dang_count > 6 else ''}. "
                        "Declared permissions define capabilities that require user approval; verify that requested capabilities adhere to the principle of least privilege."
                    ),
                    severity="Low",
                    risk_score=score,
                    evidence=f"Package: {app.package_name}, Target SDK: {app.target_sdk or 'N/A'}, Installer: {app.installer}, Declared Dangerous Permissions: {', '.join(app.dangerous_permissions)}",
                    remediation="Review runtime permissions granted to this application in Settings -> Apps -> App permissions.",
                    references=["Android App Permissions Best Practices (developer.android.com)"],
                    metadata={"package_name": app.package_name, "dangerous_count": dang_count, "installer": app.installer}
                )
                findings.append(f_app_perm)

            # Check for sensitive combinations via PermissionAnalyzer
            _, _, combinations = self.perm_analyzer.analyze_app_permissions(app.declared_permissions)
            for combo in combinations:
                combo_type = combo["type"]

                if combo_type == "ACCESSIBILITY_OVERLAY_CAPABILITY":
                    sev = "Medium"
                    score = self.risk_scorer.calculate(severity="Medium", base_override=5.5)
                elif combo_type in ("SMS_OVERLAY_CAPABILITY", "BACKGROUND_LOCATION_CAPABILITY"):
                    sev = "Low"
                    score = self.risk_scorer.calculate(severity="Low", base_override=2.5)
                else:  # PACKAGE_INSTALL_CAPABILITY or informational observations
                    sev = "Info"
                    score = self.risk_scorer.calculate(severity="Informational", base_override=0.0)

                f_combo = Finding(
                    target=target_scope,
                    host=app.package_name,
                    port=0,
                    protocol="android_app",
                    module="mobile_assessment",
                    category="Application Capability Observation",
                    title=f"{combo['title']}: {app.package_name}",
                    description=(
                        f"Package '{app.package_name}' declares specific functional capabilities: {combo['desc']}"
                    ),
                    severity=sev,
                    risk_score=score,
                    evidence=f"Package: {app.package_name}, Indicator: {combo_type}, Declared Permissions: {', '.join(app.dangerous_permissions if app.dangerous_permissions else app.declared_permissions[:4])}",
                    remediation="Confirm that declared capabilities align with intended application functionality.",
                    references=["Android Security Hardening Guidelines for Application Permissions"],
                    metadata={"package_name": app.package_name, "combo_type": combo_type}
                )
                findings.append(f_combo)

        return findings, evidence_items

