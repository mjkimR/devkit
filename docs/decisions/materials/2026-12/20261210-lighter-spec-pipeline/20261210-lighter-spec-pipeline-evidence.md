# Evidence recheck: lighter-spec-pipeline

Measured on the `plan-lighter-spec-pipeline` worktree at `628ddad78` (full history; the first commit is 2026-10-11, so
"since 2026-10-11" equals the whole history). Rerun: `python3 -I compact.py <worktree>` (about 90 s) and
`python3 -I eligible2.py <worktree>`; both scripts are below.

## Classification

- **records**: `specs/**`, `docs/proposals/**`, `docs/roadmap/**`, `docs/_archive/roadmap/**`.
- **materials**: `docs/materials/**` (reported apart from records).
- **living_docs**: other `docs/**`, `guides/**` and release documents.
- **source**: `.py` under `packages/*/src/` and `tools/*/src/`; **bundle**: non-`.py` under the same roots.
- **tests**: any path with a `tests` directory component, plus top-level `tests/`.
- **spec merge**: a first-parent merge whose subject is `chore(merge): integrate dev-<slug> into main` and whose
  diff (`merge^1..merge`) adds a `specs/**/spec.md` (a Unit).

## Draft claims against measurement

| Draft claim | Measured | Verdict |
| --- | --- | --- |
| 6,608 commits, 5,836 non-merge | 6,610 total, 5,843 non-merge, 767 merges | Off by a few; corrected |
| Records ~444k vs source 172k, tests 158k (~1.35:1) | Current tree: records 166,401 lines (4,314 files), source 81,720, tests 104,344 (0.89:1). Lines added over non-merge history: records 363,444, source 214,767, tests 227,250 (0.82:1) | Not reproducible in any variant; replaced |
| 4,223 of 5,836 (72%) record-only commits; 15% touch source or tests | 4,117 of 5,843 (70.5%) record-only; 879 (15.0%) touch source or tests | Share corrected; 15% holds |
| 285 spec merges | 362 `integrate dev-*` merges; 286 add a `spec.md` | Holds as 286 |
| 71 merges with < 30 source+bundle lines, 25.7k record lines, 39x source, 3.6x source+tests | 70 merges; 27,687 record lines added; 42.5x their 651 source+bundle lines changed; 3.0x source+tests lines added (9,146) | Corrected |
| `handoff-skips-remark-files`: 10 source, 287 record lines, 11 record commits | 10, 287 (in its own Unit directory), 11 | Holds |
| `merge-not-ff-auto`: 5 source, 202 record lines | 5, 202 (in its own Unit directory) | Holds |
| 301 of 335 specs `sdd-spec-feature`, 13 direct delivery | 301 feature, 21 `sdd-spec-bugfix`, 13 `direct-delivery` | Holds; bugfix added |
| Per Unit 7-15 record-only and 1-5 code commits | Over 286 Units: record-only median 7 (IQR 6-9, P10-P90 5-11, max 36); code median 2 (IQR 1-3) | Corrected to the IQR |
| "9 to 12 record files", "250 to 350 record lines" per tiny change | Not measured; one spot check is 202 | Removed |
| "the `session` path is rarely used" | Not observable: a session writes no records | Removed as a measurement |

## Commit model in practice

- 784 commits use the `chore(workflow): record` subject of `devkit workflow envelope commit` (13.4% of non-merge
  commits); 737 add one file. So the single-envelope command explains a minority of the 4,117 record-only commits.
- 408 record-only commits change `spec.md`, `plan.md` and `tasks.md` together: the combined manual commit
  `CAP-DLV-delivery-workflows#stage-commits-and-record-only-opt-in` already describes.
- The rest are manual record commits made at each stage boundary, as that rule's first sentence and
  `sdd-spec-feature` "Commits" require.

## Reach of part A (retro-classification proxy)

