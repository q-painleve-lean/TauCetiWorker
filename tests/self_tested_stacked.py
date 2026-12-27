#!/usr/bin/env python3
"""Only PRs targeting main can use self-tested to start review before CI finishes."""

import _isolated_state  # noqa: F401  (first: see tests/_isolated_state.py)

# isort: split
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tauceti_worker.survey import PRInfo


def pr(base, labels, rollup=()):
    return PRInfo.from_json(
        {
            "number": 951,
            "headRefOid": "a" * 40,
            "headRefName": "codex/toric-boundary-charts-verified",
            "baseRefName": base,
            "labels": [{"name": name} for name in labels],
            "statusCheckRollup": list(rollup),
        }
    )


for base in ("main", "codex/finite-field-surface-intersections"):
    labelled = pr(base, ("awaiting-dependency", "self-tested"))
    assert labelled.self_tested == (base == "main"), base
    assert labelled.review_ready == (base == "main"), base
    # Without the label both bases wait for a successful build.
    plain = pr(base, ("awaiting-dependency",))
    assert not plain.self_tested and not plain.review_ready, base
    built = pr(base, (), [{"context": "build", "state": "SUCCESS"}])
    assert built.review_ready, base
    # A failed `scope` guard still blocks a self-tested review, on any base.
    scoped = pr(base, ("self-tested",), [{"context": "scope", "state": "FAILURE"}])
    assert not scoped.review_ready, base
# The lint-repair exclusion is unchanged.
assert not pr("feature", ("self-tested", "lint-repair")).self_tested

print("self_tested_stacked: ok")
