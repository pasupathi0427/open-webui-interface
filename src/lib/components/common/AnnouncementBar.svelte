<script lang="ts">
	// CUSTOM: every admin banner in one slim ribbon instead of one row each. The most severe
	// comes first; it rotates every few seconds (paused on hover or focus), text too long for
	// the bar scrolls once like a ticker, and the chevron opens the full list.
	import { getContext, onDestroy, onMount, tick } from 'svelte';
	import { slide } from 'svelte/transition';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';
	import DOMPurify from 'dompurify';
	import { marked } from 'marked';

	import type { Banner } from '$lib/types';
	import { announcementVisible } from '$lib/stores';
	import { resolveLocalizedString } from '$lib/utils/localizedContent';

	const i18n = getContext<Writable<i18nType>>('i18n');

	export let banners: Banner[] = [];
	export let onDismiss: (banner: Banner) => void = () => {};

	const ROTATE_MS = 6000;
	const TICKER_PX_PER_SECOND = 45;
	const TICKER_DELAY_MS = 1200;
	const TICKER_HOLD_MS = 1800;

	const SEVERITY: Record<string, number> = { error: 0, warning: 1, success: 2, info: 3 };

	const STYLES: Record<string, { soft: string; dot: string; accent: string; label: string }> = {
		error: {
			soft: 'bg-red-50/80 ring-red-200 dark:bg-red-500/10 dark:ring-red-500/30',
			dot: 'bg-red-500',
			accent: 'bg-red-500',
			label: 'text-red-600 dark:text-red-400'
		},
		warning: {
			soft: 'bg-amber-50/80 ring-amber-200 dark:bg-amber-500/10 dark:ring-amber-500/30',
			dot: 'bg-amber-500',
			accent: 'bg-amber-500',
			label: 'text-amber-700 dark:text-amber-400'
		},
		success: {
			soft: 'bg-emerald-50/80 ring-emerald-200 dark:bg-emerald-500/10 dark:ring-emerald-500/30',
			dot: 'bg-emerald-500',
			accent: 'bg-emerald-500',
			label: 'text-emerald-700 dark:text-emerald-400'
		},
		info: {
			soft: 'bg-blue-50/80 ring-blue-200 dark:bg-blue-500/10 dark:ring-blue-500/30',
			dot: 'bg-blue-500',
			accent: 'bg-blue-500',
			label: 'text-blue-700 dark:text-blue-400'
		}
	};

	const kind = (banner: Banner) => {
		const type = (banner?.type ?? '').toLowerCase();
		return type in STYLES ? type : 'info';
	};

	const label = (banner: Banner) =>
		({
			error: $i18n.t('Error'),
			warning: $i18n.t('Warning'),
			success: $i18n.t('Success'),
			info: $i18n.t('Info')
		})[kind(banner)];

	const text = (banner: Banner) =>
		resolveLocalizedString(banner?.content ?? '', banner?.i18n, $i18n.language, 'content');

	// Banner content is admin-written markdown; it is still sanitised before it is rendered.
	const inlineHtml = (banner: Banner) =>
		DOMPurify.sanitize(marked.parseInline(text(banner).replace(/\s*\n\s*/g, ' ')) as string);
	const blockHtml = (banner: Banner) =>
		DOMPurify.sanitize(marked.parse(text(banner).replace(/\n/g, '<br>')) as string);

	// Only web links; anything else (javascript:, data:) is not offered.
	const safeUrl = (url?: string) => (url && /^https?:\/\//i.test(url.trim()) ? url.trim() : '');

	$: sorted = [...(banners ?? [])]
		.map((banner, order) => ({ banner, order }))
		.sort((a, b) => SEVERITY[kind(a.banner)] - SEVERITY[kind(b.banner)] || a.order - b.order)
		.map(({ banner }) => banner);

	let index = 0;
	$: if (index >= sorted.length) index = 0;
	$: current = sorted[index];
	$: announcementVisible.set(!!current);
	$: style = current ? STYLES[kind(current)] : STYLES.info;

	let expanded = false;
	let hovered = false;
	let focused = false;
	let reducedMotion = false;
	$: paused = hovered || focused || expanded;

	let viewport: HTMLDivElement;
	let content: HTMLSpanElement;
	let overflow = 0;
	$: tickerMs = overflow > 0 ? Math.round((overflow / TICKER_PX_PER_SECOND) * 1000) : 0;

	const measure = async () => {
		overflow = 0;
		await tick();
		if (viewport && content) overflow = Math.max(0, content.scrollWidth - viewport.clientWidth);
	};
	$: (current, $i18n.language, measure());

	// A lone announcement that scrolls replays its ticker; several rotate instead.
	let cycle = 0;
	let timer: ReturnType<typeof setTimeout> | null = null;
	const schedule = () => {
		if (timer) clearTimeout(timer);
		timer = null;
		if (paused || !sorted.length) return;
		const tickerWait = TICKER_DELAY_MS + tickerMs + TICKER_HOLD_MS;
		if (sorted.length > 1) {
			timer = setTimeout(() => go(1), reducedMotion ? ROTATE_MS : Math.max(ROTATE_MS, tickerWait));
		} else if (tickerMs > 0 && !reducedMotion) {
			timer = setTimeout(() => (cycle += 1), tickerWait);
		}
	};
	$: (index, cycle, paused, tickerMs, sorted.length, schedule());

	const go = (step: number) => {
		if (!sorted.length) return;
		index = (index + step + sorted.length) % sorted.length;
	};

	const dismiss = (banner: Banner) => {
		onDismiss(banner);
		if (sorted.length <= 2) expanded = false;
	};

	let resizeObserver: ResizeObserver | null = null;
	onMount(() => {
		reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false;
		resizeObserver = new ResizeObserver(() => measure());
		if (viewport) resizeObserver.observe(viewport);
	});
	onDestroy(() => {
		announcementVisible.set(false);
		if (timer) clearTimeout(timer);
		resizeObserver?.disconnect();
	});

	const control =
		'flex size-6 shrink-0 items-center justify-center rounded-full text-base-500 transition hover:bg-black/5 hover:text-base-800 dark:text-base-400 dark:hover:bg-white/10 dark:hover:text-base-100';
</script>

{#snippet icon(type: string, className: string)}
	<svg
		aria-hidden="true"
		xmlns="http://www.w3.org/2000/svg"
		viewBox="0 0 20 20"
		fill="currentColor"
		class={className}
	>
		{#if type === 'error'}
			<path
				fill-rule="evenodd"
				d="M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0Zm-8-5a.75.75 0 0 1 .75.75v4.5a.75.75 0 0 1-1.5 0v-4.5A.75.75 0 0 1 10 5Zm0 10a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"
				clip-rule="evenodd"
			/>
		{:else if type === 'warning'}
			<path
				fill-rule="evenodd"
				d="M8.485 2.495c.673-1.167 2.357-1.167 3.03 0l6.28 10.875c.673 1.167-.17 2.625-1.516 2.625H3.72c-1.347 0-2.189-1.458-1.515-2.625L8.485 2.495ZM10 5a.75.75 0 0 1 .75.75v3.5a.75.75 0 0 1-1.5 0v-3.5A.75.75 0 0 1 10 5Zm0 9a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"
				clip-rule="evenodd"
			/>
		{:else if type === 'success'}
			<path
				fill-rule="evenodd"
				d="M10 18a8 8 0 1 0 0-16 8 8 0 0 0 0 16Zm3.857-9.809a.75.75 0 0 0-1.214-.882l-3.483 4.79-1.88-1.88a.75.75 0 1 0-1.06 1.061l2.5 2.5a.75.75 0 0 0 1.137-.089l4-5.5Z"
				clip-rule="evenodd"
			/>
		{:else}
			<path
				fill-rule="evenodd"
				d="M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0Zm-7-4a1 1 0 1 1-2 0 1 1 0 0 1 2 0ZM9 9a.75.75 0 0 0 0 1.5h.253a.25.25 0 0 1 .244.304l-.459 2.066A1.75 1.75 0 0 0 10.747 15H11a.75.75 0 0 0 0-1.5h-.253a.25.25 0 0 1-.244-.304l.459-2.066A1.75 1.75 0 0 0 9.253 9H9Z"
				clip-rule="evenodd"
			/>
		{/if}
	</svg>
{/snippet}

{#snippet closeIcon()}
	<svg
		aria-hidden="true"
		xmlns="http://www.w3.org/2000/svg"
		viewBox="0 0 16 16"
		fill="currentColor"
		class="size-3.5"
	>
		<path
			d="M5.28 4.22a.75.75 0 0 0-1.06 1.06L6.94 8l-2.72 2.72a.75.75 0 1 0 1.06 1.06L8 9.06l2.72 2.72a.75.75 0 1 0 1.06-1.06L9.06 8l2.72-2.72a.75.75 0 0 0-1.06-1.06L8 6.94 5.28 4.22Z"
		/>
	</svg>
{/snippet}

{#if current}
	<div
		class="no-drag-region relative z-30 mx-auto w-full max-w-4xl px-2"
		role="region"
		aria-label={$i18n.t('Announcements')}
		on:mouseenter={() => (hovered = true)}
		on:mouseleave={() => (hovered = false)}
		on:focusin={() => (focused = true)}
		on:focusout={() => (focused = false)}
	>
		<div
			class="relative flex h-9 items-center rounded-full ring-1 shadow-sm backdrop-blur-xl transition-colors duration-300 {style.soft} {sorted.length >
			1
				? 'pl-4 pr-36 sm:pl-36'
				: 'pl-4 pr-16 sm:pl-16'}"
		>
			<div class="flex min-w-0 flex-1 items-center gap-2.5 sm:justify-center">
				<span
					class="flex shrink-0 items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wide {style.label}"
				>
					<span class="relative flex size-2" aria-hidden="true">
						{#if kind(current) === 'error' || kind(current) === 'warning'}
							<span
								class="announcement-ping absolute inline-flex size-full rounded-full opacity-60 {style.dot}"
							></span>
						{/if}
						<span class="relative inline-flex size-2 rounded-full {style.dot}"></span>
					</span>
					<span class="hidden sm:inline">{label(current)}</span>
				</span>

				<div
					bind:this={viewport}
					class="announcement-viewport relative min-w-0 overflow-hidden whitespace-nowrap text-[13px] font-medium text-base-800 dark:text-base-100"
					class:fade-edge={overflow > 0}
				>
					{#key `${current.id}-${index}-${cycle}`}
						<span
							bind:this={content}
							class="announcement-text inline-block"
							class:ticker={overflow > 0 && !reducedMotion}
							class:ticker-paused={paused}
							style="--ticker-distance: -{overflow}px; --ticker-duration: {tickerMs}ms; --ticker-delay: {TICKER_DELAY_MS}ms"
							title={reducedMotion && overflow > 0 ? text(current) : undefined}
						>
							{@html inlineHtml(current)}
						</span>
					{/key}
				</div>

				{#if safeUrl(current.url)}
					<a
						class="hidden shrink-0 text-xs font-medium underline underline-offset-2 sm:inline {style.label}"
						href={safeUrl(current.url)}
						target="_blank"
						rel="noopener noreferrer">{$i18n.t('Learn More')}</a
					>
				{/if}
			</div>

			<div class="absolute inset-y-0 right-1 flex items-center">
				{#if sorted.length > 1}
					<button class={control} aria-label={$i18n.t('Previous')} on:click={() => go(-1)}>
						<svg aria-hidden="true" viewBox="0 0 16 16" fill="currentColor" class="size-3.5">
							<path
								fill-rule="evenodd"
								d="M9.78 4.22a.75.75 0 0 1 0 1.06L7.06 8l2.72 2.72a.75.75 0 1 1-1.06 1.06L5.47 8.53a.75.75 0 0 1 0-1.06l3.25-3.25a.75.75 0 0 1 1.06 0Z"
								clip-rule="evenodd"
							/>
						</svg>
					</button>
					<span
						class="min-w-7 text-center text-[11px] tabular-nums text-base-500 dark:text-base-400"
					>
						{index + 1}/{sorted.length}
					</span>
					<button class={control} aria-label={$i18n.t('Next')} on:click={() => go(1)}>
						<svg aria-hidden="true" viewBox="0 0 16 16" fill="currentColor" class="size-3.5">
							<path
								fill-rule="evenodd"
								d="M6.22 4.22a.75.75 0 0 1 1.06 0l3.25 3.25a.75.75 0 0 1 0 1.06l-3.25 3.25a.75.75 0 0 1-1.06-1.06L8.94 8 6.22 5.28a.75.75 0 0 1 0-1.06Z"
								clip-rule="evenodd"
							/>
						</svg>
					</button>
				{/if}
				<button
					class={control}
					aria-label={expanded
						? $i18n.t('Hide all announcements')
						: $i18n.t('Show all announcements')}
					aria-expanded={expanded}
					on:click={() => (expanded = !expanded)}
				>
					<svg
						aria-hidden="true"
						viewBox="0 0 16 16"
						fill="currentColor"
						class="size-3.5 transition-transform duration-200 {expanded ? 'rotate-180' : ''}"
					>
						<path
							fill-rule="evenodd"
							d="M4.22 6.22a.75.75 0 0 1 1.06 0L8 8.94l2.72-2.72a.75.75 0 1 1 1.06 1.06l-3.25 3.25a.75.75 0 0 1-1.06 0L4.22 7.28a.75.75 0 0 1 0-1.06Z"
							clip-rule="evenodd"
						/>
					</svg>
				</button>
				<button
					class={control}
					aria-label={$i18n.t('Close Banner')}
					on:click={() => dismiss(current)}
				>
					{@render closeIcon()}
				</button>
			</div>
		</div>

		{#if expanded}
			<div
				class="mt-1 max-h-72 overflow-y-auto rounded-xl border border-base-100/80 bg-base-0/95 p-1 shadow-lg backdrop-blur-xl dark:border-base-850/80 dark:bg-base-950/95"
				transition:slide={{ duration: 150 }}
			>
				{#each sorted as banner, i (banner.id)}
					{@const s = STYLES[kind(banner)]}
					<div
						class="relative flex items-start gap-2 rounded-lg py-2 pl-3.5 pr-1 {i === index
							? 'bg-black/[0.03] dark:bg-white/[0.04]'
							: ''}"
					>
						<span class="absolute inset-y-2 left-1 w-1 rounded-full {s.accent}" aria-hidden="true"
						></span>
						<span
							class="mt-0.5 flex shrink-0 items-center gap-1 text-[11px] font-semibold uppercase tracking-wide {s.label}"
						>
							{@render icon(kind(banner), 'size-4')}
							<span class="w-14">{label(banner)}</span>
						</span>
						<div class="announcement-full min-w-0 flex-1 text-xs text-base-800 dark:text-base-100">
							{@html blockHtml(banner)}
							{#if safeUrl(banner.url)}
								<a
									class="mt-0.5 inline-block font-medium underline underline-offset-2 {s.label}"
									href={safeUrl(banner.url)}
									target="_blank"
									rel="noopener noreferrer">{$i18n.t('Learn More')}</a
								>
							{/if}
						</div>
						<button
							class={control}
							aria-label={$i18n.t('Close Banner')}
							on:click={() => dismiss(banner)}
						>
							{@render closeIcon()}
						</button>
					</div>
				{/each}
			</div>
		{/if}
	</div>
{/if}

<style>
	.announcement-text :global(p) {
		display: inline;
	}
	.announcement-text :global(a),
	.announcement-full :global(a) {
		text-decoration: underline;
		text-underline-offset: 2px;
	}
	.announcement-full :global(p) {
		margin: 0;
	}
	.fade-edge {
		mask-image: linear-gradient(to right, #000 calc(100% - 24px), transparent);
	}
	.ticker {
		animation: announcement-ticker var(--ticker-duration) linear var(--ticker-delay) 1 both;
	}
	.ticker-paused {
		animation-play-state: paused;
	}
	@keyframes announcement-ticker {
		from {
			transform: translateX(0);
		}
		to {
			transform: translateX(var(--ticker-distance));
		}
	}
	.announcement-ping {
		animation: announcement-ping 1.4s cubic-bezier(0, 0, 0.2, 1) infinite;
	}
	@keyframes announcement-ping {
		75%,
		100% {
			transform: scale(2.2);
			opacity: 0;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.ticker,
		.announcement-ping {
			animation: none;
		}
	}
</style>
