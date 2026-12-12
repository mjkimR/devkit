<script lang="ts">
	import FormalReferences from './FormalReferences.svelte';
	import { repositoryImages } from '../../api/artifacts';
	import type { RepositoryDataSource, TreeItem } from '../../api/repository';
	import FrontmatterHeader from './FrontmatterHeader.svelte';
	import type { RepositoryDocument } from '../../api/documents';
	import MarkdownArticle from './MarkdownArticle.svelte';
	import RawViewer from './RawViewer.svelte';
	import EmptyPlaceholder from './EmptyPlaceholder.svelte';
	import type { Frontmatter } from './document-parser';

	let {
		currentBlob = null,
		source = null,
		branch = 'main',
		renderedHtml = '',
		firstHeading,
		onSupportingOpen = () => {},
		loading = false,
		error = null,
		rawMode = false,
		theme = 'dark',
		diagramAction = undefined,
		relationSubject = null,
		relationDocuments = [],
		relationFiles = [],
		relationLoading = false,
		relationErrors = [],
		onRelationOpen = () => {},
		onReloadRelations = () => {}
	}: {
		source?: RepositoryDataSource | null;
		branch?: string;
		renderedHtml?: string;
		firstHeading?: { level: number; title: string };
		onSupportingOpen?: (path: string, fragment: string) => void;
		currentBlob?: {
			path: string;
			content: string;
			frontmatter: Frontmatter | null;
		} | null;
		loading?: boolean;
		error?: string | null;
		rawMode?: boolean;
		theme?: 'dark' | 'light';
		diagramAction?: (node: HTMLElement) => { destroy: () => void };
		relationSubject?: RepositoryDocument | null;
		relationDocuments?: RepositoryDocument[];
		relationFiles?: TreeItem[];
		relationLoading?: boolean;
		relationErrors?: string[];
		onRelationOpen?: (path: string, fragment?: string) => void;
		onReloadRelations?: () => void;
	} = $props();
	function assets(node: HTMLElement) {
		const a = repositoryImages(node, { source, branch }),
			d = diagramAction?.(node);
		return {
			destroy() {
				a.destroy();
				d?.destroy();
			}
		};
	}
	function links(node: HTMLElement) {
		const follow = (event: MouseEvent) => {
			const a = (event.target as Element).closest<HTMLAnchorElement>(
				'a[data-doc-path],a[data-repo-path]'
			);
			if (!a || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
			event.preventDefault();
			if (a.dataset.docPath) onRelationOpen(a.dataset.docPath, a.dataset.fragment ?? '');
			else if (
				/\.(?:md|markdown)$/i.test(a.dataset.repoPath!) &&
				!/\/artifacts\//.test(a.dataset.repoPath!)
			)
				onRelationOpen(a.dataset.repoPath!, a.dataset.fragment ?? '');
			else onSupportingOpen(a.dataset.repoPath!, a.dataset.fragment ?? '');
		};
		node.addEventListener('click', follow);
		return {
			destroy() {
				node.removeEventListener('click', follow);
			}
		};
	}
</script>

<main class="content-viewport" use:links>
	{#if error}
		<div class="error-banner" role="alert">
			<span>{error}</span>
		</div>
	{/if}

	{#if loading && !currentBlob}
		<div class="loading-placeholder" role="status">
			<p>Fetching content...</p>
		</div>
	{:else if currentBlob}
		<div class="document-container">
			{#if currentBlob.frontmatter}
				<FrontmatterHeader
					frontmatter={currentBlob.frontmatter}
					titleInBody={!rawMode &&
						firstHeading?.level === 1 &&
						firstHeading.title === currentBlob.frontmatter.title}
				/>
			{/if}

			{#if rawMode}
				<RawViewer content={currentBlob.content} />
			{:else}
				{#if relationSubject}<FormalReferences
						subject={relationSubject}
						documents={relationDocuments}
						files={relationFiles}
						onSupportingOpen={(path) => onSupportingOpen(path, '')}
						loading={relationLoading}
						errors={relationErrors}
						onOpen={onRelationOpen}
						onReload={onReloadRelations}
					/>{/if}
				{#key `${currentBlob.path}-${theme}-${renderedHtml}`}
					<MarkdownArticle html={renderedHtml} diagramAction={assets} />
				{/key}
			{/if}
		</div>
	{:else}
		<EmptyPlaceholder />
	{/if}
</main>

<style>
	.content-viewport {
		flex: 1;
		min-width: 0;
		min-height: 0;
		height: 100%;
		overflow: auto;
		background: var(--bg-panel);
		padding: 24px clamp(16px, 3vw, 48px) 80px;
		position: relative;
	}
	.error-banner {
		padding: 12px 16px;
		border: 1px solid var(--danger);
		border-radius: 6px;
		color: var(--danger);
		font-size: 14px;
		margin-bottom: 20px;
		overflow-wrap: anywhere;
	}
	.loading-placeholder {
		display: grid;
		place-items: center;
		min-height: 160px;
		color: var(--text-muted);
	}
	.document-container {
		max-width: 74ch;
		font-size: 1rem;
		margin: 0 auto;
		overflow-wrap: anywhere;
	}
</style>
