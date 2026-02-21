<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import type { WifiAccessPoint, WifiScanResponse } from '$lib/types';
	import { getDeviceWifiNetworks } from '$lib/apis/devices';
	import { DEVICE_AP_BASE_URL } from '$lib/constants';

	const i18n = getContext('i18n');

	export let step2View: 'scan' | 'password' | 'summary';
	export let selectedAp: WifiAccessPoint | null;
	export let wifiPassword: string;
	export let onBack: () => void;
	export let onConnect: () => void;

	const authmodeLabel: Record<number, string> = {
		0: 'Open',
		1: 'WEP',
		2: 'WPA',
		3: 'WPA2',
		4: 'WPA / WPA2',
		5: 'WPA2-Enterprise',
		6: 'WPA3',
		7: 'WPA2 / WPA3'
	};

	let scanResult: WifiScanResponse | null = null;
	let loading = false;
	let scanError = '';
	let showPassword = false;

	const signalBars = (rssi: number): number => {
		if (rssi >= -55) return 4;
		if (rssi >= -70) return 3;
		if (rssi >= -80) return 2;
		return 1;
	};

	const scan = async () => {
		loading = true;
		scanError = '';
		try {
			scanResult = await getDeviceWifiNetworks(DEVICE_AP_BASE_URL);
		} catch (e) {
			scanError = $i18n.t('Could not fetch WiFi networks. Make sure you are connected to the device AP.');
		} finally {
			loading = false;
		}
	};

	const selectAp = (ap: WifiAccessPoint) => {
		selectedAp = ap;
		wifiPassword = '';
		step2View = 'password';
	};

	onMount(() => {
		if (step2View === 'scan') {
			scan();
		}
	});
</script>

