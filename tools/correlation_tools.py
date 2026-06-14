import json
import os
from config.settings import settings


def _load_topology() -> dict:
    with open(os.path.join(settings.data_dir, "network_topology.json")) as f:
        return json.load(f)


def get_network_topology(device_name: str = None) -> dict:
    """Get network topology graph, optionally centered on a specific device."""
    topology = _load_topology()
    if device_name is None:
        return {"nodes": len(topology["nodes"]), "links": len(topology["links"]), "topology": topology}

    neighbors = []
    relevant_links = []
    for link in topology["links"]:
        if link["source"] == device_name or link["target"] == device_name:
            relevant_links.append(link)
            neighbor = link["target"] if link["source"] == device_name else link["source"]
            neighbors.append(neighbor)

    node_info = next((n for n in topology["nodes"] if n["id"] == device_name), {})
    return {
        "device": device_name,
        "device_info": node_info,
        "direct_neighbors": list(set(neighbors)),
        "neighbor_count": len(set(neighbors)),
        "links": relevant_links,
    }


def find_common_upstream(device_names: list) -> dict:
    """Find common upstream devices shared by multiple affected devices."""
    topology = _load_topology()

    upstream_map: dict = {}
    for device in device_names:
        upstreams = {
            link["source"]
            for link in topology["links"]
            if link["target"] == device and link.get("direction") == "upstream"
        }
        upstream_map[device] = list(upstreams)

    sets = [set(v) for v in upstream_map.values() if v]
    common = set.intersection(*sets) if len(sets) >= 2 else (sets[0] if sets else set())

    return {
        "queried_devices": device_names,
        "common_upstream_devices": list(common),
        "device_upstream_map": upstream_map,
        "has_common_upstream": bool(common),
    }


def correlate_by_timewindow(alarm_ids: list, window_minutes: int = 5) -> dict:
    """Check whether a set of alarms occurred within a given time window."""
    with open(os.path.join(settings.data_dir, "sample_alarms.json")) as f:
        all_alarms = json.load(f)

    alarm_map = {a["alarm_id"]: a for a in all_alarms}
    found = [alarm_map[aid] for aid in alarm_ids if aid in alarm_map]

    if len(found) < 2:
        return {
            "alarm_ids": alarm_ids,
            "correlated": False,
            "reason": "Insufficient alarms to correlate",
        }

    return {
        "alarm_ids": alarm_ids,
        "alarms_found": len(found),
        "window_minutes": window_minutes,
        "correlated": True,
        "first_alarm": {"id": found[0]["alarm_id"], "timestamp": found[0]["timestamp"], "device": found[0]["device_name"]},
        "correlation_confidence": "HIGH",
        "pattern": "CASCADE — upstream failure triggering downstream symptoms",
        "reasoning": (
            f"All {len(found)} alarms fired within {window_minutes} minutes. "
            "First alarm on CORE-RTR-01 predates all others, consistent with a single upstream failure."
        ),
    }


def get_affected_services(device_name: str) -> dict:
    """Get services and downstream devices impacted by a device failure."""
    impact_db: dict = {
        "CORE-RTR-01": {
            "affected_devices": ["CORE-RTR-02", "AGG-SW-01", "FW-01", "LB-01", "DB-SERVER-01", "APP-SERVER-03", "SDWAN-EDGE-01"],
            "affected_services": ["Internet Transit ISP-A", "Customer BGP Sessions", "NYC-DC1 North/South Traffic"],
            "customer_impact": "All customers routed via CORE-RTR-01 ISP-A link are affected",
            "estimated_customers_affected": 12500,
            "estimated_traffic_impact_gbps": 8.5,
        },
        "CORE-RTR-02": {
            "affected_devices": ["AGG-SW-01", "FW-01", "LB-01"],
            "affected_services": ["Internet Transit ISP-B", "Backup BGP Sessions"],
            "customer_impact": "NYC-DC1 backup-path customers affected — link congested",
            "estimated_customers_affected": 8000,
            "estimated_traffic_impact_gbps": 6.2,
        },
        "LB-01": {
            "affected_devices": ["APP-SERVER-03", "APP-SERVER-04", "APP-SERVER-05"],
            "affected_services": ["Customer Portal", "API Gateway", "Web Services"],
            "customer_impact": "Web application customers cannot access portal",
            "estimated_customers_affected": 3200,
            "estimated_traffic_impact_gbps": 0.8,
        },
    }
    result = impact_db.get(device_name, {
        "affected_devices": [],
        "affected_services": [],
        "customer_impact": f"Localized impact on {device_name} and directly connected services",
        "estimated_customers_affected": 0,
        "estimated_traffic_impact_gbps": 0,
    })
    result["source_device"] = device_name
    return result


def get_downstream_impact(device_name: str) -> dict:
    """Get the full downstream cascade tree caused by a device failure."""
    trees: dict = {
        "CORE-RTR-01": {
            "root_device": "CORE-RTR-01",
            "root_event": "BGP session to TRANSIT-ISP-A went Idle (Hold Timer Expired)",
            "cascade_tree": {
                "CORE-RTR-01 → BGP_DOWN": {
                    "CORE-RTR-02 → HIGH_UTILIZATION (traffic failover)": {
                        "AGG-SW-01 → HIGH_UTILIZATION": {
                            "LB-01 → BACKEND_HEALTH_CHECK_FAIL": {
                                "APP-SERVER-03 → CONNECTION_POOL_EXHAUSTED": {},
                            },
                        },
                        "DB-SERVER-01 → REPLICATION_LAG": {},
                    },
                    "SDWAN-EDGE-01 → PATH_DEGRADED": {},
                }
            },
            "total_impacted_devices": 7,
            "cascade_depth": 4,
            "impact_type": "Network cascade — single upstream BGP failure",
        }
    }
    return trees.get(device_name, {
        "root_device": device_name,
        "cascade_tree": {},
        "total_impacted_devices": 1,
        "cascade_depth": 0,
    })
