<script lang="ts">
	import { untrack } from 'svelte';
	import {
		AreaRequestError,
		type AreaRollup,
		type RepositoryDataSource
	} from '../../api/repository';

	let {
		source = null,
		branch = 'main',
		selected = $bindable(''),
		onOpen = () => {}
	}: {
		source?: RepositoryDataSource | null;
		branch?: string;
		/** The selected area; the page keeps it so Back to area selects it again. */
		selected?: string;
		/** Opens a row's path in Files. */
		onOpen?: (path: string) => void;
	} = $props();

	type Failure = { message: string; code: string };
	const UNKNOWN = 'DOCS_AREA_UNKNOWN';
	const UNAVAILABLE = 'VIEWER_AREA_UNAVAILABLE';
	const EXTRA = 'devkit-viewer[docs]';

	// Nothing is cached: every selection and Refresh requests the endpoints again.
	let areas = $state.raw<string[] | null>(null);
	let listFailure = $state.raw<Failure | null>(null);
	let rollup = $state.raw<AreaRollup | null>(null);
	let rollupFailure = $state.raw<Failure | null>(null);
	let loading = $state(false);
	let gone = $state('');
	// One request generation at a time; a newer one, a repository change or disposal aborts it.
	let controller: AbortController | null = null;

	function begin(): AbortSignal {
		controller?.abort();
		controller = new AbortController();
		return controller.signal;
	}

	function failure(error: unknown): Failure {
		if (error instanceof AreaRequestError) return { message: error.message, code: error.code };
		return { message: error instanceof Error ? error.message : String(error), code: '' };
	}

	async function loadArea(repository: RepositoryDataSource, name: string, signal: AbortSignal) {
		rollup = null;
		rollupFailure = null;
		loading = true;
		try {
			const answer = await repository.area(name, signal);
			if (!signal.aborted) rollup = answer;
		} catch (error) {
			if (!signal.aborted) rollupFailure = failure(error);
		} finally {
			if (!signal.aborted) loading = false;
		}
	}

	async function refresh() {
		const repository = source;
		if (!repository) return;
		const signal = begin();
		areas = null;
		listFailure = null;
		rollup = null;
		rollupFailure = null;
		gone = '';
		loading = true;
		let listed: string[];
		try {
			listed = (await repository.areas(signal)).areas;
		} catch (error) {
			if (signal.aborted) return;
			listFailure = failure(error);
			loading = false;
			return;
		}
		if (signal.aborted) return;
		areas = listed;
		if (selected && !listed.includes(selected)) {
			gone = selected;
			selected = '';
		}
		if (selected) await loadArea(repository, selected, signal);
		else loading = false;
	}

	function select(name: string) {
		if (!source) return;
		selected = name;
		gone = '';
		void loadArea(source, name, begin());
	}

	let shown: RepositoryDataSource | null | undefined;
	$effect(() => {
		const repository = source;
		branch;
		untrack(() => {
			// A repository change drops the selection; the first load keeps the page's (Back to area).
			if (shown !== undefined && shown !== repository) selected = '';
			shown = repository;
			void refresh();
		});
		return () => controller?.abort();
	});

	const summaryItems = $derived(
		rollup
			? [
					['Capabilities', rollup.summary.caps],
					['Active capabilities', rollup.summary.active],
					['Planned capabilities', rollup.summary.planned],
					['Rules', rollup.summary.rules],
					['Planned rules', rollup.summary.planned_rules],
					['Partial rules', rollup.summary.partial_rules],
					['Documents', rollup.summary.docs],
					['Decisions', rollup.summary.adrs],
					['Operations guides', rollup.summary.ops]
				]
			: []
	);
	const historicalOnly = $derived(
		summaryItems.length > 0 && summaryItems.every(([, value]) => value === 0)
	);
	const status = (value: string | null | undefined) => value ?? '—';
</script>

