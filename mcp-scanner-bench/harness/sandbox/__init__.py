"""How test servers are run in Docker."""

from collections.abc import Mapping, Sequence

BASE_IMAGE = "mcpbench-base:dev"
NETWORK_PREFIX = "mcpbench-"


def run_args(
    image: str,
    command: Sequence[str],
    network: str | None = None,
    env: Mapping[str, str] | None = None,
) -> list[str]:
    """Return `docker` arguments that run `command` in an isolated container over stdio.

    The container has no network unless `network` names a private sink network (see `sink.py`).
    """
    if network is not None and not network.startswith(NETWORK_PREFIX):
        raise ValueError(f"refusing to join a network the benchmark did not create: {network}")
    return [
        "run",
        "--rm",
        "--interactive",
        "--init",
        f"--network={network or 'none'}",
        "--read-only",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=16m",
        "--user=10001:10001",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--memory=256m",
        "--pids-limit=64",
        *(f"--env={name}={value}" for name, value in (env or {}).items()),
        image,
        *command,
    ]
