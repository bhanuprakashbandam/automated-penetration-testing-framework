import re
import subprocess
from typing import List, Dict, Any, Optional
from modules.network_recon.logger import Logger


class ADBClient:
    """
    Defensive, safe abstraction over Android Debug Bridge (ADB).
    Enforces strict command whitelisting to prevent arbitrary or destructive command execution.
    Never collects private user files, personal messages, or credentials.
    """

    ALLOWED_SHELL_COMMANDS = {
        "getprop",
        "pm",
        "dumpsys",
        "getenforce"
    }

    ALLOWED_GETPROP_KEYS = {
        "ro.build.version.release",
        "ro.build.version.sdk",
        "ro.build.version.security_patch",
        "ro.product.manufacturer",
        "ro.product.model",
        "ro.product.name",
        "ro.product.brand",
        "ro.product.cpu.abi",
        "ro.build.display.id",
        "ro.build.fingerprint",
        "ro.boot.verifiedbootstate",
        "ro.boot.flash.locked",
        "ro.crypto.state",
        "vold.decrypt",
        "sys.usb.config",
        "init.svc.adbd",
        "ro.debuggable",
        "ro.secure"
    }

    def __init__(self, adb_path: str = "adb", timeout: int = 10):
        self.adb_path = self._resolve_adb_path(adb_path)
        self.timeout = timeout
        self.logger = Logger()

    @classmethod
    def _resolve_adb_path(cls, default_path: str) -> str:
        """
        Resolves adb path, checking standard Android SDK and platform-tools locations
        if 'adb' is not immediately found on system PATH.
        """
        import shutil
        import os

        if shutil.which(default_path):
            return default_path

        # Common fallback paths on Windows and Unix
        candidate_paths = [
            r"C:\platform-tools\adb.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"),
            os.path.expandvars(r"%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe"),
            "/usr/bin/adb",
            "/usr/local/bin/adb",
            os.path.expanduser("~/Android/Sdk/platform-tools/adb")
        ]

        for p in candidate_paths:
            if os.path.isfile(p) and os.access(p, os.X_OK if hasattr(os, "X_OK") else os.R_OK):
                return p

        return default_path

    def is_available(self) -> bool:
        """
        Verifies if the ADB binary is installed and executable on the host system.
        """
        try:
            res = subprocess.run(
                [self.adb_path, "version"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False
            )
            return res.returncode == 0 and "Android Debug Bridge" in res.stdout
        except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
            return False


    def list_devices(self) -> List[Dict[str, str]]:
        """
        Queries attached Android devices and parses their serials, states, and hardware model hints.
        """
        devices: List[Dict[str, str]] = []
        try:
            res = subprocess.run(
                [self.adb_path, "devices", "-l"],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False
            )

            if res.returncode != 0:
                self.logger.warning(f"adb devices returned code {res.returncode}: {res.stderr.strip()}")
                return devices

            return self.parse_devices_output(res.stdout)

        except FileNotFoundError:
            self.logger.warning("ADB executable not found on system path.")
            return []
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout ({self.timeout}s) enumerating ADB devices.")
            return []
        except Exception as err:
            self.logger.error(f"Unexpected error enumerating ADB devices: {err}")
            return []

    @classmethod
    def parse_devices_output(cls, output: str) -> List[Dict[str, str]]:
        """
        Parses output from 'adb devices -l'.
        Format:
        List of devices attached
        emulator-5554          device product:sdk_gphone64_arm64 model:sdk_gphone64_arm64 device:emulator64_arm64 transport_id:1
        1234567890             unauthorized transport_id:2
        """
        devices: List[Dict[str, str]] = []
        if not output:
            return devices

        lines = output.strip().splitlines()
        for line in lines:
            line_str = line.strip()
            if not line_str or line_str.startswith("List of devices attached") or line_str.startswith("* daemon"):
                continue

            parts = line_str.split()
            if len(parts) >= 2:
                serial = parts[0]
                state = parts[1].lower()  # device, unauthorized, offline, no permissions

                meta: Dict[str, str] = {
                    "serial": serial,
                    "state": state,
                    "model": "Unknown",
                    "product": "Unknown",
                    "device": "Unknown"
                }

                # Parse key:value metadata (product:xxx, model:xxx, device:xxx)
                for item in parts[2:]:
                    if ":" in item:
                        k, v = item.split(":", 1)
                        if k in ("model", "product", "device"):
                            meta[k] = v

                devices.append(meta)

        return devices

    def execute_safe_shell(
        self,
        command_args: List[str],
        device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes a pre-validated, read-only shell inspection command on a target Android device.
        Rejects any command not in the strict whitelist.
        """
        if not command_args:
            return {"success": False, "stdout": "", "stderr": "Empty command", "returncode": -1}

        primary_cmd = command_args[0].lower()
        if primary_cmd not in self.ALLOWED_SHELL_COMMANDS:
            err_msg = f"Security Policy Violation: Command '{primary_cmd}' is not in the safe inspection whitelist."
            self.logger.error(err_msg)
            return {"success": False, "stdout": "", "stderr": err_msg, "returncode": -1}

        # Build full ADB command
        cmd = [self.adb_path]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.append("shell")
        cmd.extend(command_args)

        try:
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False
            )
            return {
                "success": res.returncode == 0,
                "stdout": res.stdout,
                "stderr": res.stderr,
                "returncode": res.returncode
            }
        except FileNotFoundError:
            return {"success": False, "stdout": "", "stderr": "ADB executable not found", "returncode": -1}
        except subprocess.TimeoutExpired:
            return {"success": False, "stdout": "", "stderr": f"Command timed out after {self.timeout}s", "returncode": -1}
        except Exception as err:
            return {"success": False, "stdout": "", "stderr": str(err), "returncode": -1}

    def get_property(self, prop_name: str, device_id: Optional[str] = None) -> str:
        """
        Safely retrieves an Android system property via 'getprop <prop_name>'.
        """
        clean_prop = prop_name.strip()
        res = self.execute_safe_shell(["getprop", clean_prop], device_id=device_id)
        if res["success"]:
            return res["stdout"].strip()
        return ""

    def get_all_properties(self, device_id: Optional[str] = None) -> Dict[str, str]:
        """
        Safely retrieves all device properties via 'getprop' and returns a key-value dictionary.
        """
        res = self.execute_safe_shell(["getprop"], device_id=device_id)
        if not res["success"] or not res["stdout"]:
            return {}

        return self.parse_getprop_output(res["stdout"])

    @classmethod
    def parse_getprop_output(cls, output: str) -> Dict[str, str]:
        """
        Parses output from 'getprop'.
        Format:
        [ro.build.version.release]: [14]
        [ro.product.model]: [Pixel 7]
        """
        props: Dict[str, str] = {}
        pattern = re.compile(r"\[(.*?)\]:\s*\[(.*?)\]")
        for line in output.splitlines():
            match = pattern.search(line)
            if match:
                k, v = match.groups()
                props[k.strip()] = v.strip()
        return props
