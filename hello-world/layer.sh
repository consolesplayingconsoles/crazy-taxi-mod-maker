#!/usr/bin/env bash
# Edit the mod as normal source files, then store it back as layer.patch.
#
#   bash layer.sh edit     # build/edit = the decomp with config.json's layers and this mod's layer.patch applied
#   ... edit files in build/edit ...
#   bash layer.sh save     # the changes in build/edit -> layer.patch
#
# build/edit is a throwaway git repo: its one commit is the decomp with the layers applied, so the diff is exactly this mod, new files
# included. The decomp (CT_DECOMP) is only read. Settings: .env, as build.sh.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CMD="${1:-}"
[ "$CMD" = edit ] || [ "$CMD" = save ] || { echo "usage: bash layer.sh edit|save"; exit 1; }
[ -f "$HERE/.env" ] || { echo "[ERROR] missing $HERE/.env: copy .env.sample and fill it in"; exit 1; }
set -a
# shellcheck disable=SC1091
source "$HERE/.env"
set +a
LAYERS="${LAYERS:-$HERE/../layers}"              # the skill's building blocks
WORK_DIR="${WORK_DIR:-$HERE/build}"              # gitignored
EDIT="$WORK_DIR/edit"
PATCH="$HERE/layer.patch"

G() { git -C "$EDIT" -c core.autocrlf=false -c commit.gpgsign=false -c user.name=layer -c user.email=layer@local "$@"; }
apply() {
  # The ceiling stops git finding a repo above the tree: inside one, git apply skips every path and still exits 0.
  [ -s "$2" ] || return 0
  echo "applying: $1"
  ( cd "$EDIT" && GIT_CEILING_DIRECTORIES="$(dirname "$EDIT")" git apply --whitespace=nowarn "$2" )
}

if [ "$CMD" = edit ]; then
  [ -d "$LAYERS" ] || { echo "[ERROR] the skill's layers/ is not beside this folder: set LAYERS in .env"; exit 1; }
  [ -n "${CT_DECOMP:-}" ] && [ -d "$CT_DECOMP" ] || { echo "[ERROR] CT_DECOMP in .env is not a folder"; exit 1; }
  if [ -d "$EDIT/.git" ] && [ "${FORCE:-}" != 1 ] && G add -A && ! G diff --cached --binary | cmp -s - "$PATCH"; then
    echo "[ERROR] $EDIT has unsaved changes. Run 'bash layer.sh save' first (or FORCE=1 to discard them)."; exit 1
  fi
  SHARED="$(python3 -c 'import json, sys; print(" ".join(json.load(open(sys.argv[1])).get("layers", [])))' "$HERE/config.json")"
  rm -rf "$EDIT"
  mkdir -p "$EDIT"
  rsync -rlpD --exclude=.git --exclude=/build --exclude=/examples --exclude=__pycache__ "$CT_DECOMP/" "$EDIT/"
  for l in $SHARED; do
    apply "layer $l" "$LAYERS/$l/layer.patch" || { echo "[ERROR] layer $l does not apply cleanly"; exit 1; }
  done
  G init -q
  G add -A
  G commit -q -m "the decomp and the layers under this mod"
  # Without its .git, save refuses the tree: a patch that did not apply is never overwritten with an empty one.
  apply "this mod" "$PATCH" || { rm -rf "$EDIT/.git"; echo "[ERROR] layer.patch does not apply cleanly"; exit 1; }
  echo "Edit the files in: $EDIT"
else
  [ -d "$EDIT/.git" ] || { echo "[ERROR] nothing to save: run 'bash layer.sh edit' first"; exit 1; }
  G add -A
  G diff --cached --binary > "$PATCH.tmp"
  mv "$PATCH.tmp" "$PATCH"
  echo "Saved: $PATCH"
  G diff --cached --stat
fi
