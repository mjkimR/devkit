<script lang="ts">
	import type { RepositoryDocument } from '../../api/documents';
	import { documentAnchor } from '../../api/documents';
	import MarkdownArticle from '../document/MarkdownArticle.svelte';
	import RawViewer from '../document/RawViewer.svelte';
	import FormalReferences from '../document/FormalReferences.svelte';
	import { repositoryImages } from '../../api/artifacts';
	import type { FileSource, TreeItem } from '../../api/repository';
	import { isDecision, isLivingSpec, formalArea, normalizedStatus } from '../../api/identity';

	let {
		doc,
		source = null,
		html,
		titleInBody = false,
		branch,
		theme,
		lazyDiagrams,
		trackHeading,
		onOpen,
		documents = [],
		files = [],
		onSupportingOpen = () => {},
		relationLoading = false,
		relationErrors = [],
		onRelationOpen = onOpen,
		onReloadRelations = () => {}
	}: {
		doc: RepositoryDocument;
		source?: FileSource | null;
		html: string;
		titleInBody?: boolean;
		branch: string;
		theme: string;
		lazyDiagrams: (node: HTMLElement) => { destroy: () => void };
		trackHeading: (node: HTMLElement) => { destroy: () => void };
		onOpen: (path: string) => void;
		documents?: RepositoryDocument[];
		files?: TreeItem[];
		onSupportingOpen?: (path: string) => void;
		relationLoading?: boolean;
		relationErrors?: string[];
		onRelationOpen?: (path: string) => void;
		onReloadRelations?: () => void;
	} = $props();

	let raw = $state(false);
	function assets(node: HTMLElement) {
		const images = repositoryImages(node, { source, branch }),
			diagrams = lazyDiagrams(node);
		return {
			destroy() {
				images.destroy();
				diagrams.destroy();
			}
		};
	}
	const fileLabel = (path: string) =>
		({
			'proposal.md': 'Proposal',
			'spec.md': 'Spec',
			'plan.md': 'Plan',
			'tasks.md': 'Tasks',
			'reconcile.md': 'Reconcile',
			'target-docs.md': 'Target Docs'
		})[path.split('/').at(-1)!] ?? path.split('/').slice(-2).join('/');
</script>

<section class="chapter" id={documentAnchor(doc.path)} use:trackHeading>
	<header>
		<div>
			<span class="chapter-group"
				>{fileLabel(doc.path)}{formalArea(doc) ? ' · ' + formalArea(doc) : ''}</span
			>
			{#if raw || !titleInBody}<h2>{doc.title}</h2>{/if}
			<small>{doc.meta.id ? doc.meta.id + ' · ' : ''}{doc.path}</small>
			{#if isDecision(doc) || isLivingSpec(doc)}<span
					class="decision-status"
					class:status-planned={isLivingSpec(doc) &&
						normalizedStatus(doc.meta.status) === 'planned'}
					class:status-active={isLivingSpec(doc) && normalizedStatus(doc.meta.status) === 'active'}
					class:status-retired={isLivingSpec(doc) &&
						normalizedStatus(doc.meta.status) === 'retired'}
					>{typeof doc.meta.status === 'string' ? doc.meta.status : 'Unknown status'}</span
				>{/if}
		</div>
		<button onclick={() => (raw = !raw)}>{raw ? 'Rendered' : 'View raw'}</button>
	</header>
	{#if !raw}<FormalReferences
			subject={doc}
			{files}
			{onSupportingOpen}
			{documents}
			loading={relationLoading}
			errors={relationErrors}
			onOpen={onRelationOpen}
			onReload={onReloadRelations}
		/>
	{/if}
	{#if raw}<RawViewer content={doc.raw} />{:else}
		{#key `${doc.path}-${branch}-${theme}-${doc.raw}-${html}`}
			<div class="chapter-body" use:trackHeading>
				<MarkdownArticle {html} diagramAction={assets} />
			</div>
		{/key}
	{/if}
</section>

<style>
	.chapter {
		margin: 0 auto 48px;
		scroll-margin-top: 16px;
		overflow-wrap: anywhere;
	}
	header {
		display: flex;
		justify-content: space-between;
		align-items: start;
		gap: 16px;
		padding-bottom: 16px;
		border-bottom: 1px solid var(--border-panel);
	}
	header > div {
		min-width: 0;
	}
	.decision-status {
		display: inline-block;
		margin-left: 8px;
		font-size: 12px;
		color: var(--text-secondary);
	}
	.status-planned {
		color: var(--text-muted);
	}
	.status-active {
		color: var(--success);
	}
	.status-retired {
		text-decoration: line-through;
	}
	h2 {
		font-size: 20px;
		line-height: 1.35;
		margin: 8px 0;
		letter-spacing: -0.02em;
		font-weight: 600;
	}
	small {
		display: block;
		color: var(--text-muted);
		font: 12px/1.55 var(--mono);
	}
	.chapter-group {
		display: block;
		font-size: 13px;
		font-weight: 600;
		margin-bottom: 4px;
	}
	button {
		cursor: pointer;
		flex-shrink: 0;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-btn);
		padding: 8px 12px;
		font: inherit;
		font-size: 13px;
		color: var(--text-primary);
	}
	button:hover {
		background: var(--btn-hover-bg);
	}
	.chapter-body {
		content-visibility: auto;
		contain-intrinsic-size: auto 600px;
	}
</style>
