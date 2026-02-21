export type Banner = {
	id: string;
	type: string;
	title?: string;
	content: string;
	url?: string;
	dismissible?: boolean;
	timestamp: number;
};

export enum TTS_RESPONSE_SPLIT {
	PUNCTUATION = 'punctuation',
	PARAGRAPHS = 'paragraphs',
	NONE = 'none'
}

export type DeviceModel = {
	id: string;
	name: string | null;
	status: 'pending' | 'connected' | 'disconnected';
	last_seen_at: number | null;
	created_at: number;
};

export type NewDeviceCredentials = {
	id: string;
	secret: string;
};

export type WifiAccessPoint = {
	ssid: string;
	rssi: number;
	authmode: number;
};

export type WifiScanResponse = {
	support_5g: boolean;
	aps: WifiAccessPoint[];
};
