import { WEBUI_API_BASE_URL } from '$lib/constants';
import type { DeviceModel, WifiScanResponse } from '$lib/types';

export const createDevice = async (token: string, name: string): Promise<{ id: string; secret: string; created_at: number }> => {
	let error = null;

	const res = await fetch(`${WEBUI_API_BASE_URL}/devices`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`
		},
		body: JSON.stringify({ name })
	})
		.then(async (res) => {
			if (!res.ok) throw await res.json();
			return res.json();
		})
		.catch((err) => {
			console.error(err);
			error = err.detail;
			return null;
		});

	if (error) {
		throw error;
	}

	return res;
};

export const getDevices = async (token: string): Promise<DeviceModel[]> => {
	let error = null;

	const res = await fetch(`${WEBUI_API_BASE_URL}/devices`, {
		method: 'GET',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`
		}
	})
		.then(async (res) => {
			if (!res.ok) throw await res.json();
			return res.json();
		})
		.catch((err) => {
			console.error(err);
			error = err.detail;
			return null;
		});

	if (error) {
		throw error;
	}

	return res;
};

export const deleteDevice = async (token: string, deviceId: string): Promise<boolean> => {
	let error = null;

	const res = await fetch(`${WEBUI_API_BASE_URL}/devices/${deviceId}`, {
		method: 'DELETE',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`
		}
	})
		.then(async (res) => {
			if (!res.ok) throw await res.json();
			return res.json();
		})
		.catch((err) => {
			console.error(err);
			error = err.detail;
			return null;
		});

	if (error) {
		throw error;
	}

	return res;
};

export const getDeviceWifiNetworks = async (deviceApBaseUrl: string): Promise<WifiScanResponse> => {
	const res = await fetch(`${deviceApBaseUrl}/scan`, {
		method: 'GET'
	});

	if (!res.ok) {
		throw new Error(`Failed to scan WiFi networks: ${res.status}`);
	}

	return res.json();
};

export const submitDeviceWifi = async (
	deviceApBaseUrl: string,
	payload: {
		ssid: string;
		password: string;
		device_id: string;
		secret: string;
	}
): Promise<void> => {
	const res = await fetch(`${deviceApBaseUrl}/submit`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload)
	});

	if (!res.ok) {
		throw new Error(`Device failed to connect: ${res.status}`);
	}
};

export const exitDeviceAp = async (deviceApBaseUrl: string): Promise<void> => {
	// Fire-and-forget — ignore errors
	fetch(`${deviceApBaseUrl}/exit`, { method: 'POST' }).catch(() => {});
};
