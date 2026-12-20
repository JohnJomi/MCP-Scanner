"""How test servers are run in Docker."""

from collections.abc import Sequence

BASE_IMAGE = "mcpbench-base:dev"


def run_args(image: str, command: Sequence[str]) -> list[str]:
    """Return `docker` arguments that run `command` in an isolated container over stdio."""
    return [
        "run",
        "--rm",
        "--interactive",
        "--init",
        "--network=none",
        "--read-only",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=16m",
        "--user=10001:10001",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--memory=256m",
        "--pids-limit=64",
        image,
        *command,
    ]
