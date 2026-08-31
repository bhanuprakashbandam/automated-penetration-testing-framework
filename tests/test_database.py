import os
import tempfile
from modules.network_recon.database import Database
from modules.network_recon.network_inventory import NetworkAsset


def test_database_lifecycle():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        temp_db_path = tf.name

    try:
        db = Database(db_file=temp_db_path)

        # Save dictionary
        sample_dict = {
            "port": 80,
            "service": "HTTP",
            "version": "Apache 2.4.52",
            "operating_system": "Ubuntu Linux",
            "banner": "Apache/2.4.52 (Ubuntu)"
        }
        db.save("192.168.1.100", sample_dict)

        # Save NetworkAsset
        asset = NetworkAsset(
            target="192.168.1.100",
            host="192.168.1.100",
            port=443,
            service="HTTPS",
            version="unknown",
            operating_system="Ubuntu Linux",
            banner="Not Available"
        )
        db.save("192.168.1.100", asset)

        # Query by target
        results = db.get_results_by_target("192.168.1.100")
        assert len(results) == 2
        assert results[0]["port"] == 80
        assert results[0]["service"] == "HTTP"
        assert results[1]["port"] == 443
        assert results[1]["service"] == "HTTPS"

        # Query all
        all_results = db.get_all_results()
        assert len(all_results) == 2

        db.close()
    finally:
        if os.path.exists(temp_db_path):
            try:
                os.remove(temp_db_path)
            except Exception:
                pass
