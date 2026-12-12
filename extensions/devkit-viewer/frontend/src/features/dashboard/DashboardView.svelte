<script lang="ts">
	import { clearRepositoryCache } from '../../api/cache';
	import {
		dashboardSections,
		loadDashboardSection,
		type SectionResult,
		type DashboardSection
	} from './loading';
	import type { RepositoryDataSource } from '../../api/repository';
	import { extractDashboardData, type DashboardData } from './dashboard';

	let {
		source = null,
		repoId = '',
		branch = 'main',
		onNavigate = undefined
	}: {
		source?: RepositoryDataSource | null;
		repoId?: string;
		branch?: string;
		onNavigate?: (
			view: 'files' | 'read' | 'proposals' | 'specs' | 'roadmap',
			path?: string
		) => void;
	} = $props();

	type SectionState = SectionResult & { loading: boolean };
	const emptySection = (): SectionState => ({
		metadata: [],
		documents: [],
		listErrors: [],
		errors: [],
		loading: true
	});
	let sections = $state<Record<DashboardSection, SectionState>>({
		milestones: emptySection(),
		proposals: emptySection(),
		feedback: emptySection()
	});
	let refreshGeneration = $state(0);
	// The count is unknown while a section loads or when its listing failed; failed body reads still count.

	const unknownCount = (section: DashboardSection) =>
		sections[section].loading || sections[section].listErrors.length > 0;
	function sectionData(section: DashboardSection) {
		const state = sections[section];
		const metadata = new Map(state.metadata.map((doc) => [doc.path, doc]));
		// Ordering and membership come from the listing; bodies supply titles and summaries.
		return state.documents.map((doc) => ({
			...doc,
			meta: metadata.get(doc.path)?.meta ?? doc.meta
		}));
	}

	function refresh() {
		if (source) clearRepositoryCache(source);
		refreshGeneration++;
	}
	$effect(() => {
		const repository = source;
		branch;
		refreshGeneration;
		const active = new AbortController();
		for (const section of dashboardSections) {
			sections[section] = { ...emptySection(), loading: Boolean(repository) };
			if (!repository) continue;
			void loadDashboardSection(repository, section, active.signal)
				.then((result) => {
					if (!active.signal.aborted) sections[section] = { ...result, loading: false };
				})
				.catch((error: unknown) => {
					if (active.signal.aborted) return;
					const message = error instanceof Error ? error.message : String(error);
					sections[section] = {
						...emptySection(),
						listErrors: [message],
						errors: [message],
						loading: false
					};
				});
		}
		return () => active.abort();
	});
	const data: DashboardData = $derived(
		extractDashboardData(dashboardSections.flatMap((section) => sections[section].metadata))
	);
	const displayedMilestones = $derived(
		extractDashboardData(sectionData('milestones')).milestones.open
	);
	const displayedProposals = $derived(
		extractDashboardData(sectionData('proposals')).proposals.active
	);

	const displayedFeedback = $derived(extractDashboardData(sectionData('feedback')).feedback.open);

	type Entry = (
		typeof displayedMilestones | typeof displayedProposals | typeof displayedFeedback
	)[number];
	const destinations = {
		milestones: {
			title: 'Open milestones',
			view: 'roadmap',
			action: 'Roadmap',
			empty: 'No open milestones found.'
		},
		proposals: {
			title: 'Active proposals',
			view: 'proposals',
			action: 'Proposals',
			empty: 'No active proposals found.'
		},
		feedback: {
			title: 'Open feedback & blockers',
			view: 'files',
			action: 'Files',
			empty: 'No open feedback items found.'
		}
	} as const;
</script>

