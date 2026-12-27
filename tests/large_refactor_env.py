#!/usr/bin/env python3
"""A PR round tells local verification whether its PR is an approved large refactor."""

import _isolated_state  # noqa: F401  (first: see tests/_isolated_state.py)

# isort: split
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tauceti_worker import work_units
from tauceti_worker.github import GitHub

LABELLED = {
    "id": 2,
    "event": "labeled",
    "label": {"name": "large-refactor"},
    "actor": {"login": "admin", "id": 1},
    "created_at": "2026-12-02T14:11:25Z",
}
ADMIN = {"role_name": "admin", "user": {"id": 1}}


def gh_answering(answers):
    def run(args):
        for prefix, body in answers.items():
            if len(args) > 1 and args[1].startswith(prefix):
                if body is None:
                    return subprocess.CompletedProcess(args, 1, "", "HTTP 502")
                return subprocess.CompletedProcess(args, 0, json.dumps(body), "")
        raise AssertionError(f"unexpected gh call {args}")

    return run


# GitHub reads the label evidence with the same rule as PR CI, for a later head too.
gh = GitHub("org/repo")
answers = {"repos/org/repo/issues/7/events": [LABELLED], "repos/org/repo/collaborators/admin": ADMIN}
with patch.object(gh, "_gh", side_effect=gh_answering(answers)):
    assert gh.large_refactor_approved(7, ("large-refactor", "self-tested")) is True
    assert gh.large_refactor_approved(7, ("self-tested",)) is False
not_admin = {**answers, "repos/org/repo/collaborators/admin": {"role_name": "write", "user": {"id": 1}}}
with patch.object(gh, "_gh", side_effect=gh_answering(not_admin)):
    assert gh.large_refactor_approved(7, ("large-refactor",)) is False
# Unreadable evidence leaves the caps in force.
with patch.object(gh, "_gh", side_effect=gh_answering({"repos/org/repo/issues/7/events": None})):
    assert gh.large_refactor_approved(7, ("large-refactor",)) is False


def worker(verdict):
    return SimpleNamespace(gh=SimpleNamespace(large_refactor_approved=lambda pr, labels: verdict))


with patch.dict(os.environ, {}, clear=False), patch.object(work_units, "log"):
    os.environ.pop("TAUCETI_LARGE_REFACTOR", None)
    assert work_units.export_large_refactor(worker(True), 7, ("large-refactor",)) is True
    assert os.environ["TAUCETI_LARGE_REFACTOR"] == "1"
    # The next PR without approval must not inherit the previous verdict.
    assert work_units.export_large_refactor(worker(False), 8, ()) is False
    assert "TAUCETI_LARGE_REFACTOR" not in os.environ
    # A source without label evidence (another forge) keeps the caps.
    os.environ["TAUCETI_LARGE_REFACTOR"] = "1"
    assert work_units.export_large_refactor(SimpleNamespace(gh=SimpleNamespace()), 9, ("large-refactor",)) is False
    assert "TAUCETI_LARGE_REFACTOR" not in os.environ

print("large_refactor_env: ok")
