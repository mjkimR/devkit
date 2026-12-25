import re, subprocess, sys
W = sys.argv[1]
def run(*a):
    return subprocess.run(["git","-C",W,*a],capture_output=True,text=True)
def show(c,f):
    r=run("show",f"{c}:{f}"); return r.stdout if r.returncode==0 else None
for m in sys.argv[2:]:
    p1, p2 = run("rev-parse", m+"^1").stdout.strip(), run("rev-parse", m+"^2").stdout.strip()
    mb = run("merge-base", p1, p2).stdout.strip()
    specs=set()
    for c in (p1,p2):
        out=run("grep","-h","-E","^id: SPEC-",c,"--","specs").stdout
        specs |= {l.split(":",2)[-1].strip() for l in out.splitlines()}
    def norm(t):
        t = re.sub(r"\bPROP-([a-z0-9][a-z0-9-]*[a-z0-9])\b", lambda x: f"SPEC-{x.group(1)}" if f"SPEC-{x.group(1)}" in specs else x.group(0), t)
        return re.sub(r"\[(SPEC-[a-z0-9-]+)\]", r"`\1`", t)
    files=[x for x in run("merge-tree","--write-tree","--name-only","--no-messages",p1,p2).stdout.split("\n")[1:] if x]
    for f in files:
        b,o,t=(show(c,f) for c in (mb,p1,p2))
        def k(s):
            if s is None: return "del"
            if s==b: return "same"
            return "id-only" if b is not None and norm(s)==norm(b) else "content"
        ko,kt=k(o),k(t)
        print(m[:9], f, ko, kt, "SETTLED" if "id-only" in (ko,kt) else "UNSETTLED")
