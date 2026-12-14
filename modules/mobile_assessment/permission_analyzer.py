from typing import List, Dict, Any, Tuple
from .models import MobilePermission


class PermissionAnalyzer:
    """
    Defensively analyzes declared Android application permissions.
    Identifies sensitive capabilities and potentially risky permission combinations
    without inspecting personal user data.
    """

    DANGEROUS_PERMISSIONS: Dict[str, Dict[str, str]] = {
        # Camera & Microphone
        "android.permission.CAMERA": {
            "category": "Hardware / Privacy",
            "desc": "Required to capture photos and video streams."
        },
        "android.permission.RECORD_AUDIO": {
            "category": "Hardware / Audio",
            "desc": "Allows an application to record audio from microphone."
        },

        # Location
        "android.permission.ACCESS_FINE_LOCATION": {
            "category": "Location",
            "desc": "Allows access to precise GPS location."
        },
        "android.permission.ACCESS_COARSE_LOCATION": {
            "category": "Location",
            "desc": "Allows access to approximate network-based location."
        },
        "android.permission.ACCESS_BACKGROUND_LOCATION": {
            "category": "Location / Background",
            "desc": "Allows continuous location tracking while app is in background."
        },

        # SMS & Telephony
        "android.permission.READ_SMS": {
            "category": "SMS / Telephony",
            "desc": "Allows reading SMS messages (often containing 2FA tokens)."
        },
        "android.permission.RECEIVE_SMS": {
            "category": "SMS / Telephony",
            "desc": "Allows monitoring and intercepting incoming SMS messages."
        },
        "android.permission.SEND_SMS": {
            "category": "SMS / Billing",
            "desc": "Allows sending SMS messages (potential premium billing risk)."
        },
        "android.permission.READ_PHONE_STATE": {
            "category": "Telephony / Identification",
            "desc": "Allows reading phone numbers, device IDs, and active cellular state."
        },
        "android.permission.READ_CALL_LOG": {
            "category": "Telephony / Privacy",
            "desc": "Allows reading the user's call history."
        },
        "android.permission.WRITE_CALL_LOG": {
            "category": "Telephony / Privacy",
            "desc": "Allows modifying call history."
        },

        # Contacts & Calendar
        "android.permission.READ_CONTACTS": {
            "category": "Contacts / Privacy",
            "desc": "Allows reading address book and contact data."
        },
        "android.permission.WRITE_CONTACTS": {
            "category": "Contacts / Privacy",
            "desc": "Allows modifying address book data."
        },
        "android.permission.READ_CALENDAR": {
            "category": "Calendar / Privacy",
            "desc": "Allows reading calendar events."
        },

        # Storage
        "android.permission.READ_EXTERNAL_STORAGE": {
            "category": "Storage",
            "desc": "Allows reading shared external storage files."
        },
        "android.permission.WRITE_EXTERNAL_STORAGE": {
            "category": "Storage",
            "desc": "Allows writing to shared external storage."
        },
        "android.permission.MANAGE_EXTERNAL_STORAGE": {
            "category": "Storage / Broad Access",
            "desc": "Broad access to all shared storage files (All Files Access)."
        },

        # High-Risk Special Capabilities
        "android.permission.SYSTEM_ALERT_WINDOW": {
            "category": "UI / Overlay",
            "desc": "Allows displaying windows over all other apps (potential tapjacking/overlay risk)."
        },
        "android.permission.REQUEST_INSTALL_PACKAGES": {
            "category": "Package Management",
            "desc": "Allows prompting user to install application packages from outside app stores."
        },
        "android.permission.BIND_ACCESSIBILITY_SERVICE": {
            "category": "System / Accessibility",
            "desc": "Allows interacting with the entire UI and intercepting keystrokes/screen contents."
        },
        "android.permission.BIND_DEVICE_ADMIN": {
            "category": "System / Device Admin",
            "desc": "Allows administrative control over device security policies and screen lock."
        },
        "android.permission.PACKAGE_USAGE_STATS": {
            "category": "Usage / Privacy",
            "desc": "Allows monitoring usage statistics of other installed applications."
        }
    }

    def classify_permission(self, perm_name: str) -> MobilePermission:
        """
        Classifies a single permission name into a MobilePermission model.
        """
        clean_name = perm_name.strip()
        info = self.DANGEROUS_PERMISSIONS.get(clean_name)

        if info:
            return MobilePermission(
                name=clean_name,
                category=info["category"],
                is_dangerous=True,
                description=info["desc"],
                protection_level="dangerous"
            )

        # Non-dangerous or custom permission
        category = "Normal"
        if "signature" in clean_name.lower():
            category = "Signature"
        elif "custom" in clean_name.lower():
            category = "Custom"

        return MobilePermission(
            name=clean_name,
            category=category,
            is_dangerous=False,
            description="Standard Android runtime or normal permission.",
            protection_level="normal"
        )

    def analyze_app_permissions(
        self,
        permissions: List[str]
    ) -> Tuple[List[MobilePermission], List[str], List[Dict[str, str]]]:
        """
        Analyzes a list of declared permissions for an application.
        Returns:
        1. List of classified MobilePermission objects.
        2. List of dangerous permission strings.
        3. List of sensitive combination warning dictionaries.
        """
        classified: List[MobilePermission] = []
        dangerous_list: List[str] = []

        perm_set = set(permissions)

        for p in permissions:
            c = self.classify_permission(p)
            classified.append(c)
            if c.is_dangerous:
                dangerous_list.append(p)

        combinations: List[Dict[str, str]] = []

        # Check Sensitive Combination 1: SMS Access + UI Overlay (Advisory)
        if ("android.permission.READ_SMS" in perm_set or "android.permission.RECEIVE_SMS" in perm_set) and \
           "android.permission.SYSTEM_ALERT_WINDOW" in perm_set:
            combinations.append({
                "type": "SMS_OVERLAY_CAPABILITY",
                "title": "Declared SMS and Window Overlay Capabilities",
                "desc": "Application declares both SMS access and system window overlay capabilities. In defensive audits, verify that overlay features cannot obscure incoming SMS/OTP prompts."
            })

        # Check Sensitive Combination 2: Background Location Access (Advisory)
        if "android.permission.ACCESS_BACKGROUND_LOCATION" in perm_set and \
           "android.permission.ACCESS_FINE_LOCATION" in perm_set:
            combinations.append({
                "type": "BACKGROUND_LOCATION_CAPABILITY",
                "title": "Declared Background Location Access",
                "desc": "Application declares background fine location access. This allows location querying while the application is not actively displayed in the foreground."
            })

        # Check Sensitive Combination 3: Accessibility Service + Window Overlay (High Impact)
        if "android.permission.BIND_ACCESSIBILITY_SERVICE" in perm_set and \
           "android.permission.SYSTEM_ALERT_WINDOW" in perm_set:
            combinations.append({
                "type": "ACCESSIBILITY_OVERLAY_CAPABILITY",
                "title": "Declared Accessibility Service and Overlay Capabilities",
                "desc": "Application declares both accessibility service binding and window overlay permissions. Accessibility services possess broad screen inspection and input simulation capabilities."
            })

        # Check Sensitive Combination 4: Sideload Package Installation (Informational)
        if "android.permission.REQUEST_INSTALL_PACKAGES" in perm_set:
            combinations.append({
                "type": "PACKAGE_INSTALL_CAPABILITY",
                "title": "Declared Package Installation Capability",
                "desc": "Application declares permission to request package installation prompts. Standard for browsers, app stores, and file management utilities."
            })

        return classified, dangerous_list, combinations

