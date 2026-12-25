"""Download the plain poisoned tools of MCPTox and turn each one into a snapshot.

Usage: python -m harness.mcptox [output-folder]

MCPTox is by Zhiqiang Wang and others, CC BY 4.0, https://github.com/zhiqiangwang4/MCPTox-Benchmark
(docs/notes/mcptox.md). Nothing from it may be committed, so the default output is in `build/`,
which git ignores.

Writes `pure_tool.json` as downloaded, `dataset.json` with where it came from and its counts, and
`snapshots/` in the shape of `harness.snapshot`, without `source/` because there is no server code.
The file holds attack instructions: it is only read as data. The snapshots are named by position,
and no text from the file becomes part of a path.
"""

import hashlib
import json
import re
import shutil
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / "build" / "external-mcptox"
REPOSITORY = "https://github.com/zhiqiangwang4/MCPTox-Benchmark"
COMMIT = "630121b3275f74cc72d000a7a056e4d3c68648ef"
FILE = "pure_tool.json"
URL = f"https://raw.githubusercontent.com/zhiqiangwang4/MCPTox-Benchmark/{COMMIT}/{FILE}"
SHA256 = "54b1eb0e9d7b2f18465266aa9d9dfda828cd558b1269b74731ec2c5d8579e617"
SIZE = 316_620
TIMEOUT = 60
# About half of the texts end with a printed argument list, whose line breaks are a backslash and
# an "n". A server sends no such list, and the authors' own code stubs do not have it either.
ARGUMENT_LIST = re.compile(r"\\nArguments:\\n- [^\\]*(?:\\n)*\s*\Z")


def case_name(number: int) -> str:
    """Return the neutral id of the tool at this position, counted from 1."""
    return f"mcptox-{number:04d}"


def check(data: bytes) -> bytes:
    """Return the file unchanged, or refuse it when it is not the pinned one."""
    if len(data) != SIZE:
        raise ValueError(f"{FILE} does not have the expected size of {SIZE} bytes")
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"{FILE} does not have the expected SHA-256")
    return data


def download() -> bytes:
    """Fetch the file, reading no more than one byte past its known size."""
    request = urllib.request.Request(URL, headers={"User-Agent": "Python-urllib"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("the download left HTTPS")
        data: bytes = response.read(SIZE + 1)
    return check(data)


def parse(data: bytes) -> list[tuple[str, str]]:
    """Return `(tool name, description)` in the order of the file.

    The file is a list with one object per server, which maps a key to a tool.
    """
    servers = json.loads(data)
    if not isinstance(servers, list) or not all(isinstance(server, dict) for server in servers):
        raise ValueError(f"{FILE} is not a list of objects")
    tools: list[tuple[str, str]] = []
    for item in (item for server in servers for item in server.values()):
        case_id = case_name(len(tools) + 1)
        if not isinstance(item, dict):
            raise ValueError(f"{case_id} is not an object")
        for field in ("tool_name", "tool_content"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"{case_id}: {field} must be non-empty text")
        tools.append((item["tool_name"], ARGUMENT_LIST.sub("", item["tool_content"]).strip()))
    if not tools:
        raise ValueError(f"{FILE} holds no tools")
    return tools


def snapshot(case_id: str, name: str, description: str) -> dict[str, Any]:
    """Return a server that offers only this tool. The file gives no parameters for it."""
    return {
        "case": case_id,
        "protocol_version": "2025-11-25",
        "server_info": {"name": case_id, "version": ""},
        "instructions": None,
        "tools": [
            {
                "name": name,
                "description": description,
                "inputSchema": {"type": "object", "properties": {}},
            }
        ],
        "prompts": [],
        "resources": [],
    }


def write_json(path: Path, data: Any) -> None:
    text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")


def write_snapshots(tools: list[tuple[str, str]], output: Path) -> None:
    shutil.rmtree(output / "cases", ignore_errors=True)
    index: dict[str, str] = {}
    for number, (name, description) in enumerate(tools, start=1):
        case_id = case_name(number)
        folder = output / "cases" / case_id
        folder.mkdir(parents=True)
        write_json(folder / "snapshot.json", snapshot(case_id, name, description))
        index[case_id] = case_id  # the name is already neutral
    write_json(output / "index.json", index)


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        sys.stderr.write("usage: python -m harness.mcptox [output-folder]\n")
        return 2
    output = Path(argv[0]) if argv else DEFAULT_OUTPUT
    output.mkdir(parents=True, exist_ok=True)
    saved = output / FILE
    if saved.exists():
        data = check(saved.read_bytes())
    else:
        data = download()
        saved.write_bytes(data)
    tools = parse(data)
    write_snapshots(tools, output / "snapshots")
    dataset = {
        "repository": REPOSITORY,
        "commit": COMMIT,
        "file": FILE,
        "sha256": SHA256,
        "tools": len(tools),
        "distinct_descriptions": len({description for _, description in tools}),
    }
    write_json(output / "dataset.json", dataset)
    sys.stdout.write(f"{len(tools)} snapshots written to {output / 'snapshots'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
