"""Concurrent TCP port scanner, banner grabber, and wait gate."""

from __future__ import annotations

import socket
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Dict, List, Optional

COMMON_SERVICES: Dict[int, str] = {
    21: "ftp",
    22: "ssh",
    25: "smtp",
    53: "dns",
    80: "http",
    110: "pop3",
    143: "imap",
    443: "https",
    3306: "mysql",
    5432: "postgres",
    6379: "redis",
    8000: "http-alt",
    8080: "http-proxy",
    27017: "mongodb",
}


@dataclass
class PortResult:
    port: int
    open: bool
    service: str
    latency_ms: Optional[float]
    banner: Optional[str] = None


def parse_port_spec(spec: str) -> List[int]:
    ports: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            s_str, e_str = part.split("-", 1)
            start, end = int(s_str), int(e_str)
            if start < 1 or end > 65535 or start > end:
                raise ValueError(f"Invalid port range: {part}")
            ports.update(range(start, end + 1))
        else:
            p = int(part)
            if p < 1 or p > 65535:
                raise ValueError(f"Invalid port: {p}")
            ports.add(p)
    if not ports:
        raise ValueError("No valid ports specified")
    return sorted(ports)


def probe_port(host: str, port: int, timeout_s: float = 0.5, grab_banner: bool = False) -> PortResult:
    service = COMMON_SERVICES.get(port, "unknown")
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout_s) as sock:
            latency = round((time.perf_counter() - start) * 1000.0, 2)
            banner: Optional[str] = None
            if grab_banner:
                sock.settimeout(min(timeout_s, 0.4))
                try:
                    data = sock.recv(256)
                    if data:
                        banner = data.decode("utf-8", errors="replace").strip()
                except Exception:
                    banner = None
            return PortResult(port=port, open=True, service=service, latency_ms=latency, banner=banner)
    except Exception:
        return PortResult(port=port, open=False, service=service, latency_ms=None)


def scan_ports(
    host: str,
    ports: List[int],
    timeout_s: float = 0.5,
    grab_banner: bool = False,
    workers: int = 32,
) -> List[PortResult]:
    with ThreadPoolExecutor(max_workers=min(workers, max(1, len(ports)))) as pool:
        results = list(pool.map(lambda p: probe_port(host, p, timeout_s=timeout_s, grab_banner=grab_banner), ports))
    return sorted(results, key=lambda r: r.port)


def wait_for_port(host: str, port: int, timeout_s: float = 10.0, interval_s: float = 0.2) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if probe_port(host, port, timeout_s=min(0.5, timeout_s)).open:
            return True
        time.sleep(interval_s)
    return False
