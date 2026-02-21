<script lang="ts">
	import { getContext } from 'svelte';
	import { goto } from '$app/navigation';
	import { user } from '$lib/stores';
	import DeviceList from '$lib/components/devices/DeviceList.svelte';

	const i18n = getContext('i18n');
</script>

<svelte:head>
	<title>{$i18n.t('Devices')} · {$i18n.t('Open WebUI')}</title>
</svelte:head>

<div class="flex flex-col gap-6 w-full max-w-2xl mx-auto px-4 py-8">
	<div class="flex items-center gap-3">
		<button
			type="button"
			class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition"
			on:click={() => goto('/')}
		>
			<svg xmlns="http://www.w3.org/2000/svg" class="size-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
				<path stroke-linecap="round" stroke-linejoin="round" d="M10.5 19.5L3 12m0 0l7.5-7.5M3 12h18" />
			</svg>
		</button>
		<h1 class="text-xl font-semibold dark:text-white">{$i18n.t('Devices')}</h1>
	</div>

	<DeviceList />
</div>
