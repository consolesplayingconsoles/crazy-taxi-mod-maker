#!/usr/bin/env bash
# Build this mod on the decomp's C: a copy of the decomp (CT_DECOMP, never edited) with the layers config.json lists applied in order
# (each ../layers/<name>/layer.patch), then this mod's own layer.patch, built by the decomp's own `make` and `make c`, into a copy of
# your disc (CT_IMAGE), with the mod's name under the title screen's logo (../tools/title/subtitle.py). Settings: .env (copy
# .env.sample).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$HERE/.env" ] || { echo "[ERROR] missing $HERE/.env: copy .env.sample and fill it in"; exit 1; }
set -a
# shellcheck disable=SC1091
source "$HERE/.env"
set +a
LAYERS="${LAYERS:-$HERE/../layers}"              # the skill's building blocks
TOOLS="${TOOLS:-$HERE/../tools}"                 # the skill's tools
WORK_DIR="${WORK_DIR:-$HERE/build}"              # gitignored
[ -d "$LAYERS" ] && [ -d "$TOOLS" ] || { echo "[ERROR] the skill's layers/ and tools/ are not beside this folder: set LAYERS and TOOLS in .env"; exit 1; }
[ -n "${CT_DECOMP:-}" ] && [ -d "$CT_DECOMP" ] || { echo "[ERROR] CT_DECOMP in .env is not a folder"; exit 1; }
[ -n "${CT_IMAGE:-}" ] && [ -f "$CT_IMAGE" ] || { echo "[ERROR] CT_IMAGE in .env is not a file"; exit 1; }
[ -f "$CT_DECOMP/.env" ] || { echo "[ERROR] the decomp has no .env: set it up as its README says"; exit 1; }
[ -f "$CT_DECOMP/1ST_READ.BIN" ] || { echo "[ERROR] the decomp is not set up: make setup GDI=\"your disc.gdi\" in it"; exit 1; }

NAME="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["name"])' "$HERE/config.json")"
SHARED="$(python3 -c 'import json, sys; print(" ".join(json.load(open(sys.argv[1])).get("layers", [])))' "$HERE/config.json")"
TREE="$WORK_DIR/tree"                            # the decomp with the layers applied; keeps its build/ for incremental builds
OUT="$WORK_DIR/Crazy Taxi [$NAME]"

echo "##STEP:tree"
# The decomp as it is, without its git data, builds or examples. No -t: a file rsync rewrites gets a fresh mtime, so it is built
# again. --delete: a removed change leaves no stale file.
mkdir -p "$TREE"
rsync -rlpD --checksum --delete --exclude=.git --exclude=/build --exclude=/examples --exclude=__pycache__ "$CT_DECOMP/" "$TREE/"
apply() {
  # The ceiling stops git finding a repo above the tree: inside one, git apply skips every path and still exits 0.
  [ -s "$2" ] || return 0
  echo "applying: $1"
  ( cd "$TREE" && GIT_CEILING_DIRECTORIES="$(dirname "$TREE")" git apply --whitespace=nowarn "$2" ) \
    || { echo "[ERROR] $1 does not apply cleanly"; exit 1; }
}
for l in $SHARED; do apply "layer $l" "$LAYERS/$l/layer.patch"; done
apply "this mod" "$HERE/layer.patch"

echo "##STEP:base"
# The decomp's own order: `make` first, the byte-for-byte build. It must end with MATCH.
( cd "$TREE" && make )

echo "##STEP:game"
# Then `make c`: the executable from the C (build/mbuild/game.bin).
( cd "$TREE" && make c )

echo "##STEP:title"
# The mod's name under the logo: SPRCOMM.BIN from your disc with the logo's lower tiles redrawn.
python3 "$TREE/tools/1-2-baseline/gdi_read.py" "$CT_IMAGE" SPRCOMM.BIN "$WORK_DIR/SPRCOMM.orig"
python3 "$TOOLS/title/subtitle.py" "$NAME" "$WORK_DIR/SPRCOMM.orig" "$TREE/1ST_READ.BIN" "$WORK_DIR/SPRCOMM.BIN"
FILES=("1ST_READ.BIN=$TREE/build/mbuild/game.bin" "SPRCOMM.BIN=$WORK_DIR/SPRCOMM.BIN")

echo "##STEP:disc"
rm -rf "$OUT"
python3 "$TREE/tools/8-build/disc_patch.py" "$CT_IMAGE" "$OUT" "${FILES[@]}"
echo "Built: $OUT"
