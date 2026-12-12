<script lang="ts">
	import Icon from './Icon.svelte';
	const tabs = [
		{ id: 'dashboard', label: 'Dashboard', title: 'Status Dashboard' },
		{ id: 'read', label: 'Read', title: 'Release handbook' },
		{ id: 'proposals', label: 'Proposals', title: 'Proposals' },
		{ id: 'specs', label: 'Specs', title: 'Feature Specs' },
		{ id: 'roadmap', label: 'Roadmap', title: 'Roadmap' },
		{ id: 'areas', label: 'Areas', title: 'Capability areas' },
		{ id: 'files', label: 'Files', title: 'Repository Files' }
	] as const;
	type ViewerView = (typeof tabs)[number]['id'];
	let { view = $bindable<ViewerView>('dashboard') }: { view?: ViewerView } = $props();
	let rail: HTMLElement;
	$effect(() => {
		// Section links on the Dashboard also change the selected view.
		rail
			.querySelector<HTMLElement>(`[data-view="${view}"]`)
			?.scrollIntoView?.({ inline: 'nearest', block: 'nearest' });
	});
</script>

<nav bind:this={rail} class="view-rail view-tabs" aria-label="Views">
	{#each tabs as tab}
		<button
			data-view={tab.id}
			aria-pressed={view === tab.id}
			aria-label={tab.label}
			title={tab.title}
			onclick={() => (view = tab.id)}
		>
			<Icon name={tab.id} />
			{tab.label}
		</button>
	{/each}
</nav>

<style>
	.view-rail {
		display: flex;
		flex-direction: column;
		width: var(--nav-width);
		flex: none;
		background: var(--bg-sidebar);
		border-right: 1px solid var(--border-sidebar);
		padding: 20px 12px;
		gap: 4px;
		box-sizing: border-box;
		overflow: auto;
	}
	button {
		display: flex;
		flex: none;
		align-items: center;
		gap: 12px;
		min-height: 40px;
		padding: 0 12px;
		border-radius: 7px;
		border: 0;
		background: transparent;
		color: var(--text-secondary);
		cursor: pointer;
		font: inherit;
		font-weight: 500;
	}
	button:hover {
		background: var(--tree-hover-bg);
		color: var(--text-primary);
	}
	button[aria-pressed='true'] {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
		font-weight: 650;
	}
	@media (max-width: 920px) {
		.view-rail {
			width: 100%;
			flex-direction: row;
			padding: 6px 8px;
			border-right: 0;
			border-bottom: 1px solid var(--border-sidebar);
			scroll-padding-inline: 8px;
		}
		button {
			gap: 6px;
			font-size: 13px;
			padding-inline: 10px;
		}
	}
</style>
