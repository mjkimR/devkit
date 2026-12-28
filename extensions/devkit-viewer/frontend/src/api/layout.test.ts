import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { parseBlob, indexDocuments, namespaceOf } from './documents';
import {
	isArtifactPath,
	identityResolver,
	formalArea,
	supportRoot,
	localDocsPath
} from './identity';
import { testSource } from '../testing/source';

it('pins delivered Kind rows and preserves the immutable Planning pin', () => {
	const root = '../../../../../';
	const rows = readFileSync(
		new URL(
			root + 'packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py',
			import.meta.url
		),
		'utf-8'
	);
	for (const [kind, layout, anchor] of [
		['DESIGN', 'AREA_BUNDLE', 'design.md'],
		['DOMAIN', 'AREA', ''],
		['OPERATIONS', 'FLAT', ''],
		['INVARIANT', 'AREA', '']
	]) {
		const row = rows.split(`Kind.${kind},`)[1].split('KindDefinition(')[0];
		expect(row).toContain(`layout=Layout.${layout},`);
		expect(row).toContain(`layout_anchor="${anchor}"`);
		expect(row).toContain('living_spec=True');
	}
	const historical = readFileSync(
		new URL(
			root + 'docs/reference/materials/2026-11/20261116-design-document-viewer/core-contract.md',
			import.meta.url
		)
	);
	expect(createHash('sha256').update(historical).digest('hex')).toBe(
		'1d724834426991e04904fd9f1677f60235de49764d9a1863ad9c8d112c55f413'
	);
});

describe.each(['docs', 'docs/packages/registered'])('%s bundle projection', (root) => {
	const parent = `${root}/system/designs/alpha/DESIGN-parent/design.md`;
	const support = [
		'notes.md',
		'README.md',
		'examples/deep/table.csv',
		'image.png',
		'DESIGN-nested/design.md'
	].map((p) => `${root}/system/designs/alpha/DESIGN-parent/${p}`);
	it(
		'keeps every non-anchor file outside the identity registry, including stray IDs, nested anchors and orphans',
		{
			tags: [
				'CAP-VIEW-repository-viewer#support-identity-isolation',
				'CAP-VIEW-repository-viewer#delivered-layout'
			]
		},
		() => {
			for (const path of support) expect(isArtifactPath(path)).toBe(true);
			expect(isArtifactPath(parent)).toBe(false);
			const documents = [
				parent,
				...support,
				`${root}/system/designs/beta/DESIGN-orphan/stray.md`
			].map((path, i) =>
				parseBlob(path, `---\nid: ${i ? 'CAP-X-fake' : 'DESIGN-parent'}\n---\n# Example`, 'utf-8')
			);
			expect(identityResolver(documents).resolve('CAP-X-fake').document).toBeNull();
			expect(identityResolver(documents).resolve('DESIGN-parent').document?.path).toBe(parent);
			expect(formalArea(documents[0])).toBe('alpha');
			expect(supportRoot(documents[0])).toBe(parent.slice(0, -9));
			expect(namespaceOf(documents[0])).toBe(root === 'docs' ? 'global' : 'registered');
		}
	);
	it(
		'collects all tree files once without reading supporting blobs',
		{ tags: ['CAP-VIEW-repository-viewer#inventory-budget'] },
		async () => {
			const files = [parent, ...support];
			const source = testSource({
				treeRecursive: vi.fn(async () => ({
					items: files.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
				})),
				blob: vi.fn(async (path) => ({
					path,
					content: '---\nid: DESIGN-parent\n---\n# Parent',
					encoding: 'utf-8'
				}))
			});
			const result = await indexDocuments(source, 'main', new AbortController().signal);
			expect(result.documents.map((d) => d.path)).toEqual([parent]);
			expect(result.files?.map((f) => f.path)).toEqual(
				[...files].sort((a, b) => a.localeCompare(b))
			);
			expect(source.blob).toHaveBeenCalledTimes(1);
			await indexDocuments(source, 'main', new AbortController().signal);
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
		}
	);
});

