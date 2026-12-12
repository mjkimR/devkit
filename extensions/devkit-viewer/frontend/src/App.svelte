<script lang="ts">
	import Icon from './components/shared/Icon.svelte';
	import SddViewer from './SddViewer.svelte';
	import {
		listRepositories,
		readLocation,
		repositorySource,
		writeLocation,
		type RepositorySummary
	} from './api/local';

	let repos = $state<RepositorySummary[]>([]);
	let repoId = $state('');
	let branch = $state('');
	let error = $state('');
	const requested = readLocation(window.location.hash);

	$effect(() => {
		const controller = new AbortController();
		listRepositories(controller.signal)
			.then((items) => {
				repos = items;
				repoId = items.some((r) => r.id === requested.repo) ? requested.repo : (items[0]?.id ?? '');
			})
			.catch((err) => {
				if (!controller.signal.aborted) error = `Failed to load repositories: ${err.message}`;
			});
		return () => controller.abort();
	});

	$effect(() => {
		branch = repos.find((repo) => repo.id === repoId)?.default_branch ?? '';
	});

	$effect(() => {
		if (repoId) history.replaceState(null, '', writeLocation(repoId));
	});

	const source = $derived(repoId ? repositorySource(repoId) : null);
</script>

<div class="app">
	{#snippet pickerSnippet()}
		<nav class="picker" aria-label="Repository selection">
			<label>
				<Icon name="repository" size={16} />
				<select aria-label="Repository" title={repoId} bind:value={repoId}>
					{#each repos as repo (repo.id)}<option value={repo.id}>{repo.id}</option>{/each}
				</select>
				<Icon name="chevron" size={16} />
			</label>
			{#if branch}
				<div class="branch-tag">
					<Icon name="branch" size={15} />
					<span title={branch}>Branch: {branch}</span>
				</div>
			{/if}
		</nav>
	{/snippet}

	{#if source && branch}
		{#key `${repoId}@${branch}`}
			<SddViewer dataSource={source} {repoId} {branch} picker={pickerSnippet} />
		{/key}
	{:else}
		<header class="loading-header">
			<Icon name="layers" size={24} />devkit
			{#if error}
				<span role="alert">{error}</span>
			{:else}
				<span role="status">Loading repositories…</span>
			{/if}
		</header>
	{/if}
</div>

<style>
	:global(html),
	:global(body),
	:global(#app),
	.app {
		margin: 0;
		height: 100%;
		overflow: hidden;
	}
	:global(body) {
		font-family:
			system-ui,
			-apple-system,
			BlinkMacSystemFont,
			'Segoe UI',
			sans-serif;
		font-size: 14px;
	}
	.picker,
	label,
	.branch-tag {
		display: flex;
		align-items: center;
		min-width: 0;
	}
	.picker {
		gap: 16px;
	}
	label {
		position: relative;
		border-radius: 7px;
		background: var(--bg-btn);
		color: var(--text-secondary);
	}
	label :global(svg) {
		position: absolute;
		left: 10px;
		pointer-events: none;
	}
	label :global(svg:last-child) {
		left: auto;
		right: 8px;
	}
	select {
		min-width: 0;
		max-width: min(32vw, 26rem);
		height: 36px;
		padding: 0 32px 0 34px;
		font: inherit;
		font-size: 13px;
		font-weight: 550;
		color: var(--text-primary);
		background: transparent;
		border: 1px solid var(--border-btn);
		border-radius: inherit;
		cursor: pointer;
		appearance: none;
		text-overflow: ellipsis;
	}
	select:hover {
		border-color: var(--text-muted);
	}
	option {
		background: var(--bg-panel);
		color: var(--text-primary);
	}
	.branch-tag {
		gap: 6px;
		font-size: 12px;
		color: var(--text-muted);
	}
	.branch-tag span {
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.loading-header {
		display: flex;
		align-items: center;
		gap: 10px;
		padding: 18px 22px;
		font-size: 20px;
		font-weight: 700;
		background: #19191b;
		color: #fafafa;
	}
	.loading-header span {
		font-size: 14px;
		font-weight: 400;
		overflow-wrap: anywhere;
	}
	@media (max-width: 680px) {
		.picker {
			flex: 1;
			flex-direction: column;
			align-items: stretch;
			gap: 4px;
		}
		select {
			width: 100%;
			max-width: none;
			height: 34px;
			padding-left: 10px;
		}
		label :global(svg:first-child) {
			display: none;
		}
		.branch-tag {
			padding-inline: 4px;
		}
	}
</style>
