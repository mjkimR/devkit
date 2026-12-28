import { cleanup, render, screen } from '@testing-library/svelte';
import { afterEach, describe, expect, it } from 'vitest';
import { parseBlob, renderDocument, visibleReferences } from '../../api/documents';
import {
	ID_PATTERN,
	formalArea,
	identityResolver,
	isArtifactPath,
	isFormal,
	localDocsPath,
	supportRoot
} from '../../api/identity';
import FormalReferences from './FormalReferences.svelte';
import { deriveReferences } from './references';
const doc = (path: string, id: string, body = '', meta = '') =>
	parseBlob(
		path,
		`---\nid: ${id}\ntitle: ${id}\nstatus: active\nsummary: "Example."\n${meta}---\n# [${id}] Title\n\n${body}`,
		'utf-8'
	);
describe.each([
	['DESIGN', 'system/designs'],
	['DOMAIN', 'system/domain'],
	['OPS', 'reference/operations'],
	['INV', 'direction/invariants']
])('%s complete browser identity', (prefix, dir) => {
	it(
		'classifies global, registered and structural namespaces while excluding artifacts',
		{ tags: ['CAP-VIEW-repository-viewer#independent-detail'] },
		() => {
			for (const root of ['docs', 'docs/packages/registered', 'docs/packages/structural']) {
				const node = doc(`${root}/${dir}/${prefix}-x.md`, `${prefix}-x`);
				expect(localDocsPath(node.path)).toBe(`docs/${dir}/${prefix}-x.md`);
				expect(isFormal(node)).toBe(true);
				expect(identityResolver([node]).resolve(`${prefix}-x`).document).toBe(node);
			}
			const artifact = doc(`docs/${dir}/${prefix}-x/artifacts/example.md`, `${prefix}-forbidden`);
			expect(isArtifactPath(artifact.path)).toBe(true);
			expect(isFormal(artifact)).toBe(false);
			expect(identityResolver([artifact]).resolve(`${prefix}-forbidden`).document).toBeNull();
		}
	);
	it(
		'resolves canonical before aliases and reports ambiguity, preserving retired targets',
		{ tags: ['CAP-VIEW-repository-viewer#identity'] },
		() => {
			const target = doc(
				`docs/${dir}/${prefix}-new.md`,
				`${prefix}-new`,
				'',
				`aliases: [${prefix}-old_name]\n`
			);
			target.meta.status = 'retired';
			const page = doc(
				'docs/a.md',
				'CAP-A-a',
				`See [${prefix}-old_name] and \`${prefix}-new\`.\n\n\`\`\`md\n[${prefix}-hidden]\n\`\`\`\n<!-- [${prefix}-comment] -->\n\n    [${prefix}-indented]`
			);
			expect(visibleReferences(page)).toEqual([`${prefix}-old_name`, `${prefix}-new`]);
			const html = renderDocument(page, [page, target]).html;
			expect(html.match(/data-doc-path=/g)).toHaveLength(2);
			expect(identityResolver([target]).resolve(`${prefix}-old_name`).document).toBe(target);
			const canonical = doc(`docs/${dir}/${prefix}-old_name.md`, `${prefix}-old_name`);
			expect(identityResolver([target, canonical]).resolve(`${prefix}-old_name`).document).toBe(
				canonical
			);
			expect(
				identityResolver([target, { ...target, path: 'docs/duplicate.md' }]).resolve(
					`${prefix}-new`
				).unavailable
			).toBe('ambiguous');
		}
	);
	it(
		'shows current typed/prose graph from any indexed source and separates provenance/aliases',
		{
			tags: ['CAP-VIEW-repository-viewer#current-context', 'CAP-VIEW-repository-viewer#provenance']
		},
		() => {
			const field = {
				DESIGN: 'related_designs',
				DOMAIN: 'related_domains',
				OPS: 'related_operations',
				INV: 'invariants'
			}[prefix]!;
			const target = doc(
				`docs/${dir}/${prefix}-new.md`,
				`${prefix}-new`,
				'',
				`aliases: [${prefix}-old_name]\nrelated_capabilities: [CAP-A-owner]\nproposal: PROP-origin\n`
			);
			const incoming = doc(
				'docs/reference/materials/MAT-evidence.md',
				'MAT-evidence',
				`See [${prefix}-old_name].`,
				`${field}: [${prefix}-new]\n`
			);
			const owner = doc('docs/behavior/capabilities/a/CAP-A-owner.md', 'CAP-A-owner');
			const refs = deriveReferences(target, [target, incoming, owner]);
			expect(refs.incoming.map((row) => row.field)).toEqual(['body', field]);
			expect(refs.outgoing.map((row) => row.id)).toEqual(['CAP-A-owner']);
			expect(refs.provenance[0].written).toBe('PROP-origin');
			expect(refs.issues).toEqual([]);
			incoming.meta[field] = [42, 'CAP-wrong'];
			expect(deriveReferences(target, [incoming, target]).issues).toHaveLength(2);
		}
	);
	it(
		'recognizes written targets with underscores outside fenced code',
		{ tags: ['CAP-VIEW-repository-viewer#identity'] },
		() => {
			const page = doc(
				'docs/a.md',
				'CAP-A-a',
				`See [${prefix}-under_score].\n\n\`\`\`md\n[${prefix}-hidden]\n\`\`\``
			);
			expect(ID_PATTERN.test(`${prefix}-under_score`)).toBe(true);
			expect(visibleReferences(page)).toEqual([`${prefix}-under_score`]);
		}
	);
});
it.each([
	['DESIGN', 'system/designs'],
	['DOMAIN', 'system/domain'],
	['OPS', 'reference/operations'],
	['INV', 'direction/invariants']
])(
	'%s maintenance projections retain current parents, independent splits and cross-kind retirement',
	{ tags: ['CAP-VIEW-repository-viewer#independent-detail'] },
	(prefix, dir) => {
		const old = doc(
			`docs/${dir}/${prefix}-old.md`,
			`${prefix}-old`,
			'Historical source at commit abc123: src/deleted.py.',
			''
		);
		old.meta.status = 'retired';
		const parent = doc(
			`docs/packages/registered/${dir}/${prefix}-new.md`,
			`${prefix}-new`,
			'',
			`aliases: [${prefix}-renamed]\n`
		);
		const detail = doc(`docs/packages/registered/${dir}/${prefix}-detail.md`, `${prefix}-detail`);
		const artifact = doc(
			`docs/packages/registered/${dir}/${prefix}-new/artifacts/invalid.md`,
			`${prefix}-forbidden`
		);
		const receiving = doc('docs/system/domain/DOMAIN-reclassified.md', 'DOMAIN-reclassified');
		old.body += '\n[DOMAIN-reclassified]';
		const resolver = identityResolver([old, parent, detail, artifact, receiving]);
		expect(resolver.resolve(`${prefix}-renamed`).document?.path).toBe(parent.path);
		expect(resolver.resolve(`${prefix}-forbidden`).document).toBeNull();
		expect(resolver.resolve(`${prefix}-detail`).document?.path).toBe(detail.path);
		expect(deriveReferences(old, [old, parent, detail, receiving]).outgoing[0].id).toBe(
			'DOMAIN-reclassified'
		);
		expect(old.meta.entrypoints).toBeUndefined();
		const historical = doc(
			`docs/reference/materials/history/${dir}/${prefix}-new/artifacts/MAT-history.md`,
			'MAT-history'
		);
		expect(identityResolver([historical]).resolve('MAT-history').document).toBe(historical);
	}
);

