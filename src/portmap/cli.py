"""Command-line interface for PortMap."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from .scanner import parse_port_spec, scan_ports, wait_for_port


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="portmap",
        description="Concurrent TCP port scanner, service identifier, and CI port-readiness wait tool.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan TCP ports on a host")
    p_scan.add_argument("host", help="Target hostname or IP")
    p_scan.add_argument("--ports", default="22,80,443,5432,6379,8000,8080", help="Port list/ranges")
    p_scan.add_argument("--timeout", type=float, default=0.5, help="Per-port timeout in seconds")
    p_scan.add_argument("--banner", action="store_true", help="Attempt banner grab on open ports")
    p_scan.add_argument("--json", action="store_true", help="Emit JSON output")

    p_wait = sub.add_parser("wait", help="Wait until host:port accepts TCP connections")
    p_wait.add_argument("host", help="Target hostname or IP")
    p_wait.add_argument("port", type=int, help="Target TCP port")
    p_wait.add_argument("--timeout", type=float, default=10.0, help="Total wait timeout in seconds")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "scan":
            ports = parse_port_spec(args.ports)
            results = scan_ports(args.host, ports, timeout_s=args.timeout, grab_banner=args.banner)
            open_ports = [r for r in results if r.open]
            if args.json:
                print(
                    json.dumps(
                        {
                            "host": args.host,
                            "scanned": len(results),
                            "open_count": len(open_ports),
                            "open_ports": [
                                {
                                    "port": r.port,
                                    "service": r.service,
                                    "latency_ms": r.latency_ms,
                                    "banner": r.banner,
                                }
                                for r in open_ports
                            ],
                        },
                        indent=2,
                    )
                )
            else:
                print(f"Host {args.host}: {len(open_ports)}/{len(results)} ports open")
                for r in open_ports:
                    print(f"  {r.port}/tcp OPEN ({r.service}) {r.latency_ms}ms")
            return 0

        if args.command == "wait":
            ok = wait_for_port(args.host, args.port, timeout_s=args.timeout)
            if ok:
                print(f"{args.host}:{args.port} is reachable")
                return 0
            print(f"Timed out waiting for {args.host}:{args.port}", file=sys.stderr)
            return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
