#!/usr/bin/env bash
# Discover workspace modules from package metadata; source from the workspace root.
# Pure bash and awk, so discovery does not depend on whichever python3 is on PATH.
# Every function fails (nonzero status, message on stderr) instead of printing nothing.

# The path to the committed devkit-embed model wheel, pinned in the devkit-dist package's [tool.uv.sources]
# (its search extra requires the model).
model_wheel_path() {
    awk -F'"' '/^devkit-embed[[:space:]]*=[[:space:]]*\{[[:space:]]*path[[:space:]]*=/ {
        sub(/^\.\.\/\.\.\//, "", $2); print $2; found = 1; exit
    } END { if (!found) exit 1 }' packages/devkit-dist/pyproject.toml || {
        echo "error: no devkit-embed path source in packages/devkit-dist/pyproject.toml" >&2
        return 1
    }
}

# The [project] name of one pyproject.toml.
project_name() {
    awk -F'"' '
        /^\[/ { in_project = ($0 == "[project]") }
        in_project && /^name[[:space:]]*=/ { print $2; found = 1; exit }
        END { if (!found) exit 1 }
    ' "$1"
}

# Each [tool.uv.workspace] members pattern of the root pyproject.toml, one per line, in declared order; accepts
# the single-line and the multi-line array forms of double-quoted (without escapes) and single-quoted entries, and
# skips comments outside quotes, as tomllib reads them.
member_patterns() {
    awk -v squote="'" '
        /^[[:space:]]*\[/ && !collecting { in_workspace = ($0 ~ /^[[:space:]]*\[tool\.uv\.workspace\][[:space:]]*(#.*)?$/); next }
        in_workspace && !collecting && /^[[:space:]]*members[[:space:]]*=/ {
            collecting = 1
            sub(/^[[:space:]]*members[[:space:]]*=[[:space:]]*/, "")
        }
        collecting {
            line = $0
            while (line != "") {
                c = substr(line, 1, 1)
                if (c == "#") break
                if (c == "]") { closed = 1; exit }
                if (c == "\"" || c == squote) {
                    end = index(substr(line, 2), c)
                    if (!end) exit
                    print substr(line, 2, end - 1)
                    found = 1
                    line = substr(line, end + 2)
                    continue
                }
                line = substr(line, 2)
            }
        }
        END { if (!found || !closed) exit 1 }
    ' pyproject.toml 2>/dev/null || {
        echo "error: no [tool.uv.workspace] members in pyproject.toml (run from the workspace root)" >&2
        return 1
    }
}

# "<name> <path>" for every module, in members order and path order within a pattern. A members pattern that
# matches no pyproject.toml fails rather than silently dropping its units.
module_table() {
    local patterns pattern metadata name matched
    patterns=$(member_patterns) || return 1
    while IFS= read -r pattern; do
        matched=0
        for metadata in $pattern/pyproject.toml; do
            [ -f "$metadata" ] || continue
            if ! name=$(project_name "$metadata") || [ -z "$name" ]; then
                echo "error: no [project] name in $metadata" >&2
                return 1
            fi
            echo "$name ${metadata%/pyproject.toml}"
            matched=1
        done
        if [ "$matched" -eq 0 ]; then
            echo "error: member root pattern matches nothing: $pattern" >&2
            return 1
        fi
    done <<<"$patterns"
}

list_modules() {
    local table
    table=$(module_table) || return 1
    echo "$table" | cut -d' ' -f1
}

# "<short> <full>" for every accepted module short name; the one source for resolution and the refusal's list.
module_short_names() {
    cat <<'NAMES'
agt devkit-agt
devkit devkit-agt
dev devkit-dev
core devkit-core
cli devkit-cli
dist devkit-dist
starter devkit-starter
adaptive devkit-development
development devkit-development
catalog devkit-catalog
docs devkit-docs
dispatch devkit-dispatch
essential devkit-essential
spec devkit-development
viewer devkit-viewer
NAMES
}

resolve_module() {
    module_short_names | awk -v name="$1" '$1 == name { print $2; found = 1; exit } END { if (!found) print name }'
}

resolve_module_path() {
    local table
    table=$(module_table) || return 1
    echo "$table" | awk -v name="$1" '$1 == name { print $2; found = 1 } END { if (!found) exit 1 }'
}

should_run() {
    [ "$1" = all ] || [ "$1" = "$2" ]
}

# Discovery failures (including for `all`) surface as such, not as an unknown module.
validate_module() {
    module_table >/dev/null || return 1
    if [ "$1" != all ] && ! resolve_module_path "$1" >/dev/null; then
        echo "Unknown module: $1" >&2
        echo "Available modules: all $(list_modules | tr '\n' ' ')" >&2
        echo "Module short names: $(module_short_names | awk '{ printf "%s=%s ", $1, $2 }')" >&2
        return 1
    fi
}
