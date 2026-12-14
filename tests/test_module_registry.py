from core.module_registry import ModuleRegistry
from core.adapters.network_adapter import NetworkAdapter


def test_module_registry_register_and_get():
    registry = ModuleRegistry()
    adapter = NetworkAdapter()

    module = registry.register(
        adapter=adapter,
        module_id="network_recon",
        description="Network reconnaissance",
        capabilities=[
            "host_discovery",
            "port_scanning",
            "service_detection",
        ],
    )

    assert module.module_id == "network_recon"
    assert registry.is_registered("network_recon")
    assert registry.get("network_recon") is module
    assert registry.get_adapter("network_recon") is adapter


def test_module_registry_list_modules():
    registry = ModuleRegistry()

    registry.register(
        NetworkAdapter(),
        module_id="network_recon",
    )

    assert "network_recon" in registry.list_modules()


def test_module_registry_validation():
    registry = ModuleRegistry()

    registry.register(
        NetworkAdapter(),
        module_id="network_recon",
    )

    result = registry.validate_selection(
        ["network_recon"]
    )

    assert result["valid"] is True
    assert result["valid_modules"] == ["network_recon"]
    assert result["invalid_modules"] == []


def test_unknown_module_validation():
    registry = ModuleRegistry()

    result = registry.validate_selection(
        ["unknown_module"]
    )

    assert result["valid"] is False
    assert "unknown_module" in result["invalid_modules"]


def test_module_unregister():
    registry = ModuleRegistry()

    registry.register(
        NetworkAdapter(),
        module_id="network_recon",
    )

    assert registry.unregister("network_recon") is True
    assert not registry.is_registered("network_recon")