# PortMap

Zero-dependency concurrent TCP port scanner, service identifier, and CI port-readiness checker.

## Features

- **`scan`** — Concurrent TCP connect scan across port lists or ranges (`80,443,8000-8010`) with optional banner grabbing.
- **`wait`** — Block until a host:port becomes reachable (ideal for CI/CD service startup health gates).
- **Service mapping** — Identifies common ports (`22/ssh`, `80/http`, `443/https`, `5432/postgres`, `6379/redis`, etc.).
- **CI-ready** — Emits `--json` reports and clean exit codes.

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Scan local ports
portmap scan 127.0.0.1 --ports 22,80,443,5432,8000-8010 --json

# Wait up to 10s for a local service port
portmap wait 127.0.0.1 8080 --timeout 10
```

## CI Integration

A ready-to-use GitHub Actions workflow is included in [`docs/ci.yml`](docs/ci.yml).
