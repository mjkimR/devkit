import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import SddViewer from './SddViewer.svelte';
import type { RepositoryDataSource } from './api/repository';
import { openFile } from './testing/files';
import { testSource } from './testing/source';

const checkout: Record<string, string> = {
	'docs/proposals/PROP-a/proposal.md':
		'---\nid: PROP-a\ntitle: Checkout A\nstatus: draft\n---\n# A\n',
	'docs/proposals/PROP-b/proposal.md':
		'---\nid: PROP-b\ntitle: Checkout B\nstatus: draft\n---\n# B\n'
};
const planned = '---\nid: PROP-a\ntitle: Planned A\nstatus: review\n---\n# Planned A\n';

function repository(): RepositoryDataSource {
	const listing = (path: string) => ({
		items: Object.keys(checkout)
			.filter((file) => file.startsWith(`${path}/`))
			.map((file) => ({ name: file.split('/').at(-1)!, path: file, type: 'blob' }))
	});
	return {
		info: async () => ({ default_branch: 'main' }),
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
		})),
		planningProposals: vi.fn(async () => ({
			sources: [
				{ id: 'worktree:plan-a', kind: 'worktree' as const, label: 'worktree plan-a', slug: 'a' }
			],
			items: [
				{
					source: 'worktree:plan-a',
					path: 'docs/proposals/PROP-a/proposal.md',
					content: planned,
					encoding: 'utf-8'
				}
			],
			errors: []
		})),
		planningTree: vi.fn(async () => ({
			items: [{ name: 'proposal.md', path: 'docs/proposals/PROP-a/proposal.md', type: 'blob' }]
		})),
		planningBlob: vi.fn(async (_source: string, path: string) => ({
			path,
			content: planned,
			encoding: 'utf-8'
		}))
	};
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
	it('opens a Dashboard proposal card in the Proposals tab from the same source', async () => {
		const source = repository();
		render(SddViewer, {
			dataSource: source,
			repoId: 'repo',
			branch: 'main'
		});
		await waitFor(() => expect(screen.getByText('worktree plan-a')).toBeTruthy());
		await fireEvent.click(screen.getByText('Planned A'));
		await waitFor(() =>
			expect(document.querySelector('.bundle-header h1')?.textContent).toBe('Planned A')
		);
		expect(source.planningTree).toHaveBeenCalledWith(
			'worktree:plan-a',
			'docs/proposals/PROP-a',
			expect.anything()
		);
		// The overlay is never cached: the Dashboard and the Proposals tab each ask for it.
		expect(source.planningProposals).toHaveBeenCalledTimes(2);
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
		await new Promise((resolve) => setTimeout(resolve, 20));
		await fireEvent.click(screen.getByRole('button', { name: 'Read' }));
		await new Promise((resolve) => setTimeout(resolve, 50));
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
		).toEqual(['Dashboard', 'Read', 'Proposals', 'Specs', 'Roadmap', 'Files']);
	});

	it('labels the reading tab Read and keeps its book id', async () => {
		render(SddViewer, { dataSource: repository(), repoId: 'repo' });
		const tab = screen.getByRole('button', { name: 'Read' });
		expect(tab.getAttribute('title')).toBe('Handbook and Living Spec book');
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

	it('keeps the book request across a Dashboard visit and resets it with the branch', async () => {
		const source = reading(false);
		const view = render(SddViewer, { dataSource: source, repoId: 'repo' });
		await openRead();
		await fireEvent.click(await screen.findByRole('button', { name: 'Living Spec book' }));
		await waitFor(() => expect(chapters()).toBe(2));
		await fireEvent.click(screen.getByRole('button', { name: 'Dashboard' }));
		await waitFor(() => expect(chapters()).toBe(0));
		await fireEvent.click(screen.getByRole('button', { name: 'Read' }));
		await waitFor(() => expect(chapters()).toBe(2));
		expect(screen.queryByRole('button', { name: 'Living Spec book' })).toBeNull();

		const scanned = source.treeRecursive.mock.calls.length + source.tree.mock.calls.length;
		await view.rerender({ dataSource: source, repoId: 'repo', branch: 'dev' });
		await screen.findByText(/This repository has no/);
		await new Promise((resolve) => setTimeout(resolve, 20));
		expect(chapters()).toBe(0);
		expect(source.treeRecursive.mock.calls.length + source.tree.mock.calls.length).toBe(scanned);
	});

	it('drops the book request without scanning when the data source changes', async () => {
		const first = reading(false);
		const view = render(SddViewer, { dataSource: first, repoId: 'repo' });
		await openRead();
		await fireEvent.click(await screen.findByRole('button', { name: 'Living Spec book' }));
		await waitFor(() => expect(chapters()).toBe(2));
		const second = reading(false);
		await view.rerender({ dataSource: second, repoId: 'repo' });
		await screen.findByText(/This repository has no/);
		await new Promise((resolve) => setTimeout(resolve, 20));
		expect(chapters()).toBe(0);
		expect(second.tree).not.toHaveBeenCalled();
		expect(second.treeRecursive).not.toHaveBeenCalled();
		expect(second.blob.mock.calls.map(([path]) => path)).toEqual(['handbook/manifest.json']);
	});

	it('keeps the book request across a Proposals visit', async () => {
		const source = reading(false);
		render(SddViewer, { dataSource: source, repoId: 'repo' });
		await openRead();
		await fireEvent.click(await screen.findByRole('button', { name: 'Living Spec book' }));
		await waitFor(() => expect(chapters()).toBe(2));
		await fireEvent.click(screen.getByRole('button', { name: 'Proposals' }));
		await waitFor(() =>
			expect(screen.getByRole('button', { name: 'Proposals' }).getAttribute('aria-pressed')).toBe(
				'true'
			)
		);
		await openRead();
		await waitFor(() => expect(chapters()).toBe(2));
	});

	it('opens the handbook for the default path', async () => {
		const source = reading();
		render(SddViewer, { dataSource: source, repoId: 'repo' });
		await openRead();
		await waitFor(() => expect(pageTitle()).toBe('devkit handbook'));
		expect(chapters()).toBe(0);
	});
});

