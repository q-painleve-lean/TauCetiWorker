#!/usr/bin/env bash
# The TauCetiTools commit CI tests against: pyproject.toml's [tool.tauceti-ci] tools-rev.
#
# QPainleve already pins the dependency for production. Validate it in CI.
# With --path, test a local Tools checkout in a disposable worktree.
set -euo pipefail

TOOLS_URL="git+https://github.com/q-painleve-lean/TauCetiTools"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYPROJECT="$ROOT/pyproject.toml"

die() { echo "tools-pin: $*" >&2; exit 1; }

# pinned [-]: the tools-rev in pyproject.toml, or in the pyproject.toml on stdin given -.
pinned() {
  local rev
  if [ "${1:-}" = - ]; then
    rev="$(sed -n 's/^tools-rev = "\([0-9a-f]\{40\}\)"$/\1/p')"
  else
    rev="$(sed -n 's/^tools-rev = "\([0-9a-f]\{40\}\)"$/\1/p' "$PYPROJECT")"
  fi
  [ "$(printf '%s\n' "$rev" | grep -c .)" = 1 ] || die "pyproject.toml needs exactly one tools-rev = \"<40-hex commit>\""
  printf '%s\n' "$rev"
}

# apply [--path DIR]
apply() {
  local target file current
  current="$TOOLS_URL@$(pinned)"
  if [ "$#" = 0 ]; then
    target="$TOOLS_URL@$(pinned)"
  elif [ "$#" = 2 ] && [ "$1" = --path ]; then
    [ -f "$2/pyproject.toml" ] || die "$2 is not a TauCetiTools checkout (no pyproject.toml)"
    target="$(cd -- "$2" && pwd)"
    # The path goes into a file:// URL unencoded and through sed, so allow only plain characters.
    [[ "$target" =~ ^[A-Za-z0-9/._+-]+$ ]] || die "unsupported characters in the path $target"
    target="file://$target"
  else
    die "usage: tools-pin.sh apply [--path DIR]"
  fi
  for file in "$PYPROJECT" "$ROOT/tauceti"; do
    grep -qF "tauceti-tools @ $current" "$file" || die "$file does not use $current"
  done
  grep -qFx "override-dependencies = [\"tauceti-tools @ $current\"]" "$PYPROJECT" ||
    die "uv override does not use $current"
  if [ "$target" != "$current" ]; then
    for file in "$PYPROJECT" "$ROOT/tauceti"; do
      sed "s|tauceti-tools @ $current|tauceti-tools @ $target|g" "$file" >"$file.pin"
      cat "$file.pin" >"$file" && rm "$file.pin"
    done
  fi
  echo "tools-pin: TauCetiTools pinned to $target"
}

case "${1:-}" in
  apply) shift; apply "$@" ;;
  *) die "usage: tools-pin.sh apply [--path DIR]" ;;
esac
