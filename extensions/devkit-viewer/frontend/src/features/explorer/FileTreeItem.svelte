<script lang="ts">
	import type { TreeItem } from '../../api/repository';

	let {
		item,
		isSelected = false,
		onselect
	}: {
		item: TreeItem;
		isSelected?: boolean;
		onselect: (item: TreeItem) => void;
	} = $props();
</script>

<button
	class="tree-node"
	class:selected={isSelected}
	aria-current={isSelected ? 'true' : undefined}
	onclick={() => onselect(item)}
>
	<svg
		width="16"
		height="16"
		viewBox="0 0 24 24"
		stroke="currentColor"
		stroke-width="1.7"
		fill="none"
		stroke-linecap="round"
		stroke-linejoin="round"
		aria-hidden="true"
	>
		{#if item.type === 'tree'}
			<path d="M3 6a2 2 0 0 1 2-2h5l3 3h6a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
		{:else}
			<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8zM14 3v5h5" />
			{#if item.name.endsWith('.md')}<path d="M9 12h6m-6 4h4" />{/if}
		{/if}
	</svg>
	<span class="node-name">{item.name}</span>
</button>

<style>
	.tree-node {
		display: flex;
		align-items: center;
		gap: 8px;
		width: 100%;
		min-height: 34px;
		padding: 6px 8px;
		background: none;
		border: none;
		border-radius: 6px;
		color: var(--text-secondary);
		font: inherit;
		font-size: 13px;
		line-height: 1.4;
		cursor: pointer;
		text-align: left;
	}
	.tree-node:hover {
		background: var(--tree-hover-bg);
		color: var(--text-primary);
	}
	.tree-node.selected {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
		font-weight: 600;
	}
	svg {
		flex-shrink: 0;
		color: var(--text-muted);
	}
	.selected svg {
		color: currentColor;
	}
	.node-name {
		overflow-wrap: anywhere;
	}
	@media (max-width: 760px) {
		.tree-node {
			min-height: 40px;
		}
	}
</style>
