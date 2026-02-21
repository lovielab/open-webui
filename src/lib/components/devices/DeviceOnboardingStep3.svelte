<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import type { NewDeviceCredentials, WifiAccessPoint } from '$lib/types';
	import { submitDeviceWifi } from '$lib/apis/devices';
	import { DEVICE_AP_BASE_URL } from '$lib/constants';

	const i18n = getContext('i18n');

	export let credentials: NewDeviceCredentials;
	export let selectedAp: WifiAccessPoint;
	export let wifiPassword: string;
	export let onSuccess: () => void;
	export let onBack: () => void;

	let loading = true;
	let error = '';

	const submit = async () => {
		loading = true;
		error = '';
		try {
			await submitDeviceWifi(DEVICE_AP_BASE_URL, {
				ssid: selectedAp.ssid,
				password: wifiPassword,
				device_id: credentials.id,
				secret: credentials.secret
			});
			onSuccess();
		} catch (e: any) {
			error = e?.message ?? $i18n.t('Could not connect. Check your password and try again.');
		} finally {
			loading = false;
		}
	};

	onMount(() => {
		submit();
	});
</script>

<div class="flex flex-col gap-5 items-center text-center">
	<h3 class="text-base font-semibold dark:text-white self-start">
		{$i18n.t('Step 3: Connecting your device...')}
	</h3>

	{#if loading}
		<div class="py-6 flex flex-col items-center gap-4">
			<div class="animate-spin rounded-full h-8 w-8 border-2 border-gray-300 border-t-black dark:border-t-white" />
			<p class="text-sm text-gray-500 dark:text-gray-400 max-w-xs">
				{$i18n.t('Sending WiFi credentials to device and waiting for it to connect to')} <strong class="dark:text-white">{selectedAp.ssid}</strong>...
			</p>
		</div>
	{:else if error}
		<div class="py-4 flex flex-col items-center gap-4 w-full">
			<div class="flex items-start gap-2 rounded-xl border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20 px-4 py-3 text-left w-full">
				<svg xmlns="http://www.w3.org/2000/svg" class="size-4 text-red-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
					<path stroke-linecap="round" stroke-linejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
				</svg>
				<p class="text-sm text-red-700 dark:text-red-300">{error}</p>
			</div>

			<div class="flex gap-2 w-full">
				<button
					type="button"
					class="flex-1 py-2.5 px-4 rounded-xl border border-gray-200 dark:border-gray-700 text-sm hover:bg-gray-50 dark:hover:bg-gray-800 transition"
					on:click={onBack}
				>
					← {$i18n.t('Back')}
				</button>
				<button
					type="button"
					class="flex-1 py-2.5 px-4 rounded-xl bg-black dark:bg-white text-white dark:text-black text-sm font-medium hover:opacity-90 transition"
					on:click={submit}
				>
					{$i18n.t('Retry')}
				</button>
			</div>
		</div>
	{/if}
</div>
