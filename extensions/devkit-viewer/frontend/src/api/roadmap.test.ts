import { describe, expect, it } from 'vitest';
import { parseBlob } from './documents';
import { buildRoadmap, loadRoadmapDocuments } from './roadmap';
import { testSource } from '../testing/source';

const doc = (path: string, meta: Record<string, string | string[]>, title = path) => {
	const lines = Object.entries(meta).map(([key, value]) =>
		Array.isArray(value) ? `${key}: [${value.join(', ')}]` : `${key}: ${value}`
	);
	return parseBlob(path, `---\n${lines.join('\n')}\ntitle: ${title}\n---\n\n# ${title}\n`, 'utf-8');
};
const milestone = (
	id: string,
	status: string,
	dependsOn: string[] = [],
	proposals: string[] = []
) =>
	doc(`docs/${['done', 'dropped'].includes(status) ? '_archive/' : ''}work/roadmap/${id}.md`, {
		id,
		status,
		depends_on: dependsOn,
		proposals
	});
const proposal = (slug: string, status: string) =>
	doc(`docs/work/proposals/PROP-${slug}/proposal.md`, { id: `PROP-${slug}`, status });
const spec = (slug: string, status: string) =>
	doc(`specs/2026-10/20261019-${slug}/spec.md`, { id: `SPEC-${slug}`, status });

const milestones = [
	milestone('MS-a', 'done'),
	milestone('MS-b', 'active', ['MS-a']),
	milestone('MS-c', 'planned', ['MS-b']),
	milestone('MS-d', 'dropped'),
	milestone('MS-e', 'planned', ['MS-missing', 'MS-d'])
];

describe('buildRoadmap order and readiness', () => {
	it('lists active then planned, history hidden', () => {
		const roadmap = buildRoadmap(milestones, { history: false });
		expect(roadmap.map((m) => m.id)).toEqual(['MS-b', 'MS-c', 'MS-e']);
		const [b, c] = roadmap;
		expect([b.ready, b.waitingFor]).toEqual([true, []]);
		expect([c.ready, c.waitingFor]).toEqual([false, ['MS-b']]);
	});

	it('adds done and dropped milestones with history', () => {
		const roadmap = buildRoadmap(milestones, { history: true });
		expect(roadmap.map((m) => m.id)).toEqual(['MS-b', 'MS-c', 'MS-e', 'MS-a', 'MS-d']);
	});

	it('never counts an unknown prerequisite as satisfied', () => {
		const e = buildRoadmap(milestones, { history: false }).find((m) => m.id === 'MS-e')!;
		expect([e.ready, e.unknown, e.waitingFor]).toEqual([false, ['MS-missing'], []]);
	});
});

describe('buildRoadmap members', () => {
	const base = [
		milestone('MS-a', 'done', [], ['PROP-old']),
		milestone('MS-b', 'active', ['MS-a'], ['PROP-p', 'PROP-r', 'PROP-h']),
		proposal('p', 'draft'),
		proposal('r', 'rejected'),
		spec('s', 'completed'),
		proposal('h', 'accepted'),
		proposal('other', 'draft')
	];

	it('sorts listed proposals by ID and excludes unlisted and rejected proposals', () => {
		const b = buildRoadmap(base, { history: false }).find((m) => m.id === 'MS-b')!;
		expect(b.members.map((m) => m.id)).toEqual(['PROP-h', 'PROP-p']);
	});

	it('ignores legacy placement and matches only exact anchors once', () => {
		const documents = [
			doc('docs/work/roadmap/MS-a.md', { id: 'MS-a', status: 'active' }),
			milestone(
				'MS-b',
				'planned',
				[],
				['PROP-x', 'PROP-x', 'PROP-alias', 'PROP-missing', 'SPEC-s']
			),
			doc('docs/work/proposals/PROP-x/proposal.md', { id: 'PROP-x', milestone: 'MS-a' }),
			doc('docs/work/proposals/PROP-y/proposal.md', { id: 'PROP-y', aliases: ['PROP-alias'] }),
			spec('s', 'completed')
		];
		const [a, b] = buildRoadmap(documents, { history: false });
		expect(a.members).toEqual([]);
		expect(b.members.map((m) => m.id)).toEqual(['PROP-x']);
	});

	it('does not replace PROP membership with a same-slug completed SPEC', () => {
		const documents = [...base, spec('p', 'completed')];
		const b = buildRoadmap(documents, { history: true }).find((m) => m.id === 'MS-b')!;
		expect(b.members.map((m) => m.id)).toEqual(['PROP-h', 'PROP-p']);
		expect(b.members.every((m) => m.kind === 'proposal')).toBe(true);
	});

	it('retains proposal members when showing milestone history', () => {
		const history = buildRoadmap([...base, proposal('old', 'draft')], {
			history: true
		});
		expect(history.find((m) => m.id === 'MS-a')!.members.map((m) => m.id)).toEqual(['PROP-old']);
	});
});

