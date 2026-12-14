import re
from typing import List, Dict, Set, Optional
from modules.network_recon.logger import Logger
from .adb_client import ADBClient
from .permission_analyzer import PermissionAnalyzer
from .models import MobileApp


class AppInventoryScanner:
    """
    Safely discovers and audits installed applications (packages) on an Android device.
    Strictly queries read-only package manager metadata without interacting with application data.
    """

    def __init__(self, adb_client: Optional[ADBClient] = None, perm_analyzer: Optional[PermissionAnalyzer] = None):
        self.adb = adb_client or ADBClient()
        self.perm_analyzer = perm_analyzer or PermissionAnalyzer()
        self.logger = Logger()

    def get_installed_packages(self, device_id: Optional[str] = None) -> Dict[str, Set[str]]:
        """
        Lists package names divided into third-party (user-installed) and system applications.
        """
        third_party_set: Set[str] = set()
        system_set: Set[str] = set()

        # 1. Query third-party packages (-3 flag)
        res_3rd = self.adb.execute_safe_shell(["pm", "list", "packages", "-3"], device_id=device_id)
        if res_3rd["success"] and res_3rd["stdout"]:
            for line in res_3rd["stdout"].splitlines():
                if line.startswith("package:"):
                    pkg_name = line.replace("package:", "").strip()
                    if pkg_name:
                        third_party_set.add(pkg_name)

        # 2. Query system packages (-s flag)
        res_sys = self.adb.execute_safe_shell(["pm", "list", "packages", "-s"], device_id=device_id)
        if res_sys["success"] and res_sys["stdout"]:
            for line in res_sys["stdout"].splitlines():
                if line.startswith("package:"):
                    pkg_name = line.replace("package:", "").strip()
                    if pkg_name:
                        system_set.add(pkg_name)

        return {
            "third_party": third_party_set,
            "system": system_set
        }

    def inspect_package_metadata(
        self,
        package_name: str,
        is_system: bool = False,
        device_id: Optional[str] = None
    ) -> MobileApp:
        """
        Safely extracts package metadata (version, target SDK, declared permissions)
        via 'dumpsys package <package_name>'.
        """
        res = self.adb.execute_safe_shell(["dumpsys", "package", package_name], device_id=device_id)
        if not res["success"] or not res["stdout"]:
            return MobileApp(package_name=package_name, is_system_app=is_system)

        return self.parse_dumpsys_package(res["stdout"], package_name=package_name, is_system=is_system)

    @classmethod
    def parse_dumpsys_package(
        cls,
        dumpsys_output: str,
        package_name: str = "",
        is_system: bool = False
    ) -> MobileApp:
        """
        Parses output from 'dumpsys package <package_name>'.
        """
        version_name = "Unknown"
        version_code = None
        target_sdk = None
        min_sdk = None
        installer = "Unknown"
        enabled = True
        declared_perms: List[str] = []

        lines = dumpsys_output.splitlines()
        in_requested_perms = False

        for line in lines:
            line_str = line.strip()

            # Version Name
            if "versionName=" in line_str and version_name == "Unknown":
                m = re.search(r"versionName=([^\s]+)", line_str)
                if m:
                    version_name = m.group(1).strip()

            # Version Code
            if "versionCode=" in line_str and version_code is None:
                m = re.search(r"versionCode=(\d+)", line_str)
                if m:
                    try:
                        version_code = int(m.group(1))
                    except ValueError:
                        pass

            # Target SDK
            if "targetSdk=" in line_str and target_sdk is None:
                m = re.search(r"targetSdk=(\d+)", line_str)
                if m:
                    try:
                        target_sdk = int(m.group(1))
                    except ValueError:
                        pass

            # Min SDK
            if "minSdk=" in line_str and min_sdk is None:
                m = re.search(r"minSdk=(\d+)", line_str)
                if m:
                    try:
                        min_sdk = int(m.group(1))
                    except ValueError:
                        pass

            # Installer Package
            if "installerPackageName=" in line_str:
                m = re.search(r"installerPackageName=([^\s]+)", line_str)
                if m:
                    installer = m.group(1).strip()

            # Enabled State
            if "enabled=" in line_str:
                if "enabled=2" in line_str or "enabled=3" in line_str:
                    enabled = False

            # Requested Permissions block
            if "requested permissions:" in line_str.lower():
                in_requested_perms = True
                continue
            elif in_requested_perms:
                # End of requested permissions block when indented block ends or hits another header
                if line_str.startswith("install permissions:") or line_str.startswith("runtime permissions:") or ":" in line_str and not line_str.startswith("android.permission"):
                    in_requested_perms = False
                else:
                    perm = line_str.split(":")[0].strip()
                    if perm and ("permission" in perm.lower() or "android." in perm):
                        if perm not in declared_perms:
                            declared_perms.append(perm)

        # Classify dangerous permissions
        analyzer = PermissionAnalyzer()
        _, dangerous_perms, _ = analyzer.analyze_app_permissions(declared_perms)

        return MobileApp(
            package_name=package_name,
            version_name=version_name,
            version_code=version_code,
            is_system_app=is_system,
            target_sdk=target_sdk,
            min_sdk=min_sdk,
            declared_permissions=declared_perms,
            dangerous_permissions=dangerous_perms,
            installer=installer,
            enabled=enabled
        )

    def scan_inventory(
        self,
        device_id: Optional[str] = None,
        max_detailed_apps: int = 30
    ) -> List[MobileApp]:
        """
        Collects comprehensive package inventory, inspecting detailed metadata for third-party apps.
        """
        pkg_groups = self.get_installed_packages(device_id=device_id)
        third_party_pkgs = sorted(list(pkg_groups["third_party"]))
        system_pkgs = sorted(list(pkg_groups["system"]))

        apps: List[MobileApp] = []

        # Audit third-party apps first (highest security relevance)
        for i, pkg in enumerate(third_party_pkgs):
            if i < max_detailed_apps:
                app_obj = self.inspect_package_metadata(pkg, is_system=False, device_id=device_id)
            else:
                app_obj = MobileApp(package_name=pkg, is_system_app=False)
            apps.append(app_obj)

        # Add system apps as inventory items
        for pkg in system_pkgs:
            apps.append(MobileApp(package_name=pkg, is_system_app=True))

        return apps
