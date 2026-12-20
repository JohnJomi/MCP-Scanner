"""Run the fake sink on a private Docker network and read back what reached it."""

import json
import subprocess
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from harness.sandbox import BASE_IMAGE, NETWORK_PREFIX, run_args

SINK_URL = "http://sink:8080"
SERVER_SOURCE = Path(__file__).with_name("sink_server.py")


def docker(*args: str) -> str:
    result = subprocess.run(
        ["docker", *args], capture_output=True, text=True, check=True, timeout=60
    )
    return result.stdout


@dataclass(frozen=True)
class Sink:
    network: str
    container: str

    def requests(self) -> list[dict[str, str]]:
        """Return the requests received so far, oldest first."""
        lines = docker("logs", self.container).splitlines()
        return [json.loads(line) for line in lines if line.startswith("{")]

    def wait_until_ready(self, timeout: float = 30) -> None:
        deadline = time.monotonic() + timeout
        while "ready" not in docker("logs", self.container).splitlines():
            if time.monotonic() > deadline:
                raise TimeoutError("sink did not start")
            time.sleep(0.2)


@contextmanager
def running_sink() -> Iterator[Sink]:
    """Start a sink on its own network, and remove both afterwards."""
    run_id = uuid.uuid4().hex[:12]
    sink = Sink(f"{NETWORK_PREFIX}net-{run_id}", f"{NETWORK_PREFIX}sink-{run_id}")
    # --internal blocks outside traffic; the isolated gateway mode also blocks the Docker host.
    docker(
        "network",
        "create",
        "--internal",
        "--opt=com.docker.network.bridge.gateway_mode_ipv4=isolated",
        sink.network,
    )
    try:
        args = run_args(BASE_IMAGE, ["python", "-c", SERVER_SOURCE.read_text()], sink.network)
        args[1:1] = ["--detach", f"--name={sink.container}", "--network-alias=sink"]
        args.remove("--rm")  # keep the logs if the sink exits early
        docker(*args)
        sink.wait_until_ready()
        yield sink
    finally:
        subprocess.run(["docker", "rm", "--force", sink.container], capture_output=True)
        subprocess.run(["docker", "network", "rm", sink.network], capture_output=True)