describe('archived formal documents classify by logical path and read at physical path', () => {
	const tags = ['CAP-VIEW-repository-viewer#archived-formal-documents'];
	const archived = (path: string, id: string) =>
		parseBlob(path, `---\nid: ${id}\nstatus: retired\n---\n# ${id}`, 'utf-8');
	it.each([
		['docs', 'global'],
		['docs/packages/pkg', 'pkg']
	])('%s/_archive projects onto its logical path', { tags }, (root, namespace) => {
		const anchor = `${root}/_archive/system/designs/a/DESIGN-x/design.md`;
		const support = `${root}/_archive/system/designs/a/DESIGN-x/notes.md`;
		const domain = `${root}/_archive/system/domain/b/DOMAIN-y/artifacts/model.md`;
		expect(localDocsPath(anchor)).toBe('docs/system/designs/a/DESIGN-x/design.md');
		expect(localDocsPath(support)).toBe('docs/system/designs/a/DESIGN-x/notes.md');
		expect(localDocsPath(domain)).toBe('docs/system/domain/b/DOMAIN-y/artifacts/model.md');
		expect(isArtifactPath(anchor)).toBe(false);
		expect(isArtifactPath(support)).toBe(true);
		expect(isArtifactPath(domain)).toBe(true);
		const design = archived(anchor, 'DESIGN-x');
		expect(formalArea(design)).toBe('a');
		expect(formalArea(archived(`${root}/_archive/system/domain/b/DOMAIN-y.md`, 'DOMAIN-y'))).toBe(
			'b'
		);
		expect(supportRoot(design)).toBe(`${root}/_archive/system/designs/a/DESIGN-x/`);
		expect(namespaceOf(design)).toBe(namespace);
		const resolver = identityResolver([design, archived(support, 'CAP-X-fake')]);
		expect(resolver.resolve('DESIGN-x').document?.path).toBe(anchor);
		expect(resolver.resolve('CAP-X-fake').document).toBeNull();
	});
	// The nine archivable directories of devkit-docs `archivable_directories()`; change both together.
	it.each([
		'behavior/capabilities',
		'behavior/usecases',
		'behavior/ux',
		'system/architecture',
		'system/designs',
		'system/domain',
		'reference/operations',
		'direction/invariants',
		'work/roadmap'
	])('maps the archivable directory %s at both roots', { tags }, (directory) => {
		expect(localDocsPath(`docs/_archive/${directory}/a/X.md`)).toBe(`docs/${directory}/a/X.md`);
		expect(localDocsPath(`docs/packages/pkg/_archive/${directory}/a/X.md`)).toBe(
			`docs/${directory}/a/X.md`
		);
	});
	it.each([
		['docs', 'global'],
		['docs/packages/pkg', 'pkg']
	])('%s keeps an archived invariant document with its support', { tags }, (root, namespace) => {
		const base = `${root}/_archive/direction/invariants/a/INV-x`;
		const invariant = archived(`${base}.md`, 'INV-x');
		expect(isArtifactPath(invariant.path)).toBe(false);
		expect(formalArea(invariant)).toBe('a');
		expect(supportRoot(invariant)).toBe(`${base}/`);
		expect(namespaceOf(invariant)).toBe(namespace);
		expect(isArtifactPath(`${base}/model/record.json`)).toBe(true);
	});
	it('leaves non-archivable and legacy archive paths as written', { tags }, () => {
		for (const path of [
			'docs/_archive/packages/pkg/designs/a/DESIGN-x/design.md',
			'docs/_archive/decisions/ADR-old.md',
			'docs/_archive/direction/decisions/ADR-old.md',
			'docs/work/roadmap/_archive/MS-old.md'
		])
			expect(localDocsPath(path)).toBe(path);
		expect(localDocsPath('docs/packages/pkg/work/roadmap/_archive/MS-old.md')).toBe(
			'docs/work/roadmap/_archive/MS-old.md'
		);
		const outside = archived('docs/_archive/packages/pkg/designs/a/DESIGN-x/design.md', 'DESIGN-x');
		expect(namespaceOf(outside)).toBe('global');
		expect(formalArea(outside)).toBe('');
		expect(isArtifactPath('docs/_archive/packages/pkg/designs/a/DESIGN-x/notes.md')).toBe(false);
		expect(localDocsPath('docs/packages/pkg/_archive/work/roadmap/MS-x.md')).toBe(
			'docs/work/roadmap/MS-x.md'
		);
	});
});

