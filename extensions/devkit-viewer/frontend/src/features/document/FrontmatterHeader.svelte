<script lang="ts">
	import type { Frontmatter } from '../../api/frontmatter';

	let { frontmatter, titleInBody = false }: { frontmatter: Frontmatter; titleInBody?: boolean } =
		$props();
	const statusClass = $derived(
		typeof frontmatter.status === 'string' ? frontmatter.status.trim().toLowerCase() : ''
	);
</script>

<div class="frontmatter-panel">
	<div class="fm-header">
		{#if frontmatter.id}
			<span class="fm-id-badge">{frontmatter.id}</span>
		{/if}
		{#if frontmatter.status}
			<span class="fm-status-badge status-{statusClass}">
				{frontmatter.status}
			</span>
		{/if}
		{#if frontmatter.priority}
			<span class="fm-badge priority-{frontmatter.priority}">
				{frontmatter.priority}
			</span>
		{/if}
		{#if frontmatter.milestone}
			<span class="fm-badge milestone">
				Milestone: {frontmatter.milestone}
			</span>
		{/if}
		{#if frontmatter.target_area}
			<span class="fm-badge area">
				Area: {frontmatter.target_area}
			</span>
		{/if}
	</div>
	{#if frontmatter.title && !titleInBody}
		<h1 class="document-title">{frontmatter.title}</h1>
	{/if}
</div>

<style>
	.frontmatter-panel {
		padding-bottom: 16px;
		border-bottom: 1px solid var(--border-panel);
		margin-bottom: 24px;
		overflow-wrap: anywhere;
	}
	.fm-header {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 8px;
	}
	.fm-id-badge {
		font: 12px/1.5 var(--mono);
		color: var(--text-secondary);
	}
	.fm-badge,
	.fm-status-badge {
		padding: 3px 8px;
		border-radius: 5px;
		background: var(--badge-bg);
		color: var(--badge-text);
		font-size: 12px;
	}
	.fm-status-badge {
		font-weight: 600;
	}
	.fm-status-badge:is(.status-active, .status-accepted, .status-done) {
		color: var(--success);
		background: color-mix(in srgb, var(--success) 8%, var(--bg-panel));
	}
	.fm-status-badge.status-retired {
		text-decoration: line-through;
	}
	.document-title {
		font-size: 20px;
		line-height: 1.35;
		font-weight: 600;
		color: var(--text-primary);
		margin: 12px 0 0;
		letter-spacing: -0.02em;
		text-wrap: balance;
	}
</style>
