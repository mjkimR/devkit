import { cleanup, render } from '@testing-library/svelte';
import { afterEach, describe, expect, it } from 'vitest';
import FrontmatterHeader from './FrontmatterHeader.svelte';

afterEach(cleanup);

describe('FrontmatterHeader status badge', () => {
	it.each([
		['planned', 'status-planned'],
		['active', 'status-active'],
		[' Retired ', 'status-retired']
	])(
		'labels %j with %s',
		{ tags: ['CAP-VIEW-repository-viewer#living-spec-status-labels'] },
		(status, className) => {
			const { container } = render(FrontmatterHeader, {
				frontmatter: { id: 'CAP-A-x', title: 'X', status }
			});
			const badge = container.querySelector('.fm-status-badge');
			expect(badge?.classList.contains(className)).toBe(true);
			expect(badge?.textContent?.trim()).toBe(status.trim());
		}
	);
});
