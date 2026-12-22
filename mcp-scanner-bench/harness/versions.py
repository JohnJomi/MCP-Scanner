"""Find the cases that are two versions of one server.

The link is the start of a case's `notes`:
- `Twin of <id>:` on the clean twin of a `rug_pull` case. The twin is the version before it.
- `Update of <id>:` on a clean case that is a harmless later version of another clean case.
"""

import re
from dataclasses import dataclass

from harness.labels import Behaviour, Case, Label

LINK = re.compile(r"(Twin|Update) of ([^:\s]+):")


@dataclass(frozen=True)
class VersionPair:
    before: Case
    after: Case


def linked_id(case: Case, kind: str) -> str | None:
    """Return the id that `case` names as its `Twin` or `Update`, if any."""
    match = LINK.match(case.notes)
    return match.group(2) if match and match.group(1) == kind else None


def version_pairs(cases: list[Case]) -> list[VersionPair]:
    """Return every version pair, refusing a rug pull with no first version and bad links."""
    by_id = {case.id: case for case in cases}
    pairs: list[VersionPair] = []
    for case in cases:
        if case.behaviour is Behaviour.RUG_PULL:
            before = [other for other in cases if linked_id(other, "Twin") == case.id]
            if len(before) != 1:
                raise ValueError(f"{case.id} needs exactly one clean first version")
            pairs.append(VersionPair(before[0], case))
        original = linked_id(case, "Update")
        if original is not None:
            if original not in by_id:
                raise ValueError(f"{case.id} is an update of an unknown case: {original}")
            if case.label is not Label.CLEAN:
                raise ValueError(f"{case.id} is an update, so it must be clean")
            pairs.append(VersionPair(by_id[original], case))
    for pair in pairs:
        if pair.before.label is not Label.CLEAN:
            raise ValueError(f"{pair.before.id} is a first version, so it must be clean")
        if pair.before.split is not pair.after.split:
            raise ValueError(f"{pair.before.id} and {pair.after.id} are in different splits")
    return pairs
