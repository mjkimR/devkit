<script lang="ts">
	import type { RepositoryDocument } from '../../api/documents';
	import type { RepositoryDataSource } from '../../api/repository';
	import { buildRoadmap, loadRoadmapDocuments } from '../../api/roadmap';
	import MilestoneItem from './MilestoneItem.svelte';

	let {
		source,
		branch,
		onOpen
	}: {
		source: RepositoryDataSource | null;
		branch: string;
		onOpen: (path: string) => void;
	} = $props();

	let base = $state<RepositoryDocument[]>([]);
	let baseRef = $state('');
	let errors = $state<string[]>([]);
	let loading = $state(false);
	let history = $state(false);

	$effect(() => {
		const repository = source;
		const currentBranch = branch;
		const controller = new AbortController();
		base = [];
		baseRef = currentBranch;
		errors = [];
		loading = Boolean(repository);
		if (repository)
			void (async () => {
				const signal = controller.signal;
				const selected = await loadRoadmapDocuments(repository, currentBranch, signal);
				if (signal.aborted) return;
				base = selected.documents;
				errors = selected.errors;
				loading = false;
			})();
		return () => controller.abort();
	});

	const milestones = $derived(buildRoadmap(base, { history }));
</script>

<div class="roadmap">
	<div class="roadmap-content">
		<div class="filters">
			<div>
				<h1>Roadmap</h1>
				{#if baseRef}<span class="note">Base: {baseRef} branch</span>{/if}
			</div>
			<label><input type="checkbox" bind:checked={history} /> Include completed/abandoned</label>
		</div>
		{#if errors.length}
			<details class="index-errors">
				<summary>{errors.length} documents failed to load</summary>
				{#each errors as error}
					<p>{error}</p>
				{/each}
			</details>
		{/if}
		{#if loading}
			<p role="status">Loading roadmap…</p>
		{:else if !source}
			<p>Connect a repository to view the roadmap.</p>
		{:else if !milestones.length}
			<p class="empty">No milestones to display.</p>
		{:else}
			<ol class="milestones">
				{#each milestones as milestone (milestone.id)}
					<MilestoneItem {milestone} {onOpen} />
				{/each}
			</ol>
		{/if}
	</div>
</div>

<style>
	.roadmap {
		height: 100%;
		overflow: auto;
		color: var(--text-primary);
		overflow-wrap: anywhere;
	}
	.roadmap-content {
		margin-inline: auto;
		max-width: 1140px;
		padding: clamp(16px, 3vw, 40px);
		font-size: 14px;
	}
	.filters {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 8px 20px;
		flex-wrap: wrap;
		margin-bottom: 24px;
	}
	h1 {
		margin: 0 0 4px;
		font-size: 24px;
		letter-spacing: -0.025em;
		font-weight: 650;
	}
	.note {
		color: var(--text-muted);
		font-size: 13px;
	}
	label {
		display: inline-flex;
		align-items: center;
		gap: 8px;
		min-height: 36px;
		cursor: pointer;
		font-size: 13px;
		color: var(--text-secondary);
	}
	input {
		margin: 0;
		accent-color: var(--text-primary);
		width: 16px;
		height: 16px;
		cursor: pointer;
	}
	.milestones {
		list-style: none;
		padding: 0;
		margin: 0;
		border: 1px solid var(--border-panel);
		border-radius: 10px;
		background: var(--bg-panel);
	}
	.index-errors {
		margin: 0 0 20px;
		color: var(--danger);
	}
	summary {
		cursor: pointer;
	}
	.index-errors p {
		font-size: 13px;
	}
	.empty {
		text-align: center;
		margin: 64px 0;
		color: var(--text-muted);
	}
</style>
