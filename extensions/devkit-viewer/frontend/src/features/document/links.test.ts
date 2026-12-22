import { afterEach, describe, expect, it } from 'vitest';
import { plainLink } from './links';

afterEach(() => document.body.replaceChildren());

/** The link `plainLink` returns for one click on the element `id` of the page. */
function clicked(id: string, init: MouseEventInit = {}, selector?: string) {
	let link: HTMLAnchorElement | null = null;
	const listen = (event: MouseEvent) => {
		link = plainLink(event, selector);
		event.preventDefault();
	};
	document.body.addEventListener('click', listen);
	document
		.getElementById(id)!
		.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, ...init }));
	document.body.removeEventListener('click', listen);
	return (link as HTMLAnchorElement | null)?.id ?? null;
}

describe('plainLink', () => {
	const page = () => {
		document.body.innerHTML =
			'<a id="doc" data-doc-path="docs/a.md"><code id="inner">A</code></a>' +
			'<a id="file" data-repo-path="docs/a.csv">File</a><a id="other" href="#x">Other</a><p id="text">Text</p>';
	};

	it('returns the repository link around the clicked element', () => {
		page();
		expect(clicked('inner')).toBe('doc');
		expect(clicked('file')).toBe('file');
		expect(clicked('text')).toBeNull();
	});

	it.each(['ctrlKey', 'metaKey', 'shiftKey', 'altKey'])('ignores a click with %s', (key) => {
		page();
		expect(clicked('doc', { [key]: true })).toBeNull();
		expect(clicked('other', { [key]: true }, 'a')).toBeNull();
	});

	it('matches the links of the given selector', () => {
		page();
		expect(clicked('other')).toBeNull();
		expect(clicked('other', {}, 'a')).toBe('other');
	});
});
