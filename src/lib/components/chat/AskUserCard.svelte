<script lang="ts">
	// CUSTOM: "Island" ask dialog — a centred dialog over the dimmed chat pane (messages + composer),
	// with a dot progress indicator. It replaces the card docked above the input; the composer is
	// locked by MessageInput while it is open. Same props and confirm/cancel events as before.
	import { createEventDispatcher, getContext, onDestroy, onMount, tick } from 'svelte';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';
	import { mobile, settings } from '$lib/stores';

	const i18n: Writable<i18nType> = getContext('i18n');
	const dispatch = createEventDispatcher();

	type AskUserOption = {
		label: string;
		description: string;
	};

	type AskUserQuestion = {
		id: string;
		header: string;
		question: string;
		options: AskUserOption[];
		allow_other?: boolean;
	};

	type DraftAnswer =
		| {
				type: 'option';
				option_index: number;
				label: string;
				description: string;
		  }
		| {
				type: 'other';
				text: string;
		  };

	export let show = false;
	export let questions: AskUserQuestion[] = [];
	export let allowOther = true;
	export let timeoutMs: number | null = null;
	export let modelName = '';

	let answers: Record<string, DraftAnswer> = {};
	let questionIndex = 0;
	let hint = '';
	let wasOpen = false;
	let timeoutHandle: ReturnType<typeof setTimeout> | null = null;
	let advanceHandle: ReturnType<typeof setTimeout> | null = null;

	// The dialog is moved to <body> and laid over the chat pane it belongs to (not the sidebar).
	let anchor: HTMLElement;
	let overlay: HTMLElement;
	let dialog: HTMLElement;
	let pane: HTMLElement | null = null;
	let rect = { top: 0, left: 0, width: 0, height: 0 };
	let resizeObserver: ResizeObserver | null = null;

	const place = () => {
		const box = (pane ?? document.documentElement).getBoundingClientRect();
		rect = { top: box.top, left: box.left, width: box.width, height: box.height };
	};

	const clearTimers = () => {
		if (timeoutHandle) clearTimeout(timeoutHandle);
		if (advanceHandle) clearTimeout(advanceHandle);
		timeoutHandle = advanceHandle = null;
	};

	const cancel = () => {
		clearTimers();
		show = false;
		dispatch('cancel');
	};

	$: if (show && !wasOpen) {
		answers = {};
		questionIndex = 0;
		hint = '';
		wasOpen = true;
		clearTimers();
		if (typeof timeoutMs === 'number' && timeoutMs > 0) {
			timeoutHandle = setTimeout(cancel, timeoutMs);
		}
		tick().then(() => dialog?.focus({ preventScroll: true }));
	}

	$: if (!show && wasOpen) {
		clearTimers();
		wasOpen = false;
	}

	onMount(() => {
		pane = anchor?.closest('[data-chat]') as HTMLElement | null;
		document.body.appendChild(overlay);
		place();
		resizeObserver = new ResizeObserver(place);
		if (pane) resizeObserver.observe(pane);
		window.addEventListener('resize', place);
	});

	onDestroy(() => {
		clearTimers();
		resizeObserver?.disconnect();
		window.removeEventListener('resize', place);
		overlay?.remove();
	});

	const questionAllowsOther = (q: AskUserQuestion) => q.allow_other ?? allowOther;
	const hasOptions = (q: AskUserQuestion) => (q?.options ?? []).length > 0;
	// Pills only when every answer is short and has no description; otherwise a list of rows.
	// Some models put a generic word in the label ("Recommended", "Alternative", "Option 2") and the
	// real answer in the description; show the description as the answer then (display only — the
	// answer sent back keeps the model's own label and description).
	const GENERIC_LABEL =
		/^(recommended|alternative|alternate|other|option|choice|answer)(\s*[#(]?\s*[0-9a-z]?\)?)?$/i;
	const shown = (option: AskUserOption) =>
		GENERIC_LABEL.test((option.label ?? '').trim()) && option.description?.trim()
			? { label: option.description.trim(), detail: '' }
			: { label: option.label, detail: option.description };

	const isCompact = (q: AskUserQuestion) =>
		(q?.options ?? []).every((o) => !o.description?.trim() && (o.label ?? '').length <= 24);

	$: question = questions[questionIndex];
	$: last = questionIndex >= questions.length - 1;

	const answered = (q: AskUserQuestion, all = answers) => {
		const a = all[q?.id];
		return a?.type === 'option' || (a?.type === 'other' && a.text.trim() !== '');
	};

	const answerLabel = (q: AskUserQuestion, all = answers) => {
		const a = all[q.id];
		if (a?.type === 'option') return a.label;
		if (a?.type === 'other' && a.text.trim()) return a.text.trim();
		return '';
	};

	const go = (index: number) => {
		if (advanceHandle) clearTimeout(advanceHandle);
		hint = '';
		questionIndex = Math.max(0, Math.min(questions.length - 1, index));
	};

	const submit = () => {
		const given = questions.filter((q) => answered(q));
		if (given.length === 0) {
			hint = $i18n.t('Answer at least one, or close.');
			return;
		}
		const normalized: Record<string, DraftAnswer> = {};
		for (const q of given) {
			const a = answers[q.id];
			normalized[q.id] = a.type === 'option' ? a : { type: 'other', text: a.text.trim() };
		}
		clearTimers();
		show = false;
		dispatch('confirm', { status: 'answered', answers: normalized });
	};

	const next = () => {
		if (!question) return;
		if (!answered(question)) {
			hint = hasOptions(question)
				? $i18n.t('Pick one, type your own, or skip.')
				: $i18n.t('Type your answer, or skip.');
			return;
		}
		last ? submit() : go(questionIndex + 1);
	};

	const skip = () => (last ? submit() : go(questionIndex + 1));

	const pick = (index: number) => {
		const q = question;
		const option = q?.options?.[index];
		if (!q || !option) return;
		answers = {
			...answers,
			[q.id]: {
				type: 'option',
				option_index: index,
				label: option.label,
				description: option.description
			}
		};
		hint = '';
		try {
			navigator.vibrate?.(6);
		} catch {
			// not supported
		}
		if (!last) {
			if (advanceHandle) clearTimeout(advanceHandle);
			advanceHandle = setTimeout(() => go(questionIndex + 1), 250);
		}
	};

	const setOther = (text: string) => {
		const q = question;
		if (!q) return;
		const existing = answers[q.id];
		// Typing your own replaces a picked option; clearing it keeps the picked option.
		if (text.trim() === '' && existing?.type === 'option') return;
		answers = { ...answers, [q.id]: { type: 'other', text } };
		hint = '';
	};

	$: otherText =
		question && answers[question.id]?.type === 'other' ? (answers[question.id] as any).text : '';
	$: picked =
		question && answers[question.id]?.type === 'option'
			? (answers[question.id] as any).option_index
			: -1;

	const inField = (target: EventTarget | null) =>
		target instanceof HTMLElement && !!target.closest('input, textarea, [contenteditable="true"]');

	const keydown = (event: KeyboardEvent) => {
		if (!show) return;
		if (event.isComposing || event.keyCode === 229) return; // IME composition (upstream #35295)
		if (event.key === 'Escape') {
			event.preventDefault();
			event.stopPropagation();
			cancel();
			return;
		}
		if (event.key === 'Enter') {
			if (event.target instanceof HTMLButtonElement) return; // the button's own click
			if (event.shiftKey && event.target instanceof HTMLTextAreaElement) return; // new line
			event.preventDefault();
			next();
			return;
		}
		if (inField(event.target) || event.metaKey || event.ctrlKey || event.altKey) return;
		if (event.key === 'ArrowLeft') {
			event.preventDefault();
			if (questionIndex > 0) go(questionIndex - 1);
			return;
		}
		if (
			/^[1-9]$/.test(event.key) &&
			question &&
			Number(event.key) <= (question.options ?? []).length
		) {
			event.preventDefault();
			pick(Number(event.key) - 1);
		}
	};
</script>

<svelte:window on:keydown|capture={keydown} />

<span bind:this={anchor} class="hidden" aria-hidden="true"></span>

<div
	bind:this={overlay}
	class="ask-island-layer"
	style:display={show ? undefined : 'none'}
	style:top="{rect.top}px"
	style:left="{rect.left}px"
	style:width="{rect.width}px"
	style:height="{rect.height}px"
>
	<div class="scrim"></div>
	<div class="layer">
		{#if show && question}
			<div
				bind:this={dialog}
				class="isl"
				class:touch={$mobile}
				role="dialog"
				aria-modal="true"
				aria-labelledby="ask-island-q"
				tabindex="-1"
				dir={$settings?.chatDirection ?? 'auto'}
			>
				<div class="i-top">
					<span class="mdot" aria-hidden="true"></span>
					<b>{modelName || $i18n.t('Assistant')}</b>
					{#if questions.length > 1}
						<span class="i-st">
							{#each questions as q, k (q.id)}
								<button
									type="button"
									class="i-s"
									class:dn={answered(q, answers)}
									class:on={k === questionIndex}
									aria-label={q.header}
									aria-current={k === questionIndex ? 'step' : undefined}
									on:click={() => go(k)}
								>
									<span class="tip"
										><b>{q.header}</b>{k === questionIndex
											? $i18n.t('Answering now')
											: answerLabel(q, answers) || $i18n.t('Not yet')}</span
									>
								</button>
							{/each}
						</span>
					{:else}
						<span class="i-st"></span>
					{/if}
					<button type="button" class="x" aria-label={$i18n.t('Close')} on:click={cancel}>
						<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2L2 12" /></svg>
					</button>
				</div>

				{#key question.id}
					<div class="i-bd">
						{#if question.header && question.header !== question.question}
							<div class="i-h">{question.header}</div>
						{/if}
						<h2 class="i-q" id="ask-island-q">{question.question}</h2>

						{#if hasOptions(question)}
							{@const compact = isCompact(question)}
							<!-- Short answers as pills (the design); answers with a description or long
							     labels as a list of full-width rows, so nothing wraps inside a pill. -->
							<div
								class="i-ops"
								class:list={!compact}
								role="radiogroup"
								aria-labelledby="ask-island-q"
							>
								{#each question.options as option, j}
									{@const view = shown(option)}
									<button
										type="button"
										class={compact ? 'pl' : 'opt'}
										class:on={picked === j}
										role="radio"
										aria-checked={picked === j}
										on:click={() => pick(j)}
									>
										{#if j < 9}<kbd>{j + 1}</kbd>{:else}<span></span>{/if}
										<span class="o-txt">
											<span class="o-l">{view.label}</span>
											{#if view.detail}<small>{view.detail}</small>{/if}
										</span>
										{#if j === 0}<span class="rec">{$i18n.t('Recommended')}</span>{/if}
									</button>
								{/each}
							</div>
						{:else}
							<div class="i-txt">
								<textarea
									class="txa"
									placeholder={$i18n.t('Type your answer')}
									aria-label={question.question}
									value={otherText}
									on:input={(e) => setOther(e.currentTarget.value)}
								></textarea>
							</div>
						{/if}

						<div class="i-ft">
							{#if hasOptions(question) && questionAllowsOther(question)}
								<input
									placeholder={$i18n.t('or type your own')}
									aria-label={$i18n.t('Type your own answer')}
									dir={$settings?.chatDirection ?? 'auto'}
									value={otherText}
									on:input={(e) => setOther(e.currentTarget.value)}
								/>
							{:else}
								<span class="grow"></span>
							{/if}
							<button
								type="button"
								class="tb"
								aria-label={$i18n.t('Back')}
								disabled={questionIndex === 0}
								on:click={() => go(questionIndex - 1)}>‹</button
							>
							<button type="button" class="tb" on:click={skip}>{$i18n.t('Skip')}</button>
							<button type="button" class="go" on:click={next}
								>{last ? $i18n.t('Submit') : $i18n.t('Next')}</button
							>
						</div>
						<div class="hint" role="status">{hint}</div>
					</div>
				{/key}
			</div>
		{/if}
	</div>
</div>

<style>
	/* Colours come from the One UI theme tokens (theme-tokens.css), so every theme and dark mode fit. */
	.ask-island-layer {
		position: fixed;
		z-index: 40;
	}
	.scrim {
		position: absolute;
		inset: 0;
		background: color-mix(in srgb, var(--theme-bg-2) 72%, transparent);
		-webkit-backdrop-filter: blur(6px);
		backdrop-filter: blur(6px);
	}
	.layer {
		position: absolute;
		inset: 0;
		display: flex;
		align-items: center;
		justify-content: center;
		padding: 16px;
	}
	.isl {
		position: relative;
		width: min(540px, 100%);
		max-height: 100%;
		overflow: auto;
		background: var(--theme-surface);
		color: var(--theme-ink);
		border-radius: 22px;
		box-shadow:
			var(--theme-sh-3),
			0 0 0 1px var(--theme-line);
		padding: 14px 16px 12px;
		font-size: 14px;
		line-height: 1.5;
	}
	/* The dialog takes focus on open for the keys; no ring on the dialog itself. */
	.isl:focus,
	.isl:focus-visible {
		outline: none !important;
	}
	.i-top {
		display: flex;
		align-items: center;
		gap: 8px;
	}
	.i-top > b {
		font-size: 12.5px;
		font-weight: 600;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.mdot {
		width: 10px;
		height: 10px;
		border-radius: 3px;
		flex: none;
		background: var(--theme-accent);
	}
	.i-st {
		display: flex;
		gap: 5px;
		margin-left: auto;
		align-items: center;
	}
	.i-s {
		position: relative;
		width: 8px;
		height: 8px;
		border-radius: 4px;
		background: var(--theme-line-2);
		transition:
			width 0.42s cubic-bezier(0.34, 1.32, 0.64, 1),
			background-color 0.24s cubic-bezier(0.4, 0, 0.2, 1);
		will-change: width;
	}
	.i-s.dn {
		background: var(--theme-accent-line, color-mix(in srgb, var(--theme-accent) 35%, transparent));
	}
	.i-s.on {
		width: 22px;
		background: var(--theme-accent);
	}
	/* Below the dot: the dots sit at the top of a scrolling dialog, which would clip a tip above them. */
	.tip {
		position: absolute;
		top: calc(100% + 10px);
		right: -4px;
		translate: 0 -4px;
		background: var(--theme-ink);
		color: var(--theme-bg);
		font-size: 12px;
		line-height: 1.3;
		padding: 6px 9px;
		border-radius: 8px;
		white-space: nowrap;
		max-width: 260px;
		overflow: hidden;
		text-overflow: ellipsis;
		opacity: 0;
		pointer-events: none;
		z-index: 5;
		text-align: left;
	}
	.tip b {
		display: block;
		font-size: 11px;
		font-weight: 600;
		opacity: 0.7;
	}
	.i-s:hover .tip,
	.i-s:focus-visible .tip {
		opacity: 1;
		translate: 0 0;
	}
	.x {
		width: 28px;
		height: 28px;
		border-radius: 8px;
		display: grid;
		place-items: center;
		color: var(--theme-ink-3);
		flex: none;
	}
	.x:hover {
		background: var(--theme-bg-3);
	}
	.x svg {
		width: 13px;
		height: 13px;
		stroke: currentColor;
		stroke-width: 2;
		fill: none;
	}
	.i-h {
		margin-top: 10px;
		font-size: 11.5px;
		font-weight: 600;
		letter-spacing: 0.02em;
		text-transform: uppercase;
		color: var(--theme-ink-3);
	}
	.i-q {
		margin: 4px 0 2px;
		font-size: 18px;
		line-height: 1.3;
		font-weight: 600;
		letter-spacing: -0.01em;
		text-wrap: balance;
	}
	.i-h + .i-q {
		margin-top: 2px;
	}
	.i-ops {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 10px 0 4px;
	}
	.pl {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		min-height: 36px;
		padding: 6px 13px 6px 8px;
		border-radius: 999px;
		border: 1px solid var(--theme-line-2);
		background: var(--theme-surface);
		font-size: 13.5px;
		font-weight: 500;
		text-align: start;
		max-width: 100%;
	}
	.pl small {
		color: var(--theme-ink-3);
		font-weight: 400;
		font-size: 12px;
	}
	.pl .o-txt {
		display: inline-flex;
		align-items: baseline;
		gap: 6px;
		min-width: 0;
	}
	/* List layout: one full-width row per answer, label over description. */
	.i-ops.list {
		flex-direction: column;
		flex-wrap: nowrap;
	}
	.opt {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: start;
		column-gap: 10px;
		width: 100%;
		padding: 9px 12px;
		border-radius: 14px;
		border: 1px solid var(--theme-line-2);
		background: var(--theme-surface);
		text-align: start;
		transition:
			background-color 0.12s ease,
			border-color 0.12s ease;
	}
	.opt kbd {
		margin-top: 2px;
	}
	.opt .o-txt {
		display: flex;
		flex-direction: column;
		min-width: 0;
	}
	.opt .o-l {
		font-size: 13.5px;
		font-weight: 500;
		line-height: 1.35;
		overflow-wrap: anywhere;
	}
	.opt small {
		margin-top: 1px;
		font-size: 12px;
		line-height: 1.4;
		color: var(--theme-ink-3);
		overflow-wrap: anywhere;
	}
	.opt .rec {
		margin-top: 1px;
	}
	.opt:hover {
		border-color: var(
			--theme-accent-line,
			color-mix(in srgb, var(--theme-accent) 35%, transparent)
		);
		background: var(--theme-accent-soft, color-mix(in srgb, var(--theme-accent) 10%, transparent));
	}
	.opt.on {
		background: var(--theme-accent);
		border-color: var(--theme-accent);
		color: var(--theme-on-accent);
	}
	.opt.on small {
		color: color-mix(in srgb, var(--theme-on-accent) 82%, transparent);
	}
	.opt.on .rec {
		background: color-mix(in srgb, var(--theme-on-accent) 18%, transparent);
		color: var(--theme-on-accent);
	}
	.opt.on kbd {
		background: transparent;
		color: var(--theme-on-accent);
		border-color: color-mix(in srgb, var(--theme-on-accent) 40%, transparent);
	}
	.pl:hover {
		border-color: var(
			--theme-accent-line,
			color-mix(in srgb, var(--theme-accent) 35%, transparent)
		);
		background: var(--theme-accent-soft, color-mix(in srgb, var(--theme-accent) 10%, transparent));
	}
	.pl.on {
		background: var(--theme-accent);
		border-color: var(--theme-accent);
		color: var(--theme-on-accent);
	}
	.pl.on small {
		color: color-mix(in srgb, var(--theme-on-accent) 80%, transparent);
	}
	.rec {
		font-size: 10.5px;
		padding: 1px 6px;
		border-radius: 999px;
		background: var(--theme-bg-3);
		color: var(--theme-ink-3);
		white-space: nowrap;
	}
	.pl.on .rec {
		background: color-mix(in srgb, var(--theme-on-accent) 18%, transparent);
		color: var(--theme-on-accent);
	}
	kbd {
		font:
			500 10.5px/1 'JetBrains Mono',
			ui-monospace,
			monospace;
		color: var(--theme-ink-3);
		border: 1px solid var(--theme-line-2);
		border-bottom-width: 2px;
		border-radius: 4px;
		padding: 1px 4px;
		background: var(--theme-surface);
	}
	.pl.on kbd {
		background: transparent;
		color: var(--theme-on-accent);
		border-color: color-mix(in srgb, var(--theme-on-accent) 40%, transparent);
	}
	.touch kbd {
		display: none;
	}
	.i-txt {
		margin-top: 10px;
	}
	.txa {
		width: 100%;
		min-height: 84px;
		border: 1px solid var(--theme-line-2);
		border-radius: 12px;
		padding: 10px 12px;
		resize: none;
		outline: 0;
		font-size: 14px;
		line-height: 1.5;
		background: transparent;
		color: inherit;
	}
	.txa:focus {
		border-color: var(--theme-accent);
	}
	.i-ft {
		display: flex;
		align-items: center;
		gap: 4px;
		margin-top: 8px;
	}
	.i-ft input {
		flex: 1;
		min-width: 0;
		border: 0;
		border-bottom: 1px solid var(--theme-line);
		outline: 0;
		padding: 7px 0;
		font-size: 13.5px;
		margin-right: 8px;
		background: transparent;
		color: inherit;
	}
	.i-ft input::placeholder,
	.txa::placeholder {
		color: var(--theme-ink-4);
	}
	.i-ft input:focus {
		border-color: var(--theme-accent);
	}
	.grow {
		flex: 1;
	}
	.tb {
		height: 32px;
		min-width: 32px;
		padding: 0 10px;
		border-radius: 9px;
		font-size: 13px;
		font-weight: 500;
		color: var(--theme-ink-2);
	}
	.tb:hover {
		background: var(--theme-bg-3);
	}
	.tb:disabled {
		opacity: 0.3;
		cursor: default;
	}
	.go {
		height: 34px;
		min-width: 34px;
		padding: 0 14px;
		border-radius: 999px;
		background: var(--theme-accent);
		color: var(--theme-on-accent);
		font-weight: 600;
		font-size: 13px;
	}
	.go:hover {
		background: var(--theme-accent-2, var(--theme-accent));
	}
	.hint {
		font-size: 12px;
		color: #c22a3e;
		min-height: 16px;
	}
	:global(.dark) .hint {
		color: #f47067;
	}
	.isl :focus-visible {
		outline: 2px solid var(--theme-accent);
		outline-offset: 2px;
	}
	@media (prefers-reduced-motion: reduce) {
		.i-s,
		.tip {
			transition: none;
		}
	}
</style>
