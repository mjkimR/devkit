import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/svelte';
import { tick } from 'svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SddViewer from './SddViewer.svelte';
import type { RepositoryDataSource } from './api/repository';
import { openFile } from './testing/files';
import { testSource } from './testing/source';

const checkout: Record<string, string> = {
	'docs/work/proposals/PROP-a/proposal.md':
		'---\nid: PROP-a\ntitle: Checkout A\nstatus: draft\n---\n# A\n',
	'docs/work/proposals/PROP-b/proposal.md':
		'---\nid: PROP-b\ntitle: Checkout B\nstatus: draft\n---\n# B\n'
};
function repository(): RepositoryDataSource {
	const listing = (path: string) => ({
		items: Object.keys(checkout)
			.filter((file) => file.startsWith(`${path}/`))
			.map((file) => ({ name: file.split('/').at(-1)!, path: file, type: 'blob' }))
	});
	return testSource({
		tree: vi.fn(async (path: string) => listing(path)),
		treeRecursive: vi.fn(async (path: string) => listing(path)),
		blob: vi.fn(async (path: string) => ({ path, content: checkout[path], encoding: 'utf-8' })),
		dashboardList: vi.fn(async (section: string) => ({
			items:
				section === 'proposals'
					? Object.entries(checkout).map(([path, content]) => ({
							path,
							content,
							encoding: 'utf-8'
						}))
					: [],
			errors: []
		}))
	});
}

/**
 * Settles the viewer: awaits every request the source's mocked members have answered so far, drains the microtask
 * queue and Svelte's pending updates, and repeats while settling issued new requests. Absence assertions made after
 * it hold for the settled state instead of for whatever a fixed sleep happened to cover.
 */
async function settle(source: object) {
	const mocks = Object.values(source).filter((member) => vi.isMockFunction(member));
	const calls = () => mocks.reduce((total, mock) => total + mock.mock.calls.length, 0);
	for (let seen = -1; seen !== calls();) {
		seen = calls();
		await Promise.allSettled(
			mocks.flatMap((mock) => mock.mock.results.map((result) => result.value))
		);
		await new Promise((resolve) => setTimeout(resolve, 0));
		await tick();
	}
}

beforeEach(() => {
	Element.prototype.scrollIntoView = vi.fn();
	vi.stubGlobal(
		'IntersectionObserver',
		class {
			observe() {}
			disconnect() {}
		}
	);
});
afterEach(() => {
	cleanup();
	vi.unstubAllGlobals();
});

describe('SddViewer', () => {
	it('lets an explicit theme prop win over the stored theme', async () => {
		localStorage.setItem('sdd-theme', 'light');
		try {
			render(SddViewer, { dataSource: repository(), theme: 'dark' });
			const root = document.querySelector('.sdd-viewer-root')!;
			await waitFor(() => expect(root.getAttribute('data-theme')).toBe('dark'));
			expect(root.classList.contains('theme-light')).toBe(false);
		} finally {
			localStorage.removeItem('sdd-theme');
		}
	});

	it('keeps a Dashboard card request in the Proposals tab', async () => {
		const source = repository();
		render(SddViewer, {
			dataSource: source,
			repoId: 'repo',
			branch: 'main'
		});
		await waitFor(() => expect(screen.getByText('Checkout B')).toBeTruthy());
		await fireEvent.click(screen.getByText('Checkout B'));
		await waitFor(() =>
			expect(document.querySelector('.bundle-header h1')?.textContent).toBe('Checkout B')
		);
		await settle(source);
		await fireEvent.click(screen.getByRole('button', { name: 'Read' }));
		await waitFor(() =>
			expect(screen.getByRole('button', { name: 'Read' }).getAttribute('aria-pressed')).toBe('true')
		);
		await settle(source);
		expect(screen.getByRole('button', { name: 'Read' }).getAttribute('aria-pressed')).toBe('true');
		expect(document.querySelector('.viewer-layout.hidden')).not.toBeNull();
	});

	it('opens on the Dashboard and offers no Shared tab', async () => {
		render(SddViewer, { dataSource: repository(), repoId: 'repo' });
		expect(screen.getByRole('button', { name: 'Dashboard' }).getAttribute('aria-pressed')).toBe(
			'true'
		);
		expect(screen.queryByRole('button', { name: 'Shared' })).toBeNull();
		expect(
			[...document.querySelectorAll('.view-rail button')].map((button) =>
				button.getAttribute('aria-label')
			)
		).toEqual(['Dashboard', 'Read', 'Proposals', 'Specs', 'Roadmap', 'Areas', 'Files']);
	});

	it('labels the reading tab Read with the release handbook title', async () => {
		render(SddViewer, { dataSource: repository(), repoId: 'repo' });
		const tab = screen.getByRole('button', { name: 'Read' });
		expect(tab.getAttribute('title')).toBe('Release handbook');
		expect(screen.queryByRole('button', { name: 'Book' })).toBeNull();
	});
});

