#!/usr/bin/env bash
# Frontend commands of the devkit-viewer package (extensions/devkit-viewer/frontend); they need Node and npm:
#   viewer.sh install   npm ci (into the checkout's own node_modules: a link to another checkout's is removed first)
#   viewer.sh lint      prettier --check
#   viewer.sh format    prettier --write (applies what lint reports)
#   viewer.sh check     svelte-check, warnings fail
#   viewer.sh test      vitest
#   viewer.sh contract-index
#                       write the suite's contract index to DEVKIT_CONTRACT_INDEX (the evidence source viewer of
#                       devkit docs evidence): Vitest collects the tests without running them; exits 69 (unavailable)
#                       when node or node_modules is missing, so the report continues without it
#   viewer.sh probe DIR [ARGS...]
#                       vitest on the *.test.ts files under the absolute directory DIR outside src/ (a reviewer's
#                       throwaway probes), with the package's config and its dependencies resolved from the package;
#                       ARGS go to vitest
#   viewer.sh build     rebuild the committed page into src/devkit_viewer/static/ (artifact viewer-assets)
# Every action but install, in a task worktree without node_modules, links node_modules to the primary checkout's
# when that checkout of the same repository has it, so a worktree needs no network to run them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../extensions/devkit-viewer/frontend"

action=${1:?Expected an action: install, lint, format, check, test, contract-index, probe or build}

# The primary checkout (the first entry of `git worktree list`) when this script runs in another worktree of its own
# repository; any Git failure, or a copy of the script inside another repository, finds none.
primary_checkout() {
    local root top primary
    root=$(cd ../../.. && pwd -P)
    top=$(git rev-parse --show-toplevel 2>/dev/null) || return 1
    [[ $(cd "$top" && pwd -P) == "$root" ]] || return 1
    primary=$(git worktree list --porcelain 2>/dev/null | sed -n '1s/^worktree //p') || return 1
    [[ -n $primary && -d $primary ]] || return 1
    primary=$(cd "$primary" && pwd -P)
    [[ $primary != "$root" ]] || return 1
    printf '%s\n' "$primary"
}

if [[ $action == install ]]; then
    # npm ci replaces node_modules: through a link it would rewrite the primary checkout's dependencies.
    if [[ -L node_modules ]]; then
        rm node_modules
    fi
elif [[ ! -e node_modules && ! -L node_modules ]] && primary=$(primary_checkout); then
    shared="$primary/extensions/devkit-viewer/frontend/node_modules"
    if [[ -d $shared ]]; then
        ln -s "$shared" node_modules
        echo "note: linked node_modules to the primary checkout's dependencies ($shared)" >&2
    fi
fi
# EX_UNAVAILABLE of sysexits.h: devkit docs evidence reports the source viewer unavailable instead of failed.
unavailable=69
if [[ $action == contract-index ]]; then
    if ! command -v node >/dev/null 2>&1; then
        echo "error: node is not on PATH, so the viewer evidence source cannot run; install Node, then run \`just viewer install\`" >&2
        exit $unavailable
    fi
    if [[ ! -d node_modules ]]; then
        echo "error: viewer frontend dependencies are not installed (no extensions/devkit-viewer/frontend/node_modules); run \`just viewer install\` first" >&2
        exit $unavailable
    fi
fi
if [[ $action != install && ! -d node_modules ]]; then
    echo "error: viewer frontend dependencies are not installed (no extensions/devkit-viewer/frontend/node_modules); run \`just viewer install\` first" >&2
    exit 2
fi
case "$action" in
    install) npm ci --no-audit --no-fund ;;
    lint)
        status=0
        npm run --silent lint || status=$?
        if ((status != 0)); then
            echo "hint: run \`just viewer format\` to apply the formatting" >&2
            exit $status
        fi
        ;;
    format) npm run --silent format ;;
    check) npm run --silent check ;;
    test) npm run --silent test ;;
    contract-index)
        if [[ -z ${DEVKIT_CONTRACT_INDEX:-} ]]; then
            echo "error: contract-index needs DEVKIT_CONTRACT_INDEX (devkit docs evidence sets it)" >&2
            exit 2
        fi
        DEVKIT_WORKSPACE_ROOT=${DEVKIT_WORKSPACE_ROOT:-$(cd ../../.. && pwd)} node contract-index.ts
        ;;
    probe)
        dir=${2:?Expected the absolute directory of the probe tests}
        if [[ $dir != /* || ! -d $dir ]]; then
            echo "error: probe directory must be an existing absolute path: $dir" >&2
            exit 2
        fi
        dir=$(cd "$dir" && pwd -P)
        # vitest has no include flag, so a config beside the probes extends the package's: it collects DIR's tests and
        # resolves every dependency the package declares from the package, as a test under src/ would.
        config="$dir/.viewer-probe.vitest.config.mts"
        trap 'rm -f "$config"' EXIT
        cat >"$config" <<'CONFIG'
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
const root = process.env.VIEWER_PROBE_ROOT!;
const { default: base } = await import(join(root, 'vite.config.ts'));
const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
const dedupe = Object.keys({ ...pkg.dependencies, ...pkg.devDependencies, ...pkg.peerDependencies });
export default {
	...base,
	root,
	resolve: { ...base.resolve, dedupe },
	test: { ...base.test, dir: process.env.VIEWER_PROBE_DIR, include: ['**/*.test.ts'] }
};
CONFIG
        VIEWER_PROBE_ROOT=$PWD VIEWER_PROBE_DIR=$dir npx --no-install vitest run --config "$config" "${@:3}"
        ;;
    build) npm run --silent build:app ;;
    *) echo "Unknown action: $action (expected install, lint, format, check, test, contract-index, probe or build)" >&2; exit 2 ;;
esac
