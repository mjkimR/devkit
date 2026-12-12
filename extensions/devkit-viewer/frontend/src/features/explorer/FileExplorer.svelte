<script lang="ts">
	import type { TreeItem } from '../../api/repository';
	import FileTree from './FileTree.svelte';

	let {
		treeItems = [],
		currentPath = '',
		currentBlobPath = '',
		loading = false,
		onnavigate,
		onparent
	}: {
		treeItems?: TreeItem[];
		currentPath?: string;
		currentBlobPath?: string;
		loading?: boolean;
		onnavigate: (path: string, isTree: boolean) => void;
		onparent: () => void;
	} = $props();

	let searchQuery = $state('');

	const filteredItems = $derived(
		treeItems.filter(
			(item) => !searchQuery || item.name.toLowerCase().includes(searchQuery.toLowerCase())
		)
	);
</script>

<aside class="sidebar-explorer" aria-label="Explorer">
	<div class="sidebar-header">
		<span class="section-label">Explorer</span>
		{#if currentPath}
			<button class="up-btn" title="Up one level" onclick={onparent}
				><svg
					width="15"
					height="15"
					viewBox="0 0 24 24"
					stroke="currentColor"
					stroke-width="1.8"
					fill="none"
					stroke-linecap="round"
					stroke-linejoin="round"
					aria-hidden="true"><path d="M12 20V4m-7 7 7-7 7 7" /></svg
				> Up</button
			>
		{/if}
	</div>

	<div class="search-box">
		<svg
			width="16"
			height="16"
			viewBox="0 0 24 24"
			stroke="currentColor"
			stroke-width="1.8"
			fill="none"
			stroke-linecap="round"
			aria-hidden="true"><circle cx="10" cy="10" r="6.5" /><path d="m15 15 6 6" /></svg
		>
		<input
			type="search"
			aria-label="Filter files"
			placeholder="Filter files..."
			bind:value={searchQuery}
			class="filter-input"
		/>
	</div>

	<FileTree
		items={filteredItems}
		{currentPath}
		{currentBlobPath}
		{loading}
		onselect={(item) => onnavigate(item.path, item.type === 'tree')}
	/>
</aside>

<style>
	.sidebar-explorer {
		width: clamp(240px, 21vw, 320px);
		background-color: var(--bg-sidebar);
		border-right: 1px solid var(--border-sidebar);
		display: flex;
		flex-direction: column;
		flex-shrink: 0;
		min-height: 0;
	}
	.sidebar-header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 8px;
		padding: 12px 16px 8px;
		min-height: 52px;
	}
	.section-label {
		font-size: 15px;
		font-weight: 600;
		color: var(--text-primary);
	}
	.up-btn {
		display: inline-flex;
		align-items: center;
		gap: 4px;
		min-height: 32px;
		padding: 4px 8px;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-panel);
		font: inherit;
		font-size: 13px;
		color: var(--text-secondary);
		cursor: pointer;
	}
	.up-btn:hover {
		background-color: var(--tree-hover-bg);
		color: var(--text-primary);
	}
	.search-box {
		position: relative;
		padding: 0 12px 12px;
		border-bottom: 1px solid var(--border-sidebar);
	}
	.search-box svg {
		position: absolute;
		inset: 10px auto auto 22px;
		pointer-events: none;
		color: var(--text-muted);
	}
	.filter-input {
		width: 100%;
		height: 36px;
		background-color: var(--bg-input);
		border: 1px solid var(--border-input);
		border-radius: 6px;
		padding: 6px 8px 6px 32px;
		font: inherit;
		font-size: 13px;
		color: var(--text-primary);
	}
	.filter-input::placeholder {
		color: var(--text-muted);
	}
	.filter-input:focus {
		border-color: var(--text-primary);
	}
	@media (max-width: 760px) {
		.sidebar-explorer {
			display: grid;
			grid-template-columns: auto minmax(0, 1fr);
			grid-template-rows: auto minmax(0, 1fr);
			width: 100%;
			height: clamp(112px, 30dvh, 240px);
			border-right: none;
			border-bottom: 1px solid var(--border-sidebar);
		}
		.sidebar-header {
			padding: 8px 0 8px 12px;
			min-height: 0;
			border-bottom: 1px solid var(--border-sidebar);
		}
		.section-label {
			display: none;
		}
		.up-btn {
			min-height: 36px;
		}
		.sidebar-explorer :global(.file-tree) {
			grid-column: 1 / -1;
		}
		.search-box {
			padding: 8px 12px;
		}

		.search-box svg {
			top: 18px;
		}
		.filter-input {
			font-size: 16px;
		}
	}
</style>
