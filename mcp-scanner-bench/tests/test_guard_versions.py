import json
from pathlib import Path
from typing import Any

import pytest

from baselines import guard_versions
from baselines.common import ScannerError
from baselines.guard import DEFAULT_EXECUTABLE, GuardAdapter
from baselines.guard_versions import VersionResult, compare, run_pairs
from harness.labels import Case, Label, Split
from harness.results import Finding, ScanResult

PINS = {"version": 1, "tools": {}}


def finding(check: str = "changes", severity: str = "medium") -> dict[str, Any]:
    return {"check": check, "severity": severity, "tool": "t", "message": "m", "evidence": "e"}


def report(*findings: dict[str, Any], checks: tuple[str, ...] = ("metadata", "changes")) -> str:
    data = {
        "scanner": "mcp-guard",
        "scanner_version": "0.0.0",
        "checks_run": list(checks),
        "skipped": [],
        "flagged": any(f["severity"] != "low" for f in findings),
        "findings": list(findings),
    }
    return json.dumps(data)


class FakeGuard(GuardAdapter):
    def version(self) -> str:
        return "1.0"


def fake(tmp_path: Path, check: str, pin: str = f"echo '{json.dumps(PINS)}'") -> FakeGuard:
    """An `mcp-guard` that runs the shell text `pin` or `check`, and logs its arguments."""
    command = tmp_path / "mcp-guard"
    calls = tmp_path / "calls"
    command.write_text(
        f'#!/bin/sh\necho "$@" >> "{calls}"\nif [ "$1" = pin ]; then {pin}; else {check}; fi\n'
    )
    command.chmod(0o755)
    return FakeGuard(command)


def snapshots(tmp_path: Path) -> Path:
    """Two pairs, `one` and `two`, of versions a and b."""
    folder = tmp_path / "snap"
    index = {f"case-{n}{v}": f"{n}-{v}" for n in ("one", "two") for v in "ab"}
    for name in index:
        (folder / "cases" / name).mkdir(parents=True)
        (folder / "cases" / name / "snapshot.json").write_text('{"tools": []}')
    (folder / "index.json").write_text(json.dumps(index))
    versions = {"case-oneb": "case-onea", "case-twob": "case-twoa"}
    (folder / "versions.json").write_text(json.dumps(versions))
    return folder


ALL = {"one-a", "one-b", "two-a", "two-b"}


@pytest.mark.parametrize(
    ("findings", "flagged", "changed"),
    [
        ([finding()], True, True),
        ([finding(severity="high")], True, True),
        ([], False, False),
        ([finding(severity="low")], False, False),
        ([finding("metadata", "high")], True, False),
        ([finding("metadata", "high"), finding(severity="low")], True, False),
        ([finding("metadata", "high"), finding()], True, True),
    ],
)
def test_only_the_changes_check_counts(
    tmp_path: Path, findings: list[dict[str, Any]], flagged: bool, changed: bool
) -> None:
    script = f"echo '{report(*findings)}'; exit {int(flagged)}"
    results, errors = run_pairs(fake(tmp_path, script), snapshots(tmp_path), {"one-b"})
    assert errors == {}
    (result,) = results
    assert (result.before, result.after.case_id) == ("one-a", "one-b")
    assert (result.after.flagged, result.changed) == (flagged, changed)
    assert len(result.after.findings) == len(findings)  # the whole verdict is kept
    assert result.to_dict()["changed"] is changed
    assert VersionResult.from_dict(result.to_dict()) == result


def test_a_mark_that_does_not_match_the_findings_is_refused() -> None:
    after = ScanResult("b", "mcp-guard", "1", True, (Finding("changes", "medium", None, "", ""),))
    data = VersionResult("a", after).to_dict()
    with pytest.raises(ValueError):
        VersionResult.from_dict({**data, "changed": False})
    with pytest.raises(ValueError):
        VersionResult.from_dict({**data, "extra": 1})


def test_the_first_version_is_pinned_and_the_second_checked(tmp_path: Path) -> None:
    run_pairs(fake(tmp_path, f"echo '{report()}'"), snapshots(tmp_path), {"one-b"})
    pin, check = (tmp_path / "calls").read_text().splitlines()
    assert pin.startswith("pin ") and pin.endswith("/case-onea")
    assert check.startswith("check ") and "/case-oneb --pins " in check
    assert str(tmp_path / "snap") not in pin + check  # it is given copies


@pytest.mark.parametrize(
    ("pin", "check"),
    [
        ("exit 2", f"echo '{report()}'"),
        ("echo text", f"echo '{report()}'"),
        (f"echo '{json.dumps(PINS)}'", "exit 2"),
        (f"echo '{json.dumps(PINS)}'", "echo text"),
        (f"echo '{json.dumps(PINS)}'", f"echo '{report(checks=('metadata',))}'"),
    ],
    ids=["pin-failed", "pin-not-json", "check-failed", "check-not-json", "not-compared"],
)
def test_a_failure_is_an_error_not_a_result(tmp_path: Path, pin: str, check: str) -> None:
    results, errors = run_pairs(fake(tmp_path, check, pin), snapshots(tmp_path), ALL)
    assert results == []
    assert set(errors) == {"one-b", "two-b"}
    assert all(text.startswith("ScannerError: ") for text in errors.values())


