import { cachedResult, cacheGeneration, cacheResult } from './cache';
import { isMilestonePath, loadMilestoneDocuments } from './milestones';
import { parseBlob, type RepositoryDocument } from './documents';
import { isRoadmapProposalPath } from './identity';
import { normalizeTree, readBlobs, type RepositoryDataSource } from './repository';

export interface Member {
	id: string;
	title: string;
	kind: 'proposal';
	status: string;
	path: string;
}
export interface Milestone {
	id: string;
	title: string;
	status: string;
	path: string;
	dependsOn: string[];
	/** Every `depends_on` names a known milestone that is `done` or `dropped`. */
	ready: boolean;
	/** Known prerequisites not finished yet. */
	waitingFor: string[];
	/** Prerequisites that name no milestone: never counted as satisfied. */
	unknown: string[];
	members: Member[];
}
const FINISHED = new Set(['done', 'dropped']);
const ORDER = ['active', 'planned', 'done', 'dropped'];
const MISSING = /^HTTP 404(?:\b|:)/;

const text = (value: unknown) => (typeof value === 'string' ? value : '');
const rank = (status: string) => {
	const index = ORDER.indexOf(status);
	return index < 0 ? ORDER.length : index;
};

function memberOf(doc: RepositoryDocument): Member | null {
	const id = text(doc.meta.id);
	if (!id.startsWith('PROP-') || !isRoadmapProposalPath(doc.path, id)) return null;
	const status = text(doc.meta.status) || 'unknown';
	return {
		id,
		title: doc.title,
		kind: 'proposal',
		status,
		path: doc.path
	};
}

/**
 * Milestones of the registered checkout with their readiness and members. Direct PROP members only. One member per
 * proposal ID, the first in `documents` order; rejected proposals are not members.
 */
export function buildRoadmap(
	documents: RepositoryDocument[],
	options: { history: boolean }
): Milestone[] {
	const proposals = new Map<string, Member>();
	for (const doc of documents) {
		const candidate = memberOf(doc);
		if (candidate && !proposals.has(candidate.id)) proposals.set(candidate.id, candidate);
	}
	const milestones = documents
		.filter((doc) => isMilestonePath(doc.path) && text(doc.meta.id))
		.map((doc) => ({
			id: text(doc.meta.id),
			title: doc.title,
			status: text(doc.meta.status) || 'unknown',
			path: doc.path,
			members: [...new Set<string>(Array.isArray(doc.meta.proposals) ? doc.meta.proposals : [])]
				.map((id) => proposals.get(id))
				.filter((member): member is Member => !!member && member.status !== 'rejected')
				.sort((a, b) => a.id.localeCompare(b.id)),
			dependsOn: Array.isArray(doc.meta.depends_on)
				? doc.meta.depends_on.filter((d: unknown) => typeof d === 'string')
				: []
		}));
	const statusOf = new Map(milestones.map((m) => [m.id, m.status]));
	return milestones
		.filter((m) => options.history || !FINISHED.has(m.status))
		.map((m) => {
			const unknown = m.dependsOn.filter((d: string) => !statusOf.has(d));
			const waitingFor = m.dependsOn.filter(
				(d: string) => statusOf.has(d) && !FINISHED.has(statusOf.get(d)!)
			);
			return { ...m, ready: !unknown.length && !waitingFor.length, waitingFor, unknown };
		})
		.sort((a, b) => rank(a.status) - rank(b.status) || a.id.localeCompare(b.id));
}

/** Milestones and direct proposal anchors of one branch; unreadable files are listed in `errors`. */
export async function loadRoadmapDocuments(
	source: RepositoryDataSource,
	branch: string,
	signal: AbortSignal
): Promise<{ documents: RepositoryDocument[]; errors: string[] }> {
	const cached = cachedResult<{ documents: RepositoryDocument[]; errors: string[] }>(
		source,
		branch,
		'roadmap'
	);
	if (cached && !signal.aborted) return cached;
	const generation = cacheGeneration(source);
	const milestones = await loadMilestoneDocuments(source, signal);
	const errors = milestones.errors;
	const paths: string[] = [];
	for (const root of milestones.proposalRoots) {
		if (signal.aborted) break;
		try {
			for (const item of normalizeTree(await source.tree(root, signal))) {
				if (item.path.slice(0, item.path.lastIndexOf('/')) !== root) continue;
				const path = item.type === 'tree' ? `${item.path}/proposal.md` : item.path;
				if ((item.type === 'tree' || item.type === 'blob') && isRoadmapProposalPath(path))
					paths.push(path);
			}
		} catch (error) {
			const message = error instanceof Error ? error.message : String(error);
			if (!signal.aborted) errors.push(`${root}: ${message}`);
		}
	}
	const documents: RepositoryDocument[] = [...milestones.documents];
	await readBlobs(
		source,
		paths,
		signal,
		(path, blob) => documents.push(parseBlob(path, blob.content, blob.encoding)),
		(path, error) => {
			const message = error instanceof Error ? error.message : String(error);
			// A proposal directory without proposal.md is not a proposal bundle; any other failure is listed.
			if (!path.endsWith('/proposal.md') || !MISSING.test(message))
				errors.push(`${path}: ${message}`);
		}
	);
	const result = { documents: documents.sort((a, b) => a.path.localeCompare(b.path)), errors };
	if (!signal.aborted && !errors.length) cacheResult(source, branch, 'roadmap', result, generation);
	return result;
}
