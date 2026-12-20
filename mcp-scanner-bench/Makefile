.PHONY: test lint typecheck sandbox-image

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
