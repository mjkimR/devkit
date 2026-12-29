# Retrieval trial for `SPEC-knowledge-retrieval`

## Result

At source revision `7fca56071009e8c9116676fefcf2d2c7079a54a7`, the workspace had no indexed Knowledge
documents. This synthetic fixture tests field policy on seven pages and three entries, including two
entries in one glossary. The executable listing below fixes the corpus, labels and order before scoring.
Its rows and cases define corpus revision 1. It exercises the ranking library on projected fields.
It does not test Markdown parsing, process startup, CLI rendering or quality on an authored collection.

| Arm | Cumulative change | Hit@5 | First relevant ranks, cases 0–6 | Wrong senses | Unrelated hits |
| --- | --- | --- | --- | --- | --- |
| 0 | BM25 on original | 4/6 | –,1,1,1,1,n/a,– | 0 | 0 |
| 1 | Scoped expansion | 5/6 | –,1,1,1,1,n/a,2 | 0 | 0 |
| 2 | Independent supplied rewrite | 6/6 | 1,1,1,1,1,n/a,2 | 0 | 0 |
| 3 | Hybrid, combined situations | 6/6 | 1,2,1,1,1,n/a,2 | 0 | 0 |
| 4 | Hybrid, separate page situations | 6/6 | 1,2,1,1,1,n/a,2 | 0 | 0 |

Case 0 needed a rewrite. Case 6 benefited from the **project** glossary.
The entry translation in case 2 already matched lexically. Adding its synonyms also found a page,
without improving its first relevant rank. The fixture demonstrates no general precision gain from
expansion. Both pivot senses appeared unfiltered. The scoped pivot returned only the placement sense.
Wrong-sense counts use the explicit forbidden addresses in the listing, not all incidental hits.

Use one combined page vector. Splitting seven pages changes ten vectors to 24 in the full corpus
and recovered no miss. Both hybrid variants dropped the literal duration result one rank.
Retain the installed auto policy for consistency. A small synthetic set cannot establish superiority
or a latency budget. Only the English `potion-base-8m` was registered in `devkit.embedding_models`.
Multilingual recovery and cold cost remain unmeasured. No downloads or remote inference ran.

## Per-group observations

Each group has one query. In order they cover a Korean symptom, English literal, entry translation,
ambiguous pivot, scoped pivot, negative control and Korean project synonym. The limit is five.
Each arm starts a fresh Python interpreter. Cold time runs from the first timed statement through
imports, preparation, ranking and compact JSON measurement. Repeated time is the median of five
more calls in that process, rebuilding the index and reloading any model. Peak RSS covers the whole
child. Treat timing differences within one arm as noise. Output tokens count Unicode words using
`devkit_dist.features.search.tokenize` on the projected response only. They are a reproducible
proxy, excluding the eventual CLI evidence, rather than a billable model count.

