/** The documents of a proposal or spec bundle with their labels, in reading order. */
const BUNDLE_FILES = new Map([
	['proposal.md', 'Proposal'],
	['spec.md', 'Spec'],
	['target-docs.md', 'Target Docs'],
	['plan.md', 'Plan'],
	['tasks.md', 'Tasks'],
	['reconcile.md', 'Reconcile']
]);
const ORDER = [...BUNDLE_FILES.keys()];
const fileName = (path: string) => path.split('/').at(-1)!;

/** The label of a bundle document; any other file shows its last two path segments. */
// [SHARED: fileLabel topic=viewer summary="Return the label of a proposal or spec bundle file"]
// [USE_WHEN: "listing the files of a proposal or spec bundle"]
// [NOT_WHEN: "showing the title of a document"]
export const fileLabel = (path: string) =>
	BUNDLE_FILES.get(fileName(path)) ?? path.split('/').slice(-2).join('/');

/** The reading position of a bundle document; any other file comes after them. */
export const fileRank = (path: string) => {
	const index = ORDER.indexOf(fileName(path));
	return index < 0 ? ORDER.length : index;
};
