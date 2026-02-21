<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import type { WifiAccessPoint } from '$lib/types';
	import { exitDeviceAp, getDevices } from '$lib/apis/devices';
	import { DEVICE_AP_BASE_URL } from '$lib/constants';
	import { devices } from '$lib/stores';

	const i18n = getContext('i18n');

	export let selectedAp: WifiAccessPoint;
	export let onDone: () => void;

	onMount(() => {
		// Fire-and-forget: tell device to shut down softAP
		exitDeviceAp(DEVICE_AP_BASE_URL);

		// Refresh device list in store
		getDevices(localStorage.token)
			.then((list) => devices.set(list))
			.catch(() => {});
	});
</script>

<div class="flex flex-col gap-5">
	<div class="flex flex-col items-center gap-3 py-4 text-center">
		<div class="flex items-center justify-center size-14 rounded-full bg-green-100 dark:bg-green-900/30">
			<svg xmlns="http://www.w3.org/2000/svg" class="size-7 text-green-600 dark:text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
				<path stroke-linecap="round" stroke-linejoin="round" d="M4.5 12.75l6 6 9-13.5" />
			</svg>
		</div>

		<div>
			<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Device successfully connected!')}</h3>
			<p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
				{$i18n.t('Your device is now connected to')} <strong class="dark:text-white">{selectedAp.ssid}</strong>.
			</p>
		</div>
	</div>

	<div class="flex items-start gap-2 rounded-xl border border-yellow-200 dark:border-yellow-800 bg-yellow-50 dark:bg-yellow-900/20 px-4 py-3">
		<svg xmlns="http://www.w3.org/2000/svg" class="size-4 text-yellow-600 dark:text-yellow-400 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
			<path stroke-linecap="round" stroke-linejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
		</svg>
		<div class="text-sm text-yellow-800 dark:text-yellow-300">
			<p class="font-medium">{$i18n.t('The device hotspot has been closed.')}</p>
			<p class="mt-0.5">{$i18n.t('Remember to reconnect your laptop or phone to your regular WiFi network.')}</p>
		</div>
	</div>

	<button
		type="button"
		class="w-full py-2.5 px-4 rounded-xl bg-black dark:bg-white text-white dark:text-black text-sm font-medium hover:opacity-90 transition"
		on:click={onDone}
	>
		{$i18n.t('Done')}
	</button>
</div>
