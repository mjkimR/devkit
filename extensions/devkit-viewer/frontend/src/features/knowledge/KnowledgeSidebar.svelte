<script lang="ts">
	import type { RepositoryDocument } from '../../api/documents';

	let {
		view,
		namespace = $bindable('all'),
		namespaces = [],
		query = $bindable(''),
		status = $bindable(''),
		statuses = [],
		priority = $bindable(''),
		size = $bindable(''),
		area = $bindable(''),
		areas = [],
		includeCompleted = $bindable(false),
		entries = [],
		selected = null,
		onSelect
	}: {
		view: 'proposals' | 'specs';
		namespace?: string;
		namespaces?: string[];
		query?: string;
		status?: string;
		statuses?: string[];
		priority?: string;
		size?: string;
		area?: string;
		areas?: string[];
		includeCompleted?: boolean;
		entries?: RepositoryDocument[];
		selected?: RepositoryDocument | null;
		onSelect: (doc: RepositoryDocument) => void;
	} = $props();
</script>

<aside class="outline" aria-label="Bundle list">
	<header>
		<h1>{view === 'proposals' ? 'Proposals' : 'Specs'}</h1>
		<span class="count" role="status"
			>{entries.length} {view === 'proposals' ? 'proposals' : 'specs'}</span
		>
	</header>
	<div class="filters">
		<label>
			Scope
			<select aria-label="Scope" bind:value={namespace}>
				<option value="all">All</option>
				{#each namespaces as name}
					<option value={name}>{name === 'global' ? 'Global' : name + ' + Global'}</option>
				{/each}
			</select>
		</label>
		<label class="search"
			><svg
				aria-hidden="true"
				width="16"
				height="16"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="1.8"
				stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5" /><path d="m16 16 5 5" /></svg
			>
			<input
				type="search"
				aria-label="Search title or ID"
				placeholder="Search title or ID"
				bind:value={query}
			/></label
		>
		<div class="filter-row">
			<select aria-label="Status" bind:value={status}>
				<option value="">All statuses</option>
				{#each statuses as s}
					<option value={s}>{s}</option>
				{/each}
			</select>
			{#if view === 'proposals'}
				<select aria-label="Priority" bind:value={priority}>
					<option value="">All priorities</option>
					{#each ['critical', 'high', 'medium', 'low'] as p}
						<option value={p}>{p}</option>
					{/each}
				</select>
			{/if}
		</div>
		{#if view === 'proposals'}
			<div class="filter-row">
				<select aria-label="Size" bind:value={size}>
					<option value="">All sizes</option>
					{#each ['S', 'M', 'L', 'XL'] as s}
						<option value={s}>{s}</option>
					{/each}
				</select>
				<select aria-label="Target area" bind:value={area}>
					<option value="">All areas</option>
					{#each areas as a}
						<option value={a}>{a}</option>
					{/each}
				</select>
			</div>
		{:else}
			<label class="checkbox-label">
				<input type="checkbox" bind:checked={includeCompleted} /> Include completed
			</label>
		{/if}
	</div>

	{#each entries as doc}
		<button
			class="entry"
			aria-current={selected?.path === doc.path ? 'true' : undefined}
			onclick={() => onSelect(doc)}
		>
			<span class="identity"
				><strong>{doc.title}</strong>{#if doc.meta.id}<code>{doc.meta.id}</code>{/if}</span
			>
			<span class="properties">
				{[doc.meta.priority, doc.meta.size, doc.meta.target_area, doc.meta.milestone]
					.filter(Boolean)
					.join(' · ')}
			</span>
			{#if doc.meta.status}<span class="status">{doc.meta.status}</span>{/if}
		</button>
	{/each}
	{#if !entries.length}
		<p>No matching items found.</p>
		{#if view === 'specs' && !includeCompleted}
			<p class="hint">Select “Include completed” to see finished specs.</p>
		{/if}
	{/if}
</aside>

<style>
	.outline {
		container-type: inline-size;
		min-width: 0;
		overflow: auto;
		padding: 16px;
		background: var(--bg-panel);
		border-right: 1px solid var(--border-panel);
	}
	header {
		display: flex;
		align-items: baseline;
		gap: 12px;
		flex-wrap: wrap;
		margin: 4px 0 16px;
	}
	h1 {
		margin: 0;
		font-size: 18px;
		line-height: 1.3;
		font-weight: 600;
		letter-spacing: -0.02em;
	}
	.count,
	.properties,
	code,
	.hint {
		font-size: 12px;
		color: var(--text-muted);
		line-height: 1.5;
	}
	.count {
		font-variant-numeric: tabular-nums;
	}
	.filters {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		gap: 8px;
		border-bottom: 1px solid var(--border-panel);
		padding-bottom: 16px;
	}
	.filter-row,
	label {
		display: flex;
		min-width: 0;
		align-items: center;
		gap: 8px;
		font-size: 13px;
		color: var(--text-secondary);
	}
	.search {
		position: relative;
	}
	.search svg {
		position: absolute;
		left: 10px;
		color: var(--text-muted);
		pointer-events: none;
	}
	input,
	select,
	button {
		color: var(--text-primary);
		font: inherit;
	}
	button,
	select,
	.checkbox-label {
		cursor: pointer;
	}
	input[type='search'],
	select {
		border-radius: 6px;
		border: 1px solid var(--border-input);
		background: var(--bg-input);
		min-width: 0;
		flex: 1;
		min-height: 36px;
		padding: 6px 8px;
	}
	input[type='search'] {
		padding-left: 32px;
	}
	input::placeholder {
		color: var(--text-muted);
	}
	input[type='checkbox'] {
		width: 16px;
		height: 16px;
		margin: 0;
	}
	.entry {
		display: grid;
		align-items: center;
		gap: 4px 12px;
		grid-template-columns: minmax(0, 1fr) auto;
		width: 100%;
		padding: 16px 8px;
		cursor: pointer;
		text-align: left;
		border: 0;
		border-bottom: 1px solid var(--border-panel);
		background: transparent;
		overflow-wrap: anywhere;
	}
	.entry:hover {
		background: var(--tree-hover-bg);
	}
	.entry[aria-current] {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
	}
	.identity {
		display: grid;
		gap: 4px;
		grid-column: 1/-1;
		min-width: 0;
	}
	strong {
		font-size: 14px;
		line-height: 1.45;
		font-weight: 600;
	}
	code {
		font-family: var(--mono);
	}
	.status {
		font-size: 12px;
		font-weight: 500;
		line-height: 1.5;
		color: var(--badge-text);
		background: var(--badge-bg);
		border-radius: 5px;
		padding: 2px 8px;
		justify-self: end;
		max-width: 100%;
	}
	@container (min-width: 32rem) {
		header {
			margin: 12px 0 20px;
		}
		h1 {
			font-size: 24px;
		}
		.filters {
			grid-template-columns: repeat(2, minmax(0, 1fr));
			gap: 12px;
			padding-bottom: 20px;
		}
		.entry {
			grid-template-columns: minmax(0, 1fr) minmax(0, 32%) auto;
			gap: 16px;
			padding: 16px 12px;
		}
		.identity {
			grid-column: auto;
		}
	}
	@container (min-width: 60rem) {
		.filters {
			grid-template-columns: minmax(0, 1fr) minmax(0, 1.3fr) repeat(2, minmax(0, 1.4fr));
		}
	}
	@media (pointer: coarse) {
		input[type='search'],
		select,
		.checkbox-label {
			min-height: 40px;
		}
	}
</style>
