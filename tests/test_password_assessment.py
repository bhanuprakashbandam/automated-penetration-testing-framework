from modules.password_assessment.password_assessment import PasswordAssessment
from modules.password_assessment.default_credentials import DefaultCredentials
from modules.password_assessment.password_policy import PasswordPolicy
from modules.password_assessment.password_strength import PasswordStrength


def test_default_credentials():
    dc = DefaultCredentials()
    res_ftp = dc.check("ftp")
    assert res_ftp["found"] is True
    assert ("admin", "admin") in res_ftp["credentials"]

    res_unknown = dc.check("custom_unknown_proto")
    assert res_unknown["found"] is False


def test_password_policy():
    checker = PasswordPolicy()
    compliant_policy = {
        "minimum_length": 12,
        "uppercase_required": True,
        "lowercase_required": True,
        "numbers_required": True,
        "special_characters_required": True,
        "password_expiration_days": 90,
        "account_lockout_threshold": 5
    }
    results = checker.assess(compliant_policy)
    assert all(r["compliant"] for r in results)


def test_password_strength():
    checker = PasswordStrength()
    weak_res = checker.evaluate("12345")
    assert weak_res["strength"] in ("Weak", "Very Weak")

    strong_res = checker.evaluate("Tr0ub4dor&3!Secure2026")
    assert strong_res["score"] >= 4
