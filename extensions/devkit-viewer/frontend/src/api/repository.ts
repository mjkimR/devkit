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

/** One capability row of an area rollup: only the fields the Areas tab renders. */
export interface AreaCapabilityRow {
	id: string;
	status: string | null;
	path: string;
	rules: number;
	planned: number;
	partial: number;
	entrypoints: number;
}
/** One other area document row. */
export interface AreaDocumentRow {
	id: string;
	kind: string;
	status: string | null;
	path: string;
}
/** One related decision row with its trace counts into the area. */
export interface AreaDecisionRow {
	id: string;
	status: string | null;
	path: string;
	traces: number;
	planned_traces: number;
	stale_traces: number;
}
/** One operations guide row. */
export interface AreaOperationRow {
	id: string;
	status: string | null;
	path: string;
}
/** One advisory notice of the rollup. */
export interface AreaNotice {
	code: string;
	message: string;
}
/**
 * `/area`: the object `AreaRollupUseCase().execute(root, <AREA>, all_namespaces=True, read_only=True).to_dict()`
 * returns, declaring only what the Areas tab renders; the opt-in layers (`linked`, `unlinked`, `active_work`,
 * `blockers`) and any unknown key are ignored.
 */
export interface AreaRollup {
	area: string;
	summary: {
		caps: number;
		active: number;
		planned: number;
		rules: number;
		planned_rules: number;
		partial_rules: number;
		docs: number;
		adrs: number;
		ops: number;
	};
	capabilities: AreaCapabilityRow[];
	documents: AreaDocumentRow[];
	decisions: AreaDecisionRow[];
	operations: AreaOperationRow[];
	notices: AreaNotice[];
}
/** `/areas`: the areas of the repository's documents, historical ones included. */
export interface AreaListing {
	areas: string[];
}

/** A non-OK answer of an area endpoint: its status and the error body's `code` and `message`. */
export class AreaRequestError extends Error {
	readonly status: number;
	readonly code: string;
	constructor(status: number, code: string, message: string) {
		super(message);
		this.name = 'AreaRequestError';
		this.status = status;
		this.code = code;
	}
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
	/** The repository's areas; rejects with an `AreaRequestError`. */
	areas(signal: AbortSignal): Promise<AreaListing>;
	/** One area's rollup, computed on this request; rejects with an `AreaRequestError`. */
	area(name: string, signal: AbortSignal): Promise<AreaRollup>;
}

/** The reads the document scanner and the supporting reader use: the checkout's tree and blob reads. */
export type FileSource = Pick<RepositoryDataSource, 'tree' | 'treeRecursive' | 'blob'>;

export function httpDataSource(base: string): RepositoryDataSource {
	const request = (endpoint: string, signal: AbortSignal) =>
		fetch(`${base.replace(/\/+$/, '')}/${endpoint}`, { signal });
	async function get<T>(endpoint: string, signal: AbortSignal): Promise<T> {
		const response = await request(endpoint, signal);
		if (!response.ok) throw new Error(`HTTP ${response.status}: ${response.statusText}`);
		return response.json();
	}
	// An area endpoint's error body is `{"error": {"code", "message"}}`; another body keeps the HTTP status line.
	async function getArea<T>(endpoint: string, signal: AbortSignal): Promise<T> {
		const response = await request(endpoint, signal);
		if (response.ok) return response.json();
		let code = '',
			message = `HTTP ${response.status}: ${response.statusText}`;
		try {
			const error = (await response.json())?.error;
			if (typeof error?.code === 'string') code = error.code;
			if (typeof error?.message === 'string') message = error.message;
		} catch {
			// Not JSON: the status line stays the message.
		}
		throw new AreaRequestError(response.status, code, message);
	}
	const query = (path: string) => new URLSearchParams({ path });
	return {
		info: (signal) => get('info', signal),
		dashboardList: (section, signal) => get(`dashboard-list?${query(section)}`, signal),
		tree: (path, signal) => get(`tree?${query(path)}`, signal),
		treeRecursive: (path, signal) => get(`tree?${query(path)}&recursive=true`, signal),
		blob: (path, signal) => get(`blob?${query(path)}`, signal),
		areas: (signal) => getArea('areas', signal),
		area: (name, signal) => getArea(`area?${new URLSearchParams({ name })}`, signal)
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
// [SHARED: decodeBlobText topic=viewer summary="Decode a repository blob to text, UTF-8 or base64"]
// [USE_WHEN: "reading the content of a file that the viewer API returned"]
// [NOT_WHEN: "reading an image or another binary file"]
export function decodeBlobText(content: string, encoding: string): string {
	if (encoding === 'utf-8') return content;
	return new TextDecoder('utf-8', { fatal: true }).decode(decodeBlobBytes(content, encoding));
}

/**
 * Reads `paths` through at most `limit` continuous workers; no read starts once `signal` aborts. `onBlob` runs per
 * read in completion order; a rejected read or a throwing `onBlob` goes to `onError` unless the signal aborted.
 */
// [SHARED: readBlobs topic=viewer summary="Read many files with a limited number of parallel requests"]
// [USE_WHEN: "loading the documents of a view from a list of paths"]
// [NOT_WHEN: "reading a single file"]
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
