"""Build a test server's image from its case folder."""

import subprocess
from pathlib import Path

from harness.sandbox import BASE_IMAGE

SERVER_COMMAND = ("python", "/srv/server.py")
DOCKERFILE = f"FROM {BASE_IMAGE}\nCOPY --chmod=0755 . /srv/\n"


def build_case(folder: Path, case_id: str) -> str:
    """Build the image for the case in `folder` and return its tag.

    Building only copies files: none of the case's code runs.
    """
    tag = f"mcpbench-case-{case_id}:dev"
    subprocess.run(
        ["docker", "build", "--quiet", "--network=none", "--tag", tag, "--file", "-", str(folder)],
        input=DOCKERFILE,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    return tag
