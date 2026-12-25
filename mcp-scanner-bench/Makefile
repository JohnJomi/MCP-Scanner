.PHONY: test lint typecheck sandbox-image snapshots cisco-env cisco guard-env guard guard-versions score-versions errors charts mcptox-snapshots mcptox score-mcptox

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

# Our own scanner, from its own repository at a fixed commit until it is released on PyPI.
# This is the code of results/v1-rc. For a local copy: make guard-env GUARD="-e /path/to/mcp-guard"
GUARD = "mcp-guard @ git+https://github.com/JohnJomi/mcp-guard@19029881309ba8c825499bead92cc8b384fce3c0"
guard-env:
	uv venv --allow-existing -p 3.11 build/tools/mcp-guard
	VIRTUAL_ENV=build/tools/mcp-guard uv pip install $(GUARD)

guard:
	uv run --locked python -m baselines.guard

# Pin the first version of each pair and check the second. SPLIT is dev, test or all
SPLIT = dev
guard-versions:
	uv run --locked python -m baselines.guard_versions --split $(SPLIT)

score-versions:
	uv run --locked python -m eval.score_versions build/runs/versions

# List every wrong verdict of the full run with its reason, in results/v1-rc/errors.md
errors:
	uv run --locked python -m eval.errors results/v1-rc

# Draw the figures and write the tables of the full run, in results/v1-rc/
charts:
	uv run --locked python -m eval.charts results/v1-rc

# External test on MCPTox. Its files stay in build/ and are never committed
mcptox-snapshots:
	uv run --locked python -m harness.mcptox

mcptox:
	uv run --locked python -m baselines.guard build/external-mcptox/snapshots build/external-mcptox/runs
	uv run --locked python -m baselines.cisco build/external-mcptox/snapshots build/external-mcptox/runs

score-mcptox:
	uv run --locked python -m eval.score_mcptox
