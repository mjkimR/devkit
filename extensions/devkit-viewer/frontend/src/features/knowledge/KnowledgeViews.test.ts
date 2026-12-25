import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import KnowledgeViews from './KnowledgeViews.svelte';
import type { RepositoryDataSource } from '../../api/repository';
import { testSource } from '../../testing/source';

const checkout: Record<string, string> = {
	'docs/work/proposals/PROP-a/proposal.md':
		'---\nid: PROP-a\ntitle: Checkout A\nstatus: draft\n---\n# A\nBody from the checkout.\n',
	'docs/work/proposals/PROP-a/materials/notes.md': '# Checkout notes\nTracked material.\n',
	'docs/work/proposals/PROP-a/decisions/PADR-a.md':
		'---\nid: PADR-a\ntitle: Proposed decision\nstatus: draft\n---\n# Proposed decision\n',
	'docs/work/proposals/PROP-b/proposal.md':
		'---\nid: PROP-b\ntitle: Checkout B\nstatus: draft\n---\n# Checkout B\n'
};

function repository(): RepositoryDataSource {
	const listing = (root: string) => ({
		items: Object.keys(checkout)
			.filter((path) => path.startsWith(`${root}/`))
			.map((path) => ({ name: path.split('/').at(-1)!, path, type: 'blob' }))
	});
	return testSource({
		tree: vi.fn(async (path: string) => listing(path)),
		treeRecursive: vi.fn(async (path: string) => listing(path)),
		blob: vi.fn(async (path: string) => ({ path, content: checkout[path], encoding: 'utf-8' }))
	});
}

const props = (source: RepositoryDataSource, requestedPath = '') => ({
	view: 'proposals' as const,
	source,
	branch: 'main',
	theme: 'dark',
	requestedPath,
	requestedAnchor: '',
	onOpen: vi.fn(),
	diagrams: () => ({ destroy() {} })
});

beforeEach(() => {
	// jsdom implements neither; the tests assert content, not scrolling.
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

describe('KnowledgeViews checkout proposals', () => {
	async function expectCheckoutB() {
		await screen.findByRole('heading', { name: 'Checkout B', level: 1 });
		expect(screen.queryByRole('navigation', { name: 'Bundle documents' })).toBeNull();
	}
	it('lists the checkout proposals and reads their bundle from the checkout', async () => {
		const source = repository();
		render(KnowledgeViews, props(source));
		await screen.findByText('Checkout A');
		const entries = [...document.querySelectorAll('.entry strong')].map((e) => e.textContent);
		expect(entries).toEqual(['Checkout A', 'Checkout B']);

		await fireEvent.click(screen.getByText('Checkout A'));
		await screen.findByRole('button', { name: 'materials/notes.md' });
		expect(screen.getByRole('button', { name: 'View raw' })).toBeTruthy();
		await fireEvent.click(screen.getByRole('button', { name: 'materials/notes.md' }));
		await screen.findByText('Tracked material.');
		expect(source.blob).toHaveBeenCalledWith(
			'docs/work/proposals/PROP-a/materials/notes.md',
			expect.anything()
		);

		await fireEvent.click(screen.getByRole('button', { name: 'decisions/PADR-a.md' }));
		await waitFor(() =>
			expect(document.querySelector('section.chapter header .decision-status')?.textContent).toBe(
				'draft'
			)
		);

		await fireEvent.click(screen.getByText('Checkout B'));
		await expectCheckoutB();
	});

	it('opens a requested checkout proposal', async () => {
		render(KnowledgeViews, props(repository(), 'docs/work/proposals/PROP-b/proposal.md'));
		await expectCheckoutB();
	});

	it('opens the bundle of a checkout proposal requested by its ID', async () => {
		render(KnowledgeViews, props(repository(), 'PROP-b'));
		await expectCheckoutB();
	});

	it('names the unavailable reason of a requested ID that matches no document', async () => {
		render(KnowledgeViews, props(repository(), 'PROP-missing'));
		expect(await screen.findByText('PROP-missing — unavailable (missing)')).toBeTruthy();
	});

	it('names an ambiguous requested ID unavailable without opening either bundle', async () => {
		checkout['docs/work/proposals/PROP-c/proposal.md'] =
			'---\nid: PROP-b\ntitle: Duplicate B\nstatus: draft\n---\n# Duplicate\n';
		try {
			render(KnowledgeViews, props(repository(), 'PROP-b'));
			expect(await screen.findByText('PROP-b — unavailable (ambiguous)')).toBeTruthy();
			expect(document.querySelector('.bundle-header h1')).toBeNull();
		} finally {
			delete checkout['docs/work/proposals/PROP-c/proposal.md'];
		}
	});
});

it('returns focus to the selected entry and keeps the filtered results', async () => {
	render(KnowledgeViews, props(repository()));
	const search = await screen.findByLabelText('Search title or ID');
	await fireEvent.input(search, { target: { value: 'PROP-b' } });
	const entry = screen.getByRole('button', { name: /Checkout B/ });
	await fireEvent.click(entry);
	await waitFor(() => expect(document.activeElement).toBe(screen.getByRole('main')));
	await fireEvent.click(screen.getByRole('button', { name: 'All proposals' }));
	await waitFor(() => expect(document.activeElement).toBe(entry));
	expect((search as HTMLInputElement).value).toBe('PROP-b');
	expect(screen.queryByText('Checkout A')).toBeNull();
});