{#snippet panel(key: DashboardSection, count: number, entries: Entry[])}
	{@const section = sections[key]}
	{@const destination = destinations[key]}
	<section class={key} aria-labelledby="section-{key}" aria-busy={section.loading}>
		<header class="section-header">
			<h2 id="section-{key}">
				{destination.title} <span class="count">{unknownCount(key) ? '—' : count}</span>
			</h2>
			<button
				class="view-link"
				aria-label="Open {destination.action}"
				onclick={() => onNavigate?.(destination.view)}
			>
				{destination.action}
				<svg
					aria-hidden="true"
					width="15"
					height="15"
					viewBox="0 0 24 24"
					fill="none"
					stroke="currentColor"
					stroke-width="1.8"
					stroke-linecap="round"
					stroke-linejoin="round"
				>
					<path d="M4 12h16m-7-7 7 7-7 7" />
				</svg>
			</button>
		</header>
		{#if section.loading}
			<p class="notice" role="status">Loading {key}…</p>
		{:else if section.errors.length}
			<div class="notice error" role="alert">
				Could not load all {key}. Use Refresh to try again.
				{#each section.errors as error}
					<p>{error}</p>
				{/each}
			</div>
		{:else if entries.length === 0}
			<p class="notice">{destination.empty}</p>
		{/if}
		{#each entries as entry (entry.path)}
			{@const status = 'severity' in entry ? entry.severity : entry.status}
			<article>
				<div class="entry-meta">
					<code>{entry.id}</code>
					<span class="status" data-status={status}>{status}</span>
				</div>
				<h3>
					<button
						class="entry-link"
						onclick={() =>
							onNavigate?.(destination.view, key === 'milestones' ? undefined : entry.path)}
					>
						{entry.title}
					</button>
				</h3>
				<p class="summary">{entry.summary || 'No summary provided.'}</p>
				{#if 'taskKind' in entry}
					<p class="efforts">
						<span>{entry.taskKind}</span>
						<span>Plan: {entry.planningEffort}</span>
						<span>Dev: {entry.devEffort}</span>
					</p>
					<span class="sr-only">Slug: {entry.slug}</span>
				{:else if 'dependsOn' in entry}
					{#if entry.dependsOn.length}
						<p class="detail">Depends on: <code>{entry.dependsOn.join(', ')}</code></p>
					{/if}
				{:else}
					{#if entry.target}
						<p class="detail">Target: <code>{entry.target}</code></p>
					{/if}
					<span class="sr-only"
						>Status: {entry.status}. Category: {entry.category}. Scope: {entry.scope}. Origin: {entry.origin}.</span
					>
				{/if}
				<span class="sr-only">Path: {entry.path}</span>
			</article>
		{/each}
	</section>
{/snippet}

<main class="dashboard-wrapper">
	<div class="dashboard-container">
		<header class="dashboard-header">
			<h1>Dashboard</h1>
			<button class="refresh" onclick={refresh}>
				<svg
					aria-hidden="true"
					width="16"
					height="16"
					viewBox="0 0 24 24"
					fill="none"
					stroke="currentColor"
					stroke-width="1.8"
					stroke-linecap="round"
					stroke-linejoin="round"
				>
					<path d="M3 11a9 9 0 0 1 15.4-5.4L21 8m0-5v5h-5M21 13a9 9 0 0 1-15.4 5.4L3 16m0 5v-5h5" />
				</svg>
				Refresh
			</button>
			<p>Saved files on <code>{branch}</code><span class="sr-only">{' in '}{repoId}</span></p>
		</header>
		<div class="sections">
			{@render panel('milestones', data.milestones.openCount, displayedMilestones)}
			{@render panel('proposals', data.proposals.activeCount, displayedProposals)}
			{@render panel('feedback', data.feedback.openCount, displayedFeedback)}
		</div>
	</div>
</main>

<style>
	.dashboard-wrapper {
		container-type: inline-size;
		flex: 1;
		min-height: 0;
		overflow: auto;
		overflow-wrap: anywhere;
		color: var(--text-primary);
		font-size: 14px;
		line-height: 1.5;
	}

	.dashboard-container {
		--gutter: clamp(16px, 3cqi, 40px);
		--inset: clamp(16px, 2cqi, 20px);
		max-width: 1360px;
		margin-inline: auto;
		padding: var(--gutter) var(--gutter) 48px;
	}

	h1,
	h2,
	h3,
	p {
		margin: 0;
	}

	button {
		padding: 0;
		border: 0;
		background: transparent;
		color: inherit;
		font: inherit;
		text-align: start;
		overflow-wrap: anywhere;
		cursor: pointer;
	}

	button:focus-visible {
		outline: 2px solid var(--text-primary);
		outline-offset: 2px;
	}

	code {
		font-family: var(--mono);
		font-size: 12px;
	}

	.dashboard-header {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto;
		align-items: center;
		gap: 4px 12px;
		margin-bottom: 24px;
	}

	h1 {
		font-size: clamp(24px, 3cqi, 28px);
		line-height: 1.2;
		letter-spacing: -0.03em;
		font-weight: 650;
	}

	.dashboard-header p {
		grid-column: 1/-1;
		color: var(--text-muted);
		font-size: 13px;
	}

	.dashboard-header code {
		color: var(--text-secondary);
	}

	.refresh,
	.view-link {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		min-height: 36px;
		border-radius: 6px;
		font-size: 13px;
		font-weight: 500;
	}

	.refresh {
		padding-inline: 12px;
		background: var(--bg-panel);
		border: 1px solid var(--border-btn);
	}

	.view-link {
		color: var(--text-secondary);
		padding-inline: 8px;
		margin-inline-end: -8px;
	}

	.refresh:hover,
	.view-link:hover {
		background: var(--btn-hover-bg);
	}

	.sections {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		align-items: start;
		gap: 20px;
	}

	@container (min-width: 880px) {
		.sections {
			grid-template-columns: repeat(2, minmax(0, 1fr));
			grid-template-rows: max-content 1fr;
			gap: 24px;
		}

		.proposals {
			grid-column: 2;
			grid-row: 1 / 3;
		}
	}

	section {
		background: var(--bg-panel);
		border: 1px solid var(--border-panel);
		border-radius: 10px;
		overflow: clip;
	}

	.section-header,
	.entry-meta {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 8px 16px;
	}

	.section-header {
		padding: 8px var(--inset);
		flex-wrap: wrap;
	}

	h2 {
		font-size: 16px;
		line-height: 1.4;
		font-weight: 600;
		letter-spacing: -0.015em;
	}

	.count {
		display: inline-block;
		vertical-align: middle;
		margin-inline-start: 4px;
		background: var(--badge-bg);
		color: var(--badge-text);
		border-radius: 6px;
		padding: 0 6px;
		font-size: 12px;
		font-variant-numeric: tabular-nums;
		line-height: 20px;
	}

	article,
	.notice {
		padding: 16px var(--inset);
		border-top: 1px solid var(--border-panel);
	}

	.notice {
		color: var(--text-muted);
	}

	.error {
		color: var(--danger);
	}

	.error p {
		margin-top: 4px;
		font-size: 13px;
	}

	article {
		position: relative;
	}

	article:hover,
	article:focus-within {
		background: var(--tree-hover-bg);
	}

	.entry-meta {
		color: var(--text-muted);
		font-size: 12px;
		line-height: 1.5;
	}

	.status {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		overflow-wrap: normal;
		color: var(--text-secondary);
		text-transform: capitalize;
		font-weight: 500;
	}

	.status::before {
		content: '';
		width: 6px;
		height: 6px;
		flex: none;
		border: 1.5px solid currentColor;
		border-radius: 50%;
	}

	.status[data-status='draft']::before {
		border-style: dashed;
	}

	.status:is([data-status='active'], [data-status='accepted'])::before {
		background: var(--success);
		border-color: var(--success);
	}

	.status:is([data-status='reviewing'], [data-status='critical'], [data-status='blocked']) {
		color: var(--attention);
	}

	h3 {
		margin-block: 6px 4px;
		font-size: 15px;
		line-height: 1.4;
		font-weight: 600;
		letter-spacing: -0.01em;
	}

	.entry-link::after {
		content: '';
		position: absolute;
		inset: 0;
	}

	.entry-link:focus-visible {
		outline: none;
	}

	.entry-link:focus-visible::after {
		outline: 2px solid var(--text-primary);
		outline-offset: -3px;
	}

	.summary {
		display: -webkit-box;
		-webkit-box-orient: vertical;
		-webkit-line-clamp: 2;
		line-clamp: 2;
		overflow: hidden;
		color: var(--text-secondary);
		font-size: 13px;
	}

	.efforts,
	.detail {
		margin-top: 8px;
		color: var(--text-muted);
		font-size: 12px;
	}

	.efforts {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 12px;
	}

	.efforts span:first-child {
		text-transform: capitalize;
	}

	.sr-only {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
		white-space: nowrap;
	}

	@media (pointer: coarse) {
		.view-link,
		.refresh {
			min-height: 44px;
		}
	}
</style>
