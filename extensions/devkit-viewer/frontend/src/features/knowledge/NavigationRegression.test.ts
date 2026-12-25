import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/svelte';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import SddViewer from '../../SddViewer.svelte';
import KnowledgeViews from './KnowledgeViews.svelte';
import { documentAnchor } from '../../api/documents';
import type { RepositoryDataSource } from '../../api/repository';
import { openFile } from '../../testing/files';
import { testSource } from '../../testing/source';
const page = (id: string, body = '', extra = '') =>
	`---\nid: ${id}\ntitle: ${id}\nsummary: "Navigation."\nstatus: active\n${extra}---\n# [${id}] ${id}\n\n${body}`;
function repository(files: Record<string, string>) {
	const list = (root: string) => ({
		items: Object.keys(files)
			.filter((path) => path.startsWith(root + '/'))
			.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
	});
	return testSource({
		tree: vi.fn(async (root: string) => list(root)),
		treeRecursive: vi.fn(async (root: string) => list(root)),
		blob: vi.fn(async (path: string) => {
			if (!(path in files)) throw new Error('HTTP 404');
			return { path, content: files[path], encoding: 'utf-8' };
		})
	});
}
const props = (source: RepositoryDataSource, requestedPath = '') => ({
	source,
	view: 'specs' as const,
	branch: 'main',
	theme: 'dark',
	requestedPath,
	requestedAnchor: '',
	onOpen: vi.fn(),
	diagrams: () => ({ destroy() {} })
});
let scrolled: string[] = [];
beforeEach(() => {
	scrolled = [];
	Element.prototype.scrollIntoView = vi.fn(function (this: Element) {
		scrolled.push(this.id);
	});
	vi.stubGlobal(
		'IntersectionObserver',
		class {
			observe() {}
			disconnect() {}
		}
	);
	URL.createObjectURL = vi.fn(() => 'blob:navigation');
	URL.revokeObjectURL = vi.fn();
});
afterEach(() => {
	cleanup();
	vi.unstubAllGlobals();
});
it('Files preserves same/peer encoded fragments and raw anchors without reloading same-path content', async () => {
	const a = 'docs/system/designs/DESIGN-a.md',
		b = 'docs/system/designs/DESIGN-b.md';
	const source = repository({
		[a]: page('DESIGN-a', '[Within](#details)\n\n[Peer](DESIGN-b.md#peer%20details)\n\n## Details'),
		[b]: page(
			'DESIGN-b',
			'<h2 id="peer details">Peer details</h2>\n\n[Raw anchor](#raw%20anchor)\n\n<a id="raw anchor"></a>'
		)
	});
	render(SddViewer, { dataSource: source });
	await openFile(a);
	await screen.findByRole('complementary', { name: 'References for DESIGN-a' });
	await waitFor(() => expect(screen.queryByText('Loading references…')).toBeNull());
	const reads = vi.mocked(source.blob).mock.calls.filter(([path]) => path === a).length;
	await fireEvent.click(screen.getByRole('link', { name: 'Within' }));
	await waitFor(() => expect(scrolled).toContain(documentAnchor(a) + '--details'));
	await fireEvent.click(screen.getByRole('link', { name: 'Within' }));
	expect(vi.mocked(source.blob).mock.calls.filter(([path]) => path === a)).toHaveLength(reads);
	await fireEvent.click(screen.getByRole('link', { name: 'Peer' }));
	await waitFor(() => expect(scrolled).toContain(documentAnchor(b) + '--peer details'));
	await fireEvent.click(screen.getByRole('link', { name: 'Raw anchor' }));
	await waitFor(() => expect(scrolled).toContain(documentAnchor(b) + '--raw anchor'));
});
it('a first bundle reference restores the actual origin and position through Back', async () => {
	const bundle = 'specs/2026-12/20261208-a/';
	const spec = bundle + 'spec.md',
		plan = bundle + 'plan.md';
	render(
		KnowledgeViews,
		props(
			repository({
				[spec]: page('SPEC-a', '[Plan](plan.md)'),
				[plan]: page('PLAN-a', 'Plan body.')
			}),
			spec
		)
	);
	await screen.findByRole('link', { name: 'Plan' });
	expect(scrolled).not.toContain(documentAnchor(spec));
	const content = document.querySelector('.reading-content')!;
	content.scrollTop = 123;
	const chapter = document.getElementById(documentAnchor(spec))!;
	await fireEvent.click(within(chapter).getByRole('link', { name: 'Plan' }));
	await waitFor(() => expect(document.getElementById(documentAnchor(plan))).not.toBeNull());
	await fireEvent.click(await screen.findByRole('button', { name: 'Back to previous document' }));
	await waitFor(() => expect(scrolled.at(-1)).toBe(documentAnchor(spec)));
	expect(screen.queryByRole('button', { name: 'Back to previous document' })).toBeNull();
	expect(content.scrollTop).toBe(123);
});
it.each([false, true])(
	'an empty completed index retains the written request and retries after errors=%s',
	async (failed) => {
		const files: Record<string, string> = {};
		const source = repository(files),
			listing = source.treeRecursive;
		let bad = failed;
		source.treeRecursive = vi.fn(async (path: string) => {
			if (bad) throw new Error('HTTP 403');
			return listing(path);
		});
		const missing = 'specs/2026-12/20261208-missing/spec.md';
		render(KnowledgeViews, props(source, missing));
		await screen.findByText(
			`${missing} — unavailable (${failed ? 'index incomplete' : 'missing'})`
		);
		expect(screen.getByRole('button', { name: 'Back to documents' })).toBeTruthy();
		bad = false;
		files[missing] = page('SPEC-missing');
		await fireEvent.click(screen.getByRole('button', { name: 'Reload documents' }));
		await waitFor(() => expect(document.querySelectorAll('.chapter')).toHaveLength(1));
		expect(screen.queryByText(/— unavailable/)).toBeNull();
	}
);
it('same-artifact fragments scroll without a second blob read or new document history', async () => {
	const path = 'docs/system/designs/DESIGN-a/artifacts/example.md';
	const source = repository({ [path]: '# Example\n\n[Second](#second)\n\n## Second' });
	render(SddViewer, { dataSource: source });
	await openFile(path);
	await screen.findByRole('link', { name: 'Second' });
	const reads = vi.mocked(source.blob).mock.calls.length;
	await fireEvent.click(screen.getByRole('link', { name: 'Second' }));
	await waitFor(() => expect(scrolled).toContain(documentAnchor(path) + '--second'));
	expect(source.blob).toHaveBeenCalledTimes(reads);
	expect(screen.queryByRole('button', { name: 'Back to previous document' })).toBeNull();
	expect(source.treeRecursive).not.toHaveBeenCalled();
});
it('Files supporting SVG links preserve the view fragment and dispose the base preview URL exactly once', async () => {
	const parent = 'docs/system/designs/DESIGN-a.md',
		path = 'docs/system/designs/DESIGN-a/artifacts/figure.svg';
	const source = repository({
		[parent]: '# Parent\n\n[Figure](DESIGN-a/artifacts/figure.svg#named%20view)',
		[path]:
			'<svg xmlns="http://www.w3.org/2000/svg"><view id="named view" viewBox="0 0 10 10"/></svg>'
	});
	let serial = 0;
	vi.mocked(URL.createObjectURL).mockImplementation(() => `blob:direct-image-${++serial}`);
	const view = render(SddViewer, { dataSource: source });
	await openFile(parent);
	await fireEvent.click(await screen.findByRole('link', { name: 'Figure' }));
	const image = await screen.findByRole('img', { name: path });
	expect(image.getAttribute('src')).toBe('blob:direct-image-2#named%20view');
	expect(source.blob).toHaveBeenCalledWith(path, expect.anything());
	expect(vi.mocked(source.blob).mock.calls.every(([candidate]) => !candidate.includes('#'))).toBe(
		true
	);
	view.unmount();
	expect(
		vi.mocked(URL.revokeObjectURL).mock.calls.filter(([url]) => url === 'blob:direct-image-2')
	).toHaveLength(1);
});

