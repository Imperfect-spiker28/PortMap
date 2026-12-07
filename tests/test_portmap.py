"""Tests for PortMap."""

from __future__ import annotations

import json
import socket

from portmap.cli import main
from portmap.scanner import parse_port_spec


def test_parse_port_spec() -> None:
    assert parse_port_spec("80, 443, 8000-8002") == [80, 443, 8000, 8001, 8002]


def test_scan_and_wait_local_socket(capsys) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        open_port = srv.getsockname()[1]

        rc = main(["scan", "127.0.0.1", "--ports", str(open_port), "--json"])
        assert rc == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["open_count"] == 1
        assert payload["open_ports"][0]["port"] == open_port

        assert main(["wait", "127.0.0.1", str(open_port), "--timeout", "2"]) == 0
