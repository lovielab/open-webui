<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import type { NewDeviceCredentials } from '$lib/types';
	import { createDevice, deleteDevice, getDevices } from '$lib/apis/devices';
	import { devices } from '$lib/stores';
	import DeviceOnboardingModal from './DeviceOnboardingModal.svelte';

	const i18n = getContext('i18n');

	let showOnboarding = false;
	let pendingCredentials: NewDeviceCredentials | null = null;
	let addingDevice = false;
	let deletingId: string | null = null;
	let confirmDeleteId: string | null = null;

	const statusColors: Record<string, string> = {
		connected: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
		pending: 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400',
		disconnected: 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400'
	};

	const formatLastSeen = (ts: number | null): string => {
		if (!ts) return $i18n.t('Never');
		const diff = Math.floor((Date.now() / 1000) - ts);
		if (diff < 60) return $i18n.t('Just now');
		if (diff < 3600) return `${Math.floor(diff / 60)} ${$i18n.t('min ago')}`;
		if (diff < 86400) return `${Math.floor(diff / 3600)} ${$i18n.t('hr ago')}`;
		return `${Math.floor(diff / 86400)} ${$i18n.t('days ago')}`;
	};

	const handleAddDevice = async () => {
		addingDevice = true;
		try {
			const creds = await createDevice(localStorage.token, '');
			pendingCredentials = { id: creds.id, secret: creds.secret };
			showOnboarding = true;
		} catch (e: any) {
			toast.error(e ?? $i18n.t('Failed to register device'));
		} finally {
			addingDevice = false;
		}
	};

	const handleDelete = async (deviceId: string) => {
		deletingId = deviceId;
		try {
			await deleteDevice(localStorage.token, deviceId);
			devices.update((list) => list.filter((d) => d.id !== deviceId));
			toast.success($i18n.t('Device removed'));
		} catch (e: any) {
			toast.error(e ?? $i18n.t('Failed to remove device'));
		} finally {
			deletingId = null;
			confirmDeleteId = null;
		}
	};

	onMount(async () => {
		try {
			const list = await getDevices(localStorage.token);
			devices.set(list);
		} catch {
			// silent
		}
	});
</script>

{#if pendingCredentials}
	<DeviceOnboardingModal
		bind:show={showOnboarding}
		credentials={pendingCredentials}
		onClose={() => {
			pendingCredentials = null;
		}}
	/>
{/if}

<div class="flex flex-col gap-4">
	<div class="flex items-center justify-between">
		<h2 class="text-sm font-semibold dark:text-white">{$i18n.t('My Devices')}</h2>
		<button
			type="button"
			class="flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-xl bg-black dark:bg-white text-white dark:text-black font-medium hover:opacity-90 transition disabled:opacity-50"
			disabled={addingDevice}
			on:click={handleAddDevice}
		>
			{#if addingDevice}
				<div class="animate-spin rounded-full h-3.5 w-3.5 border-2 border-white/40 dark:border-black/40 border-t-white dark:border-t-black" />
			{:else}
				<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
					<path stroke-linecap="round" stroke-linejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
				</svg>
			{/if}
			{$i18n.t('Add New Device')}
		</button>
	</div>

	{#if $devices.length === 0}
		<div class="flex flex-col items-center gap-2 py-10 text-center text-sm text-gray-400 dark:text-gray-500">
			<svg xmlns="http://www.w3.org/2000/svg" class="size-8 opacity-40" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
				<path stroke-linecap="round" stroke-linejoin="round" d="M9 17.25v1.007a3 3 0 01-.879 2.122L7.5 21h9l-.621-.621A3 3 0 0115 18.257V17.25m6-12V15a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 15V5.25m18 0A2.25 2.25 0 0018.75 3H5.25A2.25 2.25 0 003 5.25m18 0H3" />
			</svg>
			<p>{$i18n.t('No devices yet. Add one to get started.')}</p>
		</div>
	{:else}
		<div class="flex flex-col gap-2">
			{#each $devices as device (device.id)}
				<div class="flex items-center gap-3 px-4 py-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900">
					<div class="flex-1 min-w-0">
						<div class="flex items-center gap-2">
							<span class="text-sm font-medium dark:text-white truncate">
								{device.name || $i18n.t('Unnamed device')}
							</span>
							<span class="text-xs px-1.5 py-0.5 rounded-md font-medium {statusColors[device.status] ?? statusColors.disconnected}">
								{device.status}
							</span>
						</div>
						<div class="flex items-center gap-3 mt-0.5 text-xs text-gray-400">
							<span class="font-mono truncate max-w-[180px]">{device.id}</span>
							<span>·</span>
							<span>{$i18n.t('Last seen')}: {formatLastSeen(device.last_seen_at)}</span>
						</div>
					</div>

					{#if confirmDeleteId === device.id}
						<div class="flex items-center gap-1.5 shrink-0">
							<span class="text-xs text-gray-500 dark:text-gray-400">{$i18n.t('Remove?')}</span>
							<button
								type="button"
								class="text-xs px-2 py-1 rounded-lg bg-red-500 text-white hover:bg-red-600 transition disabled:opacity-50"
								disabled={deletingId === device.id}
								on:click={() => handleDelete(device.id)}
							>
								{deletingId === device.id ? '...' : $i18n.t('Yes')}
							</button>
							<button
								type="button"
								class="text-xs px-2 py-1 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800 transition"
								on:click={() => (confirmDeleteId = null)}
							>
								{$i18n.t('Cancel')}
							</button>
						</div>
					{:else}
						<button
							type="button"
							class="text-gray-400 hover:text-red-500 transition shrink-0"
							title={$i18n.t('Remove device')}
							on:click={() => (confirmDeleteId = device.id)}
						>
							<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
								<path stroke-linecap="round" stroke-linejoin="round" d="M14.74 9l-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 01-2.244 2.077H8.084a2.25 2.25 0 01-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 00-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 013.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 00-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 00-7.5 0" />
							</svg>
						</button>
					{/if}
				</div>
			{/each}
		</div>
	{/if}
</div>
