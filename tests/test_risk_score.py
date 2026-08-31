from modules.vulnerability_assessment.risk_score import RiskScore


def test_risk_score_base_calculations():
    engine = RiskScore()

    assert engine.calculate("Critical") >= 9.0
    assert engine.calculate("High") >= 7.0
    assert engine.calculate("Medium") >= 4.0
    assert engine.calculate("Low") >= 1.0
    assert engine.calculate("Info") == 0.0


def test_risk_score_environmental_factors():
    engine = RiskScore()

    # Cleartext FTP on port 21
    score_ftp = engine.calculate("Medium", port=21, is_cleartext=True)
    # High non-standard port with medium severity
    score_high_port = engine.calculate("Medium", port=50000)

    assert score_ftp > score_high_port


def test_risk_score_rating_mappings():
    engine = RiskScore()

    assert engine.rating(10.0) == "Critical"
    assert engine.rating(9.5) == "Critical"
    assert engine.rating(8.0) == "High"
    assert engine.rating(5.5) == "Medium"
    assert engine.rating(2.5) == "Low"
    assert engine.rating(0.0) == "Info"
