from core.result_normalizer import ResultNormalizer


def test_normalize_complete_result():
    result = {
        "assets": [{"ip": "192.168.1.10"}],
        "evidence": [{"type": "scan"}],
        "findings": [{"severity": "high"}],
        "errors": [],
        "metadata": {"module": "network"},
    }

    normalized = ResultNormalizer.normalize(result)

    assert normalized["assets"] == result["assets"]
    assert normalized["evidence"] == result["evidence"]
    assert normalized["findings"] == result["findings"]
    assert normalized["errors"] == []
    assert normalized["metadata"]["module"] == "network"


def test_normalize_missing_keys():
    result = {
        "assets": [{"ip": "127.0.0.1"}]
    }

    normalized = ResultNormalizer.normalize(result)

    assert normalized["assets"]
    assert normalized["evidence"] == []
    assert normalized["findings"] == []
    assert normalized["errors"] == []
    assert normalized["metadata"] == {}


def test_normalize_none():
    normalized = ResultNormalizer.normalize(None)

    assert normalized == {
        "assets": [],
        "evidence": [],
        "findings": [],
        "errors": [],
        "metadata": {},
    }


def test_normalize_invalid_result():
    normalized = ResultNormalizer.normalize("invalid")

    assert normalized["assets"] == []
    assert normalized["evidence"] == []
    assert normalized["findings"] == []
    assert len(normalized["errors"]) == 1


def test_normalize_extra_fields():
    result = {
        "assets": [],
        "custom_data": {
            "ports": [80, 443]
        }
    }

    normalized = ResultNormalizer.normalize(result)

    assert "module_data" in normalized["metadata"]
    assert normalized["metadata"]["module_data"]["custom_data"] == {
        "ports": [80, 443]
    }


def test_normalize_many():
    results = [
        {"assets": []},
        {"findings": []},
        None,
    ]

    normalized = ResultNormalizer.normalize_many(results)

    assert len(normalized) == 3
    assert all(
        "assets" in result
        and "evidence" in result
        and "findings" in result
        and "errors" in result
        and "metadata" in result
        for result in normalized
    )