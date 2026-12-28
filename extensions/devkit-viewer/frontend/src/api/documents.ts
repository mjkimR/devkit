import { marked } from 'marked';
import DOMPurify from 'dompurify';
import {
	ID_SOURCE,
	ID_PATTERN,
	documentId,
	identityResolver,
	isArtifactPath,
	isPreviousPath,
	normalizedStatus
} from './identity';
import { visibleLines } from './markdown';
import { parseFrontmatter } from './frontmatter';
import {
	decodeBlobText,
	normalizeTree,
	type FileSource,
	type RepositoryDataSource,
	type TreeItem
} from './repository';
import { cachedResult, cacheGeneration, cacheResult } from './cache';

export interface RepositoryDocument {
	path: string;
	meta: Record<string, any>;
	body: string;
	raw: string;
	title: string;
}
export interface Heading {
	id: string;
	title: string;
	level: number;
}
export interface RenderedDocument {
	html: string;
	headings: Heading[];
}
export const documentAnchor = (path: string) => `doc-${encodeURIComponent(path)}`;
export const headingSlug = (title: string) =>
	title
		.toLowerCase()
		.trim()
		.replace(/[^\p{L}\p{N}\s_-]/gu, '')
		.replace(/\s+/g, '-');

export function parseBlob(path: string, content: string, encoding: string): RepositoryDocument {
	const raw = decodeBlobText(content, encoding);
	const parsed = parseFrontmatter(raw);
	const meta = parsed.meta ?? {};
	const body = parsed.body;
	const title =
		typeof meta.title === 'string'
			? meta.title
			: (body.match(/^#\s+(.+)$/m)?.[1] ?? path.split('/').at(-1)!);
	return { path, meta, body, raw, title };
}

export interface DocumentIndex {
	documents: RepositoryDocument[];
	errors: string[];
	/** Source tree inventory, collected during the same scan without reading supporting blobs. */
	files?: TreeItem[];
}

/** One recursive listing per root, then the selected bodies through six continuous workers. */
export async function scanDocuments(
	source: FileSource,
	signal: AbortSignal,
	roots: string[],
	select: (item: TreeItem) => boolean = (item) => item.name.endsWith('.md')
): Promise<DocumentIndex> {
	type Job = { path: string; kind: 'tree' | 'blob' };
	const jobs: Job[] = roots.map((path) => ({ path, kind: 'tree' }));
	const seen = new Set<string>();
	const documents: RepositoryDocument[] = [];
	const files = new Map<string, TreeItem>();
	const errors: string[] = [];
	await new Promise<void>((resolve) => {
		let active = 0;
		function pump() {
			if (signal.aborted) jobs.length = 0;
			while (active < 6 && jobs.length) {
				const job = jobs.shift()!;
				const key = `${job.kind}:${job.path}`;
				if (seen.has(key)) continue;
				seen.add(key);
				active++;
				void (async () => {
					try {
						if (job.kind === 'tree') {
							const items = normalizeTree(await source.treeRecursive(job.path, signal));
							for (const item of items) {
								if (
									!item.path.startsWith(`${job.path}/`) ||
									item.path.split('/').some((p) => p === '..' || p === '.')
								)
									continue;
								if (item.type !== 'blob') continue;
								files.set(item.path, item);
								if (select(item)) jobs.push({ path: item.path, kind: 'blob' });
							}
						} else {
							const blob = await source.blob(job.path, signal);
							documents.push(parseBlob(job.path, blob.content, blob.encoding));
						}
					} catch (error) {
						const message = error instanceof Error ? error.message : String(error);
						if (!signal.aborted) errors.push(`${job.path}: ${message}`);
					} finally {
						active--;
						pump();
					}
				})();
			}
			if (!active && !jobs.length) resolve();
		}
		pump();
	});
	return {
		documents: documents.sort((a, b) => a.path.localeCompare(b.path, undefined, { numeric: true })),
		errors,
		files: [...files.values()].sort((a, b) => a.path.localeCompare(b.path))
	};
}

export async function indexDocuments(
	source: RepositoryDataSource,
	branch: string,
	signal: AbortSignal
): Promise<DocumentIndex> {
	const cached = cachedResult<DocumentIndex>(source, branch, 'documents');
	if (cached && !signal.aborted) return cached;
	const generation = cacheGeneration(source);
	const result = await scanDocuments(
		source,
		signal,
		['docs', 'specs'],
		(item) => item.name.endsWith('.md') && !isPreviousPath(item.path) && !isArtifactPath(item.path)
	);
	if (!signal.aborted && !result.errors.length)
		cacheResult(source, branch, 'documents', result, generation);
	return result;
}

export function idIndex(documents: RepositoryDocument[]) {
	const resolver = identityResolver(documents);
	return new Map(
		[...resolver.keys].flatMap((id) => {
			const doc = resolver.resolve(id).document;
			return doc ? [[id, doc] as const] : [];
		})
	);
}

export function visibleReferences(doc: RepositoryDocument): string[] {
	const refs: string[] = [];
	for (const line of visibleLines(doc.body.split('\n')).values()) {
		const pattern = new RegExp('`(' + ID_SOURCE + ')`|\\[(' + ID_SOURCE + ')\\]', 'g');
		for (const match of line.matchAll(pattern)) {
			const id = match[1] ?? match[2];
			if (line.trimStart().startsWith('# ') && id === documentId(doc)) continue;
			refs.push(id);
		}
	}
	return [...new Set(refs)];
}

export function resolvePath(origin: string, href: string) {
	if (/^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(href)) return null;
	const [pathname, rawFragment = ''] = href.split('#');
	let fragment: string;
	try {
		fragment = decodeURIComponent(rawFragment);
	} catch {
		return null;
	}
	let decoded: string;
	try {
		decoded = decodeURIComponent(pathname);
	} catch {
		return null;
	}
	if (/[\\\u0000-\u001f]/.test(decoded) || decoded.split('/').includes('.git')) return null;
	const parts = decoded
		? decoded.startsWith('/')
			? []
			: origin.split('/').slice(0, -1)
		: origin.split('/');
	for (const part of decoded.split('/')) {
		if (!part || part === '.') continue;
		if (part === '..') {
			if (!parts.length) return null;
			parts.pop();
		} else parts.push(part);
	}
	return { path: parts.join('/'), fragment };
}

const historicalMaterials = /^docs\/(?:decisions\/)?materials\//;

/** Only dated spec work outside feedback can retain a historical materials link. */
export function evidenceAnchor(origin: string, path: string) {
	if (!historicalMaterials.test(path)) return;
	const bundle = origin.match(/^(specs\/\d{4}-\d{2}\/(?!feedback\/)[^/]+\/)(?!feedback\/)/);
	if (bundle) return bundle[1] + 'spec.md';
}

function historical(spec: RepositoryDocument) {
	return ['completed', 'returned'].includes(normalizedStatus(spec.meta.status));
}

function evidencePath(path: string, files: { path: string }[]) {
	if (files.some((file) => file.path === path)) return path;
	const moved = path.replace(historicalMaterials, 'docs/reference/materials/');
	return files.filter((file) => file.path === moved).length === 1 ? moved : path;
}

/** Files without formal context have no index. Read only the owning spec and tree metadata on demand. */
export async function unindexedEvidence(
	source: FileSource,
	signal: AbortSignal,
	origin: RepositoryDocument,
	anchor: string,
	path: string
) {
	try {
		let spec = origin;
		if (anchor !== origin.path) {
			const blob = await source.blob(anchor, signal);
			spec = parseBlob(anchor, blob.content, blob.encoding);
		}
		if (!historical(spec)) return path;
		const { items } = await source.treeRecursive('docs', signal);
		return evidencePath(
			path,
			items.filter((item) => item.type === 'blob')
		);
	} catch {
		// Without a complete lookup, let the ordinary read report the written path.
		return path;
	}
}

export function renderDocument(
	doc: RepositoryDocument,
	documents: RepositoryDocument[],
	files: { path: string }[] = documents
): RenderedDocument {
	const wrapper = document.createElement('div');
	// Sanitize in DOMPurify's inert document before assigning HTML: relative images must never hit the viewer origin.
	DOMPurify.addHook('afterSanitizeAttributes', (node) => {
		const element = node as Element;
		for (const name of [
			'data-doc-path',
			'data-repo-path',
			'data-repo-image',
			'data-repo-image-fragment',
			'data-origin-path',
			'data-fragment',
			'srcset'
		])
			element.removeAttribute?.(name);
		if (node.nodeName !== 'IMG') return;
		const image = node as Element;
		const src = image.getAttribute('src');
		if (!src || /^https?:/i.test(src)) return;
		image.removeAttribute('src');
		const resolved = resolvePath(doc.path, src);
		if (resolved) {
			image.setAttribute('data-repo-image', resolved.path);
			image.setAttribute(
				'data-repo-image-fragment',
				src.includes('#') ? src.slice(src.indexOf('#') + 1) : ''
			);
		} else image.setAttribute('alt', `Unavailable image: ${src}`);
	});
	try {
		wrapper.innerHTML = DOMPurify.sanitize(
			marked.parse(doc.body, { gfm: true, breaks: true }) as string,
			{ USE_PROFILES: { html: true }, FORBID_TAGS: ['video', 'audio', 'source', 'track'] }
		);
	} finally {
		DOMPurify.removeHook('afterSanitizeAttributes');
	}
	const headings: Heading[] = [];
	const counts = new Map<string, number>();
	for (const node of wrapper.querySelectorAll('h1,h2,h3,h4,h5,h6')) {
		const rawTitle = node.textContent ?? '';
		const selfPrefix = `[${doc.meta.id}]`;
		const title =
			node.tagName === 'H1' && typeof doc.meta.id === 'string' && rawTitle.startsWith(selfPrefix)
				? rawTitle.slice(selfPrefix.length).trim()
				: rawTitle;
		if (title !== rawTitle) node.textContent = title;
		const slug = node.id || headingSlug(rawTitle) || 'section';
		const n = counts.get(slug) ?? 0;
		counts.set(slug, n + 1);
		const id = `${documentAnchor(doc.path)}--${slug}${n ? `-${n}` : ''}`;
		node.id = id;
		headings.push({ id, title, level: Number(node.tagName.slice(1)) });
	}
	for (const node of wrapper.querySelectorAll<HTMLElement>('[id]'))
		if (!/^H[1-6]$/.test(node.tagName)) node.id = documentAnchor(doc.path) + '--' + node.id;
	const byId = idIndex(documents);
	function linkNode(node: HTMLElement, target: RepositoryDocument, fragment = '') {
		node.setAttribute('href', `#${documentAnchor(target.path)}${fragment ? `--${fragment}` : ''}`);
		node.dataset.docPath = target.path;
		node.dataset.originPath = doc.path;
		node.dataset.fragment = fragment;
	}
	function linkedDocument(path: string) {
		const direct = documents.find((d) => d.path === path);
		const anchor = evidenceAnchor(doc.path, path);
		if (direct || !anchor) return direct;
		const specs = documents.filter((d) => d.path === anchor);
		if (specs.length !== 1 || !historical(specs[0])) return;
		const moved = evidencePath(path, files);
		const targets = documents.filter((d) => d.path === moved);
		if (targets.length === 1) return targets[0];
	}
	for (const a of wrapper.querySelectorAll<HTMLAnchorElement>('a[href]')) {
		const href = a.getAttribute('href')!;
		const byReference = byId.get(href) ?? byId.get(href.replace(/^\[|\]$/g, ''));
		const resolved = resolvePath(doc.path, href);
		const target = byReference ?? (resolved && linkedDocument(resolved.path));
		if (target && !isArtifactPath(target.path))
			linkNode(a, target, byReference ? '' : resolved!.fragment);
		else if (ID_PATTERN.test(href)) {
			a.removeAttribute('href');
			a.title = `Unavailable reference: ${href}`;
		} else if (resolved) {
			a.setAttribute('href', '#');
			a.dataset.repoPath = resolved.path;
			a.dataset.fragment = resolved.fragment;
			a.dataset.originPath = doc.path;
		} else if (!/^(?:https?:|mailto:)/i.test(href)) {
			a.removeAttribute('href');
			a.title = `Unavailable repository path: ${href}`;
		}
	}
	// ID references occur both as [ID] prose and exact inline code; fenced code is untouched.
	const walker = document.createTreeWalker(wrapper, NodeFilter.SHOW_TEXT);
	const nodes: Text[] = [];
	while (walker.nextNode()) nodes.push(walker.currentNode as Text);
	for (const node of nodes) {
		const parent = node.parentElement;
		if (!parent || parent.closest('a,pre,h1,h2,h3,h4,h5,h6')) continue;
		const value = node.textContent ?? '';
		const exactCode = parent.tagName === 'CODE' && byId.has(value);
		const pattern = exactCode ? /^(.*)$/g : new RegExp(`\\[(${ID_SOURCE})\\]`, 'g');
		let match: RegExpExecArray | null;
		let cursor = 0;
		const replacement = document.createDocumentFragment();
		while ((match = pattern.exec(value))) {
			const target = byId.get(match[1]);
			if (!target) continue;
			replacement.append(value.slice(cursor, match.index));
			const a = document.createElement('a');
			a.textContent = match[0];
			linkNode(a, target);
			replacement.append(a);
			cursor = match.index + match[0].length;
		}
		if (cursor) {
			replacement.append(value.slice(cursor));
			node.replaceWith(replacement);
		}
	}
	return { html: wrapper.innerHTML, headings };
}

export const namespaceOf = (doc: RepositoryDocument) =>
	doc.path.match(/^docs\/packages\/([^/]+)\//)?.[1] ?? String(doc.meta.namespace ?? 'global');

// Markdown list tokens exclude checkbox examples inside fenced code.
export function taskProgress(body: string) {
	let total = 0,
		checked = 0;
	function visit(tokens: any[]) {
		for (const token of tokens) {
			if (token.type === 'list')
				for (const item of token.items) {
					if (item.task) {
						total++;
						if (item.checked) checked++;
					}
					visit(item.tokens ?? []);
				}
			else if (token.type === 'blockquote') visit(token.tokens ?? []);
		}
	}
	visit(marked.lexer(body));
	return { total, checked };
}
