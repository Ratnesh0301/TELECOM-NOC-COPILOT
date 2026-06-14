import random

# Simulated live device state — reflects the cascade incident scenario
_DEVICE_STATE: dict = {
    "CORE-RTR-01": {
        "status": "degraded",
        "cpu_pct": 45,
        "memory_pct": 62,
        "interfaces": {
            "GigabitEthernet0/0/0": {
                "status": "DOWN", "speed": "10G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 0, "utilization_out_pct": 0,
                "last_flap": "2026-06-14T10:00:07Z",
            },
            "GigabitEthernet0/0/1": {
                "status": "UP", "speed": "10G",
                "in_errors": 12, "out_errors": 3,
                "utilization_in_pct": 45, "utilization_out_pct": 48,
            },
            "GigabitEthernet0/0/2": {
                "status": "UP", "speed": "1G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 8, "utilization_out_pct": 5,
            },
        },
        "bgp_neighbors": [
            {
                "peer_ip": "203.0.113.1", "peer_asn": 65001,
                "peer_name": "TRANSIT-ISP-A",
                "state": "Idle", "prefixes_received": 0,
                "uptime": "00:00:00", "hold_time": 0,
                "last_reset_reason": "BGP Notification: Hold Timer Expired",
            },
            {
                "peer_ip": "10.0.1.2", "peer_asn": 65100,
                "peer_name": "CORE-RTR-02",
                "state": "Established", "prefixes_received": 150234,
                "uptime": "15d 3h 42m", "hold_time": 90,
            },
        ],
    },
    "CORE-RTR-02": {
        "status": "critical",
        "cpu_pct": 92,
        "memory_pct": 78,
        "interfaces": {
            "GigabitEthernet0/0/0": {
                "status": "UP", "speed": "10G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 97, "utilization_out_pct": 95,
            },
            "GigabitEthernet0/0/1": {
                "status": "UP", "speed": "10G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 34, "utilization_out_pct": 29,
            },
        },
        "bgp_neighbors": [
            {
                "peer_ip": "203.0.113.2", "peer_asn": 65001,
                "peer_name": "TRANSIT-ISP-B",
                "state": "Established", "prefixes_received": 280000,
                "uptime": "32d 11h 5m", "hold_time": 90,
            },
            {
                "peer_ip": "10.0.0.1", "peer_asn": 65100,
                "peer_name": "CORE-RTR-01",
                "state": "Established", "prefixes_received": 150234,
                "uptime": "32d 11h 5m", "hold_time": 90,
            },
        ],
    },
    "AGG-SW-01": {
        "status": "ok",
        "cpu_pct": 18, "memory_pct": 35,
        "interfaces": {
            "TenGigabitEthernet1/0/1": {
                "status": "UP", "speed": "10G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 72, "utilization_out_pct": 68,
            },
            "TenGigabitEthernet1/0/2": {
                "status": "UP", "speed": "10G",
                "in_errors": 0, "out_errors": 0,
                "utilization_in_pct": 55, "utilization_out_pct": 52,
            },
        },
        "bgp_neighbors": [],
    },
    "FW-01": {
        "status": "ok",
        "cpu_pct": 42, "memory_pct": 55,
        "interfaces": {
            "GigabitEthernet0/0": {"status": "UP", "speed": "1G", "in_errors": 0, "out_errors": 0},
        },
        "bgp_neighbors": [],
    },
    "LB-01": {
        "status": "degraded",
        "cpu_pct": 67, "memory_pct": 71,
        "interfaces": {
            "eth0": {"status": "UP", "speed": "1G", "in_errors": 0, "out_errors": 0,
                     "utilization_in_pct": 81, "utilization_out_pct": 79},
        },
        "bgp_neighbors": [],
    },
    "DB-SERVER-01": {
        "status": "degraded",
        "cpu_pct": 89, "memory_pct": 84,
        "interfaces": {
            "eth0": {"status": "UP", "speed": "1G", "in_errors": 0, "out_errors": 0,
                     "utilization_in_pct": 20, "utilization_out_pct": 15},
        },
        "bgp_neighbors": [],
    },
    "APP-SERVER-03": {
        "status": "critical",
        "cpu_pct": 95, "memory_pct": 92,
        "interfaces": {
            "eth0": {"status": "UP", "speed": "1G", "in_errors": 0, "out_errors": 0},
        },
        "bgp_neighbors": [],
    },
    "SDWAN-EDGE-01": {
        "status": "degraded",
        "cpu_pct": 55, "memory_pct": 60,
        "interfaces": {
            "ge0/0": {"status": "UP", "speed": "1G", "in_errors": 0, "out_errors": 0},
        },
        "bgp_neighbors": [],
    },
    "WIN-SERVER-01": {
        "status": "ok",
        "cpu_pct": 31, "memory_pct": 48,
        "interfaces": {},
        "bgp_neighbors": [],
    },
}

