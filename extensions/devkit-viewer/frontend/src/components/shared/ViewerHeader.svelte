<script lang="ts">
	import Icon from './Icon.svelte';
	import type { Snippet } from 'svelte';
	import Breadcrumbs from './Breadcrumbs.svelte';
	import ThemeToggle from './ThemeToggle.svelte';
	import type { RepositoryInfo } from '../../api/repository';

	let {
		repoId = '',
		repoInfo = null,
		branch = 'main',
		view = 'files',
		breadcrumbs = [],
		currentPath = '',
		hasCurrentBlob = false,
		rawMode = $bindable(false),
		theme = 'dark',
		picker = undefined,
		onnavigate,
		ontoggletheme
	}: {
		repoId?: string;
		repoInfo?: RepositoryInfo | null;
		branch?: string;
		view?: string;
		breadcrumbs?: string[];
		currentPath?: string;
		hasCurrentBlob?: boolean;
		rawMode?: boolean;
		theme?: 'dark' | 'light';
		picker?: Snippet;
		onnavigate: (path: string, isTree: boolean) => void;
		ontoggletheme: () => void;
	} = $props();
</script>

<header class="viewer-header">
	<div class="top-bar">
		<div class="brand"><Icon name="layers" size={24} />devkit</div>
		{#if picker}
			{@render picker()}
		{:else}
			<span class="repo-tag">{repoId || repoInfo?.repo_id}</span>
			<span class="branch-tag">Branch: {branch}</span>
		{/if}
		<div class="action-zone"><ThemeToggle {theme} ontoggle={ontoggletheme} /></div>
	</div>
	{#if view === 'files'}
		<div class="path-bar">
			<Breadcrumbs {breadcrumbs} {currentPath} {onnavigate} />
			{#if hasCurrentBlob}
				<button class="mode-toggle-btn" onclick={() => (rawMode = !rawMode)}>
					{rawMode ? 'Preview' : 'Raw'}
				</button>
			{/if}
		</div>
	{/if}
</header>

<style>
	.viewer-header {
		background: var(--bg-header);
		border-bottom: 1px solid var(--border-header);
		flex: none;
	}
	.top-bar,
	.path-bar {
		display: flex;
		align-items: center;
		gap: 16px;
		padding-right: 20px;
	}
	.top-bar {
		min-height: 60px;
	}
	.brand {
		display: flex;
		align-items: center;
		gap: 10px;
		flex: none;
		width: var(--nav-width);
		padding-left: 22px;
		box-sizing: border-box;
		color: var(--text-primary);
		font-weight: 700;
		font-size: 20px;
		letter-spacing: -0.035em;
	}
	.repo-tag,
	.branch-tag {
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.action-zone {
		margin-left: auto;
	}
	.path-bar {
		padding-left: 16px;
		min-height: 44px;
		border-top: 1px solid var(--border-header);
	}
	.mode-toggle-btn {
		margin-left: auto;
		flex: none;
		background: var(--bg-btn);
		border: 1px solid var(--border-btn);
		color: var(--text-btn);
		border-radius: 6px;
		cursor: pointer;
		font: inherit;
		font-size: 13px;
		padding: 6px 12px;
	}
	.mode-toggle-btn:hover {
		background: var(--btn-hover-bg);
	}
	@media (max-width: 920px) {
		.brand {
			width: auto;
			padding-left: 16px;
		}
		.top-bar,
		.path-bar {
			padding-right: 12px;
			gap: 12px;
		}
		.path-bar {
			padding-left: 10px;
		}
	}
	@media (max-width: 600px) {
		.brand {
			font-size: 17px;
			gap: 6px;
			padding-left: 12px;
		}
		.top-bar {
			padding: 6px 8px 6px 0;
			gap: 8px;
			min-height: 52px;
		}
	}
</style>
