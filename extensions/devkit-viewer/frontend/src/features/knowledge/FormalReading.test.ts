import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/svelte';
import { tick } from 'svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import KnowledgeViews from './KnowledgeViews.svelte';
import SddViewer from '../../SddViewer.svelte';
import { parseBlob } from '../../api/documents';
import { formalArea, isFormal } from '../../api/identity';
import type { RepositoryDataSource } from '../../api/repository';
import { openFile } from '../../testing/files';
import { testSource } from '../../testing/source';
const roles = [
	['DESIGN', 'system/designs'],
	['DOMAIN', 'system/domain'],
	['OPS', 'reference/operations'],
	['INV', 'direction/invariants']
] as const;
const page = (id: string, body = '', extra = '') =>
	`---\nid: ${id}\ntitle: ${id} title\nsummary: "${id} example"\nstatus: active\n${extra}---\n# [${id}] ${id} title\n\n${body}`;
function repository(files: Record<string, string>) {
	if (Object.keys(files).some((path) => path.startsWith('docs/packages/registered/'))) {
		files['.devkit/config.toml'] =
			'[[tool.docs.namespaces]]\nname="registered"\npath="packages/registered"\n';
		files['packages/registered/README.md'] = '# Registered source package';
	}

	const listing = (path: string) => ({
		items: Object.keys(files)
			.filter((file) => file.startsWith(path + '/'))
			.map((file) => ({ name: file.split('/').at(-1)!, path: file, type: 'blob' }))
	});
	return testSource({
		tree: vi.fn(async (path: string, _signal: AbortSignal) => listing(path)),
		treeRecursive: vi.fn(async (path: string, _signal: AbortSignal) => listing(path)),
		blob: vi.fn(async (path: string, _signal: AbortSignal) => {
			if (!(path in files)) throw new Error('HTTP 404: Not Found');
			return {
				path,
				content: files[path],
				encoding: /\.(png|bin)$/.test(path) ? 'base64' : 'utf-8'
			};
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
beforeEach(() => {
	Element.prototype.scrollIntoView = vi.fn();
	vi.stubGlobal(
		'IntersectionObserver',
		class {
			observe() {}
			disconnect() {}
		}
	);
	URL.createObjectURL = vi.fn(() => `blob:test-${Math.random()}`);
	URL.revokeObjectURL = vi.fn();
});
afterEach(() => {
	cleanup();
	vi.unstubAllGlobals();
});
const livingSpec = [
	['CAP', 'behavior/capabilities/documents', 'CAP-DOCS-'],
	['UC', 'behavior/usecases/documents', 'UC-'],
	['UX', 'behavior/ux/viewer', 'UX-'],
	['ARCH', 'system/architecture', 'ARCH-01-'],
	['INV', 'direction/invariants/documents', 'INV-']
] as const;
describe.each(livingSpec)('%s Living Spec status', (_kind, dir, idPrefix) => {
	it(
		'labels each document status in its Files header',
		{ tags: ['CAP-VIEW-repository-viewer#living-spec-status-labels'] },
		async () => {
			const files = {
				[`docs/${dir}/${idPrefix}current.md`]: page(`${idPrefix}current`),
				[`docs/${dir}/${idPrefix}next.md`]: page(`${idPrefix}next`).replace(
					'status: active',
					'status: planned'
				),
				[`docs/${dir}/${idPrefix}old.md`]: page(`${idPrefix}old`).replace(
					'status: active',
					'status: " Retired "'
				)
			};
			render(SddViewer, { dataSource: repository(files) });
			for (const [name, style, label] of [
				['current', 'active', 'active'],
				['next', 'planned', 'planned'],
				['old', 'retired', 'Retired']
			] as const) {
				await openFile(`docs/${dir}/${idPrefix}${name}.md`);
				await waitFor(() =>
					expect(document.querySelector('.fm-id-badge')?.textContent).toBe(`${idPrefix}${name}`)
				);
				const badge = document.querySelector('.fm-status-badge')!;
				expect(badge.textContent?.trim()).toBe(label);
				expect(badge.classList.contains(`status-${style}`)).toBe(true);
				expect(document.querySelectorAll('.fm-status-badge')).toHaveLength(1);
			}
		}
	);
});
describe.each(roles)('%s real reading surfaces', (prefix, dir) => {
	it(
		'reads a moved parent by alias, independent detail, supporting formats, missing old artifact and raw/Back',
		{
			tags: [
				'CAP-VIEW-repository-viewer#source-controls',
				'CAP-VIEW-repository-viewer#independent-detail',
				'CAP-VIEW-repository-viewer#supporting-reads'
			]
		},
		async () => {
			const path = `docs/packages/registered/${dir}/${prefix}-new.md`,
				detail = `docs/packages/registered/${dir}/${prefix}-detail.md`,
				artifact = `docs/packages/registered/${dir}/${prefix}-new/artifacts/data sheet.csv`;
			const files = {
				[path]: page(
					`${prefix}-new`,
					`![Chart](${prefix}-new/artifacts/chart.png)\n\n[Example](${prefix}-new/artifacts/example.md)\n\n[Binary](${prefix}-new/artifacts/data.bin)\n\n[Data sheet](${prefix}-new/artifacts/data%20sheet.csv#row%202)\n\n[Gone](${prefix}-old/artifacts/data%20sheet.csv)\n\n[${prefix}-detail]`,
					`aliases: [${prefix}-old]\n`
				),
				[detail]: page(`${prefix}-detail`, `Independent detail of [${prefix}-old].`),
				[artifact]: 'name,value\nalpha,42',
				[`docs/packages/registered/${dir}/${prefix}-new/artifacts/example.md`]: `# Parent-owned example\n\nSupport owned by ${prefix}-new.\n\n\`\`\`mermaid\ngraph TD\nA-->B\n\`\`\``,
				[`docs/packages/registered/${dir}/${prefix}-new/artifacts/chart.png`]:
					'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==',
				[`docs/packages/registered/${dir}/${prefix}-new/artifacts/data.bin`]: btoa(
					String.fromCharCode(255, 254)
				)
			};
			const source = repository(files);
			render(SddViewer, { dataSource: source });
			// The independent detail names its parent by the parent's old alias.
			await openFile(detail);
			const byAlias = await screen.findByRole('link', { name: `[${prefix}-old]` });
			expect(byAlias.getAttribute('data-doc-path')).toBe(path);
			await fireEvent.click(byAlias);
			const article = () => document.querySelector<HTMLElement>('.content-viewport article')!;
			await waitFor(() =>
				expect(within(article()).getByRole('img', { name: 'Chart' }).getAttribute('src')).toMatch(
					/^blob:/
				)
			);
			await fireEvent.click(screen.getByRole('button', { name: 'Raw' }));
			await waitFor(() =>
				expect(document.querySelector('.content-viewport')?.textContent).toContain('aliases:')
			);
			await fireEvent.click(screen.getByRole('button', { name: 'Preview' }));
			await fireEvent.click(await within(article()).findByRole('link', { name: 'Data sheet' }));
			await screen.findByText(/name,value\s+alpha,42/);
			expect(source.blob).toHaveBeenCalledWith(artifact, expect.anything());
			await fireEvent.click(screen.getByRole('button', { name: `Back to ${prefix}-new` }));
			await fireEvent.click(await within(article()).findByRole('link', { name: 'Example' }));
			await screen.findByRole('heading', { name: 'Parent-owned example' });
			expect(
				document.querySelector('.supporting-artifact .language-mermaid')?.textContent
			).toContain('A-->B');
			await fireEvent.click(screen.getByRole('button', { name: `Back to ${prefix}-new` }));
			await fireEvent.click(await within(article()).findByRole('link', { name: 'Binary' }));
			await screen.findByText(/Unsupported preview format/);
			expect(screen.getByRole('link', { name: 'Download file' })).toBeTruthy();
			await fireEvent.click(screen.getByRole('button', { name: `Back to ${prefix}-new` }));
			await fireEvent.click(await within(article()).findByRole('link', { name: 'Gone' }));
			await screen.findByText(/File unavailable:.*old\/artifacts/);
			await fireEvent.click(screen.getByRole('button', { name: `Back to ${prefix}-new` }));
			await fireEvent.click(
				await within(article()).findByRole('link', { name: `[${prefix}-detail]` })
			);
			await screen.findByRole('complementary', { name: `References for ${prefix}-detail` });
			expect(source.treeRecursive).toHaveBeenCalledTimes(2);
		}
	);
	it(
		'cold Files shares canonical/alias links and current incoming/outgoing context',
		{ tags: ['CAP-VIEW-repository-viewer#current-context'] },
		async () => {
			const path = `docs/${dir}/${prefix}-node.md`;
			const source = repository({
				[path]: page(
					`${prefix}-node`,
					'See [CAP-A-owner].',
					'related_capabilities: [CAP-A-owner]\n'
				),
				'docs/behavior/capabilities/a/CAP-A-owner.md': page('CAP-A-owner', `See [${prefix}-alias].`)
			});
			// Current node gains an identity alias; no alias graph edge is created.
			const original = source.blob;
			source.blob = vi.fn(async (path: string, signal: AbortSignal) => {
				const blob = await original(path, signal);
				return path.endsWith(`${prefix}-node.md`)
					? {
							...blob,
							content: blob.content.replace(
								'status: active',
								'status: active\naliases: [' + prefix + '-alias]'
							)
						}
					: blob;
			});
			render(SddViewer, { dataSource: source });
			await openFile(path);
			const panel = await screen.findByRole('complementary', {
				name: `References for ${prefix}-node`
			});
			await waitFor(() =>
				expect(within(panel).getAllByRole('button', { name: /CAP-A-owner/ }).length).toBe(3)
			);
			const link = document.querySelector<HTMLAnchorElement>(
				'.content-viewport article a[data-doc-path]'
			)!;
			expect(link.textContent).toBe('[CAP-A-owner]');
			await fireEvent.click(link);
			await screen.findAllByRole('heading', { name: 'CAP-A-owner title' });
		}
	);
	it(
		'keeps missing and ambiguous written direct IDs explicit',
		{ tags: ['CAP-VIEW-repository-viewer#identity'] },
		async () => {
			const files = {
				[`docs/${dir}/${prefix}-one.md`]: page(
					`${prefix}-one`,
					'',
					`aliases: [${prefix}-ambiguous]\n`
				),
				[`docs/${dir}/${prefix}-two.md`]: page(
					`${prefix}-two`,
					'',
					`aliases: [${prefix}-ambiguous]\n`
				)
			};
			render(KnowledgeViews, props(repository(files), `${prefix}-ambiguous`));
			await screen.findByText(`${prefix}-ambiguous — unavailable (ambiguous)`);
		}
	);
});
it(
	'keeps raw, supporting-file and handbook reads outside the identity-index budget',
	{ tags: ['CAP-VIEW-repository-viewer#index-budget'] },
	async () => {
		const files = {
			'docs/plain.md': '---\nrelated_designs: [DESIGN-x]\n---\n# Plain',
			'docs/system/designs/DESIGN-x.md': page('DESIGN-x'),
			'docs/system/designs/DESIGN-x/artifacts/table.csv': 'a,b\n1,2'
		};
		const source = repository(files);
		render(SddViewer, { dataSource: source });
		await openFile('docs/plain.md');
		await screen.findByRole('heading', { name: 'Plain' });
		await fireEvent.click(screen.getByRole('button', { name: 'Raw' }));
		await openFile('docs/system/designs/DESIGN-x.md');
		await waitFor(() =>
			expect(
				document.querySelector('.raw-viewer')?.textContent ??
					document.querySelector('pre')?.textContent
			).toContain('DESIGN-x')
		);
		expect(source.treeRecursive).not.toHaveBeenCalled();
		await openFile('docs/system/designs/DESIGN-x/artifacts/table.csv');
		await screen.findByText(/a,b\s+1,2/);
		expect(source.treeRecursive).not.toHaveBeenCalled();
	}
);
it.each(roles)(
	'%s cold Files exposes incomplete index/retry and replaces stale source responses',
	{ tags: ['CAP-VIEW-repository-viewer#uncertainty'] },
	async (prefix, dir) => {
		const path = `docs/${dir}/${prefix}-node.md`,
			files = {
				[path]: page(`${prefix}-node`, '', 'related_capabilities: [CAP-A-owner]\n'),
				'docs/behavior/capabilities/a/CAP-A-owner.md': page('CAP-A-owner', `[${prefix}-node]`)
			};
		const source = repository(files);
		let failed = true;
		const list = source.treeRecursive;
		source.treeRecursive = vi.fn(async (root: string, signal: AbortSignal) => {
			if (root === 'docs' && failed) throw new Error('Read denied');
			return list(root, signal);
		});
		render(SddViewer, { dataSource: source });
		await openFile(path);
		await screen.findByText('Incomplete reference information');
		expect(screen.getByText(/Read denied/)).toBeTruthy();
		failed = false;
		await fireEvent.click(screen.getByRole('button', { name: 'Reload references' }));
		await waitFor(() => expect(screen.queryByText('Incomplete reference information')).toBeNull());
		await waitFor(() =>
			expect(document.querySelectorAll('.formal-references button').length).toBe(2)
		);
	}
);
it.each(
	roles.flatMap(([prefix, dir]) => [
		[prefix, dir, 'CAP-A-owner', 'docs/behavior/capabilities/a/CAP-A-owner.md'],
		[prefix, dir, 'UC-owner', 'docs/behavior/usecases/a/UC-owner.md'],
		[prefix, dir, 'MAT-owner', 'docs/decisions/materials/MAT-owner.md']
	])
)(
	'an indexed %s role relation on %s/%s has a usable shared Files route',
	{ tags: ['CAP-VIEW-repository-viewer#current-context'] },
	async (prefix, dir, owner, path) => {
		const field: Record<string, string> = {
			DESIGN: 'related_designs',
			DOMAIN: 'related_domains',
			OPS: 'related_operations',
			INV: 'invariants'
		};
		const files = {
			[path]: page(owner, '', `${field[prefix]}: [${prefix}-node]\n`),
			[`docs/${dir}/${prefix}-node.md`]: page(`${prefix}-node`)
		};
		render(SddViewer, { dataSource: repository(files) });
		await openFile(path);
		const panel = await screen.findByRole('complementary', { name: `References for ${owner}` });
		const target = await within(panel).findByRole('button', {
			name: `${prefix}-node — ${prefix}-node title`
		});
		await fireEvent.click(target);
		await screen.findByRole('complementary', { name: `References for ${prefix}-node` });
	}
);
it(
	'never indexes a no-ID typed declaration, ID-bearing artifact or handbook file',
	{ tags: ['CAP-VIEW-repository-viewer#index-budget'] },
	async () => {
		const files = {
			'docs/no-id.md': '---\nrelated_designs: [DESIGN-x]\n---\n# No ID',
			'docs/system/designs/DESIGN-x/artifacts/invalid.md': page('ADR-not-a-canonical-decision'),
			'handbook/en/README.md': page('DESIGN-not-a-handbook-identity')
		};
		const source = repository(files);
		const listing = source.tree;
		// The root listing names the handbook page, which lies outside `docs`.
		source.tree = vi.fn(async (path: string, signal: AbortSignal) =>
			path
				? listing(path, signal)
				: { items: [{ name: 'README.md', path: 'handbook/en/README.md', type: 'blob' }] }
		);
		render(SddViewer, { dataSource: source });
		await openFile('docs/no-id.md');
		await screen.findByRole('heading', { name: 'No ID' });
		expect(source.treeRecursive).not.toHaveBeenCalled();
		await openFile('docs/system/designs/DESIGN-x/artifacts/invalid.md');
		await screen.findByText('Format: text/markdown');
		expect(source.treeRecursive).not.toHaveBeenCalled();
		// The handbook lies outside `docs`: open it from the root listing.
		await fireEvent.click(screen.getByRole('button', { name: 'root' }));
		await fireEvent.click(
			await waitFor(() => {
				const node = [...document.querySelectorAll<HTMLButtonElement>('.tree-node')].find(
					(button) => button.querySelector('.node-name')?.textContent === 'README.md'
				);
				if (!node) throw new Error('no handbook entry');
				return node;
			})
		);
		await screen.findAllByRole('heading', { name: 'DESIGN-not-a-handbook-identity title' });
		expect(source.treeRecursive).not.toHaveBeenCalled();
	}
);

/**
 * Frozen excerpts of five repository documents (2026-12-08): their frontmatter as written, and the body structure the
 * reading test follows (headings, tables, code-span and bracket identities, relative links). The test proves how the
 * viewer reads formal documents of these shapes, so it does not depend on the live prose.
 */
const retained = {
	capability: [
		'docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md',
		[
			'---',
			'id: CAP-DIST-sync-and-transactions',
			'title: "Synchronization & Transactions"',
			'summary: "Transactional deployment, canonical receipts and effective shared/local configuration."',
			'area: distribution',
			'status: active',
			'entrypoints:',
			'  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py',
			'  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/',
			'created_at: 2026-10-17',
			'usecases:',
			'  - UC-snapshot-bundle-sources',
			'---',
			'',
			'# [CAP-DIST-sync-and-transactions] Synchronization and Transactions',
			'',
			'## 1. The Installation Receipt (`.devkit/installation.json`)',
			'',
			'The receipt is the single record of the installed state, committed to Git, `schema = 1`.',
			'An override of an asset is owned by `CAP-DIST-workspace-ownership`.',
			'',
			'## 2. Asset Selection Model',
			'',
			'For how availability, requested selection, conceptual assets, projected paths and receipt evidence relate, read',
			'`DOMAIN-bundle-selection-and-installation`. Selection and receipt',
			'contracts remain in this capability.',
			'',
			'A bundle that declares `auto_select` (`CAP-DIST-manifest-spec`) is also **selected**',
			'([below](#unselected-and-auto-selected-bundles)).',
			'',
			'### Unselected and auto-selected bundles',
			'',
			'An unselected bundle is no longer installed.',
			'',
			'## 3. Transaction Safety Guarantees',
			'',
			'For how a managed file becomes a directory or the reverse, read',
			'`DESIGN-distribution-file-directory-replacement`; it explains implementation while this section',
			'retains eligibility, safety and recovery authority.',
			'',
			'6. **Recovery**: a later `sync` that finds the journal stops with `TRANSACTION_PENDING` (fix: `devkit recover`).',
			'',
			'See the [reference](../../development/reference/distribution.md#sync-output-and-notices).',
			''
		].join('\n')
	],
	detail: [
		'docs/system/designs/distribution/DESIGN-distribution-file-directory-replacement/design.md',
		[
			'---',
			'id: DESIGN-distribution-file-directory-replacement',
			'title: "File/directory replacement: the transaction mechanism"',
			'status: active',
			'area: distribution',
			'summary: "Explains preflight, journal evidence, forward ordering and rollback for distribution file and directory replacement."',
			'aliases: [DESIGN-distribution-transactions]',
			'related_capabilities: [CAP-DIST-sync-and-transactions]',
			'entrypoints:',
			'  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/transaction.py',
			'---',
			'',
			'# [DESIGN-distribution-file-directory-replacement] File/directory replacement: the transaction mechanism',
			'',
			'## Preflight and the change set',
			'',
			'In [transaction.py](../../../../packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/transaction.py),',
			'`require_writable` checks each planned write against the owned paths this change set removes.',
			'The exact refusal conditions belong to `CAP-DIST-sync-and-transactions` §3.',
			'',
			'## Forward application',
			'',
			'`apply_changes` first calls `require_writable`, then orders the changes so that deletions come before writes.',
			'',
			'## Authority boundary',
			'',
			'`CAP-DIST-sync-and-transactions` §3 owns eligibility, admissible replacements, safety and recovery guarantees.',
			'`ARCH-05-4-distribution-components` §3 locates the installation service that implements them.',
			''
		].join('\n')
	],
	bundleDomain: [
		'docs/system/domain/distribution/DOMAIN-bundle-selection-and-installation.md',
		[
			'---',
			'id: DOMAIN-bundle-selection-and-installation',
			'title: "Bundle selection and installation"',
			'status: active',
			'area: distribution',
			'summary: "Relates available bundles, requested selection, conceptual assets, projected paths and receipt evidence."',
			'related_capabilities: [CAP-DIST-content-packages, CAP-DIST-sync-and-transactions, CAP-DIST-manifest-spec, CAP-DIST-agent-projections]',
			'related_designs: [DESIGN-distribution-file-directory-replacement]',
			'---',
			'',
			'# [DOMAIN-bundle-selection-and-installation] Bundle selection and installation',
			'',
			'## Relationship overview',
			'',
			'| Concept | Relationship | Owner |',
			'| --- | --- | --- |',
			'| Available bundle | Supplies assets and presets that selection can request | `CAP-DIST-content-packages` and `CAP-DIST-manifest-spec` |',
			'| Requested selection | Determines the selected assets and agent targets applied by sync | `CAP-DIST-sync-and-transactions` §2 |',
			'| Installation receipt | Records the applied selection, asset paths and installed file evidence | `CAP-DIST-sync-and-transactions` §1 |',
			'',
			'## Update triggers',
			'',
			'- `CAP-DIST-sync-and-transactions` §2 changes the selection inputs.',
			''
		].join('\n')
	],
	deliveryDomain: [
		'docs/system/domain/delivery/DOMAIN-delivery-relationships.md',
		[
			'---',
			'id: DOMAIN-delivery-relationships',
			'title: "Delivery relationships"',
			'status: active',
			'area: delivery',
			'summary: "Distinguishes proposal and spec identity, milestone membership, Unit prerequisites and provenance."',
			'related_capabilities: [CAP-DOCS-document-model, CAP-DLV-proposal-handoff, CAP-DLV-spec-bundles]',
			'---',
			'',
			'# [DOMAIN-delivery-relationships] Delivery relationships',
			'',
			'## Relationship overview',
			'',
			'| Relationship | Question it answers | Owner |',
			'| --- | --- | --- |',
			'| Milestone membership | Which milestone groups this proposed work | `CAP-DOCS-document-model` §3.3 owns the grammar. |',
			''
		].join('\n')
	],
	operations: [
		'docs/reference/operations/OPS-distribution-sync.md',
		[
			'---',
			'id: OPS-distribution-sync',
			'title: "Distribution sync diagnosis and routing"',
			'status: active',
			'summary: "Classifies distribution sync symptoms and evidence and routes to existing action owners."',
			'---',
			'',
			'# [OPS-distribution-sync] Distribution sync diagnosis and routing',
			'',
			'## Routing',
			'',
			'| Symptom or state | Discriminating evidence | Next useful owner |',
			'| --- | --- | --- |',
			'| Interrupted sync reports `TRANSACTION_PENDING` | A pending synchronization journal is reported | `CAP-DIST-sync-and-transactions` §3 Recovery owns eligibility. The [error reference](../development/reference/distribution.md#error-codes) maps the code. |',
			'',
			'## Update triggers',
			'',
			'- `CAP-DIST-sync-and-transactions` Recovery or Readiness Gate changes.',
			''
		].join('\n')
	]
} as const;

it('reads the four retained formal documents and their real capability ingress through Files', async () => {
	const paths = Object.values(retained).map(([path]) => path);
	const [capability, detail, bundleDomain, deliveryDomain, operations] = paths;
	const files: Record<string, string> = Object.fromEntries(Object.values(retained));
	const documents = paths.map((path) => parseBlob(path, files[path], 'utf-8'));
	expect(documents.slice(1).map((doc) => [doc.meta.id, isFormal(doc), formalArea(doc)])).toEqual([
		['DESIGN-distribution-file-directory-replacement', true, 'distribution'],
		['DOMAIN-bundle-selection-and-installation', true, 'distribution'],
		['DOMAIN-delivery-relationships', true, 'delivery'],
		['OPS-distribution-sync', true, '']
	]);
	render(SddViewer, { dataSource: repository(files) });
	const shown = () => document.querySelector('.content-viewport')?.textContent ?? '';
	const follow = async (destination: string, text: string) => {
		const link = await waitFor(() => {
			const found = document.querySelector<HTMLAnchorElement>(
				`.content-viewport article a[data-doc-path="${destination}"]`
			);
			if (!found) throw new Error(`no link to ${destination}`);
			return found;
		});
		await fireEvent.click(link);
		await waitFor(() => expect(shown()).toContain(text));
	};
	await openFile(detail);
	await waitFor(() => expect(shown()).toContain('apply_changes'));
	await follow(capability, 'Asset Selection Model');
	await openFile(bundleDomain);
	await waitFor(() => expect(shown()).toContain('Installation receipt'));
	const panel = await screen.findByRole('complementary', {
		name: 'References for DOMAIN-bundle-selection-and-installation'
	});
	await fireEvent.click(
		(
			await within(panel).findAllByRole('button', {
				name: /DESIGN-distribution-file-directory-replacement/
			})
		)[0]
	);
	await waitFor(() => expect(shown()).toContain('apply_changes'));
	await openFile(bundleDomain);
	await follow(capability, 'Asset Selection Model');
	await openFile(deliveryDomain);
	await waitFor(() => expect(shown()).toContain('Milestone membership'));
	await openFile(operations);
	await waitFor(() => expect(shown()).toContain('TRANSACTION_PENDING'));
	await follow(capability, 'Asset Selection Model');
});

it(
	'lists current bundle support at every depth without creating identities or rereading its tree',
	{
		tags: [
			'CAP-VIEW-repository-viewer#support-inventory',
			'CAP-VIEW-repository-viewer#delivered-layout',
			'CAP-VIEW-repository-viewer#inventory-budget',
			'CAP-VIEW-repository-viewer#support-identity-isolation'
		]
	},
	async () => {
		const parent = 'docs/system/designs/alpha/DESIGN-parent/design.md';
		const support = 'docs/system/designs/alpha/DESIGN-parent/examples/deep/table.csv';
		const stray = 'docs/system/designs/alpha/DESIGN-parent/examples/stray.md';
		const source = repository({
			[parent]: page('DESIGN-parent', '[DESIGN-peer]', 'area: alpha\n'),
			'docs/system/designs/beta/DESIGN-peer/design.md': page('DESIGN-peer', '', 'area: beta\n'),
			[support]: 'a,b\n1,2',
			[stray]: page('CAP-X-fake'),
			'docs/system/designs/alpha/DESIGN-parent/README.md': '# Support readme',
			'docs/system/designs/alpha/DESIGN-parent/nested/DESIGN-child/design.md': page('DESIGN-child'),
			'docs/system/designs/alpha/DESIGN-orphan/note.md': page('DOMAIN-fake'),
			'docs/system/domain/alpha/DOMAIN-real.md': page('DOMAIN-real', '', 'area: alpha\n'),
			'docs/system/domain/alpha/DOMAIN-real/artifacts/example.md': page('ADR-fake'),
			'docs/reference/operations/OPS-real.md': page('OPS-real'),
			'docs/reference/operations/OPS-real/artifacts/example.csv': 'x,y'
		});
		// Files lists `docs` flat; name only the parent among the bundle anchors.
		const listing = source.tree;
		source.tree = vi.fn(async (path: string, signal: AbortSignal) => {
			const result = await listing(path, signal);
			return path === 'docs'
				? {
						items: result.items.filter(
							(item: { name?: string; path: string }) =>
								item.name !== 'design.md' || item.path === parent
						)
					}
				: result;
		});
		render(SddViewer, { dataSource: source });
		await openFile(parent);
		const panel = await screen.findByRole('complementary', {
			name: 'References for DESIGN-parent'
		});
		await within(panel).findByRole('button', { name: 'examples/stray.md' });
		expect(within(panel).getByRole('button', { name: 'examples/stray.md' })).toBeTruthy();
		expect(within(panel).getByRole('button', { name: 'README.md' })).toBeTruthy();
		expect(
			within(panel).getByRole('button', { name: 'nested/DESIGN-child/design.md' })
		).toBeTruthy();
		expect(formalArea(parseBlob(parent, '# Parent', 'utf-8'))).toBe('alpha');
		expect(
			formalArea(parseBlob('docs/system/designs/beta/DESIGN-peer/design.md', '# Peer', 'utf-8'))
		).toBe('beta');
		expect(
			formalArea(parseBlob('docs/system/domain/alpha/DOMAIN-real.md', '# Real', 'utf-8'))
		).toBe('alpha');
		expect(source.blob).not.toHaveBeenCalledWith(stray, expect.anything());
		const reads = vi.mocked(source.treeRecursive).mock.calls.length;
		await fireEvent.click(within(panel).getByRole('button', { name: 'examples/deep/table.csv' }));
		await screen.findByText(/a,b\s+1,2/);
		await fireEvent.click(screen.getByRole('button', { name: 'Back to DESIGN-parent' }));
		expect(vi.mocked(source.treeRecursive).mock.calls.length).toBe(reads);
	}
);

const currentPath = (prefix: string, dir: string, id: string, root = 'docs', area = 'alpha') =>
	prefix === 'DESIGN'
		? `${root}/${dir}/${area}/${id}/design.md`
		: prefix === 'DOMAIN' || prefix === 'INV'
			? `${root}/${dir}/${area}/${id}.md`
			: `${root}/${dir}/${id}.md`;
const currentSupport = (prefix: string, path: string, id: string) =>
	prefix === 'DESIGN'
		? path.slice(0, -9)
		: path.slice(0, path.lastIndexOf('/') + 1) + id + (prefix === 'INV' ? '/' : '/artifacts/');

it.each(
	roles.flatMap(([prefix, dir]) =>
		['docs', 'docs/packages/registered'].map((root) => [prefix, dir, root])
	)
)(
	'%s current grammar in %s/%s preserves cold Files, support, graph, alias and source budgets',
	{
		tags: [
			'CAP-VIEW-repository-viewer#support-inventory',
			'CAP-VIEW-repository-viewer#inventory-budget'
		]
	},
	async (prefix, dir, root) => {
		const id = prefix + '-current',
			path = currentPath(prefix, dir, id, root);
		const support = currentSupport(prefix, path, id) + 'examples/deep/data sheet.csv';
		const source = repository({
			[path]: page(
				id,
				'[CAP-A-owner]',
				`aliases: [${prefix}-previous]\n${prefix === 'OPS' ? '' : 'area: alpha\n'}related_capabilities: [CAP-A-owner]\n`
			),
			[support]: 'name,value\nalpha,42',
			'docs/behavior/capabilities/a/CAP-A-owner.md': page('CAP-A-owner', `[${prefix}-previous]`)
		});
		const view = render(SddViewer, { dataSource: source, branch: 'release' });
		await openFile(path);
		const panel = await screen.findByRole('complementary', { name: `References for ${id}` });
		await within(panel).findByRole('button', { name: 'examples/deep/data sheet.csv' });
		await waitFor(() =>
			expect(within(panel).getAllByRole('button', { name: /CAP-A-owner/ })).toHaveLength(3)
		);
		const reads = vi.mocked(source.treeRecursive).mock.calls.length;
		await fireEvent.click(
			within(panel).getByRole('button', { name: 'examples/deep/data sheet.csv' })
		);
		await screen.findByText(/name,value\s+alpha,42/);
		expect(source.blob).toHaveBeenCalledWith(support, expect.anything());
		await fireEvent.click(screen.getByRole('button', { name: `Back to ${id}` }));
		await screen.findByRole('complementary', { name: `References for ${id}` });
		expect(vi.mocked(source.treeRecursive).mock.calls.length).toBe(reads);
		view.unmount();
		// Specs on the same source and branch reuse the index and resolve the alias request.
		const specsProps = props(source, prefix + '-previous');
		specsProps.branch = 'release';
		render(KnowledgeViews, specsProps);
		await screen.findByText('0 specs');
		await tick();
		expect(screen.queryByText(/unavailable/)).toBeNull();
		expect(vi.mocked(source.treeRecursive).mock.calls.length).toBe(reads);
	}
);

it.each(['DESIGN', 'DOMAIN', 'INV'])(
	'%s area moves keep identity while bundle rename/root moves retain aliases and reject stale paths',
	{ tags: ['CAP-VIEW-repository-viewer#identity'] },
	async (prefix) => {
		const dir = roles.find(([role]) => role === prefix)![1];
		const field = { DESIGN: 'related_designs', DOMAIN: 'related_domains', INV: 'invariants' }[
			prefix
		];
		const oldPath = currentPath(prefix, dir, prefix + '-before');
		const moved = currentPath(prefix, dir, prefix + '-after', 'docs/packages/registered', 'beta');
		const areaMoved = currentPath(prefix, dir, prefix + '-stable', 'docs', 'beta');
		const support = currentSupport(prefix, moved, prefix + '-after') + 'table.csv';
		const source = repository({
			[moved]: page(
				prefix + '-after',
				`[${prefix}-stable]`,
				`aliases: [${prefix}-before]\narea: beta\n`
			),
			[areaMoved]: page(prefix + '-stable', '', 'area: beta\n'),
			[support]: 'moved,data',
			'docs/behavior/capabilities/a/CAP-A-owner.md': page(
				'CAP-A-owner',
				`[${prefix}-before] [${prefix}-stable]`,
				`${field}: [${prefix}-stable]\n`
			)
		});
		// Files lists `docs` flat; name only the owner and the moved anchor.
		const listing = source.tree;
		source.tree = vi.fn(async (path: string, signal: AbortSignal) => {
			const result = await listing(path, signal);
			return path === 'docs'
				? { items: result.items.filter((item: { path: string }) => item.path !== areaMoved) }
				: result;
		});
		const files = render(SddViewer, { dataSource: source });
		await openFile('docs/behavior/capabilities/a/CAP-A-owner.md');
		const byAlias = await screen.findByRole('link', { name: `[${prefix}-before]` });
		expect(byAlias.getAttribute('data-doc-path')).toBe(moved);
		expect(
			screen.getByRole('link', { name: `[${prefix}-stable]` }).getAttribute('data-doc-path')
		).toBe(areaMoved);
		await fireEvent.click(byAlias);
		const panel = await screen.findByRole('complementary', {
			name: `References for ${prefix}-after`
		});
		await fireEvent.click(await within(panel).findByRole('button', { name: 'table.csv' }));
		await screen.findByText('moved,data');
		await fireEvent.click(screen.getByRole('button', { name: `Back to ${prefix}-after` }));
		files.unmount();
		// The old physical path is no redirect: a request for it stays unavailable.
		render(KnowledgeViews, props(source, oldPath));
		await screen.findByText(`${oldPath} — unavailable (missing)`);
		expect(screen.getByRole('option', { name: 'registered + Global' })).toBeTruthy();
	}
);

it(
	'cold Files reads an identified bundle support file without scanning identities',
	{
		tags: [
			'CAP-VIEW-repository-viewer#index-budget',
			'CAP-VIEW-repository-viewer#support-identity-isolation'
		]
	},
	async () => {
		const path = 'docs/packages/registered/system/designs/alpha/DESIGN-parent/examples/stray.md';
		const source = repository({ [path]: page('CAP-X-stray') });
		render(SddViewer, { dataSource: source });
		await openFile(path);
		await screen.findByText('Format: text/markdown');
		expect(source.treeRecursive).not.toHaveBeenCalled();
		expect(screen.queryByRole('complementary', { name: 'References for CAP-X-stray' })).toBeNull();
	}
);

it(
	'opens identified Markdown beside an invariant document as its support and returns to it',
	{
		tags: [
			'CAP-VIEW-repository-viewer#supporting-reads',
			'CAP-VIEW-repository-viewer#support-inventory',
			'CAP-VIEW-repository-viewer#support-identity-isolation'
		]
	},
	async () => {
		const path = 'docs/direction/invariants/alpha/INV-parent.md';
		const model = 'docs/direction/invariants/alpha/INV-parent/model/';
		const source = repository({
			[path]: page('INV-parent', '[Notes](INV-parent/model/notes.md)', 'area: alpha\n'),
			[`${model}notes.md`]: page('INV-stray', 'Model notes.'),
			[`${model}Parent.tla`]: '---- MODULE Parent ----',
			[`${model}model.toml`]: '[rules]'
		});
		render(SddViewer, { dataSource: source });
		await openFile(path);
		const panel = await screen.findByRole('complementary', { name: 'References for INV-parent' });
		await within(panel).findByRole('button', { name: 'model/Parent.tla' });
		expect(within(panel).getByRole('button', { name: 'model/model.toml' })).toBeTruthy();
		await fireEvent.click(screen.getByRole('link', { name: 'Notes' }));
		await screen.findByText('Format: text/markdown');
		expect(screen.queryByRole('complementary', { name: 'References for INV-stray' })).toBeNull();
		await fireEvent.click(screen.getByRole('button', { name: 'Back to INV-parent' }));
		await screen.findByRole('complementary', { name: 'References for INV-parent' });
	}
);
