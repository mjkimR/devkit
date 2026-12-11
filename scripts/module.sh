#!/usr/bin/env bash
# Shared implementation for workspace development commands:
#   module.sh <action> [module|all] [selectors...] [extra args...]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
source ./scripts/_lib.sh

action=${1:?Expected an action}
requested_target=${2:-all}
target=$(resolve_module "$requested_target")
shift $(($# < 2 ? $# : 2))
validate_module "$target"
# The arguments as given, for the preflight's [FIX]; selectors are shifted off below.
# `${a[@]+"${a[@]}"}` expands an empty array under `set -u` on macOS's bash 3.2.
given=("$@")

# Named test categories and source areas; support packages and empty cache directories are not selectors.
areas() {
    local dir search=()
    if [ "$action" = test-e2e ]; then
        search=("$1"/tests/e2e "$1"/tests/e2e/* "$1"/tests/e2e/features/*)
    else
        search=(
            "$1"/tests/{unit,integration,e2e} "$1"/tests/{unit,integration,e2e}/* \
            "$1"/tests/{unit,integration,e2e}/features/* "$1"/src/*/features/*
        )
    fi
    for dir in "${search[@]}"; do
        [ -d "$dir" ] || continue
        [ -n "$(find "$dir" -type f -name '*.py' -not -path '*/__pycache__/*' -print -quit)" ] || continue
        case "$(basename "$dir")" in
            __pycache__|support|features) ;;
            *) basename "$dir" ;;
        esac
    done | sort -u | tr '\n' ' '
}

# Explicit repository/module paths may include pytest node suffixes. Named feature selectors collect the
# corresponding tests in every category and their source subtree (including embedded rule tests).
add_selector() {
    local base=$1 selector=$2 dir found=0 search_dirs=()
    if [ -e "${selector%%::*}" ]; then
        selected+=("$selector")
        return 0
    fi
    if [[ "$selector" == */* || "$selector" == *::* ]] && [ -e "$base/${selector%%::*}" ]; then
        selected+=("$base/$selector")
        return 0
    fi
    if [ "$action" = test-e2e ]; then
        search_dirs=("$base/tests/e2e/$selector" "$base/tests/e2e/features/$selector")
    else
        search_dirs=(
            "$base/tests/$selector" "$base"/tests/{unit,integration,e2e}/"$selector" \
            "$base"/tests/{unit,integration,e2e}/features/"$selector" \
            "$base"/src/*/"$selector" "$base"/src/*/features/"$selector"
        )
    fi
    for dir in "${search_dirs[@]}"; do
        if [ -d "$dir" ] && [ -n "$(find "$dir" -type f -name '*.py' -not -path '*/__pycache__/*' -print -quit)" ]; then
            selected+=("$dir")
            found=1
        fi
    done
    [ "$found" -eq 1 ] && return 0
    echo "Unknown area for $target: $selector" >&2
    echo "Available areas: $(areas "$base")" >&2
    echo "A path is taken from the repository root or from $base." >&2
    return 1
}

# Selectors (`just test devkit gate worktree -k foo`): the arguments before the first option replace a single
# module's default test paths; the rest go to pytest. `all` passes everything on, as pytest's own paths override
# the configured testpaths.
selected=()
if [ "$target" != all ]; then
    case "$action" in
        test|test-cov|test-e2e)
            module_path=$(resolve_module_path "$target")
            while [ $# -gt 0 ] && [ "${1#-}" = "$1" ]; do
                add_selector "$module_path" "$1" || exit 2
                shift
            done
            ;;
    esac
fi
# Assigned before the loop so a discovery failure aborts under `set -e`.
modules=$(list_modules)
# pytest-xdist: worksteal keeps the slow Git-hook tests from piling onto one worker;
# extra arguments come later, so `-n0` runs serially (for pdb or a single test).
xdist=(-n auto --maxprocesses 8 --dist worksteal)

if [ "$action" = init ]; then
    if [ "$target" = all ]; then
        uv sync --no-active --all-packages
    else
        # --inexact keeps the other workspace packages and the dev tools installed.
        uv sync --no-active --inexact --package "$target"
    fi
    exit 0
fi

# Repository dogfooding only: keep a direct path when the runner itself is under repair.
case "${DEVKIT_RUN_MODE:-compact}" in
    compact|raw) ;;
    *) echo "Expected DEVKIT_RUN_MODE=compact or raw" >&2; exit 2 ;;
esac

run_check() {
    if [ "${DEVKIT_RUN_MODE:-compact}" = raw ]; then
        uv run --no-active --no-sync "$@"
    else
        uv run --no-active --no-sync devkit run -- uv run --no-active --no-sync "$@"
    fi
}