describe('SddViewer reading tab', () => {
	const files: Record<string, string> = {
		'docs/a.md': '---\nid: CAP-a\ntitle: Contract A\n---\n# Contract A\n',
		'docs/b.md': '---\nid: CAP-b\ntitle: Contract B\n---\n# Contract B\n',
		'handbook/manifest.json': '{"tag": "v0.1.4", "langs": ["en", "ko"], "generated": "2026-10-26"}',
		'handbook/en/README.md': '# devkit handbook\n',
		'handbook/ko/README.md': '# devkit 핸드북\n',
		'handbook/ko/concepts.md': '---\ntitle: 개념\n---\n# 개념\n'
	};
	function reading(withHandbook = true) {
		const present = (path: string) =>
			(withHandbook || !path.startsWith('handbook/')) && path in files;
		const listing = (path: string) => ({
			items: Object.keys(files)
				.filter((file) => present(file) && file.startsWith(`${path}/`))
				.map((file) => ({ name: file.split('/').at(-1)!, path: file, type: 'blob' }))
		});
		return testSource({
			tree: vi.fn(async (path: string) => listing(path)),
			treeRecursive: vi.fn(async (path: string) => listing(path)),
			blob: vi.fn(async (path: string) => {
				if (!present(path)) throw new Error('HTTP 404: Not Found');
				return { path, content: files[path], encoding: 'utf-8' };
			}),
			dashboardList: vi.fn(async () => ({ items: [], errors: [] }))
		});
	}
	const chapters = () => document.querySelectorAll('section.chapter').length;
	const pageTitle = () => document.querySelector('.handbook-page h1')?.textContent;
	const openRead = () => fireEvent.click(screen.getByRole('button', { name: 'Read' }));

	beforeEach(() => vi.stubGlobal('navigator', { languages: ['en'], language: 'en' }));
	afterEach(() => localStorage.clear());

	it('says the repository has no handbook without a control or a document scan', async () => {
		const source = reading(false);
		render(SddViewer, { dataSource: source, repoId: 'repo' });
		await openRead();
		await screen.findByText(/This repository has no/);
		await settle(source);
		expect(screen.queryByRole('button', { name: 'Living Spec book' })).toBeNull();
		expect(screen.queryByRole('button', { name: 'Handbook' })).toBeNull();
		expect(chapters()).toBe(0);
		expect(source.tree).not.toHaveBeenCalled();
		expect(source.treeRecursive).not.toHaveBeenCalled();
		expect(source.blob.mock.calls.map(([path]) => path)).toEqual(['handbook/manifest.json']);
	});

	it('opens the handbook for the default path', async () => {
		const source = reading();
		render(SddViewer, { dataSource: source, repoId: 'repo' });
		await openRead();
		await waitFor(() => expect(pageTitle()).toBe('devkit handbook'));
		expect(chapters()).toBe(0);
	});
});

