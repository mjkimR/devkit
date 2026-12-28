import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/svelte';
import { tick } from 'svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import AreasView from './AreasView.svelte';
import { AreaRequestError, type AreaRollup } from '../../api/repository';
import { testSource } from '../../testing/source';

/**
 * The object `AreaRollupUseCase().execute(root, 'viewer', all_namespaces=True, read_only=True).to_dict()` returns,
 * with opt-in layers `null`.
 */
function rollup(area = 'viewer'): AreaRollup {
	return {
		area,
		summary: {
			caps: 2,
			active: 1,
			planned: 1,
			rules: 17,
			planned_rules: 3,
			partial_rules: 2,
			docs: 1,
			adrs: 1,
			ops: 1,
			blockers: null
		},
		capabilities: [
			{
				id: 'CAP-VIEW-repository-viewer',
				status: 'active',
				path: 'docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md',
				rules: 12,
				planned: 3,
				partial: 2,
				linked: null,
				unlinked: null,
				entrypoints: 4,
				active_work: null
			},
			{
				id: 'CAP-VIEW-later',
				status: 'planned',
				path: 'docs/behavior/capabilities/viewer/CAP-VIEW-later.md',
				rules: 5,
				planned: 0,
				partial: 0,
				linked: null,
				unlinked: null,
				entrypoints: 0,
				active_work: null
			}
		],
		documents: [
			{
				id: 'UC-read-area-status',
				kind: 'usecase',
				status: 'active',
				path: 'docs/behavior/usecases/viewer/UC-read-area-status.md',
				active_work: null
			}
		],
		decisions: [
			{
				id: 'ADR-viewer-area-status-data-path',
				status: 'accepted',
				path: 'docs/direction/decisions/ADR-viewer-area-status-data-path.md',
				traces: 6,
				planned_traces: 1,
				stale_traces: 0
			}
		],
		operations: [
			{
				id: 'OPS-viewer-serve',
				status: 'active',
				path: 'docs/reference/operations/OPS-viewer-serve.md'
			}
		],
		blockers: null,
		notices: []
	} as unknown as AreaRollup;
}

/** An empty-section rollup: the area is carried by historical documents only. */
function historical(area = 'legacy'): AreaRollup {
	return {
		area,
		summary: {
			caps: 0,
			active: 0,
			planned: 0,
			rules: 0,
			planned_rules: 0,
			partial_rules: 0,
			docs: 0,
			adrs: 0,
			ops: 0,
			blockers: null
		},
		capabilities: [],
		documents: [],
		decisions: [],
		operations: [],
		blockers: null,
		notices: []
	} as unknown as AreaRollup;
}

function source(areas = ['legacy', 'viewer']) {
	return testSource({
		areas: vi.fn(async (_signal: AbortSignal) => ({ areas })),
		area: vi.fn(async (name: string, _signal: AbortSignal) =>
			name === 'legacy' ? historical(name) : rollup(name)
		)
	});
}

/** A promise the test settles, with the signal each request received. */
function deferred<T>() {
	let resolve!: (value: T) => void;
	let reject!: (error: unknown) => void;
	const promise = new Promise<T>((yes, no) => {
		resolve = yes;
		reject = no;
	});
	return { promise, resolve, reject };
}

const sectionNames = () =>
	[...document.querySelectorAll('.area-content section')].map((section) =>
		section.getAttribute('aria-label')
	);
const section = (name: string) =>
	document.querySelector<HTMLElement>(`.area-content section[aria-label="${name}"]`)!;
const heading = (name: string) => section(name).querySelector('h2')!.textContent?.trim();
const headers = (name: string) =>
	[...section(name).querySelectorAll('th')].map((cell) => cell.textContent);
const cells = (name: string) =>
	[...section(name).querySelectorAll('tbody tr')].map((row) =>
		[...row.querySelectorAll('td')].map((cell) => cell.textContent)
	);
const selectArea = (name: string) =>
	fireEvent.click(
		within(screen.getByRole('navigation', { name: 'Areas' })).getByRole('button', { name })
	);