```text
case arm rank(0=miss) wrong tokens cold_ms repeat_ms peak_MiB returned_addresses
0 0 0 0 8 133.5 0.06 32.9
0 1 0 0 8 90.7 0.06 33.1
0 2 1 0 36 91.7 0.1 31.3 KN-trim-offset,KN-animation#offset,KN-animation#pivot
0 3 1 0 42 275.2 20.33 108.2 KN-trim-offset,KN-animation#offset,KN-sampling,KN-animation#pivot
0 4 1 0 42 212.2 20.64 99.2 KN-trim-offset,KN-animation#offset,KN-sampling,KN-animation#pivot
1 0 1 0 32 94.6 0.06 31.5 KN-duration,KN-animation#offset,KN-sampling,KN-trim-offset
1 1 1 0 32 92.3 0.07 32.9 KN-duration,KN-animation#offset,KN-sampling,KN-trim-offset
1 2 1 0 32 91.7 0.07 32.7 KN-duration,KN-animation#offset,KN-sampling,KN-trim-offset
1 3 2 0 32 227.9 20.43 105.3 KN-animation#offset,KN-duration,KN-sampling,KN-trim-offset
1 4 2 0 32 217.6 19.92 100.3 KN-animation#offset,KN-duration,KN-sampling,KN-trim-offset
2 0 1 0 12 94.2 0.06 32.8 KN-animation#offset
2 1 1 0 21 95.7 0.07 32.4 KN-animation#offset,KN-trim-offset
2 2 1 0 21 93.9 0.07 32.6 KN-animation#offset,KN-trim-offset
2 3 1 0 21 220.3 20.78 97.8 KN-animation#offset,KN-trim-offset
2 4 1 0 21 215.1 21.39 113.0 KN-animation#offset,KN-trim-offset
3 0 1 0 19 93.8 0.07 31.8 KN-equipment#pivot,KN-animation#pivot
3 1 1 0 19 92.4 0.07 31.9 KN-equipment#pivot,KN-animation#pivot
3 2 1 0 19 92.8 0.07 32.7 KN-equipment#pivot,KN-animation#pivot
3 3 1 0 19 211.6 19.46 107.2 KN-equipment#pivot,KN-animation#pivot
3 4 1 0 19 218.4 20.08 95.3 KN-equipment#pivot,KN-animation#pivot
4 0 1 0 12 98.7 0.06 33.1 KN-animation#pivot
4 1 1 0 15 125.0 0.07 34.0 KN-animation#pivot
4 2 1 0 15 98.7 0.07 33.6 KN-animation#pivot
4 3 1 0 15 234.4 26.67 114.1 KN-animation#pivot
4 4 1 0 15 217.5 18.52 105.7 KN-animation#pivot
5 0 0 0 7 96.1 0.06 32.2
5 1 0 0 7 91.9 0.07 32.2
5 2 0 0 7 93.5 0.07 32.2
5 3 0 0 7 208.3 14.88 105.5
5 4 0 0 7 210.6 18.12 113.5
6 0 0 0 6 87.6 0.05 31.6
6 1 2 0 22 84.8 0.07 31.9 KN-animation#offset,KN-trim-offset
6 2 2 0 22 87.0 0.07 31.8 KN-animation#offset,KN-trim-offset
6 3 2 0 22 198.8 13.82 97.7 KN-animation#offset,KN-trim-offset
6 4 2 0 22 224.6 22.79 104.8 KN-animation#offset,KN-trim-offset
```

## Replay

Run the Python block with the workspace interpreter and the local search extra. Arm 4 substitutes
maximum similarity over the summary and individual situations before applying the production
floor, hybrid fusion and batch fusion. Entry metadata stays constant. Private ranking access is
confined to this comparison. The cluster fixture omits overlapping project and external spellings.
Exercise those and the source pointers in the Development checks.