describe('Files index trigger', () => {
	const files: Record<string, string> = {
		'docs/direction/decisions/old.md':
			'---\nid: ADR-old\ntitle: Old decision\nstatus: accepted\n---\n# Old body',
		'docs/direction/decisions/new.md':
			'---\nid: ADR-new\ntitle: New decision\nstatus: accepted\nsupersedes: ADR-old\n---\n# New body\n\nSee [ADR-old].',
		'docs/system/designs/DESIGN-x.md':
			'---\nid: DESIGN-x\ntitle: Design X\nstatus: active\n---\n# Design body\n\nSee [ADR-old].',
		'docs/plain.md': '# Ordinary body'
	};
	function fixture() {
		const listing = (root: string) => ({
			items: Object.keys(files)
				.filter((path) => path.startsWith(`${root}/`))
				.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
		});
		return testSource({
			tree: vi.fn(async (root: string) => listing(root)),
			treeRecursive: vi.fn(async (root: string) => listing(root)),
			blob: vi.fn(async (path: string) => ({ path, content: files[path], encoding: 'utf-8' }))
		});
	}
	it(
		'requests the index only for a rendered document with formal context',
		{ tags: ['CAP-VIEW-repository-viewer#index-budget'] },
		async () => {
			const source = fixture();
			render(SddViewer, { dataSource: source });
			await openFile('docs/plain.md');
			await screen.findByText('Ordinary body');
			expect(source.treeRecursive).not.toHaveBeenCalled();
			await openFile('docs/direction/decisions/new.md');
			await screen.findByRole('heading', { name: 'New body' });
			await settle(source);
			expect(source.treeRecursive).not.toHaveBeenCalled();
			expect(screen.queryByText(/Supersedes|Superseded by|Proposed supersession/)).toBeNull();
			expect(screen.queryByRole('link', { name: /ADR-old/ })).toBeNull();
			await openFile('docs/system/designs/DESIGN-x.md');
			await screen.findByRole('link', { name: '[ADR-old]' });
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
			await fireEvent.click(screen.getByRole('button', { name: /Raw/ }));
			await openFile('docs/direction/decisions/new.md');
			await screen.findByRole('button', { name: /Preview/ });
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
		}
	);
});

describe('Files folder list after a failed read', () => {
	const folders: Record<string, { path: string; type: 'tree' | 'blob' }[]> = {
		docs: [
			{ path: 'docs/sub', type: 'tree' },
			{ path: 'docs/sub/data.csv', type: 'blob' },
			{ path: 'docs/sub/page.md', type: 'blob' },
			{ path: 'docs/sub/gone.md', type: 'blob' },
			{ path: 'docs/plain.md', type: 'blob' },
			{ path: 'docs/missing.md', type: 'blob' }
		]
	};
	const files: Record<string, string> = {
		'docs/sub/data.csv': 'a,b',
		'docs/sub/page.md': '# Page body',
		'docs/plain.md': '# Ordinary body'
	};
	function folderSource(tree?: (path: string) => Promise<{ items: any[] }>) {
		return testSource({
			tree: vi.fn(async (path: string) => {
				if (folders[path])
					return {
						items: folders[path].map((item) => ({ ...item, name: item.path.split('/').at(-1)! }))
					};
				if (tree) return tree(path);
				throw new Error('HTTP 500: Internal Server Error');
			}),
			blob: vi.fn(async (path: string) => {
				if (!(path in files)) throw new Error('HTTP 404: Not Found');
				return { path, content: files[path], encoding: 'utf-8' };
			})
		});
	}
	const listed = () =>
		[...document.querySelectorAll('.tree-node .node-name')].map((node) => node.textContent);
	const all = ['sub', 'data.csv', 'gone.md', 'missing.md', 'page.md', 'plain.md'];
	const openDocs = () => fireEvent.click(screen.getByRole('button', { name: 'docs' }));

	it(
		'shows the error beside a supporting file and clears it after a later read',
		{ tags: ['CAP-VIEW-repository-viewer#failed-folder-read'] },
		async () => {
			const source = folderSource();
			render(SddViewer, { dataSource: source });
			await openFile('docs/sub/data.csv');
			await screen.findByText('a,b');
			await settle(source);
			expect(screen.getByRole('alert').textContent).toBe(
				'Failed to load tree (docs/sub/): HTTP 500: Internal Server Error'
			);
			expect(listed()).toEqual([]);
			await openDocs();
			await waitFor(() => expect(listed()).toEqual(all));
			expect(screen.queryByRole('alert')).toBeNull();
		}
	);

	it.each([
		['sub', 'Failed to load tree (docs/sub/): HTTP 500: Internal Server Error'],
		['page.md', 'Failed to load file (docs/sub/page.md): HTTP 500: Internal Server Error'],
		['gone.md', 'Failed to load file (docs/sub/gone.md): HTTP 404: Not Found']
	])(
		'drops the previous list when the read for %s fails',
		{ tags: ['CAP-VIEW-repository-viewer#failed-folder-read'] },
		async (name, message) => {
			const source = folderSource();
			render(SddViewer, { dataSource: source });
			await openFile(`docs/${name}`);
			await waitFor(() => expect(screen.getByRole('alert').textContent?.trim()).toBe(message));
			expect(listed()).toEqual([]);
		}
	);

	it('keeps the list of the same folder when only the file read fails', async () => {
		const source = folderSource();
		render(SddViewer, { dataSource: source });
		await openFile('docs/missing.md');
		await screen.findByRole('alert');
		expect(listed()).toEqual(all);
	});

	it('ignores the failure of a read that a newer one replaced', async () => {
		let fail!: (reason: Error) => void;
		const source = folderSource(() => new Promise((_resolve, reject) => (fail = reject)));
		render(SddViewer, { dataSource: source });
		await openFile('docs/sub/data.csv');
		await waitFor(() => expect(source.tree).toHaveBeenCalledWith('docs/sub', expect.anything()));
		await openDocs();
		await waitFor(() => expect(source.tree).toHaveBeenCalledTimes(3));
		fail(new Error('HTTP 500: Internal Server Error'));
		await settle(source);
		expect(screen.queryByRole('alert')).toBeNull();
		expect(listed()).toEqual(all);
	});
});