const flush = async () => {
	await new Promise((resolve) => setTimeout(resolve, 0));
	await tick();
};

afterEach(() => cleanup());

describe('AreasView area status', { tags: ['CAP-VIEW-repository-viewer#area-view'] }, () => {
	it('lists the areas as secondary navigation and asks for a selection', async () => {
		const repository = source();
		render(AreasView, { source: repository });
		await screen.findByText('Select an area from the list.');
		expect(
			within(screen.getByRole('navigation', { name: 'Areas' }))
				.getAllByRole('button')
				.map((button) => button.textContent)
		).toEqual(['legacy', 'viewer']);
		expect(repository.areas).toHaveBeenCalledTimes(1);
		expect(repository.area).not.toHaveBeenCalled();
	});

	it('says a repository without areas has none', async () => {
		render(AreasView, { source: source([]) });
		await screen.findByText('This repository has no area.');
		expect(screen.queryByText('Select an area from the list.')).toBeNull();
	});

	it('shows the sections in order with the answer counts and values', async () => {
		const repository = source();
		render(AreasView, { source: repository });
		await screen.findByText('Select an area from the list.');
		await selectArea('viewer');
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		expect(sectionNames()).toEqual([
			'Summary',
			'Notices',
			'Capabilities',
			'Other documents',
			'Decisions',
			'Operations guides'
		]);
		const marked = within(screen.getByRole('navigation', { name: 'Areas' })).getByRole('button', {
			name: 'viewer'
		});
		expect(marked.getAttribute('aria-current')).toBe('true');
		expect(
			[...section('Summary').querySelectorAll('.summary-item')].map((item) => [
				item.querySelector('dt')?.textContent,
				item.querySelector('dd')?.textContent
			])
		).toEqual([
			['Capabilities', '2'],
			['Active capabilities', '1'],
			['Planned capabilities', '1'],
			['Rules', '17'],
			['Planned rules', '3'],
			['Partial rules', '2'],
			['Documents', '1'],
			['Decisions', '1'],
			['Operations guides', '1']
		]);
		expect(heading('Notices')).toBe('Notices 0');
		expect(section('Notices').textContent).toContain('None');
		expect(heading('Capabilities')).toBe('Capabilities 2');
		expect(headers('Capabilities')).toEqual([
			'ID',
			'Status',
			'Rules',
			'Planned rules',
			'Partial rules',
			'Entrypoints'
		]);
		expect(cells('Capabilities')).toEqual([
			['CAP-VIEW-repository-viewer', 'active', '12', '3', '2', '4'],
			['CAP-VIEW-later', 'planned', '5', '0', '0', '0']
		]);
		expect(heading('Other documents')).toBe('Other documents 1');
		expect(headers('Other documents')).toEqual(['ID', 'Kind', 'Status']);
		expect(cells('Other documents')).toEqual([['UC-read-area-status', 'usecase', 'active']]);
		expect(heading('Decisions')).toBe('Decisions 1');
		expect(headers('Decisions')).toEqual(['ID', 'Traces', 'Planned traces', 'Stale traces']);
		expect(cells('Decisions')).toEqual([['ADR-viewer-area-status-data-path', '6', '1', '0']]);
		expect(heading('Operations guides')).toBe('Operations guides 1');
		expect(headers('Operations guides')).toEqual(['ID', 'Status']);
		expect(cells('Operations guides')).toEqual([['OPS-viewer-serve', 'active']]);
		expect(screen.queryByText(/only historical ones/)).toBeNull();
	});

	it('takes the summary values and section counts from the answer without counting rows itself', async () => {
		const repository = source();
		const answer = rollup();
		answer.summary.rules = 99;
		answer.summary.caps = 7;
		answer.summary.docs = 5;
		answer.summary.adrs = 4;
		answer.summary.ops = 3;
		repository.area.mockResolvedValue(answer);
		render(AreasView, { source: repository, selected: 'viewer' });
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		const values = [...section('Summary').querySelectorAll('dd')].map((item) => item.textContent);
		expect(values.slice(0, 4)).toEqual(['7', '1', '1', '99']);
		expect(heading('Capabilities')).toBe('Capabilities 7');
		expect(heading('Other documents')).toBe('Other documents 5');
		expect(heading('Decisions')).toBe('Decisions 4');
		expect(heading('Operations guides')).toBe('Operations guides 3');
	});

	it('shows one line per notice', async () => {
		const repository = source();
		const answer = rollup();
		answer.notices = [
			{ code: 'DOCS_EVIDENCE_PARTIAL', message: 'first notice' },
			{ code: 'DOCS_OTHER', message: 'second notice' }
		];
		repository.area.mockResolvedValue(answer);
		render(AreasView, { source: repository, selected: 'viewer' });
		await waitFor(() => expect(heading('Notices')).toBe('Notices 2'));
		expect([...section('Notices').querySelectorAll('li')].map((li) => li.textContent)).toEqual([
			'DOCS_EVIDENCE_PARTIAL first notice',
			'DOCS_OTHER second notice'
		]);
	});

	it('says an all-zero area is carried by historical documents only, every section None', async () => {
		render(AreasView, { source: source(), selected: 'legacy' });
		await screen.findByText('No current document carries this area, only historical ones.');
		for (const name of [
			'Notices',
			'Capabilities',
			'Other documents',
			'Decisions',
			'Operations guides'
		])
			expect(section(name).querySelector('.none')?.textContent).toBe('None');
		expect(heading('Capabilities')).toBe('Capabilities 0');
	});

	it('opens a row by its path', async () => {
		const onOpen = vi.fn();
		render(AreasView, { source: source(), selected: 'viewer', onOpen });
		await fireEvent.click(
			await screen.findByRole('button', { name: 'ADR-viewer-area-status-data-path' })
		);
		await fireEvent.click(screen.getByRole('button', { name: 'UC-read-area-status' }));
		expect(onOpen.mock.calls).toEqual([
			['docs/direction/decisions/ADR-viewer-area-status-data-path.md'],
			['docs/behavior/usecases/viewer/UC-read-area-status.md']
		]);
	});

	it('names an unknown area and offers Refresh', async () => {
		const repository = source();
		repository.area.mockRejectedValue(
			new AreaRequestError(404, 'DOCS_AREA_UNKNOWN', 'no document has the area viewer')
		);
		render(AreasView, { source: repository, selected: 'viewer' });
		const alert = await screen.findByRole('alert');
		expect(alert.textContent).toContain('Unknown area viewer: no document has the area viewer');
		expect(screen.getByRole('button', { name: 'Refresh' })).toBeTruthy();
	});

	it('shows the cause, code and install pointer when the extra is missing', async () => {
		const repository = source();
		repository.areas.mockRejectedValue(
			new AreaRequestError(
				500,
				'VIEWER_AREA_UNAVAILABLE',
				'devkit-docs is not installed (ModuleNotFoundError); install devkit-viewer[docs] or the viewer-docs release variant, see the viewer README'
			)
		);
		render(AreasView, { source: repository });
		const alert = await screen.findByRole('alert');
		expect(alert.textContent).toContain('Area status is unavailable: devkit-docs is not installed');
		expect(alert.textContent).toContain('Code: VIEWER_AREA_UNAVAILABLE');
		expect(alert.textContent).toContain(
			'Install the viewer with the extra devkit-viewer[docs] (release variant viewer-docs); see the viewer README.'
		);
		expect(screen.getByRole('button', { name: 'Refresh' })).toBeTruthy();
	});

	it('shows the cause and code without the install pointer for a refused index', async () => {
		const repository = source();
		repository.area.mockRejectedValue(
			new AreaRequestError(
				500,
				'VIEWER_AREA_UNAVAILABLE',
				'the document index load was refused (DOCS_YAML_MISSING)'
			)
		);
		render(AreasView, { source: repository, selected: 'viewer' });
		const alert = await screen.findByRole('alert');
		expect(alert.textContent).toContain('DOCS_YAML_MISSING');
		expect(alert.textContent).toContain('Code: VIEWER_AREA_UNAVAILABLE');
		expect(alert.textContent).not.toContain('Install the viewer');
	});

	it('hides the previous rollup and Refresh while an area loads', async () => {
		const repository = source();
		render(AreasView, { source: repository, selected: 'viewer' });
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		const pending = deferred<AreaRollup>();
		repository.area.mockReturnValueOnce(pending.promise);
		await selectArea('legacy');
		expect(sectionNames()).toEqual([]);
		expect(screen.getByRole('status').textContent).toContain('Loading area legacy...');
		expect(screen.queryByRole('button', { name: 'Refresh' })).toBeNull();
		pending.resolve(historical());
		await screen.findByText('No current document carries this area, only historical ones.');
		expect(screen.getByRole('button', { name: 'Refresh' })).toBeTruthy();
	});
});

