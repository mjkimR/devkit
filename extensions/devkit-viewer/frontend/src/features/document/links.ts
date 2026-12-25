/** The rendered links the viewer opens itself: a document or another repository file. */
export const REPOSITORY_LINK = 'a[data-doc-path],a[data-repo-path]';

/** The clicked link `selector` matches, or null when a held modifier key leaves the click to the browser. */
// [SHARED: plainLink topic=viewer summary="Return the clicked link unless a modifier key leaves it to the browser"]
// [USE_WHEN: "handling clicks on links in rendered Markdown"]
// [NOT_WHEN: "handling clicks on a button or on a link of the interface"]
export function plainLink(event: MouseEvent, selector = REPOSITORY_LINK): HTMLAnchorElement | null {
	if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return null;
	return (event.target as Element).closest<HTMLAnchorElement>(selector);
}
