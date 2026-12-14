from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional


@dataclass
class MobilePermission:
    """
    Structured representation of a declared Android application permission.
    """
    name: str = ""
    category: str = "General"  # Dangerous, Signature, Normal, Special
    is_dangerous: bool = False
    description: str = ""
    protection_level: str = "normal"

    def to_dict(self) -> Dict[str, Any]:
        """Convert MobilePermission to dictionary."""
        return {
            "name": self.name,
            "category": self.category,
            "is_dangerous": self.is_dangerous,
            "description": self.description,
            "protection_level": self.protection_level
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MobilePermission":
        """Construct MobilePermission from dictionary."""
        return cls(
            name=data.get("name", ""),
            category=data.get("category", "General"),
            is_dangerous=bool(data.get("is_dangerous", False)),
            description=data.get("description", ""),
            protection_level=data.get("protection_level", "normal")
        )


@dataclass
class MobileApp:
    """
    Structured representation of an installed Android package/application.
    Strictly collects metadata without accessing private application databases or files.
    """
    package_name: str = ""
    version_name: str = "Unknown"
    version_code: Optional[int] = None
    is_system_app: bool = False
    target_sdk: Optional[int] = None
    min_sdk: Optional[int] = None
    declared_permissions: List[str] = field(default_factory=list)
    dangerous_permissions: List[str] = field(default_factory=list)
    installer: str = "Unknown"
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert MobileApp to dictionary."""
        return {
            "package_name": self.package_name,
            "version_name": self.version_name,
            "version_code": self.version_code,
            "is_system_app": self.is_system_app,
            "target_sdk": self.target_sdk,
            "min_sdk": self.min_sdk,
            "declared_permissions": self.declared_permissions,
            "dangerous_permissions": self.dangerous_permissions,
            "installer": self.installer,
            "enabled": self.enabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MobileApp":
        """Construct MobileApp from dictionary."""
        return cls(
            package_name=data.get("package_name", ""),
            version_name=data.get("version_name", "Unknown"),
            version_code=int(data["version_code"]) if data.get("version_code") is not None else None,
            is_system_app=bool(data.get("is_system_app", False)),
            target_sdk=int(data["target_sdk"]) if data.get("target_sdk") is not None else None,
            min_sdk=int(data["min_sdk"]) if data.get("min_sdk") is not None else None,
            declared_permissions=data.get("declared_permissions", []),
            dangerous_permissions=data.get("dangerous_permissions", []),
            installer=data.get("installer", "Unknown"),
            enabled=bool(data.get("enabled", True))
        )


@dataclass
class MobileSecurityInfo:
    """
    Captures platform-level security properties and hardening indicators of an Android device.
    """
    security_patch_level: str = "Unknown"  # e.g., YYYY-MM-DD
    is_patch_outdated: bool = False
    patch_age_months: int = 0
    usb_debugging_enabled: bool = True
    storage_encryption: str = "Unknown"  # encrypted, unencrypted, unsupported, unknown
    is_encrypted: bool = False
    verified_boot_state: str = "Unknown"  # green (locked), yellow (custom key), orange (unlocked), red (corrupted), unknown
    selinux_mode: str = "Enforcing"  # Enforcing, Permissive, Disabled, Unknown
    is_selinux_enforcing: bool = True
    adb_authorization_state: str = "device"  # device, unauthorized, offline, unknown
    developer_options_enabled: Optional[bool] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert MobileSecurityInfo to dictionary."""
        return {
            "security_patch_level": self.security_patch_level,
            "is_patch_outdated": self.is_patch_outdated,
            "patch_age_months": self.patch_age_months,
            "usb_debugging_enabled": self.usb_debugging_enabled,
            "storage_encryption": self.storage_encryption,
            "is_encrypted": self.is_encrypted,
            "verified_boot_state": self.verified_boot_state,
            "selinux_mode": self.selinux_mode,
            "is_selinux_enforcing": self.is_selinux_enforcing,
            "adb_authorization_state": self.adb_authorization_state,
            "developer_options_enabled": self.developer_options_enabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MobileSecurityInfo":
        """Construct MobileSecurityInfo from dictionary."""
        return cls(
            security_patch_level=data.get("security_patch_level", "Unknown"),
            is_patch_outdated=bool(data.get("is_patch_outdated", False)),
            patch_age_months=int(data.get("patch_age_months", 0)),
            usb_debugging_enabled=bool(data.get("usb_debugging_enabled", True)),
            storage_encryption=data.get("storage_encryption", "Unknown"),
            is_encrypted=bool(data.get("is_encrypted", False)),
            verified_boot_state=data.get("verified_boot_state", "Unknown"),
            selinux_mode=data.get("selinux_mode", "Enforcing"),
            is_selinux_enforcing=bool(data.get("is_selinux_enforcing", True)),
            adb_authorization_state=data.get("adb_authorization_state", "device"),
            developer_options_enabled=data.get("developer_options_enabled")
        )


@dataclass
class MobileDevice:
    """
    Structured representation of a connected Android mobile device.
    Strictly captures hardware, OS, and defensive security posture without collecting personal data.
    """
    device_id: str = "Unknown"  # ADB serial
    manufacturer: str = "Unknown"
    model: str = "Unknown"
    market_name: str = "Unknown"
    android_version: str = "Unknown"
    sdk_version: Optional[int] = None
    build_number: str = "Unknown"
    build_fingerprint: str = "Unknown"
    cpu_abi: str = "Unknown"
    state: str = "device"  # device, unauthorized, offline, disconnected
    security: MobileSecurityInfo = field(default_factory=MobileSecurityInfo)
    total_apps: int = 0
    third_party_apps_count: int = 0
    discovered_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, Any]:
        """Convert MobileDevice to dictionary."""
        return {
            "device_id": self.device_id,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "market_name": self.market_name,
            "android_version": self.android_version,
            "sdk_version": self.sdk_version,
            "build_number": self.build_number,
            "build_fingerprint": self.build_fingerprint,
            "cpu_abi": self.cpu_abi,
            "state": self.state,
            "security": self.security.to_dict() if hasattr(self.security, "to_dict") else self.security,
            "total_apps": self.total_apps,
            "third_party_apps_count": self.third_party_apps_count,
            "discovered_at": self.discovered_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MobileDevice":
        """Construct MobileDevice from dictionary."""
        sec_raw = data.get("security", {})
        sec_obj = MobileSecurityInfo.from_dict(sec_raw) if isinstance(sec_raw, dict) else sec_raw

        return cls(
            device_id=data.get("device_id", "Unknown"),
            manufacturer=data.get("manufacturer", "Unknown"),
            model=data.get("model", "Unknown"),
            market_name=data.get("market_name", "Unknown"),
            android_version=data.get("android_version", "Unknown"),
            sdk_version=int(data["sdk_version"]) if data.get("sdk_version") is not None else None,
            build_number=data.get("build_number", "Unknown"),
            build_fingerprint=data.get("build_fingerprint", "Unknown"),
            cpu_abi=data.get("cpu_abi", "Unknown"),
            state=data.get("state", "device"),
            security=sec_obj,
            total_apps=int(data.get("total_apps", 0)),
            third_party_apps_count=int(data.get("third_party_apps_count", 0)),
            discovered_at=data.get("discovered_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