describe(
	'AreasView unrequested layers',
	{ tags: ['CAP-VIEW-repository-viewer#unrequested-layers-hidden'] },
	() => {
		it('shows no opt-in layer and ignores unknown keys at every level', async () => {
			const answer = rollup() as unknown as Record<string, unknown> & AreaRollup;
			answer.blockers = [{ id: 'FB-blocker', kind: 'feedback' }];
			answer.future_layer = { remarks: 'SECRET_TOP' };
			(answer.summary as Record<string, unknown>).blockers = 9871;
			(answer.summary as Record<string, unknown>).later_count = 31337;
			const capability = answer.capabilities[0] as unknown as Record<string, unknown>;
			capability.linked = 8;
			capability.unlinked = 4;
			capability.active_work = [{ id: 'SPEC-active-work-marker' }];
			capability.remarks = 'SECRET_ROW';
			(answer.documents[0] as unknown as Record<string, unknown>).active_work = [
				{ id: 'SPEC-doc-work-marker' }
			];
			(answer.decisions[0] as unknown as Record<string, unknown>).extra = 'SECRET_DECISION';
			const repository = source();
			repository.area.mockResolvedValue(answer);
			render(AreasView, { source: repository, selected: 'viewer' });
			await waitFor(() => expect(sectionNames()).toHaveLength(6));
			const text = document.querySelector('.area-content')!.textContent!;
			for (const absent of [
				'Linked',
				'Unlinked',
				'Active work',
				'Blockers',
				'FB-blocker',
				'SECRET_TOP',
				'SECRET_ROW',
				'SECRET_DECISION',
				'SPEC-active-work-marker',
				'SPEC-doc-work-marker',
				'31337',
				'9871'
			])
				expect(text).not.toContain(absent);
			expect(sectionNames()).toEqual([
				'Summary',
				'Notices',
				'Capabilities',
				'Other documents',
				'Decisions',
				'Operations guides'
			]);
			expect(section('Summary').querySelectorAll('.summary-item')).toHaveLength(9);
			expect(headers('Capabilities')).toHaveLength(6);
			expect(cells('Capabilities')[0]).toEqual([
				'CAP-VIEW-repository-viewer',
				'active',
				'12',
				'3',
				'2',
				'4'
			]);
		});
	}
);

