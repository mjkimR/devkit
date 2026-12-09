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
		<div class="areas-layout">
			<aside class="outline" aria-label="Area list">
				{#if areas}
					<p class="count">{areas.length} areas</p>
					<nav aria-label="Areas">
						{#each areas as name (name)}
							<button
								class="entry"
								class:active={selected === name}
								aria-current={selected === name ? 'true' : undefined}
								onclick={() => select(name)}>{name}</button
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
						<button class="nav-btn" onclick={() => void refresh()}>Refresh</button>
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
						<h2>Capabilities <span class="count-badge">{rollup.capabilities.length}</span></h2>
						{#if rollup.capabilities.length}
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
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Other documents">
						<h2>Other documents <span class="count-badge">{rollup.documents.length}</span></h2>
						{#if rollup.documents.length}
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
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Decisions">
						<h2>Decisions <span class="count-badge">{rollup.decisions.length}</span></h2>
						{#if rollup.decisions.length}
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
						{:else}
							<p class="none">None</p>
						{/if}
					</section>

					<section aria-label="Operations guides">
						<h2>
							Operations guides <span class="count-badge">{rollup.operations.length}</span>
						</h2>
						{#if rollup.operations.length}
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
	}

	.areas-layout {
		display: grid;
		grid-template-columns: 240px minmax(0, 1fr);
		flex: 1;
		min-height: 0;
		height: 100%;
		overflow: hidden;
	}

	.outline {
		overflow: auto;
		padding: 16px;
		border-right: 1px solid var(--border-panel);
	}

	.count {
		font-size: 12px;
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
		display: block;
		width: 100%;
		margin: 3px 0;
		padding: 8px 10px;
		border: 0;
		border-radius: 6px;
		background: transparent;
		text-align: left;
		overflow-wrap: anywhere;
	}

	.entry:hover,
	.entry.active {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
	}

	.entry.active {
		font-weight: 600;
	}

	.area-content {
		overflow-y: auto;
		padding: 24px clamp(16px, 4vw, 64px) 80px;
	}

	.toolbar {
		display: flex;
		align-items: center;
		gap: 12px;
		margin-bottom: 16px;
	}

	.toolbar h1 {
		font-size: 20px;
		margin: 0;
		overflow-wrap: anywhere;
	}

	.nav-btn {
		padding: 6px 12px;
		font-size: 12px;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-btn);
		color: var(--text-btn);
	}

	.nav-btn:hover {
		background: var(--btn-hover-bg);
	}

	section {
		margin-bottom: 24px;
	}

	h2 {
		display: flex;
		align-items: center;
		gap: 8px;
		font-size: 15px;
		margin: 0 0 8px;
	}

	.count-badge {
		font-size: 11px;
		padding: 1px 8px;
		border-radius: 999px;
		background: var(--badge-bg);
		color: var(--badge-text);
	}

	.summary {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
		gap: 8px;
		margin: 0;
	}

	.summary-item {
		padding: 8px 12px;
		border: 1px solid var(--border-panel);
		border-radius: 6px;
		background: var(--bg-panel);
	}

	.summary dt {
		font-size: 12px;
		color: var(--text-muted);
	}

	.summary dd {
		margin: 2px 0 0;
		font-size: 18px;
		font-weight: 600;
	}

	table {
		width: 100%;
		border-collapse: collapse;
		font-size: 13px;
	}

	th,
	td {
		padding: 6px 10px;
		border: 1px solid var(--table-border);
		text-align: left;
	}

	th {
		background: var(--th-bg);
		color: var(--th-text);
	}

	.id-link {
		padding: 0;
		border: 0;
		background: none;
		color: var(--tree-selected-text);
		text-align: left;
		overflow-wrap: anywhere;
	}

	.id-link:hover {
		text-decoration: underline;
	}

	.notices {
		margin: 0;
		padding-left: 20px;
		font-size: 13px;
	}

	.none,
	.note,
	.progress {
		color: var(--text-muted);
		font-size: 13px;
	}

	.empty {
		text-align: center;
		margin: 80px 0;
		color: var(--text-muted);
	}

	.error-banner {
		padding: 12px 16px;
		border-radius: 6px;
		background-color: #7f1d1d;
		color: #fecaca;
		font-size: 13px;
		overflow-wrap: anywhere;
	}

	.error-banner p {
		margin: 4px 0;
	}

	@media (max-width: 520px) {
		.areas-layout {
			grid-template-columns: 1fr;
			grid-template-rows: 180px minmax(0, 1fr);
		}
	}
</style>
