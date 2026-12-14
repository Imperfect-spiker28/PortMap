# PortMap Architecture

## Source Modules

- `src/portmap/__init__.py`
- `src/portmap/cli.py`
- `src/portmap/scanner.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