describe('AreasView freshness', { tags: ['CAP-VIEW-repository-viewer#area-freshness'] }, () => {
	it('requests the area again on every selection', async () => {
		const repository = source();
		render(AreasView, { source: repository });
		await screen.findByText('Select an area from the list.');
		await selectArea('viewer');
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		await selectArea('viewer');
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		await selectArea('legacy');
		await screen.findByText('No current document carries this area, only historical ones.');
		await selectArea('viewer');
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		expect(repository.area.mock.calls.map(([name]) => name)).toEqual([
			'viewer',
			'viewer',
			'legacy',
			'viewer'
		]);
		expect(repository.areas).toHaveBeenCalledTimes(1);
	});

	it('requests the list and the selected area again on Refresh', async () => {
		const repository = source();
		render(AreasView, { source: repository, selected: 'viewer' });
		await waitFor(() => expect(sectionNames()).toHaveLength(6));
		const changed = rollup();
		changed.summary.rules = 18;
		repository.area.mockResolvedValueOnce(changed);
		await fireEvent.click(screen.getByRole('button', { name: 'Refresh' }));
		await waitFor(() =>
			expect(section('Summary')?.querySelectorAll('dd')[3]?.textContent).toBe('18')
		);
		expect(repository.areas).toHaveBeenCalledTimes(2);
		expect(repository.area).toHaveBeenCalledTimes(2);
	});

	it('clears a gone area on Refresh and names it', async () => {
		const repository = source();
		repository.area.mockRejectedValueOnce(
			new AreaRequestError(404, 'DOCS_AREA_UNKNOWN', 'no document has the area viewer')
		);
		const selected = { value: 'viewer' };
		render(AreasView, {
			source: repository,
			get selected() {
				return selected.value;
			},
			set selected(value: string) {
				selected.value = value;
			}
		});
		expect((await screen.findByRole('alert')).textContent).toContain('Unknown area viewer');
		repository.areas.mockResolvedValueOnce({ areas: ['legacy'] });
		await fireEvent.click(screen.getByRole('button', { name: 'Refresh' }));
		await screen.findByText('Select an area from the list.');
		expect(screen.getByRole('status').textContent).toContain(
			'The area viewer is gone: no document carries it any more.'
		);
		expect(selected.value).toBe('');
		expect(document.querySelector('.entry.active')).toBeNull();
		expect(repository.area).toHaveBeenCalledTimes(1);
	});
});