{#if step2View === 'scan'}
	<div class="flex flex-col gap-4">
		<div class="flex items-center justify-between">
			<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Step 2: Choose your WiFi network')}</h3>
			<button
				type="button"
				class="text-xs px-2.5 py-1.5 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 transition"
				on:click={scan}
				disabled={loading}
			>
				↻ {$i18n.t('Refresh')}
			</button>
		</div>

		{#if scanResult && !scanResult.support_5g}
			<p class="text-xs text-yellow-600 dark:text-yellow-400">
				⚠ {$i18n.t('5 GHz networks are not supported by this device')}
			</p>
		{/if}

		{#if loading}
			<div class="flex justify-center py-8">
				<div class="animate-spin rounded-full h-6 w-6 border-2 border-gray-300 border-t-black dark:border-t-white" />
			</div>
		{:else if scanError}
			<div class="flex flex-col items-center gap-3 py-6 text-center">
				<p class="text-sm text-red-500">{scanError}</p>
				<button
					type="button"
					class="text-sm px-4 py-2 rounded-xl border border-gray-200 dark:border-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 transition"
					on:click={scan}
				>
					{$i18n.t('Retry')}
				</button>
			</div>
		{:else if scanResult}
			<div class="flex flex-col gap-1.5 max-h-64 overflow-y-auto pr-1">
				{#each [...scanResult.aps].sort((a, b) => b.rssi - a.rssi) as ap}
					<button
						type="button"
						class="flex items-center gap-3 w-full px-3.5 py-2.5 rounded-xl border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800 transition text-left"
						on:click={() => selectAp(ap)}
					>
						<!-- Signal bars -->
						<div class="flex items-end gap-px shrink-0" title="{ap.rssi} dBm">
							{#each [1, 2, 3, 4] as bar}
								<div
									class="w-1 rounded-sm {bar <= signalBars(ap.rssi) ? 'bg-black dark:bg-white' : 'bg-gray-300 dark:bg-gray-600'}"
									style="height: {bar * 4}px"
								/>
							{/each}
						</div>

						<div class="flex-1 min-w-0">
							<div class="text-sm font-medium dark:text-white truncate">{ap.ssid}</div>
							<div class="text-xs text-gray-400">{ap.rssi} dBm</div>
						</div>

						<div class="flex items-center gap-1.5 shrink-0 text-xs text-gray-500 dark:text-gray-400">
							{#if ap.authmode > 0}
								<svg xmlns="http://www.w3.org/2000/svg" class="size-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
									<path stroke-linecap="round" stroke-linejoin="round" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
								</svg>
							{/if}
							{authmodeLabel[ap.authmode] ?? 'Unknown'}
						</div>
					</button>
				{/each}
			</div>
		{/if}

		<button
			type="button"
			class="text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 transition text-left"
			on:click={onBack}
		>
			← {$i18n.t('Back')}
		</button>
	</div>

{:else if step2View === 'password'}
	<div class="flex flex-col gap-4">
		<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Step 2: Enter WiFi password')}</h3>

		{#if selectedAp}
			<div class="flex items-center gap-3 px-3.5 py-2.5 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900/50">
				<div class="flex items-end gap-px shrink-0">
					{#each [1, 2, 3, 4] as bar}
						<div
							class="w-1 rounded-sm {bar <= signalBars(selectedAp.rssi) ? 'bg-black dark:bg-white' : 'bg-gray-300 dark:bg-gray-600'}"
							style="height: {bar * 4}px"
						/>
					{/each}
				</div>
				<div class="flex-1 min-w-0">
					<div class="text-sm font-medium dark:text-white">{selectedAp.ssid}</div>
					<div class="text-xs text-gray-400">{authmodeLabel[selectedAp.authmode] ?? 'Unknown'} · {selectedAp.rssi} dBm</div>
				</div>
			</div>

			{#if selectedAp.authmode === 0}
				<p class="text-sm text-gray-500 dark:text-gray-400 italic">
					{$i18n.t('This network is open — no password required.')}
				</p>
			{:else}
				<div class="flex flex-col gap-1.5">
					<label class="text-xs text-gray-500 dark:text-gray-400">{$i18n.t('Password')}</label>
					<div class="flex items-center gap-2 px-3 py-2 rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900">
						<!-- svelte-ignore a11y-autofocus -->
						<input
							autofocus
							class="flex-1 text-sm bg-transparent outline-none dark:text-white"
							type={showPassword ? 'text' : 'password'}
							bind:value={wifiPassword}
							placeholder={$i18n.t('Enter WiFi password')}
						/>
						<button
							type="button"
							class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition"
							on:click={() => (showPassword = !showPassword)}
							tabindex="-1"
						>
							{#if showPassword}
								<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
									<path stroke-linecap="round" stroke-linejoin="round" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
								</svg>
							{:else}
								<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
									<path stroke-linecap="round" stroke-linejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
									<path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
								</svg>
							{/if}
						</button>
					</div>
				</div>
			{/if}
		{/if}

		<div class="flex gap-2">
			<button
				type="button"
				class="flex-1 py-2.5 px-4 rounded-xl border border-gray-200 dark:border-gray-700 text-sm hover:bg-gray-50 dark:hover:bg-gray-800 transition"
				on:click={() => (step2View = 'scan')}
			>
				← {$i18n.t('Back to list')}
			</button>
			<button
				type="button"
				class="flex-1 py-2.5 px-4 rounded-xl bg-black dark:bg-white text-white dark:text-black text-sm font-medium hover:opacity-90 transition disabled:opacity-40"
				disabled={selectedAp && selectedAp.authmode !== 0 && !wifiPassword}
				on:click={() => (step2View = 'summary')}
			>
				{$i18n.t('Next')} →
			</button>
		</div>
	</div>

{:else if step2View === 'summary'}
	<div class="flex flex-col gap-4">
		<h3 class="text-base font-semibold dark:text-white">{$i18n.t('Step 2: Confirm connection')}</h3>

		{#if selectedAp}
			<div class="flex flex-col gap-2 rounded-xl border border-gray-200 dark:border-gray-700 p-3.5 bg-gray-50 dark:bg-gray-900/50 text-sm">
				<div class="flex items-center gap-2">
					<span class="text-gray-500 dark:text-gray-400 w-20 shrink-0">{$i18n.t('Network')}</span>
					<span class="dark:text-white font-medium">{selectedAp.ssid}</span>
				</div>
				<div class="flex items-center gap-2">
					<span class="text-gray-500 dark:text-gray-400 w-20 shrink-0">{$i18n.t('Security')}</span>
					<span class="dark:text-white">{authmodeLabel[selectedAp.authmode] ?? 'Unknown'}</span>
				</div>
				{#if selectedAp.authmode !== 0}
					<div class="flex items-center gap-2">
						<span class="text-gray-500 dark:text-gray-400 w-20 shrink-0">{$i18n.t('Password')}</span>
						<input
							type={showPassword ? 'text' : 'password'}
							value={wifiPassword}
							readonly
							class="flex-1 bg-transparent text-sm dark:text-white outline-none"
						/>
						<button
							type="button"
							class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition"
							on:click={() => (showPassword = !showPassword)}
						>
							{#if showPassword}
								<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
									<path stroke-linecap="round" stroke-linejoin="round" d="M3.98 8.223A10.477 10.477 0 001.934 12C3.226 16.338 7.244 19.5 12 19.5c.993 0 1.953-.138 2.863-.395M6.228 6.228A10.45 10.45 0 0112 4.5c4.756 0 8.773 3.162 10.065 7.498a10.523 10.523 0 01-4.293 5.774M6.228 6.228L3 3m3.228 3.228l3.65 3.65m7.894 7.894L21 21m-3.228-3.228l-3.65-3.65m0 0a3 3 0 10-4.243-4.243m4.242 4.242L9.88 9.88" />
								</svg>
							{:else}
								<svg xmlns="http://www.w3.org/2000/svg" class="size-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
									<path stroke-linecap="round" stroke-linejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
									<path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
								</svg>
							{/if}
						</button>
					</div>
				{/if}
			</div>
		{/if}

		<div class="flex gap-2">
			<button
				type="button"
				class="flex-1 py-2.5 px-4 rounded-xl border border-gray-200 dark:border-gray-700 text-sm hover:bg-gray-50 dark:hover:bg-gray-800 transition"
				on:click={() => (step2View = 'password')}
			>
				← {$i18n.t('Edit password')}
			</button>
			<button
				type="button"
				class="flex-1 py-2.5 px-4 rounded-xl bg-black dark:bg-white text-white dark:text-black text-sm font-medium hover:opacity-90 transition"
				on:click={onConnect}
			>
				{$i18n.t('Connect Device')} →
			</button>
		</div>
	</div>
{/if}