describe('loadRoadmapDocuments', () => {
	const files: Record<string, string> = {
		'docs/work/roadmap/MS-b.md': '---\nid: MS-b\nstatus: active\nproposals: [PROP-p]\n---\n# B\n',
		'docs/work/roadmap/README.md': '# Roadmap\n',
		'docs/_archive/work/roadmap/MS-old.md': '---\nid: MS-old\nstatus: done\n---\n# Old\n',
		'docs/_archive/work/roadmap/year/MS-ignore.md': '# Ignore\n',
		'docs/_archive/behavior/ux/MS-ignore.md': '# Ignore\n',
		'docs/roadmap/MS-obsolete.md': '# ignored',
		'docs/_archive/work/roadmap/MS-dropped.md':
			'---\nid: MS-dropped\nstatus: dropped\n---\n# Dropped\n',
		'docs/work/roadmap/_archive/year/MS-ignore.md': '# Ignore\n',
		'docs/work/proposals/PROP-p/proposal.md': '---\nid: PROP-p\n---\n# P\n',
		'docs/work/proposals/PROP-broken/proposal.md': '---\nid: PROP-broken\nstatus: [broken\n---\n',
		'docs/work/proposals/PROP-q/notes.md': '# not a bundle anchor\n',
		'specs/2026-10/20261019-s/spec.md': '---\nid: SPEC-s\nstatus: [broken\n---\n# S\n',
		'docs/behavior/capabilities/a/CAP-A-x.md': '# unrelated\n'
	};
	const source = testSource({
		tree: async (path: string) => {
			const prefix = path ? `${path}/` : '';
			const names = new Map<string, string>();
			for (const file of Object.keys(files))
				if (file.startsWith(prefix)) {
					const [name, ...rest] = file.slice(prefix.length).split('/');
					names.set(name, rest.length ? 'tree' : 'blob');
				}
			if (!names.size) throw new Error(`HTTP 404: ${path}`);
			return {
				items: [...names].map(([name, type]) => ({ name, path: prefix + name, type }))
			};
		},
		blob: async (path: string) => {
			if (!(path in files)) throw new Error(`HTTP 404: ${path}`);
			return { path, content: files[path], encoding: 'utf-8' };
		}
	});

	it('loads only milestone and proposal anchors and preserves their error reporting', async () => {
		const { documents, errors } = await loadRoadmapDocuments(
			source,
			'main',
			new AbortController().signal
		);
		expect(documents.map((d) => d.path)).toEqual([
			'docs/_archive/work/roadmap/MS-dropped.md',
			'docs/_archive/work/roadmap/MS-old.md',
			'docs/work/proposals/PROP-p/proposal.md',
			'docs/work/roadmap/MS-b.md'
		]);
		expect(errors).toHaveLength(1);
		expect(errors[0]).toMatch(/^docs\/work\/proposals\/PROP-broken\/proposal\.md: /);
	});

	it('skips only a missing proposal anchor and lists every other read failure', async () => {
		const failures: Record<string, Error> = {
			'docs/work/proposals/PROP-missing/proposal.md': new Error('HTTP 404: Not Found'),
			'docs/work/proposals/PROP-down/proposal.md': new Error('HTTP 500: Internal Server Error'),
			'docs/work/proposals/PROP-offline/proposal.md': new TypeError('Failed to fetch')
		};
		const failing = testSource({
			tree: async (path: string) => {
				if (path === '') return { items: [{ name: 'docs', path: 'docs', type: 'tree' }] };
				if (path === 'docs') return { items: [{ name: 'work', path: 'docs/work', type: 'tree' }] };
				if (path === 'docs/work')
					return { items: [{ name: 'proposals', path: 'docs/work/proposals', type: 'tree' }] };
				if (path === 'docs/work/proposals')
					return {
						items: ['PROP-missing', 'PROP-down', 'PROP-offline', 'PROP-ok'].map((name) => ({
							name,
							path: `docs/work/proposals/${name}`,
							type: 'tree'
						}))
					};
				throw new Error(`HTTP 404: ${path}`);
			},
			blob: async (path: string) => {
				if (path in failures) throw failures[path];
				return { path, content: '---\nid: PROP-ok\n---\n# Ok\n', encoding: 'utf-8' };
			}
		});
		const { documents, errors } = await loadRoadmapDocuments(
			failing,
			'main',
			new AbortController().signal
		);
		expect(documents.map((d) => d.path)).toEqual(['docs/work/proposals/PROP-ok/proposal.md']);
		expect([...errors].sort()).toEqual([
			'docs/work/proposals/PROP-down/proposal.md: HTTP 500: Internal Server Error',
			'docs/work/proposals/PROP-offline/proposal.md: Failed to fetch'
		]);
	});
});

it('keeps done and dropped archived prerequisites satisfied before history filtering', () => {
	const base = [
		milestone('MS-done', 'done'),
		milestone('MS-drop', 'dropped'),
		milestone('MS-live', 'active', ['MS-done', 'MS-drop'])
	];
	for (const history of [false, true]) {
		const live = buildRoadmap(base, { history }).find((m) => m.id === 'MS-live')!;
		expect([live.ready, live.unknown, live.waitingFor]).toEqual([true, [], []]);
	}
	const reopened = milestone('MS-done', 'active');
	expect(reopened.path).toBe('docs/work/roadmap/MS-done.md');
	expect(buildRoadmap([reopened], { history: false })[0].status).toBe('active');
});