it(
	'reads an INV token as an ID only when the first slug segment holds a letter',
	{ tags: ['CAP-VIEW-repository-viewer#identity'] },
	() => {
		for (const id of ['INV-request-ownership', 'INV-2fa', 'INV-2fa-rules'])
			expect(ID_PATTERN.test(id)).toBe(true);
		for (const id of ['INV-1001', 'INV-1001-foo', 'INV-', 'INV'])
			expect(ID_PATTERN.test(id)).toBe(false);
		const page = doc('docs/a.md', 'CAP-A-a', 'See `INV-1001`, [INV-1001-foo] and `INV-2fa`.');
		expect(visibleReferences(page)).toEqual(['INV-2fa']);
		const targets = ['INV-1001', 'INV-1001-foo', 'INV-2fa'].map((id) =>
			doc(`docs/direction/invariants/a/${id}.md`, id)
		);
		const wrapper = document.createElement('div');
		wrapper.innerHTML = renderDocument(page, [page, ...targets]).html;
		expect([...wrapper.querySelectorAll('a')].map((a) => a.textContent)).toEqual(['INV-2fa']);
		expect(wrapper.textContent).toContain('See INV-1001, [INV-1001-foo] and INV-2fa.');
	}
);

it('retains malformed recursive metadata as explicit uncertainty without crashing the graph', () => {
	const subject = doc(
		'docs/system/designs/DESIGN-cycle.md',
		'DESIGN-cycle',
		'',
		'related_designs: &cycle [*cycle]\n'
	);
	expect(deriveReferences(subject, [subject]).issues.join(' ')).toContain('Recursive metadata');
});