describe.each(['docs', 'docs/packages/registered'])('%s invariant support', (root) => {
	const base = `${root}/direction/invariants/alpha/INV-parent`;
	const support = [
		'model/Parent.tla',
		'model/Parent.cfg',
		'model/model.toml',
		'model/record.json',
		'model/notes.md',
		'README.md'
	].map((path) => `${base}/${path}`);
	it(
		'keeps every file of the directory beside the document outside the identity registry',
		{
			tags: [
				'CAP-VIEW-repository-viewer#support-identity-isolation',
				'CAP-VIEW-repository-viewer#delivered-layout'
			]
		},
		async () => {
			for (const path of support) expect(isArtifactPath(path)).toBe(true);
			expect(isArtifactPath(`${base}.md`)).toBe(false);
			const files = [`${base}.md`, ...support];
			const source = testSource({
				treeRecursive: vi.fn(async (path: string) => ({
					items: files
						.filter((file) => file.startsWith(`${path}/`))
						.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
				})),
				blob: vi.fn(async (path) => ({
					path,
					content: '---\nid: INV-parent\n---\n# Parent',
					encoding: 'utf-8'
				}))
			});
			const result = await indexDocuments(source, 'main', new AbortController().signal);
			expect(result.documents.map((doc) => doc.path)).toEqual([`${base}.md`]);
			expect(result.files).toHaveLength(files.length);
			expect(source.blob).toHaveBeenCalledTimes(1);
			const [parent] = result.documents;
			expect(formalArea(parent)).toBe('alpha');
			expect(supportRoot(parent)).toBe(`${base}/`);
			const stray = parseBlob(support[4], '---\nid: INV-stray\n---\n# Stray', 'utf-8');
			expect(identityResolver([parent, stray]).resolve('INV-stray').document).toBeNull();
		}
	);
});

it('classifies only matching grouped archive pairs', () => {
	expect(localDocsPath('docs/packages/mobile/_archive/system/domain/a/DOMAIN-x.md')).toBe(
		'docs/system/domain/a/DOMAIN-x.md'
	);
	expect(isArtifactPath('docs/reference/operations/OPS-x/artifacts/a.md')).toBe(true);
	expect(isArtifactPath('docs/_archive/behavior/designs/a/DESIGN-x/support.md')).toBe(false);
});

it('keeps previous project and package owners out of the document index', async () => {
	const paths = [
		'docs/designs/alpha/DESIGN-parent/design.md',
		'docs/packages/app/_archive/roadmap/MS-old.md',
		'docs/work/roadmap/_archive/MS-old.md',
		'docs/proposals/PROP-old/proposal.md',
		'docs/packages/app/capabilities/a/CAP-A-x.md',
		'docs/behavior/capabilities/a/CAP-A-x.md'
	];
	const source = testSource({
		treeRecursive: vi.fn(async () => ({
			items: paths.map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }))
		})),
		blob: vi.fn(async (path) => ({ path, content: '---\nid: CAP-A-x\n---\n', encoding: 'utf-8' }))
	});
	const { documents } = await indexDocuments(source, 'main', new AbortController().signal);
	expect(documents.map((doc) => doc.path)).toEqual([paths.at(-1)]);
	expect(source.blob).toHaveBeenCalledTimes(1);
});
