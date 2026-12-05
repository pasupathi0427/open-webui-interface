<script lang="ts">
	// CUSTOM: card for a reply's ```email block (see $lib/utils/emailDraft). The block is
	// untrusted model output: headers render as plain text, the body through the sanitised
	// markdown renderer with HTML and remote content off, and nothing runs until a click.
	import { getContext } from 'svelte';
	import { toast } from 'svelte-sonner';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';

	import { copyToClipboard } from '$lib/utils';
	import { MAILTO_MAX_LENGTH, buildMailto, parseEmailDraft } from '$lib/utils/emailDraft';

	import Markdown from './Markdown.svelte';
	import Tooltip from '$lib/components/common/Tooltip.svelte';
	import Clipboard from '$lib/components/icons/Clipboard.svelte';
	import Check from '$lib/components/icons/Check.svelte';
	import CodeBracket from '$lib/components/icons/CodeBracket.svelte';

	const i18n = getContext<Writable<i18nType>>('i18n');

	export let id = '';
	export let code = '';
	export let onShowSource = () => {};

	$: draft = parseEmailDraft(code);

	let copied = false;
	let copiedTimer: ReturnType<typeof setTimeout> | null = null;

	const copyBody = async () => {
		if (!(await copyToClipboard(draft.body, null, true))) {
			toast.error($i18n.t('Failed to copy'));
			return;
		}
		copied = true;
		if (copiedTimer) clearTimeout(copiedTimer);
		copiedTimer = setTimeout(() => (copied = false), 1500);
	};

	const openInMailApp = async () => {
		let url = buildMailto(draft);
		if (url.length > MAILTO_MAX_LENGTH) {
			// Too long for a mailto link: open it without the body and put the body on the clipboard.
			url = buildMailto(draft, false);
			if (await copyToClipboard(draft.body, null, true)) {
				toast.info($i18n.t('The email is long, so the body was copied. Paste it into the draft.'));
			}
		}
		window.location.href = url;
	};

	const iconButton =
		'flex size-8 items-center justify-center rounded-lg text-base-600 transition hover:bg-base-100/60 hover:text-base-900 dark:text-base-400 dark:hover:bg-base-0/5 dark:hover:text-base-0';
</script>

<div
	class="my-1 overflow-hidden rounded-2xl border border-base-100/60 bg-base-0 shadow-sm dark:border-base-850/60 dark:bg-base-950"
	dir="ltr"
>
	<div class="flex items-center gap-2 py-1.5 pl-4 pr-1.5">
		<div class="min-w-0 flex-1 truncate text-sm font-medium text-base-600 dark:text-base-400">
			{draft.subject || $i18n.t('Email draft')}
		</div>
		<div class="flex shrink-0 items-center">
			<Tooltip content={$i18n.t('View source')}>
				<button class={iconButton} aria-label={$i18n.t('View source')} on:click={onShowSource}>
					<CodeBracket className="size-4" />
				</button>
			</Tooltip>
			<Tooltip content={copied ? $i18n.t('Copied') : $i18n.t('Copy email body')}>
				<button class={iconButton} aria-label={$i18n.t('Copy email body')} on:click={copyBody}>
					{#if copied}
						<Check className="size-4" />
					{:else}
						<Clipboard className="size-4" />
					{/if}
				</button>
			</Tooltip>
			<Tooltip content={$i18n.t('Open in mail app')}>
				<button
					class={iconButton}
					aria-label={$i18n.t('Open in mail app')}
					on:click={openInMailApp}
				>
					<svg
						aria-hidden="true"
						xmlns="http://www.w3.org/2000/svg"
						fill="none"
						viewBox="0 0 24 24"
						stroke-width="2"
						stroke="currentColor"
						class="size-4"
					>
						<path
							stroke-linecap="round"
							stroke-linejoin="round"
							d="M13.5 6H5.25A2.25 2.25 0 0 0 3 8.25v10.5A2.25 2.25 0 0 0 5.25 21h10.5A2.25 2.25 0 0 0 18 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25"
						/>
					</svg>
				</button>
			</Tooltip>
		</div>
	</div>

	<div class="px-4 text-sm">
		<div
			class="flex gap-2 border-b border-base-100/60 py-2.5 dark:border-base-850/60 {draft.to.length
				? 'text-base-900 dark:text-base-100'
				: 'text-base-400 dark:text-base-500'}"
		>
			<span class="min-w-0 break-words">
				{draft.to.length ? draft.to.join(', ') : $i18n.t('Recipients')}
			</span>
		</div>
		{#if draft.cc.length}
			<div
				class="flex gap-2 border-b border-base-100/60 py-2.5 text-base-900 dark:border-base-850/60 dark:text-base-100"
			>
				<span class="shrink-0 text-base-400 dark:text-base-500">{$i18n.t('Cc')}</span>
				<span class="min-w-0 break-words">{draft.cc.join(', ')}</span>
			</div>
		{/if}
		{#if draft.bcc.length}
			<div
				class="flex gap-2 border-b border-base-100/60 py-2.5 text-base-900 dark:border-base-850/60 dark:text-base-100"
			>
				<span class="shrink-0 text-base-400 dark:text-base-500">{$i18n.t('Bcc')}</span>
				<span class="min-w-0 break-words">{draft.bcc.join(', ')}</span>
			</div>
		{/if}
		<div
			class="border-b border-base-100/60 py-2.5 break-words text-base-900 dark:border-base-850/60 dark:text-base-100 {draft.subject
				? ''
				: 'text-base-400 dark:text-base-500'}"
		>
			{draft.subject || $i18n.t('Subject')}
		</div>
	</div>

	<div class="px-4 py-3 text-sm text-base-900 dark:text-base-100">
		<Markdown
			id={`${id}-email-body`}
			content={draft.body}
			editCodeBlock={false}
			allowEmbeds={false}
			allowHtml={false}
			allowRemoteContent={false}
		/>
	</div>
</div>
