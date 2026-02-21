<script lang="ts">
	import { getContext } from 'svelte';
	import type { NewDeviceCredentials, WifiAccessPoint } from '$lib/types';

	import Modal from '$lib/components/common/Modal.svelte';
	import XMark from '$lib/components/icons/XMark.svelte';
	import DeviceOnboardingStep1 from './DeviceOnboardingStep1.svelte';
	import DeviceOnboardingStep2 from './DeviceOnboardingStep2.svelte';
	import DeviceOnboardingStep3 from './DeviceOnboardingStep3.svelte';
	import DeviceOnboardingStep4 from './DeviceOnboardingStep4.svelte';

	const i18n = getContext('i18n');

	export let show = false;
	export let credentials: NewDeviceCredentials;
	export let onClose: () => void = () => {};

	// Wizard state
	let step: 1 | 2 | 3 | 4 = 1;
	let selectedAp: WifiAccessPoint | null = null;
	let wifiPassword: string = '';
	let step2View: 'scan' | 'password' | 'summary' = 'scan';

	const stepLabels = ['Connect', 'WiFi', 'Connecting', 'Done'];

	const close = () => {
		show = false;
		onClose();
	};

	const reset = () => {
		step = 1;
		selectedAp = null;
		wifiPassword = '';
		step2View = 'scan';
	};

	$: if (!show) {
		reset();
	}
</script>

<Modal bind:show size="sm">
	<div class="flex flex-col">
		<!-- Header -->
		<div class="flex items-center justify-between px-5 pt-4 pb-3">
			<div>
				<h2 class="text-base font-semibold dark:text-white">{$i18n.t('Add New Device')}</h2>
				<p class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
					{$i18n.t('Step')} {step} {$i18n.t('of')} 4 — {stepLabels[step - 1]}
				</p>
			</div>
			<button
				type="button"
				class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition"
				on:click={close}
			>
				<XMark className="size-5" />
			</button>
		</div>

		<!-- Step indicator -->
		<div class="flex gap-1 px-5 pb-4">
			{#each [1, 2, 3, 4] as s}
				<div
					class="h-1 flex-1 rounded-full transition-colors {s <= step ? 'bg-black dark:bg-white' : 'bg-gray-200 dark:bg-gray-700'}"
				/>
			{/each}
		</div>

		<!-- Step content -->
		<div class="px-5 pb-5">
			{#if step === 1}
				<DeviceOnboardingStep1
					{credentials}
					onNext={() => {
						step = 2;
						step2View = 'scan';
					}}
				/>
			{:else if step === 2}
				<DeviceOnboardingStep2
					bind:step2View
					bind:selectedAp
					bind:wifiPassword
					onBack={() => {
						step = 1;
					}}
					onConnect={() => {
						step = 3;
					}}
				/>
			{:else if step === 3 && selectedAp}
				<DeviceOnboardingStep3
					{credentials}
					{selectedAp}
					{wifiPassword}
					onSuccess={() => {
						step = 4;
					}}
					onBack={() => {
						step = 2;
						step2View = 'summary';
					}}
				/>
			{:else if step === 4 && selectedAp}
				<DeviceOnboardingStep4
					{selectedAp}
					onDone={close}
				/>
			{/if}
		</div>
	</div>
</Modal>
