<script lang="ts">
	// CUSTOM: one place to grant this group read access to models, tools, skills, prompts and
	// knowledge bases. Each checkbox changes only its own item. Each model row shows how many of
	// its tools / skills / knowledge this group can use (per category), "Grant all" / "Remove all",
	// and expands to tick its dependencies one by one. Tools include enabled Integrations (tool
	// servers). Each time the tab opens, a dismissible notice lists ticked models whose
	// dependencies are still unticked, with "Grant missing". Saves on its own (not via the group's Save).
	import { getContext, onMount } from 'svelte';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';
	import { toast } from 'svelte-sonner';

	import { getGroupAccess, updateGroupAccess, type GroupAccess } from '$lib/apis/groupAccess';
	import Spinner from '$lib/components/common/Spinner.svelte';
	import Search from '$lib/components/icons/Search.svelte';
	import Check from '$lib/components/icons/Check.svelte';
	import XMark from '$lib/components/icons/XMark.svelte';
	import ChevronDown from '$lib/components/icons/ChevronDown.svelte';

	const i18n: Writable<i18nType> = getContext('i18n');

	export let groupId: string;

	type Kind = 'model' | 'tool' | 'skill' | 'prompt' | 'knowledge';
	type Dep = 'tool' | 'skill' | 'knowledge';
	const KINDS: [Kind, string][] = [
		['model', 'Models'],
		['tool', 'Tools'],
		['skill', 'Skills'],
		['prompt', 'Prompts'],
		['knowledge', 'Knowledge']
	];
	// model field holding the ids of each dependency kind
	const DEPS: [Dep, 'tool_ids' | 'skill_ids' | 'knowledge_ids'][] = [
		['tool', 'tool_ids'],
		['skill', 'skill_ids'],
		['knowledge', 'knowledge_ids']
	];

	const empty = () =>
		Object.fromEntries(KINDS.map(([k]) => [k, new Set<string>()])) as Record<Kind, Set<string>>;

	let data: GroupAccess | null = null;
	let checked = empty();
	let saved = '';
	let tab: Kind = 'model';
	let query = '';
	let saving = false;

	const snapshot = (c: Record<Kind, Set<string>>) =>
		JSON.stringify(Object.fromEntries(KINDS.map(([k]) => [k, [...c[k]].sort()])));

	const load = async () => {
		data = await getGroupAccess(localStorage.token, groupId).catch((e) => {
			toast.error(`${e}`);
			return null;
		});
		if (!data) return;
		const c = empty();
		for (const [k] of KINDS) (data[k] ?? []).forEach((i) => i.granted && c[k].add(i.id));
		checked = c;
		saved = snapshot(checked);
		refreshGaps();
	};

	// ids that still exist, per dependency kind — computed from `data` directly (not `$:`), because
	// refreshGaps() runs inside load() before reactive statements would have updated
	const existing = (k: Dep) => new Set((data?.[k] ?? []).map((i) => i.id));

	/** [kind, id] pairs a model depends on (only ones that still exist) */
	const depsOf = (modelId: string): [Dep, string][] => {
		const m = data?.model.find((x) => x.id === modelId);
		return DEPS.flatMap(([k, field]) => {
			const ids = existing(k);
			return ((m?.[field] as string[] | undefined) ?? [])
				.filter((id) => ids.has(id))
				.map((id) => [k, id] as [Dep, string]);
		});
	};

	const nameOf = (kind: Dep, id: string) => data?.[kind].find((x) => x.id === id)?.name ?? id;
	const itemOf = (kind: Dep, id: string) => data?.[kind].find((x) => x.id === id);
	const DEP_LABEL: Record<Dep, string> = { tool: 'Tools', skill: 'Skills', knowledge: 'Knowledge' };

	// a dependency counts as usable when this group has it ticked or it is shared with everyone
	const usable = (c: Record<Kind, Set<string>>, k: Dep, id: string) =>
		c[k].has(id) || !!itemOf(k, id)?.everyone;

	/** per category: [kind, ids, usable count], only categories the model uses */
	const depGroups = (modelId: string, c: Record<Kind, Set<string>>) => {
		const deps = depsOf(modelId);
		return DEPS.map(([k]) => {
			const ids = deps.filter(([dk]) => dk === k).map(([, id]) => id);
			return { kind: k, ids, granted: ids.filter((id) => usable(c, k, id)).length };
		}).filter((g) => g.ids.length);
	};

	const complete = (modelId: string, c: Record<Kind, Set<string>>) =>
		c.model.has(modelId) && depsOf(modelId).every(([k, id]) => usable(c, k, id));

	// ticks the model and every tool / skill / knowledge base it uses
	const grantAll = (modelId: string) => {
		checked.model.add(modelId);
		depsOf(modelId).forEach(([k, id]) => checked[k].add(id));
		checked = checked;
	};

	// unticks the model and its dependencies, except ones another ticked model still uses
	const removeAll = (modelId: string) => {
		checked.model.delete(modelId);
		const stillUsed = new Set(
			[...checked.model].flatMap((m) => depsOf(m).map(([k, id]) => `${k}:${id}`))
		);
		depsOf(modelId).forEach(([k, id]) => {
			if (!stillUsed.has(`${k}:${id}`)) checked[k].delete(id);
		});
		checked = checked;
	};

	let expanded = new Set<string>();
	const toggleExpand = (id: string) => {
		expanded.has(id) ? expanded.delete(id) : expanded.add(id);
		expanded = expanded;
	};

	// ticking an item changes only that item (dependencies are never ticked automatically)
	const toggle = (kind: Kind, id: string, on: boolean) => {
		on ? checked[kind].add(id) : checked[kind].delete(id);
		checked = checked;
	};

	// Gaps = granted models whose tools/skills/knowledge this group still cannot use.
	// Shown each time the tab opens (from the saved access), not live while ticking — a gap can
	// be intentional; × hides it until the tab is opened again.
	type Gap = { model: string; missing: [Dep, string][] };
	let gaps: Gap[] = [];
	let showGaps = false;

	const computeGaps = (): Gap[] =>
		(data?.model ?? [])
			.filter((m) => checked.model.has(m.id))
			.map((m) => ({
				model: m.name,
				missing: depsOf(m.id).filter(([k, d]) => !checked[k].has(d))
			}))
			.filter((g) => g.missing.length);

	const refreshGaps = () => {
		gaps = computeGaps();
		showGaps = gaps.length > 0;
	};

	const dismissGaps = () => (showGaps = false);

	const fixGaps = () => {
		gaps.forEach((g) => g.missing.forEach(([k, d]) => checked[k].add(d)));
		checked = checked;
		showGaps = false;
	};

	$: items = data
		? (data[tab] ?? []).filter(
				(i) =>
					!query.trim() ||
					`${i.name} ${i.id} ${i.description}`.toLowerCase().includes(query.trim().toLowerCase())
			)
		: [];
	$: dirty = data ? snapshot(checked) !== saved : false;

	const setAll = (on: boolean) => items.forEach((i) => toggle(tab, i.id, on));

	const save = async () => {
		saving = true;
		try {
			await updateGroupAccess(
				localStorage.token,
				groupId,
				Object.fromEntries(KINDS.map(([k]) => [k, [...checked[k]]])) as Record<Kind, string[]>
			);
			toast.success($i18n.t('Access saved'));
			await load();
		} catch (e) {
			toast.error(`${e}`);
		}
		saving = false;
	};

	onMount(load);
