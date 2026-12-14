import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from database.connection import DatabaseConnection


class AssetRepository:
    """
    Repository for managing discovered network/host Assets, Services, and legacy scan results.
    Uses ON CONFLICT DO UPDATE for safe upserts.
    """

    def __init__(self, connection_manager: DatabaseConnection):
        self.conn_mgr = connection_manager

    def save_asset(self, asset: Union[Dict[str, Any], Any], assessment_id: Optional[str] = None) -> str:
        """Persist a discovered Asset entity safely."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = asset.to_dict() if hasattr(asset, "to_dict") else asset
        target = str(data.get("target") or data.get("host") or "127.0.0.1")
        host = str(data.get("host") or target)
        ip_address = str(data.get("ip_address") or host)
        hostname = str(data.get("hostname") or "")
        mac_address = str(data.get("mac_address") or "")
        os_name = str(data.get("operating_system") or "unknown")
        status = str(data.get("status") or "discovered")
        created_at = data.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        asset_id = str(data.get("asset_id") or data.get("id") or f"ASSET-{host.replace('.', '_')}")

        if assessment_id:
            cursor.execute("""
            INSERT INTO assessments (id, target, status, created_at)
            VALUES (?, ?, 'RUNNING', ?)
            ON CONFLICT(id) DO NOTHING
            """, (str(assessment_id), target, created_at))

        cursor.execute("""
        INSERT INTO assets
        (asset_id, assessment_id, target, host, ip_address, hostname, mac_address, operating_system, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(asset_id) DO UPDATE SET
            assessment_id=COALESCE(excluded.assessment_id, assets.assessment_id),
            target=excluded.target,
            host=excluded.host,
            ip_address=excluded.ip_address,
            hostname=excluded.hostname,
            mac_address=excluded.mac_address,
            operating_system=excluded.operating_system,
            status=excluded.status,
            created_at=excluded.created_at
        """, (
            asset_id, assessment_id, target, host, ip_address, hostname, mac_address, os_name, status, created_at
        ))
        conn.commit()
        return asset_id

    def save_service(self, service: Union[Dict[str, Any], Any], asset_id: str, assessment_id: Optional[str] = None):
        """Persist a discovered network Service on an Asset safely."""
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = service.to_dict() if hasattr(service, "to_dict") else service
        port = int(data.get("port", 0))
        protocol = str(data.get("protocol", "tcp"))
        service_name = str(data.get("service") or data.get("service_name") or "unknown")
        product = str(data.get("product") or "")
        version = str(data.get("version") or "unknown")
        banner = str(data.get("banner") or "Not Available")
        state = str(data.get("state") or "open")
        created_at = data.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        service_id = str(data.get("service_id") or f"SRV-{asset_id}-{port}-{protocol}")

        cursor.execute("""
        INSERT INTO services
        (service_id, asset_id, assessment_id, port, protocol, service_name, product, version, banner, state, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(service_id) DO UPDATE SET
            service_name=excluded.service_name,
            product=excluded.product,
            version=excluded.version,
            banner=excluded.banner,
            state=excluded.state,
            created_at=excluded.created_at
        """, (
            service_id, asset_id, assessment_id, port, protocol, service_name, product, version, banner, state, created_at
        ))
        conn.commit()

    def save_legacy_scan_result(self, ip: str, result: Union[Dict[str, Any], Any], assessment_id: Optional[str] = None):
        """
        Saves reconnaissance result into legacy scan_results table AND normalizes into assets/services tables.
        Guarantees 100% backward compatibility for existing tests and Part 1 modules.
        """
        conn = self.conn_mgr.get_connection()
        cursor = conn.cursor()

        data = result.to_dict() if hasattr(result, "to_dict") else result
        port = int(data.get("port", 0))
        service = str(data.get("service", "unknown"))
        version = str(data.get("version", "unknown"))
        operating_system = str(data.get("operating_system", "unknown"))
        banner = str(data.get("banner", "Not Available"))

        # 1. Legacy scan_results insert
        cursor.execute("""
        INSERT INTO scan_results
        (target_ip, port, service, version, operating_system, banner)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (str(ip), port, service, version, operating_system, banner))

        conn.commit()

        # 2. Normalized assets & services upsert
        asset_id = self.save_asset({
            "target": str(ip),
            "host": str(ip),
            "operating_system": operating_system
        }, assessment_id=assessment_id)

        self.save_service({
            "port": port,
            "protocol": data.get("protocol", "tcp"),
            "service": service,
            "product": data.get("product", ""),
            "version": version,
            "banner": banner
        }, asset_id=asset_id, assessment_id=assessment_id)

    def get_results_by_target(self, ip: str) -> List[Dict[str, Any]]:
        """Query stored scan results for a specific target IP from scan_results table."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, target_ip, port, service, version, operating_system, banner
        FROM scan_results
        WHERE target_ip = ?
        ORDER BY port ASC
        """, (str(ip),))

        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "target_ip": row[1],
                "port": row[2],
                "service": row[3],
                "version": row[4],
                "operating_system": row[5],
                "banner": row[6]
            })
        return results

    def get_all_results(self) -> List[Dict[str, Any]]:
        """Query all stored scan results across all targets."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT id, target_ip, port, service, version, operating_system, banner
        FROM scan_results
        ORDER BY id ASC
        """)

        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "target_ip": row[1],
                "port": row[2],
                "service": row[3],
                "version": row[4],
                "operating_system": row[5],
                "banner": row[6]
            })
        return results

    def get_assets_by_assessment(self, assessment_id: str) -> List[Dict[str, Any]]:
        """Retrieve all assets associated with an assessment."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT asset_id, assessment_id, target, host, ip_address, hostname, mac_address, operating_system, status, created_at
        FROM assets
        WHERE assessment_id = ?
        ORDER BY created_at ASC
        """, (str(assessment_id),))

        rows = cursor.fetchall()
        assets = []
        for row in rows:
            assets.append({
                "asset_id": row[0],
                "assessment_id": row[1],
                "target": row[2],
                "host": row[3],
                "ip_address": row[4],
                "hostname": row[5],
                "mac_address": row[6],
                "operating_system": row[7],
                "status": row[8],
                "created_at": row[9]
            })
        return assets

    def get_services_by_asset(self, asset_id: str) -> List[Dict[str, Any]]:
        """Retrieve all services running on a specific asset."""
        cursor = self.conn_mgr.cursor()
        cursor.execute("""
        SELECT service_id, asset_id, assessment_id, port, protocol, service_name, product, version, banner, state, created_at
        FROM services
        WHERE asset_id = ?
        ORDER BY port ASC
        """, (str(asset_id),))

        rows = cursor.fetchall()
        services = []
        for row in rows:
            services.append({
                "service_id": row[0],
                "asset_id": row[1],
                "assessment_id": row[2],
                "port": row[3],
                "protocol": row[4],
                "service": row[5],
                "product": row[6],
                "version": row[7],
                "banner": row[8],
                "state": row[9],
                "created_at": row[10]
            })
        return services


__all__ = ["AssetRepository"]