`eligible2.py` maps each changed line of `docs/capabilities/**` in a Unit's merge diff to the numbered bold rule
containing it (or to a non-rule section) and counts other Living Spec changes (`docs/architecture/`,
`docs/decisions/`, `docs/usecases/`). Over the 286 Units:

| Capability rules touched | Units |
| --- | --- |
| 0 | 108 (17 of them change no Living Spec file at all) |
| exactly 1 | 45 (5 of them change nothing else in the Living Spec) |
| 2 or more | 133 |

Limits: the proxy cannot see whether a Unit added an acceptance criterion beyond the rule (every Unit has acceptance
criteria by construction), counts entrypoint and frontmatter edits as non-rule changes, and counts the Unit's own
reconcile edits. A's reach is therefore between 5 and 45 Units of 286 (2% to 16%). The 17 Units without any Living
Spec change were already session-eligible under today's rule when no design choice was open.

## Scripts

### compact.py

```python
# Compact reproduction of PROP-lighter-spec-pipeline section 1 (read-only). Run: python3 -I compact.py /abs/repo
import subprocess, sys, re, statistics, collections as C
R = sys.argv[1]
def g(*a): return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, check=True).stdout
def cls(p):
    parts = p.split("/")
    if "tests" in parts[:-1] or parts[0] == "tests": return "tests"
    if p.startswith(("specs/", "docs/proposals/", "docs/roadmap/", "docs/_archive/roadmap/")): return "record"
    if p.startswith("docs/materials/"): return "materials"
    if p.startswith(("docs/", "handbook/", "guides/")): return "living_docs"
    if re.match(r"^(packages|tools)/[^/]+/src/", p): return "source" if p.endswith(".py") else "bundle"
    return "other"
def numstat(rev_args):  # list of (added, deleted, path) per commit
    out, cur = [], None
    for l in g("log", "--no-renames", "--numstat", "--format=@@%H %P %s", *rev_args).splitlines():
        if l.startswith("@@"): cur = []; out.append((l, cur))
        elif l.strip(): a, d, p = l.split("\t", 2); cur.append((0 if a == "-" else int(a), 0 if d == "-" else int(d), p))
    return out
print("commits total/non-merge/merge:", g("rev-list", "--count", "HEAD").strip(), g("rev-list", "--count", "--no-merges", "HEAD").strip(), g("rev-list", "--count", "--merges", "HEAD").strip())
# tree line counts (current HEAD)
tree = C.Counter()
for p in g("ls-tree", "-r", "--name-only", "HEAD").splitlines():
    k = cls(p)
    tree[k] += subprocess.run(["git", "-C", R, "show", f"HEAD:{p}"], capture_output=True, check=True).stdout.count(b"\n")
print("tree lines:", dict(tree))
# history: all non-merge commits, added lines per category
add = C.Counter(); rec_only = code = 0; n = 0
for hdr, files in numstat(["--no-merges", "HEAD"]):
    n += 1; cats = set()
    for a, d, p in files: add[cls(p)] += a; cats.add(cls(p))
    rec_only += cats <= {"record"}; code += bool(cats & {"source", "tests"})
print("history added (non-merge):", dict(add))
print(f"record-only {rec_only}/{n} = {100*rec_only/n:.1f}%; touch source/tests {code}/{n} = {100*code/n:.1f}%")
# spec merges: first-parent integrations of dev-* into main
merges = [l.split("\t") for l in g("log", "--first-parent", "--merges", "--format=%H\t%s", "HEAD").splitlines()]
spec = [h for h, s in merges if re.fullmatch(r"chore\(merge\): integrate dev-\S+ into main", s)]
small, ro, cc, adds_spec = 0, [], [], 0
rec_small = 0
for h in spec:
    st = g("diff", "--numstat", "--no-renames", f"{h}^1", h).splitlines()
    rows = [l.split("\t", 2) for l in st]
    sb = sum(int(r[0]) + int(r[1]) for r in rows if cls(r[2]) in ("source", "bundle") and r[0] != "-")
    spec_md = any(r[2].endswith("/spec.md") and r[2].startswith("specs/") and r[0] != "0" for r in rows)
    adds_spec += spec_md
    if sb < 30 and spec_md:
        small += 1; rec_small += sum(int(r[0]) for r in rows if cls(r[2]) == "record" and r[0] != "-")
    if spec_md:
        branch = g("log", "--no-merges", "--no-renames", "--numstat", "--format=@@%H", f"{h}^1..{h}").split("@@")[1:]
        cats = []
        for blk in branch:
            cs = {cls(l.split("\t", 2)[2]) for l in blk.splitlines()[1:] if l.count("\t") >= 2}
            cats.append(cs)
        ro.append(sum(1 for cs in cats if cs and cs <= {"record"})); cc.append(sum(1 for cs in cats if cs & {"source", "tests", "bundle"}))
print(f"integrate-dev merges on first-parent: {len(spec)}; adding spec.md: {adds_spec}; <30 src+bundle lines: {small}; their record lines added: {rec_small}")
q = lambda v: (statistics.median(v), statistics.quantiles(v, n=4, method="inclusive")[0], statistics.quantiles(v, n=4, method="inclusive")[2])
print("per spec Unit record-only commits median/Q1/Q3:", q(ro), "code commits:", q(cc))
```

