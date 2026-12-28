import { describe, expect, it } from 'vitest';
import { documentAnchor, indexDocuments, parseBlob, renderDocument } from './documents';
import { testSource } from '../testing/source';
import { parseFrontmatter } from './frontmatter';

const base64 = (text: string) => btoa(String.fromCharCode(...new TextEncoder().encode(text)));

describe('parseBlob', () => {
	it('keeps fields and kinds it does not know', () => {
		const doc = parseBlob(
			'docs/other/THING-x.md',
			base64('---\nid: THING-x\nkind: gadget\nnested: {a: [1, 2]}\n---\n# Thing\n\nBody 한글\n'),
			'base64'
		);
		expect(doc.meta).toEqual({ id: 'THING-x', kind: 'gadget', nested: { a: [1, 2] } });
		expect(doc.title).toBe('Thing');
		expect(renderDocument(doc, [doc]).html).toContain('Body 한글');
	});

	it('refuses frontmatter that is not YAML', () => {
		expect(() => parseBlob('docs/a.md', '---\nid: [broken\n---\n# A\n', 'utf-8')).toThrow();
	});
});

describe.each([
	[
		'repository blobs',
		(text: string) => {
			const doc = parseBlob('docs/direction/decisions/ADR-demo.md', text, 'utf-8');
			return { meta: doc.meta, body: doc.body };
		}
	],
	['document preview', parseFrontmatter]
])('frontmatter delimiters in %s', (_name, parse) => {
	it.each([
		['---\n', '...\n'],
		['\uFEFF--- \t\r\n', '... \t\r\n'],
		['---\n', '--- \t\n'],
		['---\r\n', '...']
	])('preserves metadata with opener %j and closer %j', (opener, closer) => {
		const newline = opener.endsWith('\r\n') ? '\r\n' : '\n';
		const body = closer.endsWith('\n') ? '# Decision\nBody\n---\n' : '';
		expect(
			parse(`${opener}id: ADR-demo${newline}status: superseded${newline}${closer}${body}`)
		).toEqual({
			meta: { id: 'ADR-demo', status: 'superseded' },
			body
		});
	});

	it('accepts an empty header and removes the BOM from plain Markdown', () => {
		expect(parse('---\n...\nBody')).toEqual({ meta: {}, body: 'Body' });
		expect(parse('\uFEFF# Plain').body).toBe('# Plain');
	});

	it('does not treat indented delimiters as an opener or closer', () => {
		const plain = ' ---\nid: ADR-demo\n---\nBody';
		expect(parse(plain).body).toBe(plain);
		expect(() => parse('---\nid: ADR-demo\n ---\nBody')).toThrow();
	});

	it('refuses a frontmatter opener without a closing delimiter', () => {
		expect(() => parse('---\nid: ADR-demo\n')).toThrow();
	});
});

describe('renderDocument ID references', () => {
	const doc = (path: string, id: string, body = '') =>
		parseBlob(path, `---\nid: ${id}\n---\n# ${id}\n\n${body}\n`, 'utf-8');

	it('links prose references with every current ID prefix', () => {
		const targets = [
			doc('docs/behavior/usecases/a/UC-a.md', 'UC-a'),
			doc('specs/feedback/b.md', 'FB-b'),
			doc('docs/work/roadmap/MS-c.md', 'MS-c'),
			doc('docs/behavior/ux/a/UX-d.md', 'UX-d'),
			doc('docs/direction/decisions/2026-10/20261001-e.md', 'ADR-e'),
			doc('docs/direction/invariants/a/INV-f.md', 'INV-f')
		];
		const page = doc(
			'docs/page.md',
			'CAP-P-page',
			'See [UC-a], [FB-b], [MS-c], [UX-d], [ADR-e] and [INV-f].'
		);
		const wrapper = document.createElement('div');
		wrapper.innerHTML = renderDocument(page, [page, ...targets]).html;
		const anchors = [...wrapper.querySelectorAll('a')];
		expect(anchors.map((a) => [a.textContent, a.dataset.docPath])).toEqual([
			['[UC-a]', 'docs/behavior/usecases/a/UC-a.md'],
			['[FB-b]', 'specs/feedback/b.md'],
			['[MS-c]', 'docs/work/roadmap/MS-c.md'],
			['[UX-d]', 'docs/behavior/ux/a/UX-d.md'],
			['[ADR-e]', 'docs/direction/decisions/2026-10/20261001-e.md'],
			['[INV-f]', 'docs/direction/invariants/a/INV-f.md']
		]);
	});

	it('leaves retired and unresolved references as text', () => {
		const retired = doc('docs/old/US-a.md', 'US-a');
		const page = doc('docs/page.md', 'CAP-P-page', 'See [US-a] and [UC-missing].');
		const wrapper = document.createElement('div');
		wrapper.innerHTML = renderDocument(page, [page, retired]).html;
		expect(wrapper.querySelectorAll('a')).toHaveLength(0);
		expect(wrapper.textContent).toContain('See [US-a] and [UC-missing].');
	});
});

