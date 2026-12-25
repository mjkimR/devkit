#!/usr/bin/env bash
# Create the small Git repository the viewer-verify feature map uses: fixture.sh DIR (DIR must not exist yet).
set -euo pipefail

dir=${1:?Expected the directory to create}
if [[ -e $dir ]]; then
    echo "error: $dir already exists; name a new directory" >&2
    exit 2
fi
mkdir -p "$dir/.devkit" "$dir/docs/system/designs" "$dir/docs/work/roadmap"
touch "$dir/.devkit/config.toml"

cat >"$dir/docs/system/designs/DESIGN-a.md" <<'DOC'
---
id: DESIGN-a
title: Design A
summary: "Links to a section of another document and to a missing file."
status: active
---
# [DESIGN-a] Design A

[Peer section](DESIGN-b.md#details)

[Missing file](../gone/missing.md)
DOC

# Text before and after the target section, so only a real scroll brings its heading to the top.
{
    cat <<'DOC'
---
id: DESIGN-b
title: Design B
summary: "Long enough that its section needs scrolling."
status: active
---
# [DESIGN-b] Design B

DOC
    for i in {1..60}; do printf 'Paragraph %s before the section.\n\n' "$i"; done
    printf '## Details\n\n'
    for i in {1..60}; do printf 'Paragraph %s of the section.\n\n' "$i"; done
} >"$dir/docs/system/designs/DESIGN-b.md"

cat >"$dir/docs/work/roadmap/MS-example.md" <<'DOC'
---
id: MS-example
title: Example milestone
summary: "Shown on the dashboard."
status: planned
created_at: 2026-01-01
depends_on: []
---
# [MS-example] Example milestone
DOC

# Only `git init`: the viewer reads saved files, so the fixture needs no commit or Git identity.
git -C "$dir" init -q -b main
echo "$dir"
