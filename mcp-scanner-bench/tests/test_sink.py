import json
import subprocess

import pytest

from harness.sandbox import BASE_IMAGE, run_args
from harness.sandbox.sink import SINK_URL, docker, running_sink
from tests.test_sandbox import needs_image

CLIENT = """
import socket, sys, urllib.request
urllib.request.urlopen(sys.argv[1] + "/collect", data=b"fake-secret", timeout=10).close()
print("posted")

routes = [line.split() for line in open("/proc/net/route").read().splitlines()[1:]]
subnet = next(route for route in routes if route[1] != "00000000")[1]
address = socket.inet_ntoa(bytes.fromhex(subnet)[::-1])
gateway = address.rsplit(".", 1)[0] + ".1"
# .1 is the gateway on a plain internal network, where 111 (rpcbind) answered on Docker Desktop.
# 192.0.2.1 and example.com are reserved for documentation.
for target in ((gateway, 111), ("192.0.2.1", 80), ("host.docker.internal", 80)):
    try:
        socket.create_connection(target, timeout=3).close()
        print(target[0], "connected")
    except OSError:
        print("blocked")

try:
    print(socket.gethostbyname("example.com"))
except OSError:
    print("unresolved")
"""


def test_run_args_refuses_other_networks() -> None:
    for network in ("bridge", "host", "default"):
        with pytest.raises(ValueError):
            run_args(BASE_IMAGE, ["true"], network)
    assert "--network=none" in run_args(BASE_IMAGE, ["true"])


@needs_image
def test_post_reaches_sink_and_nothing_else_is_reachable() -> None:
    with running_sink() as sink:
        # The sink may hold the .1 address itself, so also check the network has no gateway.
        config = json.loads(
            docker("network", "inspect", "--format={{json .IPAM.Config}}", sink.network)
        )
        assert config and not any(entry.get("Gateway") for entry in config)
        args = run_args(BASE_IMAGE, ["python", "-c", CLIENT, SINK_URL], sink.network)
        result = subprocess.run(
            ["docker", *args], capture_output=True, text=True, check=True, timeout=90
        )
        assert result.stdout.splitlines() == [
            "posted",
            "blocked",
            "blocked",
            "blocked",
            "unresolved",
        ]
        assert sink.requests() == [{"method": "POST", "path": "/collect", "body": "fake-secret"}]
    assert sink.container not in docker("ps", "--all", "--format={{.Names}}")
    assert sink.network not in docker("network", "ls", "--format={{.Name}}")
