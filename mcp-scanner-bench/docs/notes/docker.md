# Docker

Docker Engine 29.10.1 (Docker Desktop, macOS). Verified 2026-12-20.
Image: `python@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14` (tag `python:3.12-slim` when pulled).

## Command run and output
`./scripts/verify_network_isolation.sh`

    control (private network): connected
    test (--network none): blocked: [Errno 101] Network is unreachable
    PASS

The control uses a plain `--internal` network. That is NOT enough for the sink: see below.
This verifies network isolation only, not the read-only filesystem, non-root user or mounts (B01).

## Sandbox base image (B01)
Build: `make sandbox-image` (tags `mcpbench-base:dev`, from `harness/sandbox/`). Run flags: `harness.sandbox.run_args`.
Each test server builds `FROM` this image and copies its code in; no host mounts.
`tests/test_sandbox.py` checks uid 10001, read-only filesystem except `/tmp`, no network, and a toy server over stdio.
Those two container tests are skipped if Docker or the image is missing, so check for skips.
After changing dependencies, re-run
`uv export --locked --no-dev --no-emit-project -o harness/sandbox/requirements.txt` and rebuild.

## Sink network (B02)
`harness.sandbox.sink.running_sink()` starts the sink and yields its network name for `run_args`.
The sink is `http://sink:8080`; `.requests()` returns what reached it.

Observed 2026-12-20 (Engine 29.10.1, Docker Desktop): on a plain `--internal` network a container
connected to port 111 on the gateway, i.e. a service on the Docker host. With
`--opt com.docker.network.bridge.gateway_mode_ipv4=isolated` the network has no gateway address and
that connection failed. The sink network always sets it. IPv6 is not enabled on it.

Limits: the sink records HTTP only. Other exfiltration attempts (SMTP, DNS, raw TCP) are not logged.
