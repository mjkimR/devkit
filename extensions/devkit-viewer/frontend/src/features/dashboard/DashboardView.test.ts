import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import DashboardView from './DashboardView.svelte';
import type { RepositoryDataSource } from '../../api/repository';
import { testSource } from '../../testing/source';
import { cachedResult, cacheGeneration, cacheResult } from '../../api/cache';

describe('DashboardView', () => {
	afterEach(() => {
		cleanup();
	});

	const bodies: Record<string, string> = {
		'docs/work/roadmap/MS-core.md':
			'---\nid: MS-core\ntitle: Core System\nstatus: active\nsummary: Core system architecture\n---\n# MS-core\nDetailed exit conditions.',
		'docs/work/proposals/PROP-test/proposal.md':
			'---\nid: PROP-test\ntitle: Test Proposal\nstatus: draft\ntask_kind: feature\nplanning_effort: medium\ndev_effort: low\n---\n# PROP-test\nSummary of test proposal.',
		'specs/2026-10/unit-a/feedback/fb-issue.md':
			'---\nid: FB-issue\ntitle: CLI Issue\nstatus: open\nseverity: critical\ntarget: cli.py\n---\n# FB-issue\nContext: CLI argument parsing fails.'
	};
	const sectionOf = (path: string) =>
		path.includes('/roadmap/')
			? 'milestones'
			: path.includes('/proposals/')
				? 'proposals'
				: 'feedback';
	function mockSource() {
		return testSource({
			dashboardList: vi.fn(async (section: string, _signal: AbortSignal) => ({
				items: Object.entries(bodies)
					.filter(([path]) => sectionOf(path) === section)
					.map(([path, content]) => ({
						path,
						encoding: 'utf-8',
						content: content.slice(0, content.indexOf('\n---\n') + 5)
					})),
				errors: [] as string[]
			})),
			blob: vi.fn(async (path: string, _signal: AbortSignal) => ({
				path,
				encoding: 'utf-8',
				content: bodies[path] ?? ''
			}))
		});
	}

	it('groups repository entries by section with branch context and counts', async () => {
		const source = mockSource();
		render(DashboardView, { props: { source, repoId: 'test-repo', branch: 'main' } });

		await waitFor(() => {
			expect(screen.getByText('Core System')).toBeTruthy();
		});

		expect(screen.getByText('Test Proposal')).toBeTruthy();
		await waitFor(() => expect(screen.getByText('CLI Issue')).toBeTruthy());
		expect(screen.getByText('main').parentElement?.textContent).toContain(
			'Saved files on main in test-repo'
		);
		for (const name of [/Open milestones 1/, /Active proposals 1/, /Open feedback & blockers 1/]) {
			expect(
				within(screen.getByRole('region', { name })).getByRole('heading', { level: 3 })
			).toBeTruthy();
		}
		expect(document.querySelector('[aria-label*="AI Assistant"]')).toBeNull();
		expect(document.body.textContent).not.toContain('AI Context and Operating Guidelines');
	});

	it('lists a reviewing proposal as active with its status badge', async () => {
		const source = mockSource();
		const content =
			'---\nid: PROP-rev\ntitle: Reviewing Proposal\nstatus: reviewing\n---\n# PROP-rev\nUnder review.';
		source.dashboardList.mockImplementation(async (section) => ({
			items:
				section === 'proposals'
					? [{ path: 'docs/work/proposals/PROP-rev/proposal.md', encoding: 'utf-8', content }]
					: [],
			errors: []
		}));
		source.blob.mockImplementation(async (path) => ({ path, encoding: 'utf-8', content }));
		render(DashboardView, { props: { source, branch: 'main' } });
		await waitFor(() => expect(screen.getByText('Reviewing Proposal')).toBeTruthy());
		expect(
			within(screen.getByRole('region', { name: /Active proposals 1/ })).getByText('reviewing')
		).toBeTruthy();
	});

	it('calls onNavigate callback when clicking a card or action button', async () => {
		const source = mockSource();
		const onNavigate = vi.fn();
		render(DashboardView, {
			props: { source, repoId: 'test-repo', branch: 'main', onNavigate }
		});

		await waitFor(() => {
			expect(screen.getByText('Core System')).toBeTruthy();
		});

		await fireEvent.click(screen.getByText('Core System'));
		expect(onNavigate).toHaveBeenCalledWith('roadmap', undefined);

		await fireEvent.click(screen.getByRole('button', { name: 'Test Proposal' }));
		expect(onNavigate).toHaveBeenCalledWith(
			'proposals',
			'docs/work/proposals/PROP-test/proposal.md'
		);
	});
	it('publishes fast sections independently, reloads on remount and on Refresh', async () => {
		const source = mockSource();
		const original = source.blob;
		let release!: () => void;
		const slow = new Promise<void>((resolve) => {
			release = resolve;
		});
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => {
			if (args[0].includes('/feedback/')) await slow;
			return original(...args);
		});
		const props = { source, repoId: 'test', branch: 'main' };
		const view = render(DashboardView, { props });
		await waitFor(() => expect(screen.getByText('Core System')).toBeTruthy());
		expect(screen.getByText('Loading feedback…')).toBeTruthy();
		expect(
			screen.getByRole('region', { name: 'Open feedback & blockers —' }).getAttribute('aria-busy')
		).toBe('true');
		expect(screen.queryByText('No open feedback items found.')).toBeNull();
		release();
		await waitFor(() => expect(screen.getByText('CLI Issue')).toBeTruthy());
		const calls = vi.mocked(source.blob).mock.calls.length;
		view.unmount();
		render(DashboardView, { props });
		await waitFor(() => expect(screen.getByText('CLI Issue')).toBeTruthy());
		// The dashboard caches nothing: a new view lists and reads again.
		expect(source.blob).toHaveBeenCalledTimes(calls * 2);
		await fireEvent.click(screen.getByText('Refresh'));
		await waitFor(() => expect(source.blob).toHaveBeenCalledTimes(calls * 3));
		expect(source.dashboardList).toHaveBeenCalledTimes(9);
	});
	it('clears the source caches on Refresh', async () => {
		const source = mockSource();
		render(DashboardView, { props: { source, repoId: 'test', branch: 'main' } });
		await waitFor(() => expect(screen.getByText('CLI Issue')).toBeTruthy());
		cacheResult(
			source,
			'main',
			'documents',
			{ documents: [], errors: [] },
			cacheGeneration(source)
		);
		expect(cachedResult(source, 'main', 'documents')).toBeDefined();
		await fireEvent.click(screen.getByText('Refresh'));
		expect(cachedResult(source, 'main', 'documents')).toBeUndefined();
	});
	it('keeps errors local and ignores the old source after switching', async () => {
		const source = mockSource();
		const original = source.blob;
		let release!: () => void;
		const slow = new Promise<void>((resolve) => {
			release = resolve;
		});
		source.blob = vi.fn(async (...args: Parameters<RepositoryDataSource['blob']>) => {
			if (args[0].includes('/feedback/')) {
				await slow;
				throw new Error('old feedback failure');
			}
			return original(...args);
		});
		const view = render(DashboardView, { props: { source, branch: 'main' } });
		await waitFor(() => expect(screen.getByText('Core System')).toBeTruthy());
		const replacement = mockSource();
		replacement.blob = vi.fn(async () => {
			throw new Error('new source failure');
		});
		await view.rerender({ source: replacement, branch: 'other' });
		await waitFor(() => expect(screen.getAllByRole('alert').length).toBe(3));
		expect(screen.queryByText('Core System')).toBeNull();
		expect(screen.queryByText('No open milestones found.')).toBeNull();
		release();
		await waitFor(() =>
			expect(vi.mocked(source.blob).mock.settledResults.every((r) => r.type !== 'incomplete')).toBe(
				true
			)
		);
		expect(screen.queryByText(/old feedback failure/)).toBeNull();
	});
	it('shows every eligible card without paging and counts a failed read with its path', async () => {
		const entries = Array.from({ length: 15 }, (_, i) => ({
			path: `specs/month/unit/feedback/${String(i).padStart(2, '0')}.md`,
			encoding: 'utf-8',
			content: `---\nid: FB-${String(i).padStart(2, '0')}\ntitle: Issue ${i}\nstatus: open\nseverity: noise\n---\n`
		}));
		const source = mockSource();
		source.dashboardList.mockImplementation(async (section) => ({
			items: section === 'feedback' ? entries : [],
			errors: []
		}));
		source.blob.mockImplementation(async (path) => {
			if (path.endsWith('/07.md')) throw new Error('moved');
			return {
				path,
				encoding: 'utf-8',
				content: entries.find((e) => e.path === path)!.content + 'Summary'
			};
		});
		render(DashboardView, { props: { source, branch: 'main' } });
		const cards = () => screen.getAllByRole('heading', { level: 3, name: /^Issue / });
		await waitFor(() => expect(cards()).toHaveLength(14));
		expect(cards().map((card) => card.textContent)).toEqual(
			Array.from({ length: 15 }, (_, i) => `Issue ${i}`).filter((title) => title !== 'Issue 7')
		);
		expect(source.blob).toHaveBeenCalledTimes(15);
		expect(screen.queryByRole('button', { name: 'Load more' })).toBeNull();
		expect(screen.queryByRole('button', { name: 'Retry' })).toBeNull();
		expect(screen.getByRole('alert').textContent).toContain(
			'specs/month/unit/feedback/07.md: moved'
		);
		expect(screen.getByRole('region', { name: 'Open feedback & blockers 15' })).toBeTruthy();
		await fireEvent.click(screen.getByRole('button', { name: 'Refresh' }));
		await waitFor(() => expect(source.blob).toHaveBeenCalledTimes(30));
		await waitFor(() => expect(cards()).toHaveLength(14));
	});
});