describe('AreasView disposal', { tags: ['CAP-VIEW-repository-viewer#area-disposal'] }, () => {
	it('aborts a pending rollup on a repository change and loads the new list', async () => {
		const first = source(['viewer']);
		const pending = deferred<AreaRollup>();
		first.area.mockReturnValueOnce(pending.promise);
		const view = render(AreasView, { source: first, selected: 'viewer' });
		await waitFor(() => expect(first.area).toHaveBeenCalledTimes(1));
		const signal = first.area.mock.calls[0][1];
		const second = source(['docs']);
		await view.rerender({ source: second });
		expect(signal.aborted).toBe(true);
		await screen.findByText('Select an area from the list.');
		pending.resolve(rollup());
		await flush();
		expect(sectionNames()).toEqual([]);
		expect(second.areas).toHaveBeenCalledTimes(1);
		expect(second.area).not.toHaveBeenCalled();
		expect(
			within(screen.getByRole('navigation', { name: 'Areas' }))
				.getAllByRole('button')
				.map((button) => button.textContent)
		).toEqual(['docs']);
	});

	it('aborts a pending list on a repository change and never shows it', async () => {
		const first = source(['stale-area']);
		const pending = deferred<{ areas: string[] }>();
		first.areas.mockReturnValueOnce(pending.promise);
		const view = render(AreasView, { source: first });
		await waitFor(() => expect(first.areas).toHaveBeenCalledTimes(1));
		const signal = first.areas.mock.calls[0][0];
		const second = source(['fresh-area']);
		await view.rerender({ source: second });
		expect(signal.aborted).toBe(true);
		await screen.findByRole('button', { name: 'fresh-area' });
		pending.resolve({ areas: ['stale-area'] });
		await flush();
		expect(screen.queryByRole('button', { name: 'stale-area' })).toBeNull();
	});

	it('aborts pending requests when the view is disposed', async () => {
		const repository = source();
		const pending = deferred<AreaRollup>();
		repository.area.mockReturnValueOnce(pending.promise);
		const view = render(AreasView, { source: repository, selected: 'viewer' });
		await waitFor(() => expect(repository.area).toHaveBeenCalledTimes(1));
		view.unmount();
		expect(repository.area.mock.calls[0][1].aborted).toBe(true);
	});
});
