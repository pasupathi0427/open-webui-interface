<!-- CUSTOM: shown while a response has no text and no status yet (replaces the lone blinking cursor). -->
<script lang="ts">
	import { getContext } from 'svelte';

	const i18n = getContext<typeof import('$lib/i18n').default>('i18n');
</script>

<div
	role="status"
	aria-live="polite"
	class="flex w-full min-w-0 items-center gap-2 pt-0.5 pb-0.5 text-[0.90625rem] text-base-400 dark:text-base-500"
>
	<span class="flex shrink-0 items-center gap-1" aria-hidden="true">
		{#each [0, 1, 2] as dot}
			<span
				class="thinking-dot size-1.5 rounded-full bg-base-400 dark:bg-base-500"
				style="animation-delay: {dot * 0.16}s"
			></span>
		{/each}
	</span>
	<span class="shimmer">{$i18n.t('Thinking...')}</span>
</div>

<style>
	@keyframes thinking-dot {
		0%,
		80%,
		100% {
			opacity: 0.35;
			transform: translateY(0);
		}
		40% {
			opacity: 1;
			transform: translateY(-0.2rem);
		}
	}

	.thinking-dot {
		animation: thinking-dot 1.2s ease-in-out infinite;
	}

	@media (prefers-reduced-motion: reduce) {
		.thinking-dot {
			animation: none;
			opacity: 0.6;
		}
	}
</style>