describe('Files decision supersession', () => {
	const initial = () => ({
		'docs/decisions/old.md':
			'---\nid: ADR-old\ntitle: Old decision\nstatus: accepted\n---\n# Old body',
		'docs/decisions/new.md':
			'---\nid: ADR-new\ntitle: New decision\nstatus: accepted\nsupersedes: ADR-old\n---\n# New body\n\nSupersedes in part `ADR-old`: displayed scope.',
		'docs/plain.md': '# Ordinary body'
	});
	function fixture(files: Record<string, string>): RepositoryDataSource {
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
		'loads relations lazily, follows same-view links and does not scan ordinary/raw views',
		{
			tags: [
				'CAP-VIEW-repository-viewer#surfaces',
				'CAP-VIEW-repository-viewer#read-budget',
				'CAP-VIEW-repository-viewer#navigation-and-safety',
				'CAP-VIEW-repository-viewer#index-budget'
			]
		},
		async () => {
			const files = initial(),
				source = fixture(files);
			const view = render(SddViewer, { dataSource: source });
			await openFile('docs/plain.md');
			await screen.findByText('Ordinary body');
			expect(source.treeRecursive).not.toHaveBeenCalled();
			await openFile('docs/decisions/new.md');
			await screen.findByRole('link', { name: /ADR-old — Old decision/ });
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
			await fireEvent.click(screen.getByRole('link', { name: /ADR-old — Old decision/ }));
			await screen.findByRole('heading', { name: 'Old body' });
			await fireEvent.click(screen.getByRole('button', { name: /Raw/ }));
			await openFile('docs/decisions/new.md');
			await screen.findByRole('button', { name: /Preview/ });
			expect(document.querySelector('.supersession-summary')).toBeNull();
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
		}
	);
	it(
		'keeps the displayed subject aligned within cache TTL and on relation-only reload',
		{ tags: ['CAP-VIEW-repository-viewer#freshness'] },
		async () => {
			const files: Record<string, string> = initial(),
				source = fixture(files);
			const view = render(SddViewer, { dataSource: source });
			await openFile('docs/decisions/new.md');
			await screen.findByRole('link', { name: /ADR-old — Old decision/ });
			await openFile('docs/plain.md');
			await screen.findByText('Ordinary body');
			files['docs/decisions/new.md'] = files['docs/decisions/new.md'].replace(
				'displayed scope.',
				'saved scope.'
			);
			await openFile('docs/decisions/new.md');
			await waitFor(() =>
				expect(document.querySelector('.replacement-text')?.textContent).toBe('saved scope.')
			);
			files['docs/decisions/new.md'] = files['docs/decisions/new.md'].replace(
				'saved scope.',
				'newer unseen scope.'
			);
			await fireEvent.click(screen.getByRole('button', { name: 'Reload relations' }));
			await waitFor(() => expect(screen.queryByText('Loading supersession relations…')).toBeNull());
			expect(document.querySelector('.replacement-text')?.textContent).toBe('saved scope.');
			expect(document.querySelector('.markdown-body')?.textContent).toContain('saved scope.');
		}
	);
	it(
		'keeps the body usable on partial reads and retries failed paths',
		{ tags: ['CAP-VIEW-repository-viewer#loading-and-uncertainty'] },
		async () => {
			const files = initial(),
				source = fixture(files),
				blob = source.blob;
			let denied = true;
			source.blob = vi.fn(async (...args) => {
				if (args[0] === 'docs/decisions/old.md' && denied) throw new Error('denied');
				return blob(args[0], args[1]);
			});
			render(SddViewer, { dataSource: source });
			await openFile('docs/decisions/new.md');
			await screen.findByRole('heading', { name: 'New body' });
			await screen.findByText(/Incomplete/);
			expect(screen.getByText('docs/decisions/old.md: denied')).toBeTruthy();
			denied = false;
			await fireEvent.click(screen.getByRole('button', { name: 'Reload relations' }));
			await screen.findByRole('link', { name: /ADR-old — Old decision/ });
			expect(screen.queryByText(/Incomplete/)).toBeNull();
		}
	);
	it(
		'does not publish an old source scan after switching repositories',
		{ tags: ['CAP-VIEW-repository-viewer#freshness'] },
		async () => {
			const files = initial(),
				first = fixture(files),
				original = first.treeRecursive!;
			let release!: () => void;
			const pending = new Promise<void>((resolve) => (release = resolve));
			first.treeRecursive = vi.fn(async (...args) => {
				await pending;
				return original(args[0], args[1]);
			});
			const view = render(SddViewer, { dataSource: first });
			await openFile('docs/decisions/new.md');
			await screen.findByText('Loading supersession relations…');
			const secondFiles = initial();
			secondFiles['docs/decisions/new.md'] = secondFiles['docs/decisions/new.md']
				.replaceAll('ADR-old', 'ADR-other')
				.replace('displayed scope.', 'second source.');
			const second = fixture(secondFiles);
			await view.rerender({ dataSource: second });
			await screen.findByText('ADR-other (missing target)');
			release();
			await new Promise((resolve) => setTimeout(resolve, 20));
			expect(document.querySelector('.replacement-text')?.textContent).toBe('second source.');
			expect(screen.queryByRole('link', { name: /ADR-old — Old decision/ })).toBeNull();
		}
	);
});