</script>

{#if !data}
	<div class="flex justify-center py-8"><Spinner className="size-5" /></div>
{:else}
	<div class="flex h-full min-w-0 flex-col gap-3 text-sm">
		<div class="flex flex-wrap gap-1" role="tablist" aria-label={$i18n.t('Access type')}>
			{#each KINDS as [k, label]}
				<button
					type="button"
					role="tab"
					aria-selected={tab === k}
					class="rounded-full px-3 py-1 text-xs transition {tab === k
						? 'bg-(--theme-accent) text-(--theme-on-accent)'
						: 'bg-gray-50 text-gray-600 hover:bg-gray-100 dark:bg-gray-850 dark:text-gray-300 dark:hover:bg-gray-800'}"
					on:click={() => {
						tab = k;
						query = '';
					}}
				>
					{$i18n.t(label)}
					<span class="ml-1 opacity-60 tabular-nums"
						>{checked[k].size}/{(data[k] ?? []).length}</span
					>
				</button>
			{/each}
		</div>

		{#if showGaps}
			<div
				class="flex flex-wrap items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800 dark:border-amber-900/50 dark:bg-amber-950/30 dark:text-amber-300"
				role="status"
			>
				<div class="min-w-0 flex-1">
					<div class="font-medium">
						{$i18n.t("Some models use tools, skills or knowledge this group can't access")}
					</div>
					{#each gaps.slice(0, 3) as g}
						<div class="truncate">
							{g.model}: {g.missing.map(([k, d]) => nameOf(k, d)).join(', ')}
						</div>
					{/each}
					{#if gaps.length > 3}<div>+{gaps.length - 3}</div>{/if}
				</div>
				<button
					type="button"
					class="shrink-0 rounded-lg border border-amber-300 px-2.5 py-1 font-medium hover:bg-amber-100 dark:border-amber-800 dark:hover:bg-amber-900/40"
					on:click={fixGaps}>{$i18n.t('Grant missing')}</button
				>
				<button
					type="button"
					class="shrink-0 rounded-md p-1 opacity-70 hover:bg-amber-100 hover:opacity-100 dark:hover:bg-amber-900/40"
					aria-label={$i18n.t('Dismiss')}
					title={$i18n.t('Dismiss')}
					on:click={dismissGaps}
				>
					<XMark className="size-3.5" strokeWidth="2" />
				</button>
			</div>
		{/if}

		<div class="flex items-center gap-2">
			<label
				class="flex flex-1 items-center gap-2 rounded-lg border border-gray-100 px-2.5 py-1.5 dark:border-gray-850"
			>
				<Search className="size-3.5 text-gray-400" />
				<input
					class="w-full bg-transparent text-sm outline-hidden"
					placeholder={$i18n.t('Search')}
					aria-label={$i18n.t('Search')}
					bind:value={query}
				/>
			</label>
			<button
				type="button"
				class="shrink-0 text-xs text-gray-500 hover:text-gray-900 dark:hover:text-white"
				on:click={() => setAll(true)}>{$i18n.t('Select all')}</button
			>
			<button
				type="button"
				class="shrink-0 text-xs text-gray-500 hover:text-gray-900 dark:hover:text-white"
				on:click={() => setAll(false)}>{$i18n.t('Clear')}</button
			>
		</div>

		<div class="min-h-0 flex-1 overflow-y-auto -mx-1 px-1">
			{#if items.length === 0}
				<div class="py-6 text-center text-xs text-gray-500">{$i18n.t('No items found')}</div>
			{:else}
				{#each items as item (item.id)}
					{@const on = checked[tab].has(item.id)}
					{@const uses = tab === 'model' ? depsOf(item.id) : []}
					{@const groups = tab === 'model' ? depGroups(item.id, checked) : []}
					{@const open = tab === 'model' && expanded.has(item.id)}
					<div
						class="rounded-lg {open ? 'bg-gray-50 dark:bg-gray-850/60' : ''} {tab === 'model'
							? 'mb-0.5'
							: ''}"
					>
						<div class="flex items-center gap-2">
							<!-- one control per row (no nested checkbox button), so a click always toggles once -->
							<button
								type="button"
								role="checkbox"
								aria-checked={on}
								class="flex min-w-0 flex-1 items-center gap-3 rounded-lg px-2 py-2 text-left hover:bg-gray-50 dark:hover:bg-gray-850"
								on:click={() => toggle(tab, item.id, !on)}
							>
								<span
									class="grid size-4 shrink-0 place-items-center rounded-[4px] border transition {on
										? 'border-(--theme-accent) bg-(--theme-accent) text-(--theme-on-accent)'
										: 'border-(--theme-line-2)'}"
									aria-hidden="true"
								>
									{#if on}<Check className="size-3" strokeWidth="3" />{/if}
								</span>
								<span class="min-w-0 flex-1">
									<span class="flex items-center gap-2">
										<span class="truncate">{item.name}</span>
										{#if item.integration}
											<span
												class="shrink-0 rounded-full border border-(--theme-line-2) px-1.5 py-0.5 text-[0.625rem] text-gray-500 dark:text-gray-400"
												title={$i18n.t('Tool server from Settings › Integrations')}
												>{$i18n.t('Integration')} · {item.integration === 'mcp'
													? 'MCP'
													: 'OpenAPI'}</span
											>
										{/if}
										{#if item.everyone}
											<span
												class="shrink-0 rounded-full bg-gray-100 px-1.5 py-0.5 text-[0.625rem] text-gray-500 dark:bg-gray-800 dark:text-gray-400"
												title={$i18n.t('Already shared with all users')}>{$i18n.t('Everyone')}</span
											>
										{/if}
									</span>
									{#if uses.length || item.description}
										<span class="block truncate text-xs text-gray-500">
											{#if uses.length}
												{$i18n.t('Uses')}: {uses.map(([k, d]) => nameOf(k, d)).join(', ')}
											{:else}
												{item.description}
											{/if}
										</span>
									{/if}
								</span>
							</button>

							{#if tab === 'model' && groups.length}
								{@const full = complete(item.id, checked)}
								<!-- only for models that use something; otherwise the checkbox does the same -->
								<div class="flex shrink-0 items-center gap-2 pr-1">
									<!-- one summary pill, coloured by the model's real state: not ticked = grey -->
									<button
										type="button"
										class="hidden items-center gap-1 rounded-full px-2.5 py-0.5 text-[0.6875rem] tabular-nums sm:flex {!on
											? 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'
											: full
												? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-300'
												: 'bg-amber-100 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300'}"
										aria-expanded={open}
										title={on
											? $i18n.t('Show what this model uses')
											: $i18n.t('Model not granted yet')}
										on:click={() => toggleExpand(item.id)}
									>
										{#each groups as g, i}
											{#if i}<span class="opacity-50">·</span>{/if}
											<span>{$i18n.t(DEP_LABEL[g.kind])} {g.granted}/{g.ids.length}</span>
										{/each}
									</button>
									{#if full}
										<button
											type="button"
											class="w-20 rounded-full border border-transparent py-0.5 text-xs text-gray-500 hover:border-(--theme-line-2) hover:text-gray-900 dark:hover:text-white"
											title={$i18n.t(
												'Remove this model and what it uses (items another ticked model uses are kept)'
											)}
											on:click={() => removeAll(item.id)}>{$i18n.t('Remove all')}</button
										>
									{:else}
										<button
											type="button"
											class="w-20 rounded-full border border-(--theme-accent) py-0.5 text-xs font-medium text-(--theme-accent) hover:bg-(--theme-accent) hover:text-(--theme-on-accent)"
											title={$i18n.t('Grant this model and everything it uses')}
											on:click={() => grantAll(item.id)}>{$i18n.t('Grant all')}</button
										>
									{/if}
									<button
										type="button"
										class="rounded-md p-1 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800"
										aria-expanded={open}
										aria-label={$i18n.t('Show what this model uses')}
										on:click={() => toggleExpand(item.id)}
									>
										<ChevronDown
											className="size-3.5 transition {open ? 'rotate-180' : ''}"
											strokeWidth="2"
										/>
									</button>
								</div>
							{/if}
						</div>

						{#if open}
							<div class="space-y-2 px-3 pb-3 pl-9">
								{#each groups as g}
									<div>
										<div class="mb-1 text-[0.6875rem] font-medium text-gray-500 tabular-nums">
											{$i18n.t(DEP_LABEL[g.kind])}
											{g.granted}/{g.ids.length}
										</div>
										<div class="flex flex-wrap gap-1.5">
											{#each g.ids as id}
												{@const dep = itemOf(g.kind, id)}
												{@const depOn = checked[g.kind].has(id)}
												<button
													type="button"
													role="checkbox"
													aria-checked={depOn}
													class="flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs transition {depOn
														? 'border-(--theme-accent) text-gray-900 dark:text-white'
														: 'border-(--theme-line-2) text-gray-500'}"
													on:click={() => toggle(g.kind, id, !depOn)}
												>
													<span
														class="grid size-3 place-items-center rounded-[3px] border {depOn
															? 'border-(--theme-accent) bg-(--theme-accent) text-(--theme-on-accent)'
															: 'border-(--theme-line-2)'}"
														aria-hidden="true"
														>{#if depOn}<Check className="size-2.5" strokeWidth="3" />{/if}</span
													>
													{dep?.name ?? id}
													{#if dep?.integration}<span class="opacity-60"
															>· {$i18n.t('Integration')}</span
														>{/if}
													{#if dep?.everyone}<span class="opacity-60">· {$i18n.t('Everyone')}</span
														>{/if}
												</button>
											{/each}
										</div>
									</div>
								{/each}
							</div>
						{/if}
					</div>
				{/each}
			{/if}
		</div>

		<div
			class="flex items-center justify-between gap-2 border-t border-gray-100 pt-3 dark:border-gray-850"
		>
			<span class="text-xs text-gray-500">
				{$i18n.t('Only read access for this group is changed.')}
			</span>
			<button
				class="px-3.5 py-1.5 text-sm font-medium bg-black hover:bg-gray-900 text-white dark:bg-white dark:text-black dark:hover:bg-gray-100 transition rounded-full disabled:opacity-50"
				disabled={!dirty || saving}
				on:click={save}
			>
				{$i18n.t('Save')}
			</button>
		</div>
	</div>
{/if}
