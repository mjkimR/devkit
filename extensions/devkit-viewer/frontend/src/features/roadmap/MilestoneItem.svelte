<script lang="ts">
	import type { Milestone } from '../../api/roadmap';

	let {
		milestone,
		onOpen
	}: {
		milestone: Milestone;
		onOpen: (path: string) => void;
	} = $props();
</script>

<li class="milestone">
	<header>
		<div>
			<h2>{milestone.title}</h2>
			<div class="info">
				<span class="id">{milestone.id}</span>
				<span class="status status-{milestone.status}">{milestone.status}</span>
				{#if milestone.ready}
					<span class="readiness ready">Ready</span>
				{:else}
					{#if milestone.waitingFor.length}
						<span class="readiness waiting">Blocked by: {milestone.waitingFor.join(', ')}</span>
					{/if}
					{#if milestone.unknown.length}
						<span class="readiness unknown"
							>Unknown dependencies: {milestone.unknown.join(', ')}</span
						>
					{/if}
				{/if}
			</div>
		</div>
		<button class="raw" onclick={() => onOpen(milestone.path)}
			><svg
				width="14"
				height="14"
				viewBox="0 0 24 24"
				stroke="currentColor"
				stroke-width="1.8"
				fill="none"
				stroke-linecap="round"
				stroke-linejoin="round"
				aria-hidden="true"><path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16" /></svg
			>View raw</button
		>
	</header>
	{#if milestone.members.length}
		<ul class="members">
			{#each milestone.members as member (member.id)}
				<li>
					<span class="settled" class:done={member.settled}>
						{member.settled ? 'Settled' : 'In progress'}
					</span>
					<button class="title" onclick={() => onOpen(member.path)}>{member.title}</button>
					<span class="meta">{member.id} · {member.status}</span>
				</li>
			{/each}
		</ul>
	{:else}
		<p class="empty-members">No members</p>
	{/if}
</li>

<style>
	.milestone {
		padding: 20px 24px;
	}
	.milestone:not(:first-child) {
		border-top: 1px solid var(--border-panel);
	}
	header {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto;
		gap: 8px 20px;
		align-items: start;
	}
	h2 {
		font-size: 16px;
		font-weight: 600;
		line-height: 1.4;
		letter-spacing: -0.012em;
		margin: 0;
	}
	.info {
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		gap: 6px 12px;
		margin-top: 8px;
		font-size: 12px;
		line-height: 1.5;
		color: var(--text-muted);
	}
	.id,
	.meta {
		font-family: var(--mono);
		font-size: 12px;
	}
	.status {
		color: var(--badge-text);
		background: var(--badge-bg);
		padding: 1px 7px;
		border-radius: 5px;
		text-transform: capitalize;
		font-weight: 500;
	}
	.readiness.ready,
	.status-done,
	.settled.done {
		color: var(--success);
	}
	.readiness.waiting,
	.readiness.unknown {
		color: var(--attention);
	}
	.readiness.ready,
	.settled {
		display: inline-flex;
		align-items: center;
		gap: 6px;
	}
	.readiness.ready::before,
	.settled::before {
		content: '';
		width: 6px;
		height: 6px;
		background: currentColor;
		border-radius: 50%;
	}
	button {
		cursor: pointer;
		font: inherit;
		color: var(--text-primary);
		background: none;
	}
	.raw {
		display: inline-flex;
		gap: 6px;
		align-items: center;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		padding: 0 10px;
		min-height: 32px;
		font-size: 12px;
		font-weight: 500;
		white-space: nowrap;
	}
	.raw:hover {
		background: var(--btn-hover-bg);
	}
	.members {
		list-style: none;
		padding: 0;
		margin: 16px 0 0;
	}
	.members li {
		display: grid;
		align-items: center;
		grid-template-columns: minmax(0, 1fr) auto;
		gap: 2px 12px;
		border-top: 1px solid var(--border-panel);
		padding: 12px 0;
		color: var(--text-muted);
		font-size: 12px;
	}
	.members li:last-child {
		padding-bottom: 0;
	}
	.settled {
		grid-column: 2;
		grid-row: 1 / span 2;
	}
	.title {
		font-size: 14px;
		font-weight: 500;
		text-align: left;
		border: 0;
		padding: 4px 0;
		overflow-wrap: anywhere;
	}
	.title:hover {
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.empty-members {
		color: var(--text-muted);
		font-size: 13px;
		margin: 12px 0 0;
	}
	@media (max-width: 600px) {
		.milestone {
			padding: 16px;
		}
		header {
			display: flex;
			flex-wrap: wrap;
			justify-content: space-between;
			align-items: center;
		}
		h2 {
			font-size: 15px;
		}
		.raw {
			min-height: 36px;
		}
		.empty-members {
			margin-top: 8px;
		}
		.members li {
			display: flex;
			flex-direction: column;
			align-items: flex-start;
			gap: 4px;
		}
	}
</style>
