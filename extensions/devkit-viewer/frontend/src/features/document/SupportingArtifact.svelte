<script lang="ts">
	import { tick } from 'svelte';
	import type { FileSource } from '../../api/repository';
	import { readSupportingFile, fileUrl, type SupportingFile } from '../../api/artifacts';
	import { parseBlob, renderDocument, type RepositoryDocument } from '../../api/documents';
	import ErrorBanner from './ErrorBanner.svelte';
	import { articleAssets } from './images';
	import { plainLink } from './links';
	import RawViewer from './RawViewer.svelte';
	import MarkdownArticle from './MarkdownArticle.svelte';
	let {
		source,
		branch,
		path,
		parent = '',
		sourceLabel = '',
		documents = [],
		fragment = '',
		viewerError = null,
		onBack = () => {},
		onOpen = () => {},
		diagrams = () => ({ destroy() {} })
	}: {
		source: FileSource | null;
		branch: string;
		path: string;
		parent?: string;
		sourceLabel?: string;
		documents?: RepositoryDocument[];
		fragment?: string;
		/** An error of the surrounding view, such as a failed folder read; the file's own read reports separately. */
		viewerError?: string | null;
		onBack?: () => void;
		onOpen?: (path: string, fragment?: string) => void;
		diagrams?: (node: HTMLElement) => { destroy: () => void };
	} = $props();
	let file = $state.raw<SupportingFile | null>(null),
		error = $state(''),
		loading = $state(false),
		raw = $state(false),
		retry = $state(0);
	let preview = $state(''),
		download = $state('');
	let root: HTMLElement;
	const repositorySource = $derived(source),
		repositoryPath = $derived(path),
		repositoryBranch = $derived(branch);
	$effect(() => {
		const repository = repositorySource,
			target = repositoryPath;
		repositoryBranch;
		retry;
		const controller = new AbortController();
		let urls: string[] = [];
		file = null;
		error = '';
		loading = true;
		preview = '';
		download = '';
		raw = false;
		if (repository)
			void readSupportingFile(repository, target, controller.signal)
				.then(async (result) => {
					if (controller.signal.aborted) return;
					file = result;
					download = fileUrl(result);
					urls.push(download);
					if (result.kind === 'image') {
						preview = fileUrl(result, true);
						urls.push(preview);
					}
					loading = false;
				})
				.catch((reason) => {
					if (!controller.signal.aborted) {
						error = String(reason);
						loading = false;
					}
				});
		else {
			loading = false;
			error = 'Repository source unavailable';
		}
		return () => {
			controller.abort();
			urls.forEach((url) => URL.revokeObjectURL(url));
		};
	});
	const rendered = $derived.by(() => {
		if (file?.kind !== 'markdown' || file.text === null) return { html: '', error: '' };
		try {
			return {
				html: renderDocument(parseBlob(path, file.text, 'utf-8'), documents).html,
				error: ''
			};
		} catch (error) {
			return { html: '', error: String(error) };
		}
	});
	const html = $derived(rendered.html);
	$effect(() => {
		const requested = fragment,
			content = file;
		html;
		if (!requested || !content || raw) return;
		let cancelled = false;
		void tick().then(() => {
			if (cancelled || file !== content || fragment !== requested) return;
			root?.querySelectorAll('[id]').forEach((node) => {
				if (node.id.endsWith('--' + requested) || node.id === requested)
					node.scrollIntoView({ block: 'start' });
			});
		});
		return () => {
			cancelled = true;
		};
	});

	const assets = (node: HTMLElement) => articleAssets(node, { source, branch }, diagrams);
	function links(node: HTMLElement) {
		node.addEventListener('click', follow);
		return {
			destroy() {
				node.removeEventListener('click', follow);
			}
		};
	}
	function follow(event: MouseEvent) {
		const link = plainLink(event);
		if (!link) return;
		event.preventDefault();
		onOpen(link.dataset.docPath ?? link.dataset.repoPath!, link.dataset.fragment ?? '');
	}
</script>

<section class="supporting-artifact" bind:this={root}>
	{#if viewerError}<ErrorBanner message={viewerError} />{/if}
	<header>
		<button onclick={onBack}>Back{parent ? ' to ' + parent : ''}</button>
		<h2>{path}</h2>
		<p>Source: {sourceLabel || branch}</p>
		{#if fragment}<small>Requested fragment: {fragment}</small>{/if}
	</header>
	{#if loading}<p role="status">Loading supporting file…</p>{/if}
	{#if error}<p role="status">File unavailable: {path} — {error}</p>
		<button onclick={() => retry++}>Retry file</button>{/if}
	{#if file}
		<p>Format: {file.mime}</p>
		{#if file.text !== null}<button onclick={() => (raw = !raw)}
				>{raw ? 'Rendered' : 'View raw'}</button
			>{/if}
		{#if download}<a href={download} download={path.split('/').at(-1)}>Download file</a>{/if}
		{#if raw && file.text !== null}<RawViewer content={file.text} />
		{:else if file.kind === 'image' && preview}<img
				src={preview + (fragment ? `#${encodeURIComponent(fragment)}` : '')}
				alt={path}
			/>
		{:else if file.kind === 'markdown' && rendered.error}<p role="status">
				Markdown preview unavailable: {rendered.error}. View raw or download the source.
			</p>
		{:else if file.kind === 'markdown'}<div aria-label="Supporting Markdown" use:links>
				{#key html}<MarkdownArticle {html} diagramAction={assets} />{/key}
			</div>
		{:else if file.kind === 'text'}<RawViewer content={file.text ?? ''} />
		{:else}<p>
				Unsupported preview format for {path}. Download the available bytes or inspect readable raw
				source.
			</p>{/if}
	{/if}
</section>

<style>
	.supporting-artifact {
		flex: 1;
		min-width: 0;
		overflow: auto;
		box-sizing: border-box;
		padding: clamp(12px, 3vw, 36px);
		font-size: 1rem;
		overflow-wrap: anywhere;
	}
	.supporting-artifact :global(.markdown-body) {
		max-width: 74ch;
	}
	img {
		max-width: 100%;
		height: auto;
	}
	button,
	a {
		margin: 4px 12px 4px 0;
		max-width: 100%;
		overflow-wrap: anywhere;
		color: var(--text-primary);
		font: inherit;
	}
	h2 {
		font: 600 16px/1.4 var(--mono);
	}
	header p {
		font-size: 13px;
		color: var(--text-muted);
	}
	button:hover {
		background: var(--btn-hover-bg);
	}
	button {
		font-size: 14px;
		background: var(--bg-panel);
		border: 1px solid var(--border-panel);
		border-radius: 6px;
		padding: 8px;
		cursor: pointer;
	}
</style>
