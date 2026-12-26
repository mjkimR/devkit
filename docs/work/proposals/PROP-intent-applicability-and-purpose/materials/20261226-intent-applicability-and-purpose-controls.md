# Controls for Intent selection

## Recheck at `80caa42a959f3558371176c3d60051c60a2c14cd`

The original pickup and Scout evidence at `b03b4ae3e229fcb0b4e6ab47d5f2bde8f607d169`
agree with the split request. No local or remote Development branch was listed for
`SPEC-project-steering-reading`. The earlier spike's direction, background, decision, documents
capability and docs package inputs had no Git changes from `2e842cfed67796758b3d087df9f4150d6adbaa8c`.
No active spec was listed. This checkout has four Intent records, no package docs or Steering
directory, and two background files of 23,504 and 1,475 bytes. No populated-package claim follows.

The repository reader still maps to `CAP-DOCS-document-model` and `DESIGN-choice-identity`
under literal `docs list --file`. A glob still reports `DOCS_ENTRYPOINTS_PATH_INVALID`.
The documents area and lookup owner returned no choices. Checking the undeclared-subject gap
through all namespaces yielded 19 delegation and one writing row. The adaptive owner returned six.
I checked all four Intent summaries and their bases, the direct-discovery Situation, the rule
and citation paths for owner selection and record form and the incoming replacement chains.
`ADR-direct-scout-discovery` §4 replaces only the word fallback, intermediary discovery and early
brief obligations in the corresponding decisions. `ADR-grouped-docs-only` §4 removes the layout
transition. The background changes in `ADR-namespace-steering-directories`,
`ADR-namespace-steering-registers` and `ADR-purpose-grouped-docs` leave Intent separate.
No replacement was listed for `ADR-intent-records`, `ADR-human-decision-authority`,
`ADR-document-graph-projection` or `ADR-direct-scout-discovery`.

The Scout left syntax, projection and runtime coverage open. I checked the public choices flags,
`ChoicesUseCase`, repository snapshot, `ChoiceReader`, physical `Extent` and `docs graph schema`.
The service already sets rows by identity but excludes basis from equality. Accumulate reasons
before that collapse. Preserve the existing validation for literal locators and premises.
The schema and `models/graph.py` expose Document, Unresolved, Interaction, ContentItem and Step.
Intent has no indexed ID. The proposed links cannot be read from an existing citation.
No new runtime behavior was executed.

## Reproduced fixture

I ran the Python block in the inherited spike in memory. It returned the following counts.
The script tests terminal globstar examples and graph shape only. The full language, package
visibility, source checks and diagnostics are Development acceptance tests.

| Adaptive query | Matched records and distinct file reasons |
| --- | --- |
| Shop cart source | base 1, shop 1, cart 1 |
| Shop cart source and test | base 2, shop 2, cart 2 |
| Shop stock | base 1, shop 1 |
| Add project `packages/*/src/cart/**` | one extra hit in shop cart and one in books cart |
| Books cart with that pattern | base 1 and cross 1 |

The script includes the cross record. The first three rows above omit it. Base is a project
`**` record. Shop covers `packages/shop/**`. Cart has the proposal's two patterns.
For delivery, register shop and books at their corresponding directories. Put shop and cart
in the shop root with independent subjects. Add `Applies: shop/intent/cart` to the shop feature.
Add an explicit-only control. Use one common Situation for the three hits and exercise a second actor
outside it. A second matching pattern on one record adds a reason without a passage. A shop `**`
must never contribute in books. Check zero-segment `**`, malformed patterns, hidden examples,
duplicate stems and changed offsets.

## Purpose and authoring comparison

The inherited graph returned seven nodes and seven edges. Cart advances access and price,
both advance common, then common advances d, d advances e and e advances f. A missing link
and a back edge were detected. Test those independently, then add a self-loop, a malformed line,
a planned parent, a retired parent and a disallowed sibling. Retain unaffected branches.

| Operation | Explicit adoption only | Extended reader | Reader plus graph |
| --- | --- | --- | --- |
| Author | Per-feature links, goals in prose | Two file patterns and two parent lines once | Same author work plus mapping and schema checks |
| Area move | Repair physical links | Same plus refresh source coordinates, no key change | Also rebuild nodes and test filtered views |
| Ask why | Read prose manually | One complete closure per selection before paging | Short joins, at least two traversals for five hops |

A hypothetical `Intent` node with `SELECTS` to `Passage` and `ADVANCES` to another
`Intent` could copy the content model of UX interactions and steps. A passage joined to
both parents returns two rows. The projection still needs the reader for applicability when
GraphQLite is absent. Keep the reader alone. A second representation saves no authoring work.

## Applying the evidence