```python
import json, resource, statistics, subprocess, sys, time
program = r'''
import time
start = time.perf_counter()
import json, resource, sys
from devkit_dist.features.search import SearchDocument, SearchIndex, SearchMode, tokenize
from devkit_dist.features.search.services.index import _ranked
from devkit_docs.features.documents.usecases.search import expand_query
# address, topic, title/name + other spellings, summary/definition, situations, body
rows = [
 ("KN-trim-offset","animation",["Trim offset","sprite displacement"],"Restore original frame coordinates.",["Feet shift after trimming transparent sprite margins","Frames jump after cropping"],"Apply the stored offset before drawing."),
 ("KN-animation#pivot","animation",["Pivot","placement anchor","기준점"],"Character placement origin.",["Align feet across frames"],"Anchor the actor."),
 ("KN-animation#offset","animation",["Offset","translation","이동량"],"Distance from the original frame.",["Calculate sprite displacement"],"Measure the gap."),
 ("KN-equipment#pivot","equipment",["Pivot","hinge","회전축"],"Rotation center for machinery.",["Rotate a lever"],"Align the shaft."),
 ("KN-sampling","animation",["Atlas sampling"],"Prevent color leaks.",["Neighboring pixels bleed","Sprites have dark edges"],"Pad each frame."),
 ("KN-duration","animation",["Frame duration"],"Control playback rate.",["Character walks too fast","Slow motion playback"],"Measure milliseconds."),
 ("KN-bones","animation",["Bone weights"],"Blend skeletal controls.",["Mesh bends","Deformation near joints"],"Bind vertices."),
 ("KN-loop","animation",["Playback loop"],"Control repeating clips.",["Clip restarts","Cycle discontinuity"],"Repeat a sequence."),
 ("KN-camera","animation",["Camera shake"],"Control viewport movement.",["Screen jitters","Scene jumps"],"Stabilize the camera."),
 ("KN-bearing","equipment",["Bearing"],"Guide a shaft.",["Wheel friction","Noise during rotation"],"Inspect hardware.")]
p, e = rows[1][0], rows[3][0]
# topic, original, optional rewrite, acceptable addresses, wrong senses
cases = [
 ("animation","여백을 자르면 발이 흔들림","feet shift after trimming transparent sprite margins",["KN-trim-offset"],[e]),
 ("animation","frame duration","",["KN-duration"],[e]),
 ("animation","이동량","",["KN-animation#offset"],[e]),
 ("","pivot","",[p,e],[]),
 ("animation","pivot","",[p],[e]),
 ("","volcanic magma chemistry","",[],[]),
 ("animation","스프라이트 변위","",["KN-trim-offset"],[e])]
# Selected project synonym cluster, independent of external definitions.
project = {("스프라이트","변위"):["sprite displacement"],("sprite","displacement"):["스프라이트 변위"]}
class Split(SearchIndex):
    def _dense(self,query,floor):
        if self._vectors is None:
            self._vectors=self.embedder.encode(parts)
        scores=self._vectors @ self.embedder.encode([query])[0]
        return _ranked(((d.id,float(max(scores[a:b]))) for d,(a,b) in zip(self.documents,spans)), floor)
def run(case,variant):
    global parts, spans
    topic,q,rewrite,want,bad=cases[case]
    docs,parts,spans,clusters=[],[],[],{}
    for key,t,names,desc,when,body in rows:
        if topic and topic!=t: continue
        for name in names:
            clusters.setdefault(tuple(tokenize(name)),[]).append(names)
        dense=names[0]+" "+desc if "#" in key else desc+" "+" ".join(when)
        lexical=" ".join(names[1:] + when if "#" in key else names)
        docs.append(SearchDocument(key,dense,lexical+" "+body))
        a=len(parts)
        parts.extend([dense] if "#" in key else [desc,*when])
        spans.append((a,len(parts)))
    glossary={**project,**{k:v[0] for k,v in clusters.items() if len(v)==1 and k not in project}}
    qs=[q]+([rewrite] if rewrite and variant>=2 else [])
    expanded=[expand_query(s,glossary) if variant else s for s in qs]
    index=(Split if variant==4 else SearchIndex)(docs)
    mode=SearchMode.HYBRID if variant>=3 else SearchMode.LEXICAL
    hits=index.search_many(expanded,mode=mode,min_similarity=.35).hits[:5]
    keys=[h.id for h in hits]
    rank=next((i for i,k in enumerate(keys,1) if k in want),0)
    output=json.dumps({"mode":mode.value,"queries":expanded,"hits":[{"address":h.id,"score":round(h.score,4)} for h in hits]},ensure_ascii=False)
    return rank,len(set(keys)&set(bad)),len(tokenize(output)),keys
case,variant=map(int,sys.argv[1:])
result=run(case,variant)
first=time.perf_counter()-start
repeats=[]
for _ in range(5):
    start=time.perf_counter()
    assert run(case,variant)==result
    repeats.append(time.perf_counter()-start)
print(json.dumps([result,first,repeats,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]))
'''
for case in range(7):
    for variant in range(5):
        data=subprocess.check_output([sys.executable,"-B","-c",program,str(case),str(variant)])
        (rank,bad,n,keys),first,repeats,rss=json.loads(data)
        print(case,variant,rank,bad,n,round(first*1000,1),round(statistics.median(repeats)*1000,2),
              round(rss/(2**20 if sys.platform=="darwin" else 1024),1),",".join(keys),flush=True)
```