describe(
	'SddViewer area navigation',
	{ tags: ['CAP-VIEW-repository-viewer#area-navigation'] },
	() => {
		const files: Record<string, string> = {
			'docs/behavior/capabilities/CAP-x.md':
				'---\nid: CAP-x\ntitle: Contract X\nstatus: active\n---\n# Contract X body\n'
		};
		function areaSource() {
			return testSource({
				tree: vi.fn(async (root: string) => ({
					items: Object.keys(files)
						.filter((path) => path.startsWith(`${root}/`))
						.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
				})),
				blob: vi.fn(async (path: string) => ({ path, content: files[path], encoding: 'utf-8' })),
				areas: vi.fn(async (_signal: AbortSignal) => ({ areas: ['docs', 'viewer'] })),
				area: vi.fn(async (name: string, _signal: AbortSignal) => ({
					area: name,
					summary: {
						caps: 1,
						active: 1,
						planned: 0,
						rules: 2,
						planned_rules: 0,
						partial_rules: 0,
						docs: 0,
						adrs: 0,
						ops: 0
					},
					capabilities: [
						{
							id: 'CAP-x',
							status: 'active',
							path: 'docs/behavior/capabilities/CAP-x.md',
							rules: 2,
							planned: 0,
							partial: 0,
							entrypoints: 1
						}
					],
					documents: [],
					decisions: [],
					operations: [],
					notices: []
				}))
			});
		}

		it('opens a row in Files and Back returns to the same area, requesting it again', async () => {
			const source = areaSource();
			render(SddViewer, { dataSource: source, repoId: 'repo' });
			await fireEvent.click(screen.getByRole('button', { name: 'Areas' }));
			await fireEvent.click(await screen.findByRole('button', { name: 'viewer' }));
			await fireEvent.click(await screen.findByRole('button', { name: 'CAP-x' }));
			await screen.findByRole('heading', { name: 'Contract X body' });
			expect(screen.getByRole('button', { name: 'Files' }).getAttribute('aria-pressed')).toBe(
				'true'
			);
			expect(source.blob.mock.calls.map(([path]) => path)).toContain(
				'docs/behavior/capabilities/CAP-x.md'
			);
			expect(source.area).toHaveBeenCalledTimes(1);
			await fireEvent.click(screen.getByRole('button', { name: 'Back to area viewer' }));
			expect(screen.getByRole('button', { name: 'Areas' }).getAttribute('aria-pressed')).toBe(
				'true'
			);
			await screen.findByRole('button', { name: 'CAP-x' });
			expect(source.area.mock.calls.map(([name]) => name)).toEqual(['viewer', 'viewer']);
			const marked = document.querySelector('.entry.active');
			expect(marked?.textContent).toBe('viewer');
			expect(screen.queryByRole('button', { name: 'Back to area viewer' })).toBeNull();
		});

		it('shows no Back to area control for a document opened from Files', async () => {
			const source = areaSource();
			render(SddViewer, { dataSource: source, repoId: 'repo' });
			await openFile('docs/behavior/capabilities/CAP-x.md');
			await screen.findByRole('heading', { name: 'Contract X body' });
			expect(screen.queryByRole('button', { name: /Back to area/ })).toBeNull();
		});
	}
);
