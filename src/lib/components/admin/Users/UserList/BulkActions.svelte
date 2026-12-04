<script lang="ts">
	// CUSTOM: bulk role change and bulk delete for the selected users in Admin › Users.
	// Each action calls the existing single-user endpoint once per user, so the backend's
	// primary-admin and self-protection rules and its audit events apply unchanged.
	import { getContext } from 'svelte';
	import { toast } from 'svelte-sonner';

	import { deleteUserById, updateUserById } from '$lib/apis/users';
	import ConfirmDialog from '$lib/components/common/ConfirmDialog.svelte';
	import XMark from '$lib/components/icons/XMark.svelte';

	const i18n: any = getContext('i18n');

	export let users: any[] = [];
	export let onDone: () => void = () => {};
	export let onClear: () => void = () => {};

	const ROLES = ['admin', 'user', 'pending'];
	const BATCH = 4;

	let busy = false;
	let role = '';
	let pendingRole = '';
	let showDeleteConfirm = false;
	let showAdminConfirm = false;

	const runAll = async (items: any[], action: (user: any) => Promise<unknown>) => {
		const failed: string[] = [];
		let done = 0;
		for (let i = 0; i < items.length; i += BATCH) {
			const results = await Promise.allSettled(items.slice(i, i + BATCH).map(action));
			results.forEach((result, j) => {
				if (result.status === 'fulfilled' && result.value) {
					done += 1;
				} else {
					const reason = result.status === 'rejected' ? `${result.reason}` : '';
					failed.push(`${items[i + j].name}${reason ? `: ${reason}` : ''}`);
				}
			});
		}
		return { done, failed };
	};

	const report = (message: string, skipped: number, failed: string[]) => {
		const parts = [message];
		if (skipped) parts.push($i18n.t('Skipped {{COUNT}}', { COUNT: skipped }));
		if (failed.length) parts.push($i18n.t('Failed {{COUNT}}', { COUNT: failed.length }));
		const text = parts.join(' · ');
		if (failed.length) {
			toast.error(`${text}\n${failed.join('\n')}`);
		} else {
			toast.success(text);
		}
	};

	const deleteSelected = async () => {
		busy = true;
		// Admins are never deleted in bulk, the same as the single-user Delete button.
		const targets = users.filter((u) => u.role !== 'admin');
		const { done, failed } = await runAll(targets, (u) => deleteUserById(localStorage.token, u.id));
		report($i18n.t('Deleted {{COUNT}}', { COUNT: done }), users.length - targets.length, failed);
		busy = false;
		onDone();
	};

	const changeRole = async (newRole: string) => {
		busy = true;
		const targets = users.filter((u) => u.role !== newRole);
		const { done, failed } = await runAll(targets, (u) =>
			// The endpoint applies only the fields that are sent.
			updateUserById(localStorage.token, u.id, { role: newRole } as any)
		);
		report(
			$i18n.t('Changed {{COUNT}} to {{ROLE}}', { COUNT: done, ROLE: $i18n.t(newRole) }),
			users.length - targets.length,
			failed
		);
		busy = false;
		role = '';
		onDone();
	};

	const onRoleSelected = () => {
		if (!role) return;
		if (role === 'admin') {
			pendingRole = role;
			showAdminConfirm = true;
		} else {
			changeRole(role);
		}
	};

	$: adminCount = users.filter((u) => u.role === 'admin').length;
</script>

<ConfirmDialog
	bind:show={showDeleteConfirm}
	title={$i18n.t('Delete {{COUNT}} users?', { COUNT: users.length - adminCount })}
	message={$i18n.t('Their chats and data are removed. This cannot be undone.') +
		(adminCount
			? ' ' + $i18n.t('{{COUNT}} admin(s) in the selection will be skipped.', { COUNT: adminCount })
			: '')}
	on:confirm={deleteSelected}
/>

<ConfirmDialog
	bind:show={showAdminConfirm}
	title={$i18n.t('Make {{COUNT}} users admins?', { COUNT: users.length })}
	message={$i18n.t('Admins get full access to the Admin Panel, all users and all settings.')}
	on:confirm={() => changeRole(pendingRole)}
	on:cancel={() => (role = '')}
/>

<div class="flex h-8 flex-1 items-center w-full gap-2 text-xs">
	<button
		class="p-1 rounded-lg text-gray-500 hover:bg-black/5 dark:hover:bg-white/5 dark:text-gray-400"
		aria-label={$i18n.t('Clear selection')}
		disabled={busy}
		on:click={onClear}
	>
		<XMark className="size-3.5" strokeWidth="2" />
	</button>

	<div class="font-medium text-gray-900 dark:text-gray-100">
		{$i18n.t('{{COUNT}} selected', { COUNT: users.length })}
	</div>

	<div class="flex-1"></div>

	<select
		class="rounded-lg bg-gray-50 px-2 py-1 text-xs text-gray-900 ring-1 ring-gray-200 outline-hidden dark:bg-gray-850 dark:text-gray-100 dark:ring-gray-800"
		aria-label={$i18n.t('Change role')}
		disabled={busy}
		bind:value={role}
		on:change={onRoleSelected}
	>
		<option value="" disabled>{$i18n.t('Change role')}</option>
		{#each ROLES as r}
			<option value={r}>{$i18n.t(r)}</option>
		{/each}
	</select>

	<button
		class="shrink-0 rounded-lg px-2.5 py-1 text-xs text-red-600 ring-1 ring-red-200 transition hover:bg-red-50 dark:text-red-400 dark:ring-red-900/60 dark:hover:bg-red-950/40 disabled:opacity-50"
		disabled={busy || users.length === adminCount}
		on:click={() => (showDeleteConfirm = true)}
	>
		{busy ? $i18n.t('Working…') : $i18n.t('Delete')}
	</button>
</div>
