import { normalizeTree, type RepositoryDataSource, type TreeItem } from './repository';
import { parseBlob, type DocumentIndex } from './documents';

const safePath = (path: string) =>
	!path.includes('\\') &&
	!path.includes('\0') &&
	!path
		.split('/')
		.some((part) => !part || part === '.' || part === '..' || part.toLowerCase() === '.git');
// A docs root's `roadmap/`, its `_archive/roadmap/` and the legacy `roadmap/_archive/`, for `docs/` and each
// `docs/packages/<name>/`.
export const isMilestonePath = (path: string) =>
	safePath(path) &&
	/^docs\/(?:packages\/[^/]+\/)?(?:roadmap\/(?:_archive\/)?|_archive\/roadmap\/)MS-[^/]+\.md$/.test(
		path
	);

/** Shallow structural discovery of the roadmap tab. */
export async function discoverMilestonePaths(
	source: RepositoryDataSource,
	signal: AbortSignal
): Promise<{ paths: string[]; errors: string[]; docsEntries: TreeItem[] }> {
	const errors: string[] = [];
	const list = async (path: string): Promise<TreeItem[]> => {
		if (signal.aborted) return [];
		try {
			const prefix = path ? `${path}/` : '';
			return normalizeTree(await source.tree(path, signal)).filter(
				(item) =>
					safePath(item.path) &&
					item.path.startsWith(prefix) &&
					item.path.slice(prefix.length).indexOf('/') < 0
			);
		} catch (error) {
			const message = error instanceof Error ? error.message : String(error);
			if (!signal.aborted) errors.push(`${path}: ${message}`);
			return [];
		}
	};
	const root = await list('');
	const docs = root.some((item) => item.type === 'tree' && item.path === 'docs')
		? await list('docs')
		: [];
	const hasTree = (entries: TreeItem[], path: string) =>
		entries.some((item) => item.type === 'tree' && item.path === path);
	const docsRoots: [string, TreeItem[]][] = [['docs', docs]];
	if (hasTree(docs, 'docs/packages'))
		for (const pkg of await list('docs/packages'))
			if (pkg.type === 'tree') docsRoots.push([pkg.path, await list(pkg.path)]);
	const paths: string[] = [];
	for (const [root, rootEntries] of docsRoots) {
		const entries: TreeItem[] = [];
		if (hasTree(rootEntries, `${root}/roadmap`)) {
			const roadmap = await list(`${root}/roadmap`);
			entries.push(...roadmap);
			if (hasTree(roadmap, `${root}/roadmap/_archive`))
				entries.push(...(await list(`${root}/roadmap/_archive`)));
		}
		if (hasTree(rootEntries, `${root}/_archive`)) {
			const archive = await list(`${root}/_archive`);
			if (hasTree(archive, `${root}/_archive/roadmap`))
				entries.push(...(await list(`${root}/_archive/roadmap`)));
		}
		for (const item of entries)
			if (item.type === 'blob' && isMilestonePath(item.path)) paths.push(item.path);
	}
	return { paths: [...new Set(paths)].sort(), errors, docsEntries: docs };
}

/** The discovered milestone bodies, read with six continuous workers. */
export async function loadMilestoneDocuments(
	source: RepositoryDataSource,
	signal: AbortSignal
): Promise<DocumentIndex & { docsEntries: TreeItem[] }> {
	const { paths, errors, docsEntries } = await discoverMilestonePaths(source, signal);
	const documents: DocumentIndex['documents'] = [];
	let cursor = 0;
	await Promise.all(
		Array.from({ length: Math.min(6, paths.length) }, async () => {
			while (!signal.aborted && cursor < paths.length) {
				const path = paths[cursor++];
				try {
					const blob = await source.blob(path, signal);
					documents.push(parseBlob(path, blob.content, blob.encoding));
				} catch (error) {
					if (!signal.aborted)
						errors.push(`${path}: ${error instanceof Error ? error.message : String(error)}`);
				}
			}
		})
	);
	return { documents: documents.sort((a, b) => a.path.localeCompare(b.path)), errors, docsEntries };
}
