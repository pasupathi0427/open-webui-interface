import { describe, expect, it } from 'vitest';
import { buildMailto, parseEmailDraft } from './emailDraft';

describe('parseEmailDraft', () => {
	it('reads headers, then the body', () => {
		const draft = parseEmailDraft(
			'To: devops@karix.com; ops@karix.com\nCc: lead@karix.com\nSubject: New AWS VM\n\nHi DevOps Team,\n\n- **CPU:** 8 cores'
		);
		expect(draft.to).toEqual(['devops@karix.com', 'ops@karix.com']);
		expect(draft.cc).toEqual(['lead@karix.com']);
		expect(draft.subject).toBe('New AWS VM');
		expect(draft.body).toBe('Hi DevOps Team,\n\n- **CPU:** 8 cores');
	});

	it('leaves missing headers empty and keeps a body that starts right away', () => {
		const draft = parseEmailDraft('Subject: Hello\nHi team');
		expect(draft.to).toEqual([]);
		expect(draft.subject).toBe('Hello');
		expect(draft.body).toBe('Hi team');
	});

	it('treats a body line that looks like a header as body once the body started', () => {
		const draft = parseEmailDraft('Subject: Hi\n\nTo: whom it may concern');
		expect(draft.to).toEqual([]);
		expect(draft.body).toBe('To: whom it may concern');
	});

	it('handles partial blocks while the reply streams', () => {
		expect(parseEmailDraft('To: a@b.c\nSubj').body).toBe('Subj');
		expect(parseEmailDraft('').subject).toBe('');
	});

	it('strips control characters from headers', () => {
		const draft = parseEmailDraft('Subject: Hi\u0000\u001b there\r\n\r\nBody');
		expect(draft.subject).toBe('Hi there');
		expect(draft.body).toBe('Body');
	});
});

describe('buildMailto', () => {
	it('encodes each field separately', () => {
		const url = buildMailto(
			parseEmailDraft('To: a@karix.com\nSubject: VM & disk?\n\nLine 1\nLine 2')
		);
		expect(url).toBe('mailto:a@karix.com?subject=VM%20%26%20disk%3F&body=Line%201%0D%0ALine%202');
	});

	it('cannot be steered into extra headers or recipients', () => {
		const url = buildMailto(
			parseEmailDraft(
				'To: a@karix.com?bcc=evil@x.com, b@karix.com\nSubject: Hi%0ABcc: evil@x.com&bcc=evil@x.com\n\nBody'
			)
		);
		const parsed = new URL(url);
		expect(parsed.protocol).toBe('mailto:');
		expect(parsed.searchParams.get('bcc')).toBeNull();
		expect(parsed.searchParams.get('subject')).toBe('Hi%0ABcc: evil@x.com&bcc=evil@x.com');
		expect(decodeURIComponent(parsed.pathname)).toBe('a@karix.com?bcc=evil@x.com,b@karix.com');
	});

	it('turns markdown emphasis and bullets into plain text', () => {
		const url = buildMailto(parseEmailDraft('Subject: S\n\n- **CPU:** 8\n## Notes'));
		expect(decodeURIComponent(url.split('body=')[1])).toBe('• CPU: 8\r\nNotes');
	});

	it('can leave the body out', () => {
		expect(buildMailto(parseEmailDraft('To: a@karix.com\n\nLong body'), false)).toBe(
			'mailto:a@karix.com'
		);
	});
});
