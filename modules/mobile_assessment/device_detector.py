from datetime import datetime
from typing import List, Dict, Any, Optional
from modules.network_recon.logger import Logger
from .adb_client import ADBClient
from .models import MobileDevice, MobileSecurityInfo


class DeviceDetector:
    """
    Discovers, enumerates, and evaluates hardware, OS platform, and firmware security
    attributes of attached Android devices.
    """

    def __init__(self, adb_client: Optional[ADBClient] = None):
        self.adb = adb_client or ADBClient()
        self.logger = Logger()

    def detect_devices(self) -> List[MobileDevice]:
        """
        Enumerates all attached Android devices and gathers safe system properties.
        """
        raw_devices = self.adb.list_devices()
        devices: List[MobileDevice] = []

        for raw in raw_devices:
            serial = raw.get("serial", "Unknown")
            state = raw.get("state", "disconnected").lower()
            model_hint = raw.get("model", "Unknown")

            # Handle unauthorized, offline, or restricted devices gracefully
            if state != "device":
                sec_info = MobileSecurityInfo(
                    security_patch_level="Unknown",
                    adb_authorization_state=state,
                    storage_encryption="Unknown",
                    verified_boot_state="Unknown"
                )
                dev = MobileDevice(
                    device_id=serial,
                    model=model_hint if model_hint != "Unknown" else "Android Device",
                    state=state,
                    security=sec_info
                )
                devices.append(dev)
                continue

            # For authorized devices in 'device' state, safely gather properties
            dev = self.inspect_authorized_device(serial, model_hint=model_hint)
            devices.append(dev)

        return devices

    def inspect_authorized_device(self, serial: str, model_hint: str = "Unknown") -> MobileDevice:
        """
        Gathers safe system properties and security parameters from an authorized Android device.
        """
        props = self.adb.get_all_properties(device_id=serial)

        manufacturer = props.get("ro.product.manufacturer") or props.get("ro.product.brand") or "Unknown"
        model = props.get("ro.product.model") or model_hint
        market_name = props.get("ro.product.name") or model
        android_ver = props.get("ro.build.version.release") or "Unknown"

        sdk_ver = None
        if "ro.build.version.sdk" in props and props["ro.build.version.sdk"].isdigit():
            sdk_ver = int(props["ro.build.version.sdk"])

        build_no = props.get("ro.build.display.id") or props.get("ro.build.id") or "Unknown"
        build_fp = props.get("ro.build.fingerprint") or "Unknown"
        cpu_abi = props.get("ro.product.cpu.abi") or "Unknown"

        # Security attributes
        patch_level = props.get("ro.build.version.security_patch", "Unknown")
        is_outdated, patch_age_months = self._evaluate_patch_age(patch_level)

        # Storage Encryption
        crypto_state = props.get("ro.crypto.state", "").lower()
        vold_state = props.get("vold.decrypt", "").lower()
        if crypto_state in ("encrypted", "block", "file") or vold_state in ("0", ""):
            if crypto_state == "unencrypted":
                storage_enc = "unencrypted"
                is_enc = False
            elif crypto_state in ("encrypted", "block", "file"):
                storage_enc = f"encrypted ({crypto_state})"
                is_enc = True
            else:
                storage_enc = "encrypted"
                is_enc = True
        else:
            storage_enc = crypto_state if crypto_state else "Unknown"
            is_enc = False

        # Verified Boot state (green=locked, yellow=custom key, orange=unlocked bootloader, red=corrupted)
        vboot = props.get("ro.boot.verifiedbootstate", "Unknown").lower()

        # SELinux mode via getenforce
        selinux_res = self.adb.execute_safe_shell(["getenforce"], device_id=serial)
        selinux_mode = selinux_res["stdout"].strip() if selinux_res["success"] and selinux_res["stdout"] else "Unknown"
        is_selinux_enf = selinux_mode.lower() == "enforcing"

        sec_info = MobileSecurityInfo(
            security_patch_level=patch_level,
            is_patch_outdated=is_outdated,
            patch_age_months=patch_age_months,
            usb_debugging_enabled=True,  # Active if communicating via ADB
            storage_encryption=storage_enc,
            is_encrypted=is_enc,
            verified_boot_state=vboot,
            selinux_mode=selinux_mode,
            is_selinux_enforcing=is_selinux_enf,
            adb_authorization_state="device"
        )

        return MobileDevice(
            device_id=serial,
            manufacturer=manufacturer,
            model=model,
            market_name=market_name,
            android_version=android_ver,
            sdk_version=sdk_ver,
            build_number=build_no,
            build_fingerprint=build_fp,
            cpu_abi=cpu_abi,
            state="device",
            security=sec_info
        )

    @classmethod
    def _evaluate_patch_age(cls, patch_str: str) -> tuple[bool, int]:
        """
        Determines whether a security patch string (YYYY-MM-DD) is older than 6 months.
        """
        if not patch_str or patch_str.lower() in ("unknown", "none"):
            return True, 0

        try:
            # Android patches are formatted as YYYY-MM-DD
            parts = patch_str.split("-")
            if len(parts) >= 2:
                year = int(parts[0])
                month = int(parts[1])
                day = int(parts[2]) if len(parts) > 2 else 1
                patch_date = datetime(year, month, day)

                now = datetime.now()
                diff_days = (now - patch_date).days
                age_months = max(0, diff_days // 30)

                # Flag as outdated if older than 180 days (6 months)
                return diff_days > 180, age_months
        except Exception:
            pass

        return False, 0
