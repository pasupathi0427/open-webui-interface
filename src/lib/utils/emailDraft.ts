// CUSTOM: email draft cards. A reply's ```email block is parsed here and shown by
// EmailDraft.svelte. Everything in the block is untrusted model output: headers are
// treated as plain text, and the mailto link encodes every field separately.

export type EmailDraft = {
	to: string[];
	cc: string[];
	bcc: string[];
	subject: string;
	body: string;
};

const HEADER = /^(to|cc|bcc|subject)\s*:\s*(.*)$/i;
// Control characters (including CR/LF) can never reach a header value or the mailto link.
// eslint-disable-next-line no-control-regex
const CONTROL = /[\u0000-\u001f\u007f]/g;

// Longer mailto links are cut off or refused by some mail apps (Outlook on Windows among them).
export const MAILTO_MAX_LENGTH = 1800;

const cleanHeader = (value: string) => value.replace(CONTROL, ' ').replace(/\s+/g, ' ').trim();

const splitRecipients = (value: string) =>
	cleanHeader(value)
		.split(/[,;]/)
		.map((address) => address.trim())
		.filter(Boolean);

/** Headers (To, Cc, Bcc, Subject) come first, one per line; the body starts after them. */
export const parseEmailDraft = (code: string): EmailDraft => {
	const draft: EmailDraft = { to: [], cc: [], bcc: [], subject: '', body: '' };
	const lines = (code ?? '').replace(/\r\n?/g, '\n').split('\n');

	let index = 0;
	while (index < lines.length && lines[index].trim() === '') index++;

	for (; index < lines.length; index++) {
		const match = lines[index].match(HEADER);
		if (!match) break;
		const key = match[1].toLowerCase();
		if (key === 'subject') draft.subject = cleanHeader(match[2]);
		else draft[key as 'to' | 'cc' | 'bcc'].push(...splitRecipients(match[2]));
	}

	draft.body = lines.slice(index).join('\n').trim();
	return draft;
};

/** Markdown the model may use for emphasis, reduced to plain text for the mail app. */
export const bodyToPlainText = (body: string) =>
	body
		.replace(/\*\*(.+?)\*\*/g, '$1')
		.replace(/__(.+?)__/g, '$1')
		.replace(/^#{1,6}\s+/gm, '')
		.replace(/^(\s*)[-*+]\s+/gm, '$1• ');

const encodeAddresses = (addresses: string[]) =>
	addresses.map((address) => encodeURIComponent(address).replace(/%40/g, '@')).join(',');

/** A mailto: link with each field encoded on its own (RFC 6068), so no field can add another. */
export const buildMailto = (draft: EmailDraft, includeBody = true) => {
	const params: string[] = [];
	if (draft.cc.length) params.push(`cc=${encodeAddresses(draft.cc)}`);
	if (draft.bcc.length) params.push(`bcc=${encodeAddresses(draft.bcc)}`);
	if (draft.subject) params.push(`subject=${encodeURIComponent(draft.subject)}`);
	if (includeBody && draft.body) {
		const body = bodyToPlainText(draft.body).replace(/\n/g, '\r\n');
		params.push(`body=${encodeURIComponent(body)}`);
	}
	return `mailto:${encodeAddresses(draft.to)}${params.length ? `?${params.join('&')}` : ''}`;
};
