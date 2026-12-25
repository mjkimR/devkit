import { describe, expect, it } from 'vitest';
import type { RepositoryDocument } from '../../api/documents';
import { extractDashboardData } from './dashboard';

describe('extractDashboardData', () => {
	it('handles empty document list', () => {
		const result = extractDashboardData([]);
		expect(result.milestones.totalCount).toBe(0);
		expect(result.milestones.openCount).toBe(0);
		expect(result.proposals.totalCount).toBe(0);
		expect(result.proposals.activeCount).toBe(0);
		expect(result.feedback.totalCount).toBe(0);
		expect(result.feedback.openCount).toBe(0);
	});

	it('extracts and sorts milestones correctly', () => {
		const docs: RepositoryDocument[] = [
			{
				path: 'docs/work/roadmap/MS-catalog.md',
				meta: { id: 'MS-catalog', status: 'planned', depends_on: ['MS-auth'] },
				body: 'Milestone summary text',
				raw: '',
				title: 'Catalog'
			},
			{
				path: 'docs/work/roadmap/MS-auth.md',
				meta: { id: 'MS-auth', status: 'active', summary: 'Authentication milestone' },
				body: '',
				raw: '',
				title: 'Authentication'
			},
			{
				path: 'docs/work/roadmap/MS-old.md',
				meta: { id: 'MS-old', status: 'done' },
				body: 'Done milestone',
				raw: '',
				title: 'Old'
			}
		];

		const result = extractDashboardData(docs);
		expect(result.milestones.totalCount).toBe(3);
		expect(result.milestones.openCount).toBe(2);
		// Active before planned
		expect(result.milestones.open[0].id).toBe('MS-auth');
		expect(result.milestones.open[0].status).toBe('active');
		expect(result.milestones.open[0].summary).toBe('Authentication milestone');
		expect(result.milestones.open[1].id).toBe('MS-catalog');
		expect(result.milestones.open[1].dependsOn).toEqual(['MS-auth']);
	});

	it('extracts and sorts proposals correctly', () => {
		const docs: RepositoryDocument[] = [
			{
				path: 'docs/work/proposals/PROP-feature-b/proposal.md',
				meta: {
					id: 'PROP-feature-b',
					status: 'draft',
					task_kind: 'feature',
					planning_effort: 'high',
					dev_effort: 'medium'
				},
				body: 'Feature B description',
				raw: '',
				title: 'Feature B'
			},
			{
				path: 'docs/work/proposals/PROP-feature-a/proposal.md',
				meta: {
					id: 'PROP-feature-a',
					status: 'reviewing',
					task_kind: 'refactor',
					summary: 'Feature A under review'
				},
				body: '',
				raw: '',
				title: 'Feature A'
			},
			{
				path: 'docs/work/proposals/PROP-feature-c/proposal.md',
				meta: { id: 'PROP-feature-c', status: 'rejected' },
				body: '',
				raw: '',
				title: 'Feature C'
			}
		];

		const result = extractDashboardData(docs);
		expect(result.proposals.totalCount).toBe(3);
		expect(result.proposals.activeCount).toBe(2);
		// Reviewing before draft
		expect(result.proposals.active[0].id).toBe('PROP-feature-a');
		expect(result.proposals.active[0].status).toBe('reviewing');
		expect(result.proposals.active[0].slug).toBe('feature-a');
		expect(result.proposals.active[1].id).toBe('PROP-feature-b');
		expect(result.proposals.active[1].status).toBe('draft');
	});

	it('extracts and sorts feedback by severity', () => {
		const feedback = (id: string, severity?: string, status = 'open'): RepositoryDocument => ({
			path: `specs/2026-10/unit-1/feedback/${id}.md`,
			meta: severity ? { id, status, severity } : { id, status },
			body: `${id} details`,
			raw: '',
			title: id
		});
		const docs: RepositoryDocument[] = [
			feedback('FB-missing'),
			feedback('FB-noise', 'noise'),
			feedback('FB-workaround', 'workaround'),
			feedback('FB-blocked', 'blocked'),
			feedback('FB-crit', 'critical'),
			feedback('FB-resolved', 'critical', 'resolved')
		];

		const result = extractDashboardData(docs);
		expect(result.feedback.totalCount).toBe(6);
		expect(result.feedback.openCount).toBe(5);
		// critical, blocked, workaround, noise, then a missing severity as unknown
		expect(result.feedback.open.map((f) => [f.id, f.severity])).toEqual([
			['FB-crit', 'critical'],
			['FB-blocked', 'blocked'],
			['FB-workaround', 'workaround'],
			['FB-noise', 'noise'],
			['FB-missing', 'unknown']
		]);
	});
});

it('counts grouped archives as history and skips misplaced files', () => {
	const docs = ['done', 'dropped'].map((status) => ({
		path: `docs/_archive/work/roadmap/MS-${status}.md`,
		meta: { id: `MS-${status}`, status },
		body: '',
		raw: '',
		title: status
	}));
	const result = extractDashboardData(docs);
	expect(result.milestones.totalCount).toBe(2);
	expect(result.milestones.openCount).toBe(0);
	expect(result.milestones.all.map((m) => m.status)).toEqual(['done', 'dropped']);
	expect(
		extractDashboardData([{ ...docs[0], path: 'docs/work/roadmap/_archive/MS-done.md' }]).milestones
			.totalCount
	).toBe(0);
	expect(
		extractDashboardData([{ ...docs[0], path: 'docs/_archive/work/roadmap/year/MS-done.md' }])
			.milestones.totalCount
	).toBe(0);
	expect(
		extractDashboardData([{ ...docs[0], path: 'docs/work/roadmap/_archive/year/MS-done.md' }])
			.milestones.totalCount
	).toBe(0);
});