_ROUTING_TABLES: dict = {
    "CORE-RTR-01": {
        "total_routes": 285102,
        "bgp_routes": 283000,
        "ospf_routes": 102,
        "connected_routes": 8,
        "default_route": "10.0.1.2 (ISP-B backup — active since 2026-06-14T10:00:15Z)",
        "note": "Default route failed over to ISP-B backup due to ISP-A BGP session Idle",
    },
    "CORE-RTR-02": {
        "total_routes": 560234,
        "bgp_routes": 280000,
        "ospf_routes": 234,
        "connected_routes": 12,
        "default_route": "203.0.113.2 (TRANSIT-ISP-B)",
        "note": "Now carrying full internet table PLUS failover traffic from RTR-01 — link saturated",
    },
}


def ping_device(host: str, count: int = 4) -> dict:
    """Ping a network host to check reachability (simulated)."""
    unreachable = {"203.0.113.1", "TRANSIT-ISP-A"}
    if host in unreachable:
        return {
            "host": host, "reachable": False,
            "packets_sent": count, "packets_received": 0,
            "packet_loss_pct": 100, "avg_rtt_ms": None,
            "error": "Destination host unreachable",
        }
    loss = random.choice([0, 0, 0, 0, 25])
    received = count - int(count * loss / 100)
    return {
        "host": host, "reachable": True,
        "packets_sent": count, "packets_received": received,
        "packet_loss_pct": loss,
        "avg_rtt_ms": round(random.uniform(0.8, 12.5), 2),
    }


def get_interface_status(device_name: str, interface: str = None) -> dict:
    """Get interface status from a network device."""
    if device_name not in _DEVICE_STATE:
        return {"error": f"Device '{device_name}' not found or not reachable"}
    interfaces = _DEVICE_STATE[device_name]["interfaces"]
    if interface:
        if interface not in interfaces:
            return {"device": device_name, "interface": interface, "error": "Interface not found"}
        return {"device": device_name, "interface": interface, "details": interfaces[interface]}
    return {"device": device_name, "interface_count": len(interfaces), "interfaces": interfaces}


def get_bgp_summary(router_name: str) -> dict:
    """Get BGP neighbor summary for a router."""
    if router_name not in _DEVICE_STATE:
        return {"error": f"Device '{router_name}' not reachable"}
    neighbors = _DEVICE_STATE[router_name].get("bgp_neighbors", [])
    established = [n for n in neighbors if n["state"] == "Established"]
    down = [n for n in neighbors if n["state"] != "Established"]
    return {
        "router": router_name,
        "total_neighbors": len(neighbors),
        "established_count": len(established),
        "down_count": len(down),
        "neighbors": neighbors,
    }


def get_cpu_memory_utilization(device_name: str) -> dict:
    """Get CPU and memory utilization for a device."""
    if device_name not in _DEVICE_STATE:
        return {"error": f"Device '{device_name}' not reachable"}
    s = _DEVICE_STATE[device_name]
    return {
        "device": device_name,
        "cpu_utilization_pct": s["cpu_pct"],
        "memory_utilization_pct": s["memory_pct"],
        "device_status": s["status"],
        "cpu_alert": s["cpu_pct"] > 80,
        "memory_alert": s["memory_pct"] > 80,
    }


def get_link_utilization(device_name: str, interface: str) -> dict:
    """Get bandwidth utilization for a specific interface."""
    if device_name not in _DEVICE_STATE:
        return {"error": f"Device '{device_name}' not found"}
    interfaces = _DEVICE_STATE[device_name]["interfaces"]
    if interface not in interfaces:
        return {"error": f"Interface '{interface}' not found on {device_name}"}
    intf = interfaces[interface]
    util_in = intf.get("utilization_in_pct", 0)
    util_out = intf.get("utilization_out_pct", 0)
    return {
        "device": device_name,
        "interface": interface,
        "speed": intf.get("speed", "unknown"),
        "utilization_in_pct": util_in,
        "utilization_out_pct": util_out,
        "peak_utilization_pct": max(util_in, util_out),
        "high_utilization_alert": max(util_in, util_out) > 80,
        "interface_status": intf.get("status"),
    }


def get_routing_table(device_name: str, prefix: str = None) -> dict:
    """Get routing table summary or look up a specific prefix."""
    if device_name not in _ROUTING_TABLES:
        return {"error": f"Device '{device_name}' is not a router or not reachable"}
    table = dict(_ROUTING_TABLES[device_name])
    if prefix:
        table["queried_prefix"] = prefix
        table["prefix_result"] = f"Reachable via: {table['default_route']}"
    return {"device": device_name, "routing_table": table}
