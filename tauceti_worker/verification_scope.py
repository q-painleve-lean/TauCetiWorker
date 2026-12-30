"""Shared offline scope calculation with the selected source's routing context."""

import os

from tauceti_tools.local_scope import CANONICAL, MODULE, PINS, POLICIES, git, untracked
from tauceti_tools.local_scope import local_main as shared_local_main
from tauceti_tools.local_scope import scope as shared_scope

from .config import environment

__all__ = ["CANONICAL", "MODULE", "PINS", "POLICIES", "git", "local_main", "scope", "untracked"]


def local_main(root):
    """Reuse canonical-ref discovery with native content routing when selected."""
    configuration = os.environ.get("TAUCETI_SOURCE_GH_CONF")
    if not configuration:
        return shared_local_main(root)
    # The human-owned project settings remain unchanged for other consumers.
    # Only this offline lookup uses the native content configuration already
    # supplied to the source CLI, rather than defaulting to GitHub's origin.
    with environment(TAUCETI_CONF=configuration, TAUCETI_CONF_SOURCE=None, TAUCETI_CONF_SNAPSHOT=None):
        return shared_local_main(root)


def scope(root, base, policy):
    """Supply deletion metadata until QPainleve pins Tools with TauCetiTools #525."""
    selected = shared_scope(root, base, policy)
    if "deleted_modules" in selected or selected["mode"] != "full" or policy != "ordinary":
        return selected
    # Older Tools reports only the first reason. Check the entire diff before
    # allowing the planner to narrow a build. Keep the audit scope unchanged.
    if not selected["reason"].startswith("deleted module: "):
        return selected
    deleted = set()
    for name in selected["changed"]:
        if name in PINS:
            return selected
        if not name.endswith(".lean"):
            continue
        if not MODULE.fullmatch(name):
            return selected
        path = root / name
        if path.is_file():
            continue
        try:
            path.lstat()
        except FileNotFoundError:
            deleted.add(name[:-5].replace("/", "."))
        except OSError:
            return selected
        else:
            return selected  # A directory or dangling symlink is not a deletion.
    return dict(selected, broad_reasons=[], deleted_modules=sorted(deleted))
