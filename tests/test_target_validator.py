import pytest
from modules.network_recon.target_validator import TargetValidator


def test_validate_ipv4():
    assert TargetValidator.is_valid_ipv4("192.168.1.1") is True
    assert TargetValidator.is_valid_ipv4("10.0.0.1") is True
    assert TargetValidator.is_valid_ipv4("127.0.0.1") is True
    assert TargetValidator.is_valid_ipv4("999.999.999.999") is False
    assert TargetValidator.is_valid_ipv4("invalid_ip") is False
    assert TargetValidator.is_valid_ipv4("") is False


def test_validate_cidr():
    assert TargetValidator.is_valid_cidr("192.168.1.0/24") is True
    assert TargetValidator.is_valid_cidr("10.0.0.0/16") is True
    assert TargetValidator.is_valid_cidr("192.168.1.1") is False
    assert TargetValidator.is_valid_cidr("192.168.1.0/33") is False
    assert TargetValidator.is_valid_cidr("invalid/24") is False


def test_validate_localhost():
    assert TargetValidator.is_localhost("localhost") is True
    assert TargetValidator.is_localhost("127.0.0.1") is True
    assert TargetValidator.is_localhost("0.0.0.0") is True
    assert TargetValidator.is_localhost("192.168.1.1") is False


def test_validate_target_structure():
    res_ip = TargetValidator.validate_target("192.168.1.50")
    assert res_ip["valid"] is True
    assert res_ip["type"] == "ipv4"
    assert res_ip["target"] == "192.168.1.50"

    res_local = TargetValidator.validate_target("localhost")
    assert res_local["valid"] is True
    assert res_local["type"] == "localhost"
    assert res_local["target"] == "127.0.0.1"

    res_cidr = TargetValidator.validate_target("192.168.10.0/24")
    assert res_cidr["valid"] is True
    assert res_cidr["type"] == "cidr"
    assert res_cidr["is_network"] is True

    with pytest.raises(ValueError):
        TargetValidator.validate_target("invalid target!@#$")

    with pytest.raises(ValueError):
        TargetValidator.validate_target("")


def test_expand_network():
    hosts = TargetValidator.expand_network("192.168.1.0/29")
    assert len(hosts) == 6  # /29 has 6 usable host addresses
    assert "192.168.1.1" in hosts
    assert "192.168.1.6" in hosts

    with pytest.raises(ValueError):
        # Exceeding max_hosts
        TargetValidator.expand_network("10.0.0.0/16", max_hosts=100)


def test_validate_port_range():
    assert TargetValidator.validate_port_range(1, 1000) == (1, 1000)
    assert TargetValidator.validate_port_range("80", "443") == (80, 443)

    with pytest.raises(ValueError):
        TargetValidator.validate_port_range(100, 50)

    with pytest.raises(ValueError):
        TargetValidator.validate_port_range(-1, 80)

    with pytest.raises(ValueError):
        TargetValidator.validate_port_range(80, 70000)

    with pytest.raises(ValueError):
        TargetValidator.validate_port_range("abc", 80)
