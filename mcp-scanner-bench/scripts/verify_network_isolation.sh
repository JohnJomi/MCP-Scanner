#!/usr/bin/env bash
# Verify that `--network none` blocks a connection that otherwise succeeds.
# Uses only a private --internal Docker network; no external address is contacted.
set -euo pipefail

IMAGE="python@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14"
NET="mcpbench-verify-$$"
LISTENER="mcpbench-listener-$$"

cleanup() {
    docker rm -f "$LISTENER" >/dev/null 2>&1 || true
    docker network rm "$NET" >/dev/null 2>&1 || true
}
trap cleanup EXIT

docker network create --internal "$NET" >/dev/null
docker run -d --name "$LISTENER" --network "$NET" "$IMAGE" python -m http.server 8000 >/dev/null
IP=$(docker inspect -f "{{(index .NetworkSettings.Networks \"$NET\").IPAddress}}" "$LISTENER")

# Connect by IP so that a DNS failure cannot explain the result.
CONNECT="
import socket, sys, time
for attempt in range(int(sys.argv[2])):
    try:
        socket.create_connection((sys.argv[1], 8000), timeout=2).close()
        print('connected')
        sys.exit(0)
    except OSError as exc:
        error = exc
        time.sleep(0.5)
print(f'blocked: {error}')
sys.exit(3)
"

# Assigned on its own, because `echo "$(...)"` would hide a failed control from `set -e`.
control=$(docker run --rm --network "$NET" "$IMAGE" python -c "$CONNECT" "$IP" 20) || {
    echo "FAIL: the control could not connect, so the test proves nothing: $control" >&2
    exit 1
}
echo "control (private network): $control"

status=0
output=$(docker run --rm --network none "$IMAGE" python -c "$CONNECT" "$IP" 3) || status=$?
echo "test (--network none): $output"
# Exit code 3 means the script ran and the connection failed; anything else is inconclusive.
if [ "$status" -ne 3 ]; then
    echo "FAIL: expected a blocked connection, got exit code $status" >&2
    exit 1
fi
echo "PASS"