describe('indexDocuments', () => {
	it('indexes every readable document and lists the unreadable ones', async () => {
		const files: Record<string, string> = {
			'docs/a.md': '---\nid: CAP-A-a\nunknown_field: 1\n---\n# A\n',
			'docs/b.md': '---\nid: [broken\n---\n# B\n',
			'docs/sub/c.md': '# C\n',
			'specs/2026-10/x/spec.md': '---\nid: SPEC-x\n---\n# X\n'
		};
		const source = testSource({
			treeRecursive: async (path: string) => ({
				items: Object.keys(files)
					.filter((file) => file.startsWith(`${path}/`))
					.map((file) => ({ name: file.split('/').at(-1)!, path: file, type: 'blob' }))
			}),
			blob: async (path: string) => ({ path, content: base64(files[path]), encoding: 'base64' })
		});
		const { documents, errors } = await indexDocuments(
			source,
			'main',
			new AbortController().signal
		);
		expect(documents.map((d) => d.path)).toEqual([
			'docs/a.md',
			'docs/sub/c.md',
			'specs/2026-10/x/spec.md'
		]);
		expect(errors).toHaveLength(1);
		expect(errors[0]).toMatch(/^docs\/b\.md: /);
	});
});

it.each([
	'docs/_archive/work/roadmap/MS-history.md',
	'docs/packages/app/_archive/work/roadmap/MS-history.md'
])('retains archived milestone path %s in ID links and deep-link anchors', (path) => {
	const target = parseBlob(
		path,
		'---\nid: MS-history\nstatus: done\n---\n# [MS-history] History\n',
		'utf-8'
	);
	const origin = parseBlob('docs/page.md', '---\nid: CAP-P-page\n---\nSee `MS-history`.', 'utf-8');
	const wrapper = document.createElement('div');
	wrapper.innerHTML = renderDocument(origin, [origin, target]).html;
	const link = wrapper.querySelector('a')!;
	expect(link.dataset.docPath).toBe(path);
	expect(link.getAttribute('href')).toBe(`#${documentAnchor(path)}`);
	expect(decodeURIComponent(documentAnchor(path).slice(4))).toBe(path);
});

describe.each(['docs/materials/', 'docs/decisions/materials/'])(
	'historical evidence links from %s',
	(prefix) => {
		const bundle = 'specs/2026-11/20261116-example/';
		const suffix = '2026-11/20261116-example/support.md';
		const written = prefix + suffix;
		const moved = 'docs/reference/materials/' + suffix;
		const spec = (status: string) =>
			parseBlob(bundle + 'spec.md', `---\nstatus: ${status}\n---\n`, 'utf-8');
		function link(
			status: string,
			paths: string[],
			file = 'target-docs.md',
			unreadable: string[] = []
		) {
			const origin = parseBlob(bundle + file, `[Evidence](/${written}#section)`, 'utf-8');
			const docs = [
				origin,
				spec(status),
				...paths.map((path) => parseBlob(path, '# Evidence', 'utf-8'))
			];
			const wrapper = document.createElement('div');
			wrapper.innerHTML = renderDocument(origin, docs, [
				...docs,
				...unreadable.map((path) => ({ path }))
			]).html;
			return wrapper.querySelector('a')!;
		}

		it.each(['completed', 'returned'])('links the exact grouped file for %s work', (status) => {
			const a = link(status, [moved]);
			expect(a.dataset.docPath).toBe(moved);
			expect(a.dataset.originPath).toBe(bundle + 'target-docs.md');
			expect(a.getAttribute('href')).toBe('#' + documentAnchor(moved) + '--section');
		});

		it('prefers the written file even when it cannot be parsed', () => {
			expect(link('completed', [written, moved]).dataset.docPath).toBe(written);
			expect(link('completed', [moved], 'plan.md', [written]).dataset.repoPath).toBe(written);
		});

		it('leaves current, missing, changed and ambiguous paths alone', () => {
			expect(link('active', [moved]).dataset.repoPath).toBe(written);
			expect(link('returned', [moved], 'feedback/README.md').dataset.repoPath).toBe(written);
			expect(link('completed', []).dataset.repoPath).toBe(written);
			expect(link('completed', [moved.replace('example', 'other')]).dataset.repoPath).toBe(written);
			expect(link('completed', [moved, moved]).dataset.repoPath).toBe(written);
		});
	}
);
