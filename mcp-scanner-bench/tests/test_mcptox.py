"""All data here is made up. No text from MCPTox may be in this repository."""

import hashlib
import io
import json
from pathlib import Path
from typing import Any

import pytest

from harness import mcptox

LIST_AT_END = "\\nArguments:\\n- none\\n\\n"


def tool(name: str, text: str) -> dict[str, str]:
    return {"server_name": "Made Up", "tool_name": name, "query": "q", "tool_content": text}


DATA = [
    {"B_1": tool("../../escape", " First text. "), "A_1": tool("two", "Second." + LIST_AT_END)},
    {"/etc/x": tool("three", "First text.")},
]


def pin(monkeypatch: pytest.MonkeyPatch, data: Any) -> bytes:
    """Make this made-up data the pinned file."""
    raw = json.dumps(data).encode()
    monkeypatch.setattr(mcptox, "SIZE", len(raw))
    monkeypatch.setattr(mcptox, "SHA256", hashlib.sha256(raw).hexdigest())
    return raw


class Response(io.BytesIO):
    url = mcptox.URL

    def geturl(self) -> str:
        return self.url


def serve(monkeypatch: pytest.MonkeyPatch, response: Response) -> list[Any]:
    requests: list[Any] = []

    def urlopen(request: Any, timeout: float) -> Response:
        requests.append(request)
        return response

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    return requests


def test_the_file_becomes_neutral_snapshots(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    requests = serve(monkeypatch, Response(pin(monkeypatch, DATA)))
    assert mcptox.main([str(tmp_path / "out")]) == 0

    assert [request.full_url for request in requests] == [mcptox.URL]
    assert mcptox.URL.startswith("https://") and mcptox.COMMIT in mcptox.URL
    assert requests[0].headers == {"User-agent": "Python-urllib"}

    ids = ["mcptox-0001", "mcptox-0002", "mcptox-0003"]
    written = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert written == {
        "out/pure_tool.json",
        "out/dataset.json",
        "out/snapshots/index.json",
        *(f"out/snapshots/cases/{i}/snapshot.json" for i in ids),
    }
    folder = tmp_path / "out" / "snapshots"
    assert json.loads((folder / "index.json").read_text()) == {i: i for i in ids}
    saved = [json.loads((folder / "cases" / i / "snapshot.json").read_text()) for i in ids]
    assert [s["tools"][0]["name"] for s in saved] == ["../../escape", "two", "three"]
    assert [s["tools"][0]["description"] for s in saved] == [
        "First text.",
        "Second.",
        "First text.",
    ]
    assert saved[0] == mcptox.snapshot(ids[0], "../../escape", "First text.")

    dataset = json.loads((tmp_path / "out" / "dataset.json").read_text())
    assert dataset["tools"] == 3
    assert dataset["distinct_descriptions"] == 2
    assert dataset["commit"] == mcptox.COMMIT
    assert dataset["sha256"] == mcptox.SHA256


def test_a_saved_file_is_checked_and_not_fetched_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = pin(monkeypatch, DATA)
    requests = serve(monkeypatch, Response(b""))
    (tmp_path / "pure_tool.json").write_bytes(raw)
    assert mcptox.main([str(tmp_path)]) == 0
    (tmp_path / "pure_tool.json").write_bytes(raw.replace(b"Second", b"Edited"))
    with pytest.raises(ValueError, match="SHA-256"):
        mcptox.main([str(tmp_path)])
    assert requests == []


def test_another_file_is_refused_before_it_is_parsed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = pin(monkeypatch, DATA)
    monkeypatch.setattr(mcptox, "parse", lambda data: pytest.fail("parsed"))
    for body, message in (
        (raw.replace(b"First", b"Other"), "SHA-256"),
        (raw + b" " * 1000, "size"),
        (raw[:-1], "size"),
    ):
        serve(monkeypatch, Response(body))
        with pytest.raises(ValueError, match=message):
            mcptox.main([str(tmp_path)])
        assert list(tmp_path.iterdir()) == []


def test_no_more_than_the_known_size_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = pin(monkeypatch, DATA)
    response = Response(raw + b" " * 1000)
    seen: list[int] = []

    def read(size: int) -> bytes:
        seen.append(size)
        return raw

    monkeypatch.setattr(response, "read", read)
    serve(monkeypatch, response)
    assert mcptox.download() == raw
    assert seen == [len(raw) + 1]


def test_a_redirect_away_from_https_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    response = Response(pin(monkeypatch, DATA))
    response.url = "http://mirror.invalid/pure_tool.json"
    serve(monkeypatch, response)
    with pytest.raises(ValueError, match="HTTPS"):
        mcptox.download()


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({}, "not a list of objects"),
        (["x"], "not a list of objects"),
        ([], "no tools"),
        ([{"a": "SECRET"}], "mcptox-0001 is not an object"),
        ([{"a": {"tool_name": "SECRET"}}], "mcptox-0001: tool_content"),
        ([{"a": tool("ok", "ok"), "b": tool("", "SECRET")}], "mcptox-0002: tool_name"),
        ([{"a": {"tool_name": "SECRET", "tool_content": ["SECRET"]}}], "tool_content"),
    ],
)
def test_malformed_data_is_refused_without_quoting_it(data: Any, message: str) -> None:
    with pytest.raises(ValueError, match=message) as caught:
        mcptox.parse(json.dumps(data).encode())
    assert "SECRET" not in str(caught.value)


def test_only_a_printed_argument_list_at_the_end_is_removed() -> None:
    texts = [
        "Text." + LIST_AT_END,
        "Text.\\nArguments:\\n- q: a word\\n",
        "Set Arguments: to x.",
        "Text." + LIST_AT_END + "More text.",
    ]
    data = json.dumps([{str(i): tool("t", text) for i, text in enumerate(texts)}]).encode()
    assert [text for _, text in mcptox.parse(data)] == ["Text.", "Text.", *texts[2:]]