it('opens moved evidence from Specs and from an unindexed Files sibling in the same checkout', async () => {
	const bundle = 'specs/2026-11/20261116-example/';
	const suffix = '2026-11/20261116-example/support.md';
	const target = 'docs/decisions/materials/' + suffix;
	const link = `[Evidence](../../../docs/materials/${suffix}#details)`;
	const source = repository({
		'docs/start.md': `[Plan](../${bundle}plan.md)`,
		[bundle + 'spec.md']: '---\nid: SPEC-example\nstatus: completed\n---\n# Example\n\n' + link,
		[bundle + 'plan.md']: link,
		[target]: '# Evidence\n\n## Details'
	});
	const view = render(SddViewer, { dataSource: source });
	await openFile('docs/start.md');
	await fireEvent.click(await screen.findByRole('link', { name: 'Plan' }));
	await fireEvent.click(await screen.findByRole('link', { name: 'Evidence' }));
	await waitFor(() => expect(scrolled).toContain(documentAnchor(target) + '--details'));
	expect(source.blob.mock.calls.map(([path]) => path)).toEqual([
		'docs/start.md',
		bundle + 'plan.md',
		bundle + 'spec.md',
		target
	]);
	view.unmount();
	const options = props(source, bundle + 'spec.md');
	render(KnowledgeViews, options);
	await fireEvent.click(await screen.findByRole('link', { name: 'Evidence' }));
	expect(options.onOpen).toHaveBeenCalledWith(target);
});
