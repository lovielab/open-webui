<script lang="ts">
	import { getContext } from 'svelte';
	import type { NewDeviceCredentials } from '$lib/types';

	const i18n = getContext('i18n');

	export let credentials: NewDeviceCredentials;
	export let onNext: () => void;

	let copiedId = false;
	let copiedSecret = false;

	const copyToClipboard = async (text: string, type: 'id' | 'secret') => {
		await navigator.clipboard.writeText(text);
		if (type === 'id') {
			copiedId = true;
			setTimeout(() => (copiedId = false), 2000);
		} else {
			copiedSecret = true;
			setTimeout(() => (copiedSecret = false), 2000);
		}
	};
</script>

<div class="flex flex-col gap-5">
	<div>
		<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Your device credentials')}</h3>
		<p class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
			{$i18n.t('Save these — the secret will not be shown again.')}
		</p>
	</div>

	<div class="flex flex-col gap-2 rounded-xl border border-gray-200 dark:border-gray-700 p-3.5 bg-gray-50 dark:bg-gray-900/50 text-sm">
		<!-- Device ID -->
		<div class="flex items-center gap-2">
			<span class="text-gray-500 dark:text-gray-400 w-20 shrink-0">{$i18n.t('Device ID')}</span>
			<code class="flex-1 font-mono text-xs truncate dark:text-white">{credentials.id}</code>
			<button
				type="button"
				class="text-xs px-2 py-1 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 transition shrink-0"
				on:click={() => copyToClipboard(credentials.id, 'id')}
			>
				{copiedId ? $i18n.t('Copied!') : $i18n.t('Copy')}
			</button>
		</div>

		<!-- Secret -->
		<div class="flex items-center gap-2">
			<span class="text-gray-500 dark:text-gray-400 w-20 shrink-0">{$i18n.t('Secret')}</span>
			<code class="flex-1 font-mono text-xs truncate dark:text-white">{credentials.secret}</code>
			<button
				type="button"
				class="text-xs px-2 py-1 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 transition shrink-0"
				on:click={() => copyToClipboard(credentials.secret, 'secret')}
			>
				{copiedSecret ? $i18n.t('Copied!') : $i18n.t('Copy')}
			</button>
		</div>
	</div>

	<div class="flex flex-col gap-1.5">
		<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Step 1: Connect to device WiFi')}</h3>
		<p class="text-sm text-gray-600 dark:text-gray-300">
			{$i18n.t('Look for a WiFi network named')} <strong class="font-semibold dark:text-white">DeviceAP-XXXX</strong> {$i18n.t('and connect your laptop or phone to it.')}
		</p>
	</div>

	<button
		type="button"
		class="w-full py-2.5 px-4 rounded-xl bg-black dark:bg-white text-white dark:text-black text-sm font-medium hover:opacity-90 transition"
		on:click={onNext}
	>
		{$i18n.t("I'm connected to the device AP")} →
	</button>
</div>
