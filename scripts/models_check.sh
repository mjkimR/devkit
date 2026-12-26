#!/usr/bin/env bash
# Run every TLA+ model of this repository's invariant documents (needs Java and the checker, `just tlc-fetch`).
# Every model runs even when an earlier one fails; the script fails when one failed or when it found none.
# A passing run writes the model's record.json, so a changed record shows up in `git diff`.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
shopt -s nullglob

found=0
failed=()
for model in docs/direction/invariants/*/INV-*/model docs/packages/*/direction/invariants/*/INV-*/model; do
    [[ -d "$model" ]] || continue
    found=$((found + 1))
    id=$(basename "$(dirname "$model")")
    echo "==> $id"
    uv run --no-active devkit docs model check "$id" || failed+=("$id")
done

if ((found == 0)); then
    echo "error: no model found under docs/direction/invariants/ or docs/packages/*/direction/invariants/" >&2
    exit 1
fi
if ((${#failed[@]} > 0)); then
    echo "error: ${#failed[@]} of $found models failed: ${failed[*]}" >&2
    exit 1
fi
echo "[OK: $found models passed]"