it(
	'uses reconcile_id identity for typed references from another indexed kind',
	{ tags: ['CAP-VIEW-repository-viewer#current-context'] },
	() => {
		const target = doc('docs/system/designs/DESIGN-x.md', 'DESIGN-x');
		const source = parseBlob(
			'specs/month/unit/reconcile.md',
			'---\nreconcile_id: REC-example\nstatus: resolved\nrelated_designs: [DESIGN-x]\n---\n# Reconcile',
			'utf-8'
		);
		expect(identityResolver([source, target]).resolve('REC-example').document).toBe(source);
		expect(deriveReferences(target, [source, target]).incoming[0].id).toBe('REC-example');
	}
);

describe.each(['docs', 'docs/packages/pkg'])('%s archived design', (root) => {
	afterEach(cleanup);
	it(
		'keeps its supporting files attached to the archived anchor through the physical support root',
		{ tags: ['CAP-VIEW-repository-viewer#archived-formal-documents'] },
		() => {
			const bundle = `${root}/_archive/system/designs/a/DESIGN-x/`;
			const subject = doc(`${bundle}design.md`, 'DESIGN-x');
			subject.meta.status = 'retired';
			const support = doc(`${bundle}notes.md`, 'CAP-X-fake');
			expect(supportRoot(subject)).toBe(bundle);
			expect(formalArea(subject)).toBe('a');
			expect(identityResolver([subject, support]).resolve('CAP-X-fake').document).toBeNull();
			const files = [
				`${bundle}design.md`,
				`${bundle}notes.md`,
				`${bundle}examples/table.csv`,
				`${root}/system/designs/a/DESIGN-x/live.md`
			].map((path) => ({ path, name: path.split('/').at(-1)!, type: 'blob' }));
			render(FormalReferences, { subject, documents: [subject], files });
			const listed = screen
				.getAllByRole('button')
				.map((button) => button.textContent?.trim())
				.filter((text) => text && !text.includes(' '));
			expect(listed).toEqual(['notes.md', 'examples/table.csv']);
		}
	);
});

it('resolves membership in both directions from the exact proposal list only', () => {
	const owner = doc(
		'docs/packages/pkg/work/roadmap/MS-a.md',
		'MS-a',
		'',
		'proposals: [PROP-x, PROP-alias]\n'
	);
	const proposal = doc(
		'docs/work/proposals/PROP-x/proposal.md',
		'PROP-x',
		'',
		'aliases: [PROP-alias]\nmilestone: MS-a\n'
	);
	const docs = [owner, proposal];
	const refs = deriveReferences(proposal, docs);
	expect(refs.incoming).toMatchObject([
		{ id: 'MS-a', path: owner.path, field: 'proposals', referencedAs: 'PROP-x' }
	]);
	expect(refs.outgoing).toEqual([]);
	expect(deriveReferences(owner, docs).outgoing).toMatchObject([
		{ id: 'PROP-alias', path: null, unavailable: 'missing' },
		{ id: 'PROP-x', path: proposal.path }
	]);
});

it.each([
	['docs/packages/api/work/proposals/PROP-x/proposal.md', true],
	['docs/work/proposals/PROP-x.md', true],
	['docs/work/proposals/PROP-y.md', false],
	['docs/packages/api/work/proposals/PROP-x.md', false]
] as const)('checks roadmap references to %s against the anchor and declared ID', (path, valid) => {
	const owner = doc('docs/work/roadmap/MS-a.md', 'MS-a', '', 'proposals: [PROP-x]\n');
	const proposal = doc(path, 'PROP-x');
	const docs = [owner, proposal];
	expect(deriveReferences(owner, docs).outgoing[0].path).toBe(valid ? path : null);
	expect(deriveReferences(proposal, docs).incoming.map((ref) => ref.path)).toEqual(
		valid ? [owner.path] : []
	);
});
