import { expect, it } from 'vitest';
import { fileLabel, fileRank } from './bundle-files';

it('labels and orders the bundle documents, with other files last', () => {
	const paths = ['specs/a/notes.md', 'reconcile.md', 'tasks.md', 'plan.md', 'target-docs.md'];
	paths.push('spec.md', 'proposal.md');
	expect(paths.sort((a, b) => fileRank(a) - fileRank(b)).map(fileLabel)).toEqual([
		'Proposal',
		'Spec',
		'Target Docs',
		'Plan',
		'Tasks',
		'Reconcile',
		'a/notes.md'
	]);
});