# asyncio uses local sockets to wake its event loop from threads.
# Fail before pytest starts when a sandbox blocks those writes; the caller owns approval and retry.
case "$action" in
    test|test-cov|test-e2e)
        preflight=()
        if [ "$target" = all ]; then
            # Leading selectors are pytest paths. With no leading path, keep full-suite requirements;
            # option values (for example --basetemp) must not accidentally narrow a full run.
            for arg in "$@"; do
                [[ "$arg" == -* ]] && break
                preflight+=(--test-path "$arg")
            done
            if [ ${#preflight[@]} -eq 0 ] && [ "$action" = test-e2e ]; then
                for module in $modules; do
                    mpath=$(resolve_module_path "$module")
                    [ ! -d "$mpath/tests/e2e" ] || preflight+=(--test-path "$mpath/tests/e2e")
                done
            fi
        elif [ ${#selected[@]} -gt 0 ]; then
            for path in "${selected[@]}"; do preflight+=(--test-path "$path"); done
        elif [ "$action" = test-e2e ]; then
            preflight+=(--test-path "$module_path/tests/e2e")
        else
            preflight+=(--test-path "$module_path/tests" --test-path "$module_path/src")
        fi
        # Additional pytest paths after options can broaden an explicit/default module selection.
        # Ignore flags are deliberately not parsed: a false positive keeps the check conservative.
        if [ ${#preflight[@]} -gt 0 ]; then
            for arg in "$@"; do
                [ ! -e "${arg%%::*}" ] || preflight+=(--test-path "$arg")
            done
        fi
        uv run --no-active --no-sync python scripts/check_test_environment.py ${preflight[@]+"${preflight[@]}"} \
            -- just "$action" "$requested_target" ${given[@]+"${given[@]}"}
        ;;
esac

# Every pytest run loads the global-home isolation plugin (SPEC-dist-global-scope D9); its support directory is
# importable before pytest applies an ini pythonpath, and the environment reaches pytest through `devkit run`.
isolation=(-p distsupport.global_home)
export PYTHONPATH="$PWD/packages/devkit-dist/tests/support${PYTHONPATH:+:$PYTHONPATH}"

# One pytest session over every module: the root configuration lists all test paths.
if [ "$target" = all ]; then
    case "$action" in
        test)
            run_check pytest "${isolation[@]}" "${xdist[@]}" "$@"
            exit 0
            ;;
        test-e2e)
            e2e_paths=()
            for module in $modules; do
                mpath=$(resolve_module_path "$module")
                if [ -d "$mpath/tests/e2e" ]; then
                    e2e_paths+=("$mpath/tests/e2e")
                fi
            done
            if [ ${#e2e_paths[@]} -gt 0 ]; then
                run_check pytest "${isolation[@]}" "${xdist[@]}" "${e2e_paths[@]}" "$@"
            fi
            exit 0
            ;;
        test-cov)
            cov=()
            for module in $modules; do
                cov+=("--cov=$(resolve_module_path "$module")/src")
            done
            run_check pytest "${isolation[@]}" "${xdist[@]}" "${cov[@]}" --cov-config=pyproject.toml "$@"
            exit 0
            ;;
    esac
fi

for module in $modules; do
    should_run "$target" "$module" || continue
    path=$(resolve_module_path "$module")
    # Tests may also live beside the code (each rule's `tests/` folder under src), so src is collected too.
    test_paths=("$path/tests")
    if [ -d "$path/src" ]; then
        test_paths+=("$path/src")
    fi
    if [ ${#selected[@]} -gt 0 ]; then
        test_paths=("${selected[@]}")
    fi
    case "$action" in
        lint)
            run_check ruff check --fix "$path"
            run_check ruff format "$path"
            ;;
        lint-check)
            run_check ruff check "$path"
            run_check ruff format --check "$path"
            ;;
        check) run_check pyright "$path" ;;
        test) run_check pytest "${isolation[@]}" "${xdist[@]}" "${test_paths[@]}" "$@" ;;
        test-e2e)
            if [ ${#selected[@]} -gt 0 ]; then
                run_check pytest "${isolation[@]}" "${xdist[@]}" "${selected[@]}" "$@"
            elif [ -d "$path/tests/e2e" ]; then
                run_check pytest "${isolation[@]}" "${xdist[@]}" "$path/tests/e2e" "$@"
            fi
            ;;
        test-cov)
            COVERAGE_FILE=".coverage.$module" \
                run_check pytest "${isolation[@]}" "${xdist[@]}" --cov="$path/src" --cov-config=pyproject.toml \
                "${test_paths[@]}" "$@"
            ;;
        *) echo "Unknown action: $action" >&2; exit 1 ;;
    esac
done
