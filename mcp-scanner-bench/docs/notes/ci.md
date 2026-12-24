# CI

Workflow: `.github/workflows/ci.yml`. Runs on every pull request (any base branch) and on pushes to `main`.
It uses no secrets and a read-only token.

## Versions
- Runner `ubuntu-24.04`. Its Docker version is printed by the `docker version` step.
- uv 0.13.13, `actions/checkout` v7.0.1, `astral-sh/setup-uv` v10.4.2. Actions are pinned by commit SHA.
- Python 3.12 from each project's `.python-version`. mcp-guard is installed for the adapter tests on 3.11.

To update an action, change the SHA and the version comment together.

## What runs
- `make test`, `make lint` and `make typecheck` for `mcp-guard`, and `make lint` and `make typecheck` for the bench: one job each.
- Bench tests, in one job: `scripts/verify_network_isolation.sh`, `make sandbox-image`, `make guard-env`, `make test`.
  Test servers run only in Docker, through the harness, as they do locally.

## What is skipped
- The Docker tests may not be skipped. The job sets `REQUIRE_DOCKER=1`, which turns off the skip in
  `tests/test_sandbox.py` (`needs_image`), so without Docker or the image they fail. Locally they still skip.
  New Docker tests must use `needs_image`, not their own skip.
- The three tests in `tests/test_cisco.py` that need the real Cisco scanner are skipped. It is a large
  separate install (`make cisco-env`); run them locally after changing that adapter.
- Skips are listed at the end of the test step (`-rs`). Only the Cisco ones are expected.
