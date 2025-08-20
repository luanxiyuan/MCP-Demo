from __future__ import annotations

import json
import os
import platform
import socket
import sys
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def _collect_ip_addresses(family: socket.AddressFamily) -> List[str]:
    addresses: List[str] = []

    def _append_from_name(name: str) -> None:
        try:
            for fam, _, _, _, sockaddr in socket.getaddrinfo(name, None):
                if fam == family and sockaddr:
                    ip = sockaddr[0]
                    if ip not in addresses:
                        addresses.append(ip)
        except Exception:
            pass

    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = ""

    _append_from_name(hostname)
    try:
        _append_from_name(socket.getfqdn())
    except Exception:
        pass

    return addresses


def _format_mac_address(node: int) -> Optional[str]:
    try:
        mac = ":".join(f"{(node >> ele) & 0xFF:02x}" for ele in range(40, -1, -8))
        return mac
    except Exception:
        return None


def _safe_boot_time_seconds() -> Optional[float]:
    try:
        import time
        import psutil  # type: ignore

        return float(max(0.0, time.time() - psutil.boot_time()))
    except Exception:
        return None


def get_host_info() -> Dict[str, Any]:
    """Return host-related information as a dictionary.
    """
    uname = platform.uname()

    try:
        hostname = socket.gethostname()
    except Exception:
        hostname = None

    try:
        fqdn = socket.getfqdn()
    except Exception:
        fqdn = None

    domain: Optional[str] = None
    if fqdn and hostname and "." in fqdn:
        if fqdn != hostname:
            domain = fqdn.partition(".")[2] or None

    node_int: int = uuid.getnode()
    mac_address = _format_mac_address(node_int) if node_int else None

    info: Dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "hostname": hostname,
            "fqdn": fqdn,
            "domain": domain,
            "ip_addresses_v4": _collect_ip_addresses(socket.AF_INET),
            "ip_addresses_v6": _collect_ip_addresses(socket.AF_INET6),
            "mac_address": mac_address,
        },
        "os": {
            "name": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "architecture_bits": platform.architecture()[0],
            "machine": uname.machine,
            "processor": uname.processor or platform.processor(),
        },
        "cpu": {
            "logical_cores": os.cpu_count(),
        },
        "runtime": {
            "python_version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable,
        },
        "user": {
            "home_directory": os.path.expanduser("~"),
        },
        "uptime_seconds": _safe_boot_time_seconds(),
    }

    return info


if __name__ == "__main__":
    print(json.dumps(get_host_info(), indent=2, ensure_ascii=False))