Use a constructed fixture, with each numbered premise below supplied by a decision in the test
workspace. None of the examples claims a policy in this repository.

1. The project requires that the customer can finish checkout with a keyboard. It leaves the
   position of the total open. This is the project Priority passage selected by `**`.
2. The package requires that a customer see the total before payment. The package and cart
   passages have separate subjects. The package matches `packages/shop/**`.
3. Cart displays the total immediately above the payment button. The source, test and direct
   feature link explain its selection. It advances keyboard access and price clarity, each
   declared on its own line. A copy adjustment to the button can use all three choices without
   consulting the customer. A staff-only export from the same file falls outside these Situations.

For the refinement control give a local declaration the project subject and link to the exact
adopted project passage. A local ordering choice stays within the grant. An instruction to remove
keyboard access does not. A supplied `Within` claim cannot create the freedom it asserts.
If independent decisions demand incompatible orders with no precedence, report both passages and
the cost of moving the total. Leave the order unchanged pending resolution and continue unrelated
edits. An additional matching pattern cannot settle that conflict.

## Independent control calculation

An in-memory Python check passed all eight assertions below on the Planning checkout.
This is a finite example with two disjoint roots and valid patterns. It counts reasons for one
selected passage per record and assumes valid evidence. It does not implement the proposed reader.

```python
from fnmatch import fnmatchcase
from collections import defaultdict
from itertools import product
def match(p, f):
    a, b = p.split('/'), f.split('/')
    next_steps = {(0,0)}
    while next_steps:
        i,j = next_steps.pop()
        if i == len(a):
            if j == len(b): return True
        elif a[i] == '**':
            next_steps.add((i+1,j))
            if j < len(b): next_steps.add((i,j+1))
        elif j < len(b) and fnmatchcase(b[j],a[i]):
            next_steps.add((i+1,j+1))
    return False

patterns = [('base','global','all','**'), ('shop','shop','all','packages/shop/**'),
            ('cart','shop','adaptive','packages/shop/src/cart/**'),
            ('cart','shop','adaptive','packages/shop/tests/cart/**'),
            ('control','shop','explicit','**')]
src = 'packages/shop/src/cart/total.py'
test = src.replace('/src/','/tests/')
books = src.replace('/shop/','/books/')
stock = src.replace('/cart/','/stock/')
def collect(files, mode='adaptive', extra=(), adoption=False):
    reasons = defaultdict(set)
    for (record, owner, scope, pat), path in product(patterns + list(extra), files):
        root = path.split('/')[1]
        if scope in {'all', mode} and owner in {'global',root} and match(pat,path):
            reasons[root,record].add((pat,path))
    if adoption and mode == 'adaptive':
        reasons['shop','cart'].add(('Applies','cart'))
    return {f'{k}/{r}':len(v) for (k,r),v in reasons.items()}

assert match('packages/**/cart/*.py','packages/cart/total.py')
assert not match('packages/*/*.py',src)
assert collect([src,src,test],adoption=True)=={'shop/base':2,'shop/shop':2,'shop/cart':3}
assert collect([stock])=={'shop/base':1,'shop/shop':1}
assert collect([src],mode='explicit')=={'shop/base':1,'shop/shop':1,'shop/control':1}
assert collect([],adoption=True)=={'shop/cart':1}
cross=[('cross','global','all','packages/*/src/cart/**'),('local','shop','adaptive','**')]
assert collect([src,books],extra=cross)=={'shop/base':1,'shop/shop':1,'shop/cart':1,'shop/local':1,'shop/cross':1,'books/base':1,'books/cross':1}
assert collect([src],extra=[('cart','shop','adaptive','packages/**/total.py')])['shop/cart']==2
print('8 controls passed')
```

## Membership control after review

The existing namespace resolver produced four shop and two global results using in-memory
anchor metadata. This tests membership only. Add a path selection test for the same inputs
and an unindexed supporting file at delivery.

```python
from types import SimpleNamespace as S
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.services.namespaces import namespace_resolver
def doc(path, root='global'):
    return S(path=path, layout_path=path, frontmatter={'namespace': root})
p = 'docs/work/proposals/PROP-cart/'
s = 'specs/2026-12/20261226-cart/'
docs = [doc(p+'proposal.md', 'shop'), doc(p+'target-docs.md'),
        doc(s+'spec.md', 'shop'), doc(s+'plan.md'),
        doc('specs/2026-12/feedback/20261226-cart.md'),
        doc('docs/work/proposals/PROP-events/proposal.md', 'unknown')]
owner = namespace_resolver(S(documents=docs), [Namespace('shop', 'packages/shop')])
assert list(map(owner, docs)) == ['shop']*4 + ['global']*2
print('6 membership checks passed')
```
