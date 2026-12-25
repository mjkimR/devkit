import type { RepositoryDocument } from './documents';

export const ID_SOURCE =
	'(?:CAP|UC|UX|ARCH|ADR|PROP|PADR|SPEC|PLAN|TASKS|REC|FB|MAT|MS|DESIGN|DOMAIN|OPS)-[A-Za-z0-9][A-Za-z0-9_-]*';
export const ID_PATTERN = new RegExp(`^${ID_SOURCE}$`);
export const documentId = (doc: RepositoryDocument | null | undefined): string =>
	typeof doc?.meta.id === 'string' && doc.meta.id
		? doc.meta.id
		: typeof doc?.meta.reconcile_id === 'string'
			? doc.meta.reconcile_id
			: '';
// The archivable directories of a docs root's `_archive/`: each Living Spec kind's and the milestone's (devkit-docs
// `archivable_directories()` in `models/archive.py`; keep this list equal to it). `packages` and `decisions` are not
// among them, so `docs/_archive/packages/...` and `docs/_archive/decisions/...` stay as written, as does the legacy
// `<root>/roadmap/_archive/`.
const ARCHIVED =
	/^docs\/_archive\/(capabilities|usecases|ux|architecture|designs|domain|operations|roadmap)\//;
/**
 * Core-owned layout projection only; schema validation remains in devkit-docs. Returns the logical path with the
 * package namespace stripped: `docs/packages/<name>/` becomes `docs/`, then `docs/_archive/<dir>/` becomes
 * `docs/<dir>/` for an archivable directory (devkit-docs `logical_path`). Classify by this path; read blobs and
 * derive support roots and namespaces from the physical `doc.path`.
 */
export const localDocsPath = (path: string) =>
	path
		.replace(/^docs\/packages\/[^/]+\//, 'docs/')
		.replace(
			/^docs\/(_archive\/)?(?:behavior\/(?=capabilities\/|usecases\/|ux\/)|system\/(?=architecture\/|designs\/|domain\/)|reference\/(?=operations\/)|work\/(?=roadmap\/))/,
			'docs/$1'
		)
		.replace(ARCHIVED, 'docs/$1/');
export const isArtifactPath = (path: string) => {
	const local = localDocsPath(path);
	const bundle = local.match(/^docs\/designs\/[^/]+\/DESIGN-[^/]+\/(.+)$/);
	if (bundle) return bundle[1] !== 'design.md';
	return /^docs\/(?:domain\/(?:[^/]+\/)?|operations\/|designs\/)[^/]+\/artifacts\//.test(local);
};
export const formalArea = (doc: RepositoryDocument) =>
	!isArtifactPath(doc.path)
		? (localDocsPath(doc.path).match(/^docs\/(?:designs|domain)\/([^/]+)\//)?.[1] ?? '')
		: '';
export function supportRoot(doc: RepositoryDocument): string | null {
	if (!isFormal(doc)) return null;
	if (/\/designs\/[^/]+\/DESIGN-[^/]+\/design\.md$/.test(doc.path))
		return doc.path.slice(0, -'design.md'.length);
	return doc.path.slice(0, -3) + '/artifacts/';
}
/** The seven Living Spec kinds share one status vocabulary: planned | active | retired. */
export const isLivingSpec = (doc: RepositoryDocument | null | undefined) =>
	Boolean(
		doc &&
		!isArtifactPath(doc.path) &&
		/^(?:CAP|UC|UX|ARCH|DESIGN|DOMAIN|OPS)-/.test(documentId(doc))
	);
/** A frontmatter status trimmed and lower-cased; '' when it is not a string. */
export const normalizedStatus = (value: unknown) =>
	typeof value === 'string' ? value.trim().toLowerCase() : '';
/** A decision record (`ADR-` or proposal `PADR-`); its status label shows beside the title. */
export const isDecision = (doc: RepositoryDocument | null | undefined) =>
	typeof doc?.meta.id === 'string' && !isArtifactPath(doc.path) && /^(ADR|PADR)-/.test(doc.meta.id);

export const isFormal = (doc: RepositoryDocument | null | undefined) =>
	Boolean(doc && !isArtifactPath(doc.path) && /^(?:DESIGN|DOMAIN|OPS)-/.test(documentId(doc)));

export const hasFormalContext = (doc: RepositoryDocument | null | undefined) =>
	Boolean(
		doc &&
		!isArtifactPath(doc.path) &&
		ID_PATTERN.test(documentId(doc)) &&
		(isFormal(doc) ||
			['related_designs', 'related_domains', 'related_operations'].some(
				(field) => field in doc.meta
			))
	);

export function identityResolver(documents: RepositoryDocument[]) {
	const declared = new Map<string, RepositoryDocument[]>();
	const aliases = new Map<string, RepositoryDocument[]>();
	for (const doc of documents) {
		const id = documentId(doc);
		if (!id || isArtifactPath(doc.path)) continue;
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

/** A direct proposal anchor: `docs/proposals/PROP-<slug>/proposal.md`. */
// [SHARED: isProposalPath topic=viewer summary="Tell whether a path is the main file of a proposal"]
// [USE_WHEN: "selecting proposals from the repository tree"]
// [NOT_WHEN: "selecting the other files of a proposal bundle"]
export const isProposalPath = (path: string) =>
	/^docs\/(?:work\/)?proposals\/PROP-[^/]+\/proposal\.md$/.test(path);
/** A feedback record under `docs/` or `specs/`: a Markdown file in a `feedback/` directory, not its README. */
// [SHARED: isFeedbackPath topic=viewer summary="Tell whether a path is a feedback record"]
// [USE_WHEN: "selecting or counting feedback records from the repository tree"]
// [NOT_WHEN: "selecting proposals or specs"]
export const isFeedbackPath = (path: string) =>
	/^(docs|specs)\//.test(path) &&
	path.includes('/feedback/') &&
	path.endsWith('.md') &&
	!path.endsWith('/README.md');
