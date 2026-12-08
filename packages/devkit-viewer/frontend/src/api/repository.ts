export interface TreeItem {
	name: string;
	path: string;
	type: string;
	size?: number;
}

/** `/tree`: `{"items": [...]}`, the only shape the server sends. */
export interface TreeResponse {
	items: TreeItem[];
}
/** `/info`: the registered repository and its checked-out branch. */
export interface RepositoryInfo {
	default_branch: string;
	repo_id?: string;
}
/** `/blob` and one `/dashboard-list` entry. */
export interface RepositoryBlob {
	path: string;
	content: string;
	encoding: string;
	size?: number;
}
/** `/dashboard-list`: frontmatter-only entries of one section and the listing failures. */
export interface DashboardListing {
	items: RepositoryBlob[];
	errors: string[];
}

/** The local server's read-only API for one registered repository (`devkit viewer serve`). */
export interface RepositoryDataSource {
	info(signal: AbortSignal): Promise<RepositoryInfo>;
	tree(path: string, signal: AbortSignal): Promise<TreeResponse>;
	/** Metadata of every descendant in one response. */
	treeRecursive(path: string, signal: AbortSignal): Promise<TreeResponse>;
	blob(path: string, signal: AbortSignal): Promise<RepositoryBlob>;
	/** Frontmatter-only listing of one dashboard section. */
	dashboardList(section: string, signal: AbortSignal): Promise<DashboardListing>;
}

/** The reads the document scanner and the supporting reader use: the checkout's tree and blob reads. */
export type FileSource = Pick<RepositoryDataSource, 'tree' | 'treeRecursive' | 'blob'>;

export function httpDataSource(base: string): RepositoryDataSource {
	async function get<T>(endpoint: string, signal: AbortSignal): Promise<T> {
		const response = await fetch(`${base.replace(/\/+$/, '')}/${endpoint}`, { signal });
		if (!response.ok) throw new Error(`HTTP ${response.status}: ${response.statusText}`);
		return response.json();
	}
	const query = (path: string) => new URLSearchParams({ path });
	return {
		info: (signal) => get('info', signal),
		dashboardList: (section, signal) => get(`dashboard-list?${query(section)}`, signal),
		tree: (path, signal) => get(`tree?${query(path)}`, signal),
		treeRecursive: (path, signal) => get(`tree?${query(path)}&recursive=true`, signal),
		blob: (path, signal) => get(`blob?${query(path)}`, signal)
	};
}

/** The tree's items, directories first, each group by name; a response without items lists nothing. */
export function normalizeTree(response: Partial<TreeResponse>): TreeItem[] {
	return [...(response?.items ?? [])].sort((a, b) =>
		a.type !== b.type ? (a.type === 'tree' ? -1 : 1) : a.name.localeCompare(b.name)
	);
}

/** A blob's bytes: `utf-8` content is encoded, `base64` content decoded; any other encoding throws. */
export function decodeBlobBytes(content: string, encoding: string): Uint8Array {
	if (encoding === 'utf-8') return new TextEncoder().encode(content);
	if (encoding === 'base64')
		return Uint8Array.from(atob(content.replace(/\s/g, '')), (c) => c.charCodeAt(0));
	throw new Error(`Unsupported encoding: ${encoding}`);
}

/** A blob's text: `utf-8` content as sent, `base64` content decoded as strict UTF-8. */
export function decodeBlobText(content: string, encoding: string): string {
	if (encoding === 'utf-8') return content;
	return new TextDecoder('utf-8', { fatal: true }).decode(decodeBlobBytes(content, encoding));
}

/**
 * Reads `paths` through at most `limit` continuous workers; no read starts once `signal` aborts. `onBlob` runs per
 * read in completion order; a rejected read or a throwing `onBlob` goes to `onError` unless the signal aborted.
 */
export async function readBlobs(
	source: Pick<RepositoryDataSource, 'blob'>,
	paths: string[],
	signal: AbortSignal,
	onBlob: (path: string, blob: RepositoryBlob) => void,
	onError: (path: string, error: unknown) => void,
	limit = 6
): Promise<void> {
	let cursor = 0;
	await Promise.all(
		Array.from({ length: Math.min(limit, paths.length) }, async () => {
			while (!signal.aborted && cursor < paths.length) {
				const path = paths[cursor++];
				try {
					onBlob(path, await source.blob(path, signal));
				} catch (error) {
					if (!signal.aborted) onError(path, error);
				}
			}
		})
	);
}