### eligible2.py

```python
import subprocess, sys, re, collections as C
R=sys.argv[1]
def g(*a,check=True): return subprocess.run(["git","-C",R,*a],capture_output=True,text=True,check=check).stdout
merges=[l.split("\t") for l in g("log","--first-parent","--merges","--format=%H\t%s","HEAD").splitlines()]
spec=[h for h,s in merges if re.fullmatch(r"chore\(merge\): integrate dev-\S+ into main",s)]
RULE=re.compile(r"^(\d+)\. \*\*([^*]+)\*\*")
def rule_at(lines,i):
    for j in range(min(i,len(lines))-1,-1,-1):
        if lines[j].startswith("#"): return ("section",lines[j].strip())
        m=RULE.match(lines[j])
        if m: return ("rule",m.group(2).strip())
    return ("head","")
res=C.Counter()
for h in spec:
    files=g("diff","--name-only","--no-renames",f"{h}^1",h).splitlines()
    if not any(f.startswith("specs/") and f.endswith("/spec.md") for f in files): continue
    res["units"]+=1
    touched=set(); nonrule=False
    for f in [x for x in files if x.startswith("docs/capabilities/") and x.endswith(".md")]:
        new=g("show",f"{h}:{f}",check=False).splitlines(); old=g("show",f"{h}^1:{f}",check=False).splitlines()
        for hk in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@",g("diff","-U0","--no-renames",f"{h}^1",h,"--",f),re.M):
            os_,oc,ns,nc=int(hk[1]),int(hk[2] or 1),int(hk[3]),int(hk[4] or 1)
            spans=[(new,ns,nc)] if nc else [(old,os_,oc)]
            for src,s,c in spans:
                for i in range(s,s+max(c,1)):
                    k=rule_at(src,i) if src[i-1:i] and not RULE.match(src[i-1]) else (("rule",RULE.match(src[i-1])[2].strip()) if src[i-1:i] else ("head",""))
                    if k[0]=="rule": touched.add((f,k[1]))
                    else: nonrule=True
    other=any(x.startswith(("docs/architecture/","docs/decisions/","docs/usecases/")) for x in files)
    n=len(touched); key={0:"0",1:"1"}.get(n,"2+")
    res["rules="+key]+=1
    if n==1 and not other and not nonrule: res["exactly 1 rule, nothing else in Living Spec"]+=1
    if n==0 and not other and not nonrule: res["no Living Spec contract change"]+=1
print(dict(res))
```

## Intersection with small merges (challenger round 1)

`intersect.py` (same rule mapping as `eligible2.py`, restricted to the 70 small spec merges): 13 changed no Living
Spec file (already session-eligible when no choice was open), 9 touched exactly one capability rule, and 2 of those
changed nothing else in the Living Spec.
