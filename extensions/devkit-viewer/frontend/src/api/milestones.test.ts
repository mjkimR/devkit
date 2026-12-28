import { afterEach, describe, expect, it, vi } from 'vitest';
import { discoverMilestonePaths, isMilestonePath, loadMilestoneDocuments } from './milestones';
import { buildRoadmap, loadRoadmapDocuments } from './roadmap';
import { loadDashboardSection } from '../features/dashboard/loading';
import { extractDashboardData } from '../features/dashboard/dashboard';
import { clearRepositoryCache } from './cache';
import type { RepositoryDataSource } from './repository';
import { testSource } from '../testing/source';

const signal = () => new AbortController().signal;
const header = (id: string, status = 'planned', extra = '') =>
	`---\nid: ${id}\nstatus: ${status}\n${extra}---\n# Body\n`;
const files: Record<string, string> = {
	'docs/work/roadmap/MS-global.md': header('MS-global', 'planned', 'depends_on: [MS-api]\n'),
	'docs/_archive/work/roadmap/MS-base.md': header('MS-base', 'done'),
	'docs/packages/api/_archive/work/roadmap/MS-api.md': header('MS-api', 'dropped'),
	'docs/packages/web/work/roadmap/MS-web.md': header(
		'MS-web',
		'planned',
		'depends_on: [MS-base, MS-api]\nproposals: [PROP-api]\n'
	),
	'docs/work/proposals/PROP-api/proposal.md': header('PROP-api', 'draft'),
	'docs/packages/api/_archive/work/roadmap/deep/MS-ignore.md': '# ignored',
	'docs/packages/api/_archive/behavior/ux/MS-ignore.md': '# ignored',
	'docs/_archive/packages/api/roadmap/MS-ignore.md': '# ignored',
	'docs/packages/api/work/roadmap/_archive/deep/MS-ignore.md': '# ignored',
	'docs/packages/api/work/roadmap/deep/MS-ignore.md': '# ignored',
	'docs/packages/api/work/roadmap/README.md': '# ignored',
	'docs/packages/api/behavior/ux/MS-ignore.md': '# ignored'
};
const expected = Object.keys(files).filter(isMilestonePath).sort();
function fixture(values = files): RepositoryDataSource {
	return testSource({
		tree: vi.fn(async (path: string) => {
			const prefix = path ? `${path}/` : '';
			const children = new Map<string, string>();
			for (const file of Object.keys(values))
				if (file.startsWith(prefix)) {
					const [name, ...rest] = file.slice(prefix.length).split('/');
					children.set(name, rest.length ? 'tree' : 'blob');
				}
			if (!children.size && path) throw new Error('HTTP 404: Not Found');
			return { items: [...children].map(([name, type]) => ({ name, path: prefix + name, type })) };
		}),
		blob: vi.fn(async (path: string) => {
			if (!(path in values)) throw new Error('HTTP 404: Not Found');
			return { path, content: values[path], encoding: 'utf-8' };
		}),
		treeRecursive: vi.fn(async () => {
			throw new Error('must stay shallow');
		}),
		dashboardList: vi.fn(async () => ({
			items: Object.entries(values).map(([path, content]) => ({
				path,
				content,
				encoding: 'utf-8'
			})),
			errors: []
		}))
	});
}
afterEach(() => vi.useRealTimers());
describe('namespace milestone discovery', () => {
	it.each([undefined, '', 'invalid [toml', '[[tool.docs.namespaces]]\nname="api"\npath="api"'])(
		'ignores config %s and shares candidates in generic routes',
		async (config) => {
			const source = fixture(
				config === undefined ? files : { ...files, '.devkit/config.toml': config }
			);
			expect((await discoverMilestonePaths(source, signal())).paths).toEqual(expected);
			const dashboard = await loadDashboardSection(source, 'milestones', signal());
			const roadmap = await loadRoadmapDocuments(source, 'main', signal());
			expect(dashboard.metadata.map((d) => d.path).sort()).toEqual(expected);
			expect(dashboard.documents.map((d) => d.path).sort()).toEqual([
				'docs/packages/web/work/roadmap/MS-web.md',
				'docs/work/roadmap/MS-global.md'
			]);
			expect(
				roadmap.documents
					.filter((d) => isMilestonePath(d.path))
					.map((d) => d.path)
					.sort()
			).toEqual(expected);
			expect([dashboard.errors, roadmap.errors]).toEqual([[], []]);
			expect(source.treeRecursive).not.toHaveBeenCalled();
			expect(
				vi
					.mocked(source.blob)
					.mock.calls.every(([p]) => isMilestonePath(p) || /\/proposal.md$/.test(p))
			).toBe(true);
			expect(
				vi.mocked(source.tree).mock.calls.some(([p]) => p === 'docs/packages/api/behavior/ux')
			).toBe(false);
		}
	);
	it('discovers only grouped live and archived milestones at both roots', async () => {
		const valid = [
			'docs/_archive/work/roadmap/MS-archived.md',
			'docs/packages/pkg/_archive/work/roadmap/MS-pkg-archived.md',
			'docs/packages/pkg/work/roadmap/MS-pkg-live.md',
			'docs/work/roadmap/MS-live.md'
		];
		const source = fixture({
			...Object.fromEntries(
				valid.map((path) => [path, header(path.slice(path.lastIndexOf('/') + 1, -3))])
			),
			'docs/roadmap/MS-legacy.md': '# ignored',
			'docs/packages/pkg/work/roadmap/_archive/MS-pkg-legacy.md': '# ignored',
			'docs/_archive/behavior/ux/MS-other.md': '# ignored',
			'docs/_archive/work/roadmap/deep/MS-nested.md': '# ignored',
			'docs/_archive/packages/pkg/roadmap/MS-misplaced.md': '# ignored',
			'docs/packages/pkg/_archive/system/designs/MS-other.md': '# ignored',
			'docs/packages/pkg/_archive/work/roadmap/deep/MS-nested.md': '# ignored',
			'docs/work/roadmap/_archive/deep/MS-nested.md': '# ignored'
		});
		expect(await discoverMilestonePaths(source, signal())).toMatchObject({
			paths: valid,
			errors: []
		});
		expect(valid.every(isMilestonePath)).toBe(true);
		expect(source.treeRecursive).not.toHaveBeenCalled();
		expect(
			vi
				.mocked(source.tree)
				.mock.calls.some(
					([p]) => /\/(?:ux|designs|packages\/pkg|deep)$/.test(p) && p.includes('_archive')
				)
		).toBe(false);
	});
	it.each([
		'docs/packages/../work/roadmap/MS-x.md',
		'docs/packages/.git/work/roadmap/MS-x.md',
		'docs//roadmap/MS-x.md',
		'docs/packages/api/work/roadmap/_archive/deep/MS-x.md',
		'docs/packages/api/_archive/work/roadmap/deep/MS-x.md',
		'docs/_archive/behavior/ux/MS-x.md',
		'docs/_archive/MS-x.md',
		'docs/_archive/packages/api/roadmap/MS-x.md',
		'docs/_archive/work/roadmap/_archive/MS-x.md',
		'docs/packages/api/deep/_archive/roadmap/MS-x.md',
		'docs/packages/api/work/roadmap/MS-x.md/extra',
		'docs/packages/api/work/roadmap/MS-x\\.md'
	])('rejects noncanonical path %s', (path) => {
		expect(isMilestonePath(path)).toBe(false);
	});
	it('ignores hostile non-child entries without reading their bodies', async () => {
		const source = fixture();
		const tree = source.tree;
		source.tree = vi.fn(async (...args: Parameters<RepositoryDataSource['tree']>) => ({
			items: [
				...((await tree(...args)).items ?? []),
				{ path: `${args[0]}/../secret`, name: 'secret', type: 'tree' },
				{ path: `${args[0]}/deep/roadmap`, name: 'roadmap', type: 'tree' },
				{ path: 'docs/work/roadmap/MS-secret.md', name: 'secret', type: 'symlink' }
			]
		}));
		expect((await discoverMilestonePaths(source, signal())).paths).toEqual(expected);
	});
	it('keeps successful roots and retries errors instead of caching them', async () => {
		const source = fixture();
		const tree = source.tree;
		let fail = true;
		source.tree = vi.fn(async (...args: Parameters<RepositoryDataSource['tree']>) => {
			if (fail && args[0] === 'docs/packages/api/_archive/work/roadmap')
				throw new Error('HTTP 403: Forbidden');
			return tree(...args);
		});
		const first = await loadRoadmapDocuments(source, 'main', signal());
		expect(first.documents.filter((d) => isMilestonePath(d.path))).toHaveLength(3);
		expect(first.errors).toEqual(['docs/packages/api/_archive/work/roadmap: HTTP 403: Forbidden']);
		fail = false;
		expect(
			(await loadRoadmapDocuments(source, 'main', signal())).documents.filter((d) =>
				isMilestonePath(d.path)
			)
		).toHaveLength(4);
	});
	it('does not hide a listed 404 and treats absent docs as empty', async () => {
		const source = fixture();
		const tree = source.tree;
		source.tree = vi.fn(async (...args: Parameters<RepositoryDataSource['tree']>) => {
			if (args[0] === 'docs/packages/api') throw new Error('HTTP 404: removed');
			return tree(...args);
		});
		expect((await discoverMilestonePaths(source, signal())).errors).toEqual([
			'docs/packages/api: HTTP 404: removed'
		]);
		expect(await discoverMilestonePaths(fixture({}), signal())).toMatchObject({
			paths: [],
			errors: []
		});
	});
	it('preserves roadmap cache expiry and refresh', async () => {
		vi.useFakeTimers();
		const source = fixture();
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(5);
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(5);
		vi.advanceTimersByTime(30000);
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(10);
		clearRepositoryCache(source);
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(15);
	});
	it('resolves all cross-root directions before hiding archives and attaches direct proposals once', async () => {
		const source = fixture({
			...files,
			'docs/packages/api/work/roadmap/MS-api-live.md': header(
				'MS-api-live',
				'planned',
				'depends_on: [MS-base, MS-api]\n'
			),
			'docs/packages/web/work/roadmap/MS-wait.md': header(
				'MS-wait',
				'planned',
				'depends_on: [MS-web, MS-missing]\n'
			),
			'docs/packages/web/work/roadmap/MS-web.md': header(
				'MS-web',
				'planned',
				'depends_on: [MS-base, MS-api]\nproposals:\n  - PROP-api\n  - PROP-reject\n'
			),
			'docs/work/proposals/PROP-reject/proposal.md': header('PROP-reject', 'rejected'),
			'specs/month/unit/spec.md': header('SPEC-unit', 'in-progress')
		});
		const result = await loadRoadmapDocuments(source, 'main', signal());
		const graph = buildRoadmap(result.documents, { history: false });
		expect(
			graph
				.filter((m) => m.ready)
				.map((m) => m.id)
				.sort()
		).toEqual(['MS-api-live', 'MS-global', 'MS-web']);
		expect(graph.find((m) => m.id === 'MS-wait')).toMatchObject({
			ready: false,
			waitingFor: ['MS-web'],
			unknown: ['MS-missing']
		});
		expect(graph.find((m) => m.id === 'MS-web')?.members.map((m) => m.id)).toEqual(['PROP-api']);
		expect(graph.some((m) => ['MS-base', 'MS-api'].includes(m.id))).toBe(false);
	});
	it('reads package proposal bundles and exact global single files across roots', async () => {
		const bundle = 'docs/packages/api/work/proposals/PROP-api/proposal.md';
		const single = 'docs/work/proposals/PROP-web.md';
		const source = fixture({
			'docs/work/roadmap/MS-live.md': header(
				'MS-live',
				'active',
				'proposals: [PROP-api, PROP-web, PROP-wrong, PROP-nested]\n'
			),
			[bundle]: header('PROP-api', 'draft'),
			[single]: header('PROP-web', 'queued'),
			'docs/work/proposals/PROP-other.md': header('PROP-wrong', 'draft'),
			'docs/packages/api/work/proposals/PROP-nested.md': header('PROP-nested', 'draft')
		});
		const { documents, errors } = await loadRoadmapDocuments(source, 'main', signal());
		expect(errors).toEqual([]);
		expect(buildRoadmap(documents, { history: false })[0].members.map((m) => m.path)).toEqual([
			bundle,
			single
		]);
		expect(source.blob).not.toHaveBeenCalledWith(
			'docs/packages/api/work/proposals/PROP-nested.md',
			expect.anything()
		);
	});
	it('counts archived milestones in totals but reads only open bodies, in order, without scanning trees', async () => {
		const values: Record<string, string> = {
			...Object.fromEntries(
				Array.from({ length: 10 }, (_, i) => [
					`docs/packages/api/work/roadmap/MS-${i}.md`,
					header(`MS-${i}`)
				])
			),
			'docs/_archive/work/roadmap/MS-base.md': header('MS-base', 'done'),
			'docs/packages/api/_archive/work/roadmap/MS-api.md': header('MS-api', 'dropped')
		};
		const source = fixture(values);
		source.dashboardList = vi.fn(async () => ({
			items: Object.entries(values)
				.reverse()
				.map(([path, content]) => ({ path, content, encoding: 'utf-8' })),
			errors: []
		}));
		const result = await loadDashboardSection(source, 'milestones', signal());
		expect(result.metadata).toHaveLength(12);
		expect(extractDashboardData(result.metadata).milestones).toMatchObject({
			totalCount: 12,
			openCount: 10
		});
		expect(result.documents.map((d) => d.meta.id)).toEqual(
			Array.from({ length: 10 }, (_, i) => `MS-${i}`)
		);
		expect([result.listErrors, result.errors]).toEqual([[], []]);
		expect(source.tree).not.toHaveBeenCalled();
		expect(source.blob).toHaveBeenCalledTimes(10);
		expect(vi.mocked(source.blob).mock.calls.some(([p]) => p.includes('/_archive/'))).toBe(false);
	});
	it('bounds roadmap milestone body reads to six and refills before a slow request completes', async () => {
		const values = Object.fromEntries(
			Array.from({ length: 12 }, (_, i) => [
				`docs/packages/api/work/roadmap/MS-${String(i).padStart(2, '0')}.md`,
				header(`MS-${i}`)
			])
		);
		const source = fixture(values);
		const blob = source.blob;
		let release!: () => void;
		const slow = new Promise<void>((resolve) => {
			release = resolve;
		});
		let active = 0,
			maximum = 0;
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => {
			maximum = Math.max(maximum, ++active);
			try {
				if (args[0].endsWith('MS-00.md')) await slow;
				return await blob(...args);
			} finally {
				active--;
			}
		});
		const loading = loadMilestoneDocuments(source, signal());
		await vi.waitFor(() => expect(source.blob).toHaveBeenCalledTimes(12));
		expect(maximum).toBeLessThanOrEqual(6);
		release();
		expect((await loading).documents).toHaveLength(12);
	});
	it('rejects stale roadmap writes after refresh and aborted roadmap caching', async () => {
		const source = fixture();
		const blob = source.blob;
		let refresh = true;
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => {
			if (refresh) {
				clearRepositoryCache(source);
				refresh = false;
			}
			return blob(...args);
		});
		await loadRoadmapDocuments(source, 'main', signal());
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(10);
		clearRepositoryCache(source);
		const controller = new AbortController();
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => {
			controller.abort();
			return blob(...args);
		});
		await loadRoadmapDocuments(source, 'main', controller.signal);
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => blob(...args));
		await loadRoadmapDocuments(source, 'main', signal());
		await loadRoadmapDocuments(source, 'main', signal());
		expect(source.blob).toHaveBeenCalledTimes(5);
	});
	it('reports a proposal root listed by metadata that disappears before its read', async () => {
		const source = fixture();
		const tree = source.tree;
		source.tree = vi.fn(async (...args: Parameters<RepositoryDataSource['tree']>) => {
			if (args[0] === 'docs/work/proposals') throw new Error('HTTP 404: disappeared');
			return tree(...args);
		});
		expect((await loadRoadmapDocuments(source, 'main', signal())).errors).toEqual([
			'docs/work/proposals: HTTP 404: disappeared'
		]);
	});
	it('discovers an absent docs root from parent metadata without requiring tree error text', async () => {
		const source = fixture({});
		source.tree = vi.fn(async (path: string) => {
			if (path === '') return { items: [] };
			throw new Error('ENOENT');
		});
		expect((await discoverMilestonePaths(source, signal())).errors).toEqual([]);
		expect(vi.mocked(source.tree).mock.calls.map(([path]) => path)).toEqual(['']);
	});
	it('preserves a read failure of docs advertised by root metadata', async () => {
		const source = fixture({});
		source.tree = vi.fn(async (path: string) => {
			if (path === '') return { items: [{ name: 'docs', path: 'docs', type: 'tree' }] };
			throw new Error('HTTP 404: removed');
		});
		expect((await discoverMilestonePaths(source, signal())).errors).toEqual([
			'docs: HTTP 404: removed'
		]);
	});
});

it('reads grouped archive, package and proposal anchors at their physical locations', async () => {
	const grouped = {
		'docs/work/roadmap/MS-example.md': header('MS-example'),
		'docs/packages/app/_archive/work/roadmap/MS-old.md': header('MS-old', 'done'),
		'docs/work/proposals/PROP-one/proposal.md': header('PROP-one', 'draft')
	};
	const result = await loadRoadmapDocuments(fixture(grouped), 'main', signal());
	expect(result.errors).toEqual([]);
	expect(result.documents.map((d) => d.path)).toEqual(Object.keys(grouped).sort());
});