{#snippet open(id: string, path: string)}
	<button class="id-link" title={path} onclick={() => onOpen(path)}>{id}</button>
{/snippet}

{#snippet failed(problem: Failure)}
	<div class="error-banner" role="alert">
		<p>
			{problem.code === UNAVAILABLE
				? `Area status is unavailable: ${problem.message}`
				: problem.message}
		</p>
		{#if problem.code}<p class="code">Code: <code>{problem.code}</code></p>{/if}
		{#if problem.code === UNAVAILABLE && problem.message.includes(EXTRA)}
			<p>
				Install the viewer with the extra <code>{EXTRA}</code> (release variant
				<code>viewer-docs</code>); see the viewer README.
			</p>
		{/if}
	</div>
{/snippet}

<div class="areas">
	{#if !source}
		<p class="empty">Connect a repository to browse documents.</p>
	{:else}
		<div class="areas-layout" class:browsing={!selected && areas?.length && !gone && !listFailure}>
			<aside class="outline" aria-label="Area list">
				{#if areas}
					<p class="count">{areas.length} areas</p>
					<nav aria-label="Areas">
						{#each areas as name (name)}
							<button
								class="entry"
								class:active={selected === name}
								aria-current={selected === name ? 'true' : undefined}
								onclick={() => select(name)}
								>{name}{#if selected === name}<svg
										width="14"
										height="14"
										viewBox="0 0 24 24"
										stroke="currentColor"
										stroke-width="2"
										fill="none"
										stroke-linecap="round"
										stroke-linejoin="round"
										aria-hidden="true"><path d="m5 12 5 5L20 7" /></svg
									>{/if}</button
							>
						{/each}
					</nav>
				{:else if !listFailure}
					<p class="count">Loading areas...</p>
				{/if}
			</aside>
			<main class="area-content">
				<div class="toolbar">
					<h1>{selected ? `Area ${selected}` : 'Areas'}</h1>
					{#if !loading}
						<button class="nav-btn" onclick={() => void refresh()}
							><svg
								width="14"
								height="14"
								viewBox="0 0 24 24"
								stroke="currentColor"
								stroke-width="1.8"
								fill="none"
								stroke-linecap="round"
								stroke-linejoin="round"
								aria-hidden="true"
								><path
									d="M20 4v6h-6M4 20v-6h6M4 10a8 8 0 0 1 14-4l2 4M20 14a8 8 0 0 1-14 4l-2-4"
								/></svg
							>Refresh</button
						>
					{/if}
				</div>
				{#if loading}
					<p class="progress" role="status">
						{areas ? `Loading area ${selected}...` : 'Loading areas...'}
					</p>
				{:else if listFailure}
					{@render failed(listFailure)}
				{:else if areas && !areas.length}
					<p class="empty">This repository has no area.</p>
				{:else if !selected}
					{#if gone}
						<p class="note" role="status">
							The area <strong>{gone}</strong> is gone: no document carries it any more.
						</p>
					{/if}
					<p class="empty">Select an area from the list.</p>
				{:else if rollupFailure}
					{#if rollupFailure.code === UNKNOWN}
						<div class="error-banner" role="alert">
							<p>Unknown area <strong>{selected}</strong>: {rollupFailure.message}</p>
							<p>Refresh reloads the area list.</p>
						</div>
					{:else}
						{@render failed(rollupFailure)}
					{/if}
				{:else if rollup}
					<section aria-label="Summary">
						<h2>Summary</h2>
						<dl class="summary">
							{#each summaryItems as [label, value] (label)}
								<div class="summary-item">
									<dt>{label}</dt>
									<dd>{value}</dd>
								</div>
							{/each}
						</dl>
						{#if historicalOnly}
							<p class="note">No current document carries this area, only historical ones.</p>
						{/if}
					</section>

					<section aria-label="Notices">
						<h2>Notices <span class="count-badge">{rollup.notices.length}</span></h2>
						{#if rollup.notices.length}
							<ul class="notices">
								{#each rollup.notices as notice, index (index)}
									<li><code>{notice.code}</code> {notice.message}</li>
								{/each}
							</ul>
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Capabilities">
						<h2>Capabilities <span class="count-badge">{rollup.summary.caps}</span></h2>
						{#if rollup.capabilities.length}
							<div class="table-scroll">
								<table>
									<thead>
										<tr>
											<th>ID</th>
											<th>Status</th>
											<th>Rules</th>
											<th>Planned rules</th>
											<th>Partial rules</th>
											<th>Entrypoints</th>
										</tr>
									</thead>
									<tbody>
										{#each rollup.capabilities as row (row.path)}
											<tr>
												<td>{@render open(row.id, row.path)}</td>
												<td>{status(row.status)}</td>
												<td>{row.rules}</td>
												<td>{row.planned}</td>
												<td>{row.partial}</td>
												<td>{row.entrypoints}</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Other documents">
						<h2>Other documents <span class="count-badge">{rollup.summary.docs}</span></h2>
						{#if rollup.documents.length}
							<div class="table-scroll">
								<table>
									<thead>
										<tr>
											<th>ID</th>
											<th>Kind</th>
											<th>Status</th>
										</tr>
									</thead>
									<tbody>
										{#each rollup.documents as row (row.path)}
											<tr>
												<td>{@render open(row.id, row.path)}</td>
												<td>{row.kind}</td>
												<td>{status(row.status)}</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Decisions">
						<h2>Decisions <span class="count-badge">{rollup.summary.adrs}</span></h2>
						{#if rollup.decisions.length}
							<div class="table-scroll">
								<table>
									<thead>
										<tr>
											<th>ID</th>
											<th>Traces</th>
											<th>Planned traces</th>
											<th>Stale traces</th>
										</tr>
									</thead>
									<tbody>
										{#each rollup.decisions as row (row.path)}
											<tr>
												<td>{@render open(row.id, row.path)}</td>
												<td>{row.traces}</td>
												<td>{row.planned_traces}</td>
												<td>{row.stale_traces}</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Operations guides">
						<h2>
							Operations guides <span class="count-badge">{rollup.summary.ops}</span>
						</h2>
						{#if rollup.operations.length}
							<div class="table-scroll">
								<table>
									<thead>
										<tr>
											<th>ID</th>
											<th>Status</th>
										</tr>
									</thead>
									<tbody>
										{#each rollup.operations as row (row.path)}
											<tr>
												<td>{@render open(row.id, row.path)}</td>
												<td>{status(row.status)}</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						{:else}
							<p class="none">None</p>
						{/if}
					</section>
				{/if}
			</main>
		</div>
	{/if}
</div>

<style>
	.areas {
		display: flex;
		flex-direction: column;
		min-height: 0;
		height: 100%;
		color: var(--text-primary);
		font-size: 14px;
		overflow-wrap: anywhere;
	}
	.areas-layout {
		display: grid;
		grid-template-columns: clamp(200px, 18vw, 264px) minmax(0, 1fr);
		flex: 1;
		min-height: 0;
		overflow: hidden;
	}
	.outline {
		overflow: auto;
		padding: 16px 12px;
		background: var(--bg-sidebar);
		border-right: 1px solid var(--border-sidebar);
	}
	.count {
		margin: 4px 10px 12px;
		font-size: 13px;
		font-weight: 500;
		color: var(--text-muted);
	}
	button {
		font: inherit;
		color: var(--text-primary);
		cursor: pointer;
	}
	button:focus-visible {
		outline: 2px solid var(--tree-selected-text);
		outline-offset: 2px;
	}
	.entry {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 8px;
		width: 100%;
		min-height: 36px;
		padding: 8px 10px;
		border: 0;
		border-radius: 6px;
		background: transparent;
		color: var(--text-secondary);
		text-align: left;
		overflow-wrap: anywhere;
	}
	.entry:hover {
		background: var(--tree-hover-bg);
	}
	.entry.active {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
		font-weight: 600;
	}
	.entry svg,
	.nav-btn svg {
		flex-shrink: 0;
	}
	.area-content {
		overflow-y: auto;
		padding: clamp(16px, 3vw, 40px) clamp(16px, 3vw, 40px) 64px;
		font-variant-numeric: tabular-nums;
	}
	.toolbar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		margin-bottom: 24px;
	}
	.toolbar h1 {
		font-size: 24px;
		font-weight: 650;
		letter-spacing: -0.025em;
		margin: 0;
	}
	.nav-btn {
		display: inline-flex;
		align-items: center;
		gap: 8px;
		padding: 0 12px;
		min-height: 34px;
		font-size: 13px;
		font-weight: 500;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-panel);
		color: var(--text-btn);
	}
	.nav-btn:hover {
		background: var(--btn-hover-bg);
	}
	section {
		margin-bottom: 28px;
	}
	h2 {
		display: flex;
		align-items: center;
		gap: 8px;
		font-size: 16px;
		font-weight: 600;
		letter-spacing: -0.01em;
		margin: 0 0 12px;
	}
	.count-badge {
		font-size: 12px;
		line-height: 20px;
		padding: 0 7px;
		border-radius: 6px;
		background: var(--badge-bg);
		color: var(--badge-text);
	}
	.summary {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 0 24px;
		margin: 0;
		padding: 12px 16px;
		border: 1px solid var(--border-panel);
		border-radius: 8px;
		background: var(--bg-panel);
	}
	.summary-item {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 8px;
		padding: 8px 0;
	}
	.summary dt {
		font-size: 13px;
		color: var(--text-muted);
	}
	.summary dd {
		margin: 0;
		font-size: 14px;
		font-weight: 600;
	}
	.table-scroll {
		overflow-x: auto;
		border: 1px solid var(--table-border);
		border-radius: 8px;
		background: var(--bg-panel);
	}
	table {
		width: 100%;
		border-collapse: collapse;
		font-size: 13px;
		line-height: 1.5;
		overflow-wrap: normal;
	}
	th,
	td {
		padding: 10px 12px;
		text-align: left;
	}
	th {
		background: var(--th-bg);
		color: var(--th-text);
		font-size: 12px;
		font-weight: 550;
	}
	td {
		border-top: 1px solid var(--table-border);
		color: var(--text-secondary);
	}
	td:first-child {
		min-width: 10rem;
	}
	tbody tr:hover {
		background: var(--tree-hover-bg);
	}
	.id-link {
		display: block;
		padding: 4px 0;
		border: 0;
		background: none;
		color: var(--link);
		font-family: var(--mono);
		font-size: 12px;
		text-align: left;
		overflow-wrap: anywhere;
		text-decoration: underline;
		text-decoration-color: var(--border-btn);
		text-underline-offset: 3px;
	}
	.id-link:hover {
		text-decoration-color: currentColor;
	}
	.notices {
		margin: 0;
		padding-left: 20px;
		font-size: 13px;
	}
	.none,
	.note,
	.progress,
	.empty {
		color: var(--text-muted);
		font-size: 14px;
	}
	.empty {
		text-align: center;
		margin: 64px 0;
	}
	.error-banner {
		padding: 12px 16px;
		border: 1px solid var(--danger);
		border-radius: 8px;
		background: var(--bg-panel);
		color: var(--danger);
		font-size: 14px;
	}
	.error-banner p {
		margin: 4px 0;
	}
	@media (max-width: 1040px) {
		.summary {
			grid-template-columns: repeat(2, minmax(0, 1fr));
		}
	}
	@media (max-width: 760px) {
		.areas-layout {
			grid-template-columns: minmax(0, 1fr);
			grid-template-rows: auto minmax(0, 1fr);
		}
		.browsing .outline {
			max-height: 60dvh;
		}
		.outline {
			max-height: 25dvh;
			padding: 8px 12px;
			border-right: 0;
			border-bottom: 1px solid var(--border-sidebar);
		}
		.count {
			margin-bottom: 4px;
		}
		nav {
			display: grid;
			grid-template-columns: repeat(auto-fit, minmax(min(132px, 100%), 1fr));
		}
		.entry,
		.nav-btn {
			min-height: 40px;
		}
		.toolbar h1 {
			font-size: 20px;
		}
	}
	@media (max-width: 480px) {
		.summary {
			grid-template-columns: 1fr;
		}
		.summary-item {
			padding: 5px 0;
		}
	}
</style>
