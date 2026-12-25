import { repositoryImages } from '../../api/artifacts';
import type { FileSource } from '../../api/repository';

type NodeAction = (node: HTMLElement) => { destroy: () => void };

/** Loads the repository images of a rendered article and runs its diagram action, if it has one, as one action. */
// [SHARED: articleAssets topic=viewer summary="Load the images and diagrams of a rendered article as one action"]
// [USE_WHEN: "showing rendered Markdown of the repository in a new view"]
// [NOT_WHEN: "showing a supporting image file by itself"]
export function articleAssets(
	node: HTMLElement,
	context: { source: FileSource | null; branch: string },
	diagrams?: NodeAction
) {
	const images = repositoryImages(node, context),
		rendered = diagrams?.(node);
	return {
		destroy() {
			images.destroy();
			rendered?.destroy();
		}
	};
}
