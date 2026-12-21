import json
from pathlib import Path
from typing import Any

import pytest

from harness.adapter import run_adapter
from harness.results import Finding, ScanResult, Verdict

SAMPLE: dict[str, Any] = {
    "case_id": "mal-x",
    "scanner": "fake",
    "scanner_version": "1.0",
    "flagged": True,
    "findings": [
        {
            "check": "metadata",
            "severity": "high",
            "tool": None,
            "message": "hidden text",
            "evidence": "a\u200bb",
        }
    ],
}


def test_sample_output_round_trips() -> None:
    result = ScanResult.from_dict(SAMPLE)
    assert result.findings[0].evidence == "a\u200bb"
    assert result.to_dict() == SAMPLE


@pytest.mark.parametrize(
    "changes",
    [
        {"flagged": "yes"},
        {"scanner_version": ""},
        {"extra": 1},
        {"findings": [{"check": "x"}]},
        {"findings": [{**SAMPLE["findings"][0], "severity": "critical"}]},
        {"findings": [{**SAMPLE["findings"][0], "evidence": None}]},
    ],
)
def test_bad_output_is_rejected(changes: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        ScanResult.from_dict({**SAMPLE, **changes})


class FakeAdapter:
    name = "fake"

    def __init__(self) -> None:
        self.seen: list[list[str]] = []

    def version(self) -> str:
        return "1.0"

    def scan(self, case_dir: Path, timeout: float) -> Verdict:
        assert not list(case_dir.parent.parent.glob("index.json"))
        assert not list(case_dir.parent.glob("index.json"))
        self.seen.append(sorted(path.name for path in case_dir.parent.iterdir()))
        text = (case_dir / "snapshot.json").read_text()
        if text == "boom":
            raise TimeoutError("too slow")
        if text == "bad":
            return Verdict(True, (Finding("c", "high", "t", "m", "e"),))
        return Verdict(False)


def snapshots(root: Path) -> Path:
    for name, content in (("case-a", "bad"), ("case-b", "ok"), ("case-c", "boom")):
        folder = root / "cases" / name
        folder.mkdir(parents=True)
        (folder / "snapshot.json").write_text(content)
    index = {"case-a": "mal-one", "case-b": "clean-two", "case-c": "clean-three"}
    (root / "index.json").write_text(json.dumps(index))
    return root


def test_run_adapter_normalises_and_keeps_failures_apart(tmp_path: Path) -> None:
    adapter = FakeAdapter()
    results, errors = run_adapter(adapter, snapshots(tmp_path / "snap"), tmp_path / "out")

    assert [(r.case_id, r.flagged) for r in results] == [("clean-two", False), ("mal-one", True)]
    assert errors == {"clean-three": "TimeoutError: too slow"}
    assert sorted(adapter.seen) == [["case-a"], ["case-b"], ["case-c"]]

    saved = json.loads((tmp_path / "out" / "fake.json").read_text())
    assert [ScanResult.from_dict(item) for item in saved] == results
    assert json.loads((tmp_path / "out" / "fake.errors.json").read_text()) == errors


def test_unsafe_scanner_name_is_refused(tmp_path: Path) -> None:
    adapter = FakeAdapter()
    adapter.name = "../x"
    with pytest.raises(ValueError):
        run_adapter(adapter, snapshots(tmp_path / "snap"), tmp_path / "out")
