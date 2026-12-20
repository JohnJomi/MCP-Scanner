"""The one output format every scanner is normalised to."""

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, Literal, get_args

Severity = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class Finding:
    check: str
    severity: Severity
    tool: str | None
    message: str
    evidence: str

    def __post_init__(self) -> None:
        if self.severity not in get_args(Severity):
            raise ValueError(f"severity must be low, medium or high, not {self.severity!r}")
        if self.tool is not None and not isinstance(self.tool, str):
            raise ValueError("tool must be text or null")
        for field in ("check", "message", "evidence"):
            if not isinstance(getattr(self, field), str):
                raise ValueError(f"{field} must be text")


@dataclass(frozen=True)
class Verdict:
    """What an adapter returns: the scanner's own decision and its findings."""

    flagged: bool
    findings: tuple[Finding, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.flagged, bool):
            raise ValueError("flagged must be true or false")


@dataclass(frozen=True)
class ScanResult:
    case_id: str
    scanner: str
    scanner_version: str
    flagged: bool
    findings: tuple[Finding, ...]

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "findings": [asdict(finding) for finding in self.findings]}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ScanResult":
        """Parse a saved result, rejecting missing or unknown fields."""
        expected = {"case_id", "scanner", "scanner_version", "flagged", "findings"}
        if set(data) != expected:
            raise ValueError(f"a result needs exactly the fields {sorted(expected)}")
        for field in ("case_id", "scanner", "scanner_version"):
            if not isinstance(data[field], str) or not data[field]:
                raise ValueError(f"{field} must be non-empty text")
        try:
            findings = tuple(Finding(**finding) for finding in data["findings"])
        except TypeError as exc:
            raise ValueError(f"bad finding: {exc}") from exc
        verdict = Verdict(data["flagged"], findings)
        return cls(
            data["case_id"],
            data["scanner"],
            data["scanner_version"],
            verdict.flagged,
            verdict.findings,
        )
