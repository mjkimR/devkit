import type { RepositoryDocument } from './documents';

/** An `INV` token is an ID only when the first `-` segment of its slug holds a letter: `INV-1001` stays plain text. */
export const ID_SOURCE =
	'(?:CAP|UC|UX|ARCH|ADR|PROP|PADR|SPEC|PLAN|TASKS|REC|FB|MAT|MS|DESIGN|DOMAIN|OPS|INV(?=-[0-9_]*[A-Za-z]))-[A-Za-z0-9][A-Za-z0-9_-]*';
export const ID_PATTERN = new RegExp(`^${ID_SOURCE}$`);
export const documentId = (doc: RepositoryDocument | null | undefined): string =>
	doc && isPreviousPath(doc.path)
		? ''
		: typeof doc?.meta.id === 'string' && doc.meta.id
			? doc.meta.id
			: typeof doc?.meta.reconcile_id === 'string'
				? doc.meta.reconcile_id
				: '';
// Keep the full group and kind pairs in sync with devkit-docs' archivable_directories().
const ARCHIVED =
	/^docs\/_archive\/(behavior\/capabilities|behavior\/usecases|behavior\/ux|system\/architecture|system\/designs|system\/domain|reference\/operations|direction\/invariants|work\/roadmap)\//;

/** Strip a package root and the archive marker only for an archivable group and kind. */
export const localDocsPath = (path: string) =>
	path.replace(/^docs\/packages\/[^/]+\//, 'docs/').replace(ARCHIVED, 'docs/$1/');

/** Old files can be opened from Files but cannot own a document in the checkout. */
export const isPreviousPath = (path: string) =>
	/^docs\/(?:packages\/[^/]+\/)?(?:_archive\/)?(?:steering|capabilities|usecases|ux|architecture|designs|domain|development|operations|decisions\/\d{4}-\d{2}|materials|roadmap|proposals|invariants|work\/roadmap\/_archive)\//.test(
		path
	);

export const isArtifactPath = (path: string) => {
	const local = localDocsPath(path);
	// Everything under `INV-<slug>/`, beside `INV-<slug>.md`, is support of that document.
	if (/^docs\/direction\/invariants\/(?:[^/]+\/)?INV-[^/]+\//.test(local)) return true;
	const bundle = local.match(/^docs\/system\/designs\/[^/]+\/DESIGN-[^/]+\/(.+)$/);
	if (bundle) return bundle[1] !== 'design.md';
	return /^docs\/(?:system\/domain\/(?:[^/]+\/)?|reference\/operations\/|system\/designs\/)[^/]+\/artifacts\//.test(
		local
	);
};
export const formalArea = (doc: RepositoryDocument) =>
	!isArtifactPath(doc.path)
		? (localDocsPath(doc.path).match(
				/^docs\/(?:system\/(?:designs|domain)|direction\/invariants)\/([^/]+)\//
			)?.[1] ?? '')
		: '';
export function supportRoot(doc: RepositoryDocument): string | null {
	if (!isFormal(doc)) return null;
	if (/\/designs\/[^/]+\/DESIGN-[^/]+\/design\.md$/.test(doc.path))
		return doc.path.slice(0, -'design.md'.length);
	if (documentId(doc).startsWith('INV-')) return doc.path.slice(0, -3) + '/';
	return doc.path.slice(0, -3) + '/artifacts/';
}
/** The eight Living Spec kinds share one status vocabulary: planned | active | retired. */
export const isLivingSpec = (doc: RepositoryDocument | null | undefined) =>
	Boolean(
		doc &&
		!isArtifactPath(doc.path) &&
		/^(?:CAP|UC|UX|ARCH|DESIGN|DOMAIN|OPS|INV)-/.test(documentId(doc))
	);
/** A frontmatter status trimmed and lower-cased; '' when it is not a string. */
export const normalizedStatus = (value: unknown) =>
	typeof value === 'string' ? value.trim().toLowerCase() : '';
/** A decision record (`ADR-` or proposal `PADR-`); its status label shows beside the title. */
export const isDecision = (doc: RepositoryDocument | null | undefined) =>
	typeof doc?.meta.id === 'string' &&
	!isArtifactPath(doc.path) &&
	/^(ADR|PADR)-/.test(documentId(doc));

export const isFormal = (doc: RepositoryDocument | null | undefined) =>
	Boolean(doc && !isArtifactPath(doc.path) && /^(?:DESIGN|DOMAIN|OPS|INV)-/.test(documentId(doc)));

export const hasFormalContext = (doc: RepositoryDocument | null | undefined) =>
	Boolean(
		doc &&
		!isArtifactPath(doc.path) &&
		ID_PATTERN.test(documentId(doc)) &&
		(isFormal(doc) ||
			['related_designs', 'related_domains', 'related_operations', 'invariants'].some(
				(field) => field in doc.meta
			))
	);

export function identityResolver(documents: RepositoryDocument[]) {
	const declared = new Map<string, RepositoryDocument[]>();
	const aliases = new Map<string, RepositoryDocument[]>();
	for (const doc of documents) {
		const id = documentId(doc);
		if (!id || isArtifactPath(doc.path)) continue;
		if (id.startsWith('INV-') && !ID_PATTERN.test(id)) continue;
		declared.set(id, [...(declared.get(id) ?? []), doc]);
		if (Array.isArray(doc.meta.aliases))
			for (const alias of new Set(doc.meta.aliases)) {
				if (
					typeof alias !== 'string' ||
					!ID_PATTERN.test(alias) ||
					alias.split('-')[0] !== id.split('-')[0]
				)
					continue;
				aliases.set(alias, [...(aliases.get(alias) ?? []), doc]);
			}
	}
	const candidates = (id: string) => declared.get(id) ?? aliases.get(id) ?? [];
	const resolve = (id: string) => {
		const found = candidates(id);
		return {
			document: found.length === 1 ? found[0] : null,
			unavailable: found.length > 1 ? 'ambiguous' : found.length ? null : 'missing'
		} as const;
	};
	return { resolve, candidates, keys: new Set([...declared.keys(), ...aliases.keys()]) };
}

/** A direct proposal anchor: `docs/work/proposals/PROP-<slug>/proposal.md`. */
// [SHARED: isProposalPath topic=viewer summary="Tell whether a path is the main file of a proposal"]
// [USE_WHEN: "selecting proposals from the repository tree"]
// [NOT_WHEN: "selecting the other files of a proposal bundle"]
export const isProposalPath = (path: string) =>
	/^docs\/work\/proposals\/PROP-[^/]+\/proposal\.md$/.test(path);

/** Roadmap links also accept package bundles and global single files whose stem matches the declared ID. */
export function isRoadmapProposalPath(path: string, id?: string): boolean {
	if (isProposalPath(localDocsPath(path))) return true;
	const single = /^docs\/work\/proposals\/(PROP-[^/]+)\.md$/.exec(path);
	return !!single && (id === undefined || single[1] === id);
}

/** A feedback record under `docs/` or `specs/`: a Markdown file in a `feedback/` directory, not its README. */
// [SHARED: isFeedbackPath topic=viewer summary="Tell whether a path is a feedback record"]
// [USE_WHEN: "selecting or counting feedback records from the repository tree"]
// [NOT_WHEN: "selecting proposals or specs"]
export const isFeedbackPath = (path: string) =>
	/^(docs|specs)\//.test(path) &&
	!isPreviousPath(path) &&
	path.includes('/feedback/') &&
	path.endsWith('.md') &&
	!path.endsWith('/README.md');
