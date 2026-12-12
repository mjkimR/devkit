<script lang="ts">
	import type { RepositoryDocument, RenderedDocument } from '../../api/documents';

	let {
		selected,
		bundle = [],
		detail = null,
		taskChecks = { total: 0, checked: 0 },
		relations = [],
		ids,
		rendered,
		onOpen,
		onJump,
		onSelectDetail
	}: {
		selected: RepositoryDocument;
		bundle: RepositoryDocument[];
		detail?: RepositoryDocument | null;
		taskChecks: { total: number; checked: number };
		relations: string[];
		ids: Map<string, RepositoryDocument>;
		rendered: Map<string, RenderedDocument>;
		onOpen: (path: string) => void;
		onJump: (path: string, headingId: string) => void;
		onSelectDetail: (path: string) => void;
	} = $props();

	const first = $derived(rendered.get(selected.path)?.headings[0]);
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

<div class="bundle-header" class:compact={detail === selected}>
	{#if detail !== selected || first?.level !== 1 || first.title !== selected.title}
		<h1>{selected.title}</h1>
	{/if}
	<p>
		{selected.meta.id} · {selected.meta.status ?? 'unknown'}
	</p>
	{#if taskChecks.total}
		<p>
			Task checks: {taskChecks.checked}/{taskChecks.total} — see records for verification and integration
			state.
		</p>
	{/if}
	{#if relations.length}
		<div class="relations">
			Related: {#each relations as id}
				{#if ids.has(id)}
					<button onclick={() => onOpen(ids.get(id)!.path)}>{id}</button>
				{:else}
					<span>{id}</span>
				{/if}
			{/each}
		</div>
	{/if}
	{#if bundle.length > 1}
		<nav aria-label="Bundle documents">
			{#each bundle as doc}
				<button
					class:active={detail?.path === doc.path}
					onclick={() => {
						onSelectDetail(doc.path);
					}}
				>
					{fileLabel(doc.path)}
				</button>
			{/each}
		</nav>
	{/if}
	{#if detail}
		<details>
			<summary>Document outline</summary>
			<nav class="detail-toc" aria-label="Document outline">
				{#each rendered.get(detail.path)?.headings ?? [] as h}
					<button onclick={() => onJump(detail.path, h.id)}>{h.title}</button>
				{/each}
			</nav>
		</details>
	{/if}
</div>

<style>
	.bundle-header {
		margin: 0 auto 20px;
		overflow-wrap: anywhere;
	}
	h1 {
		margin: 0 0 6px;
		font-size: 24px;
		line-height: 1.3;
		font-weight: 600;
		letter-spacing: -0.02em;
		text-wrap: balance;
	}
	.compact h1 {
		font-size: 16px;
		letter-spacing: normal;
	}
	p,
	.relations {
		font-size: 13px;
		color: var(--text-muted);
		line-height: 1.5;
		margin: 4px 0;
	}
	p:first-of-type {
		font: 12px/1.6 var(--mono);
	}
	nav,
	.relations {
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		gap: 6px;
		margin: 12px 0;
	}
	button {
		cursor: pointer;
		max-width: 100%;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-panel);
		padding: 8px 12px;
		text-align: left;
		font: inherit;
		font-size: 13px;
		color: var(--text-primary);
		overflow-wrap: anywhere;
	}
	button:hover {
		background: var(--tree-hover-bg);
	}
	button.active {
		background: var(--text-primary);
		color: var(--bg-panel);
		border-color: transparent;
	}
	summary {
		cursor: pointer;
		font-size: 13px;
		color: var(--text-secondary);
		padding: 8px 0;
	}
	.detail-toc {
		display: grid;
		gap: 0;
		justify-items: start;
	}
	.detail-toc button,
	.relations button {
		color: var(--link);
		padding: 6px 0;
		line-height: 1.4;
		border: none;
		background: transparent;
	}
	.detail-toc button:hover,
	.relations button:hover {
		text-decoration: underline;
	}
</style>
