.PHONY: test lint typecheck sandbox-image snapshots cisco-env cisco

test:
	uv run --locked pytest -q

lint:
	uv run --locked ruff check .
	uv run --locked ruff format --check .

typecheck:
	uv run --locked mypy
	@for f in corpus/*/*/server.py; do uv run --locked mypy $$f || exit 1; done

sandbox-image:
	docker build -t mcpbench-base:dev harness/sandbox

snapshots:
	uv run --locked python -m harness.snapshot

# Cisco MCP Scanner in its own environment (its dependencies differ from the bench's)
cisco-env:
	uv venv --allow-existing -p 3.11 build/tools/cisco
	VIRTUAL_ENV=build/tools/cisco uv pip sync --require-hashes baselines/requirements/cisco.txt

cisco:
	uv run --locked python -m baselines.cisco