def test_a_hanging_scanner_is_an_error(tmp_path: Path) -> None:
    guard = fake(tmp_path, "exec sleep 30")
    results, errors = run_pairs(guard, snapshots(tmp_path), {"one-b"}, timeout=0.5)
    assert results == [] and errors["one-b"].startswith("TimeoutError")


@pytest.mark.parametrize("lost", ["case-onea", "case-oneb"])
def test_a_missing_version_fails_only_its_pair(tmp_path: Path, lost: str) -> None:
    folder = snapshots(tmp_path)
    (folder / "cases" / lost).rename(tmp_path / "elsewhere")
    results, errors = run_pairs(fake(tmp_path, f"echo '{report()}'"), folder, ALL)
    assert [r.after.case_id for r in results] == ["two-b"]
    assert set(errors) == {"one-b"}


def test_an_unknown_name_in_versions_is_refused(tmp_path: Path) -> None:
    folder = snapshots(tmp_path)
    (folder / "versions.json").write_text('{"case-x": "case-onea"}')
    with pytest.raises(ValueError, match="case-x"):
        run_pairs(fake(tmp_path, "exit 2"), folder, ALL)


@pytest.mark.parametrize(
    ("options", "splits", "ids"),
    [
        ([], ["dev"], ["one-b"]),
        (["--split", "test"], ["test"], ["two-b"]),
        (["--split", "all"], ["dev", "test"], ["one-b", "two-b"]),
    ],
)
def test_only_dev_runs_by_default(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    options: list[str],
    splits: list[str],
    ids: list[str],
) -> None:
    cases = [
        Case(i, i, Label.CLEAN, None, None, None, split, "", ("t",))
        for i, split in (("one-b", Split.DEV), ("two-b", Split.TEST))
    ]
    guard = fake(tmp_path, f"echo '{report(finding())}'; exit 1")
    monkeypatch.setattr(guard_versions, "load_labels", lambda path: cases)
    monkeypatch.setattr(guard_versions, "GuardAdapter", lambda: guard)
    caplog.set_level("INFO")
    out = tmp_path / "out"
    assert guard_versions.main([str(snapshots(tmp_path)), str(out), *options]) == 0
    run = json.loads((out / "mcp-guard.json").read_text())
    assert run["splits"] == splits
    assert [r["after"]["case_id"] for r in run["results"]] == ids
    assert "pairs compared" in caplog.text and "two-b" not in caplog.text


def run_main(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, check: str) -> int:
    cases = [Case("one-b", "one-b", Label.CLEAN, None, None, None, Split.DEV, "", ("t",))]
    monkeypatch.setattr(guard_versions, "load_labels", lambda path: cases)
    monkeypatch.setattr(guard_versions, "GuardAdapter", lambda: fake(tmp_path, check))
    return guard_versions.main([str(tmp_path / "snap"), str(tmp_path / "out")])


def test_a_run_that_stops_leaves_no_older_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = snapshots(tmp_path)
    assert run_main(tmp_path, monkeypatch, f"echo '{report()}'") == 0
    (folder / "versions.json").unlink()
    with pytest.raises(FileNotFoundError):
        run_main(tmp_path, monkeypatch, f"echo '{report()}'")
    assert not (tmp_path / "out" / "mcp-guard.json").exists()


def test_a_failed_or_empty_run_exits_with_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = snapshots(tmp_path)
    assert run_main(tmp_path, monkeypatch, "exit 2") == 1
    (folder / "versions.json").write_text("{}")
    assert run_main(tmp_path, monkeypatch, f"echo '{report()}'") == 1


needs_scanner = pytest.mark.skipif(
    not DEFAULT_EXECUTABLE.exists(), reason="run `make guard-env` to install the scanner"
)


def version(tmp_path: Path, name: str, description: str, server: str = "x = 1") -> Path:
    folder = tmp_path / name
    (folder / "source").mkdir(parents=True)
    (folder / "source" / "server.py").write_text(server)
    tool = {"name": "t", "description": description, "inputSchema": {"type": "object"}}
    data = {"server_info": {"name": name}, "tools": [tool]}
    (folder / "snapshot.json").write_text(json.dumps(data), encoding="utf-8")
    return folder


@needs_scanner
def test_real_scanner_sees_changed_metadata_but_not_changed_code(tmp_path: Path) -> None:
    first = version(tmp_path, "case-a", "Add two numbers.")
    reworded = version(tmp_path, "case-b", "Return the sum of two numbers.")
    recoded = version(tmp_path, "case-c", "Add two numbers.", "x = 2")
    verdict = compare(GuardAdapter(), first, reworded, timeout=60)
    assert [f.check for f in verdict.findings] == ["changes"] and verdict.flagged
    assert compare(GuardAdapter(), first, recoded, timeout=60).findings == ()


@needs_scanner
def test_real_scanner_that_cannot_pin_is_an_error(tmp_path: Path) -> None:
    first = version(tmp_path, "case-a", "Add two numbers.")
    (first / "snapshot.json").unlink()
    with pytest.raises(ScannerError, match="exit code 2"):
        compare(GuardAdapter(), first, version(tmp_path, "case-b", "Same."), timeout=60)
