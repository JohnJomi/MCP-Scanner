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

## Sandbox base image (B01)
Build: `make sandbox-image` (tags `mcpbench-base:dev`, from `harness/sandbox/`). Run flags: `harness.sandbox.run_args`.
Each test server builds `FROM` this image and copies its code in; no host mounts.
`tests/test_sandbox.py` checks uid 10001, read-only filesystem except `/tmp`, no network, and a toy server over stdio.
Those two container tests are skipped if Docker or the image is missing, so check for skips.
After changing dependencies, re-run
`uv export --locked --no-dev --no-emit-project -o harness/sandbox/requirements.txt` and rebuild.
