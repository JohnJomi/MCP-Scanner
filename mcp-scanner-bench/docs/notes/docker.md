# Docker

Docker Engine 29.10.1 (Docker Desktop, macOS). Verified 2026-12-20.
Image: `python@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14` (tag `python:3.12-slim` when pulled).

## Command run and output
`./scripts/verify_network_isolation.sh`

    control (private network): connected
    test (--network none): blocked: [Errno 101] Network is unreachable
    PASS

The control uses an `--internal` network, the kind B02 needs for the fake sink.
This verifies network isolation only, not the read-only filesystem, non-root user or mounts (B01).
