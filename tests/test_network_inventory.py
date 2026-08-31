from modules.network_recon.network_inventory import NetworkAsset, NetworkInventory


def test_network_asset_creation():
    asset = NetworkAsset(
        target="192.168.1.10",
        host="192.168.1.10",
        port=80,
        protocol="tcp",
        state="open",
        service="HTTP",
        product="Apache",
        version="2.4.52",
        operating_system="Ubuntu Linux",
        banner="Apache/2.4.52 (Ubuntu)",
        discovery_method="tcp_connect"
    )

    data = asset.to_dict()
    assert data["port"] == 80
    assert data["service"] == "HTTP"
    assert data["version"] == "2.4.52"
    assert data["operating_system"] == "Ubuntu Linux"
    assert data["banner"] == "Apache/2.4.52 (Ubuntu)"

    reconstructed = NetworkAsset.from_dict(data)
    assert reconstructed.port == 80
    assert reconstructed.service == "HTTP"
    assert reconstructed.version == "2.4.52"


def test_network_inventory_operations():
    inv = NetworkInventory()
    assert len(inv.get_assets()) == 0

    asset1 = NetworkAsset(target="127.0.0.1", host="127.0.0.1", port=80)
    asset2 = NetworkAsset(target="127.0.0.1", host="127.0.0.1", port=443)

    inv.add_asset(asset1)
    inv.add_asset(asset2)

    assert len(inv.get_assets()) == 2
    dict_list = inv.to_dict_list()
    assert len(dict_list) == 2
    assert dict_list[0]["port"] == 80
    assert dict_list[1]["port"] == 443

    inv.clear()
    assert len(inv.get_assets()) == 0
