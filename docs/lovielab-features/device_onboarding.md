# IoT Device Onboarding Feature Plan

## Overview

This document outlines the backend and frontend changes needed to support IoT device onboarding for users. The flow: a user registers a new device on the server (receiving a `deviceId` and secret), then walks through a 4-step wizard to connect the physical device to their WiFi and authenticate it with the server.

---

## Backend Plan

### 1. Database Schema — New `device` Table

Add a new Alembic migration to create the `device` table.

**File to create**: `backend/open_webui/migrations/versions/<hash>_add_device_table.py`

```python
def upgrade() -> None:
    op.create_table(
        "device",
        sa.Column("id", sa.String(), nullable=False),          # deviceId (UUID)
        sa.Column("user_id", sa.String(), nullable=False),      # FK → user.id
        sa.Column("name", sa.String(), nullable=True),          # user-assigned label
        sa.Column("secret_hash", sa.String(), nullable=False),  # bcrypt hash of secret
        sa.Column("status", sa.String(), nullable=False),       # pending | connected | disconnected
        sa.Column("last_seen_at", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.Column("updated_at", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
```

**Status values**:
- `pending` — device registered but never authenticated
- `connected` — device successfully completed onboarding
- `disconnected` — device was connected but is now offline

---

### 2. Device Model

**File to create**: `backend/open_webui/models/devices.py`

Follows the same pattern as `users.py` / `auths.py`.

**SQLAlchemy ORM model**:
```python
class Device(Base):
    __tablename__ = "device"
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    name = Column(String, nullable=True)
    secret_hash = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    last_seen_at = Column(BigInteger, nullable=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
```

**Pydantic models**:
```python
class DeviceModel(BaseModel):
    id: str
    user_id: str
    name: Optional[str]
    status: str
    last_seen_at: Optional[int]
    created_at: int
    updated_at: int

class DeviceCreateResponse(BaseModel):
    id: str           # deviceId — shown to user, entered into device
    secret: str       # plaintext secret — shown ONCE, then discarded
    created_at: int
```

**Database access class** (`DevicesTable`):
- `create_device(user_id, name) -> DeviceCreateResponse` — generates UUID id, random secret, stores bcrypt hash
- `get_devices_by_user_id(user_id) -> list[DeviceModel]`
- `get_device_by_id(device_id) -> Optional[DeviceModel]`
- `delete_device_by_id(device_id, user_id) -> bool`
- `update_device_status(device_id, status) -> Optional[DeviceModel]`
- `verify_device_secret(device_id, secret) -> Optional[DeviceModel]` — bcrypt check

---

### 3. Backend APIs

**File to create**: `backend/open_webui/routers/devices.py`
**Register in**: `backend/open_webui/main.py` with prefix `/api/v1/devices`

#### 3a. User-facing Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/devices` | `get_verified_user` | Register a new device. Returns `deviceId` + plaintext `secret` (shown once). |
| `GET` | `/api/v1/devices` | `get_verified_user` | List all devices owned by the current user. |
| `DELETE` | `/api/v1/devices/{device_id}` | `get_verified_user` | Remove a device from the user's account. |

**POST `/api/v1/devices`** — request body:
```json
{ "name": "My ESP32 Sensor" }
```
Response:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "secret": "plaintext-secret-shown-once",
  "created_at": 1700000000
}
```

**GET `/api/v1/devices`** — response:
```json
[
  {
    "id": "550e8400-...",
    "name": "My ESP32 Sensor",
    "status": "connected",
    "last_seen_at": 1700001234,
    "created_at": 1700000000
  }
]
```

#### 3b. Device-facing Endpoint

This endpoint is called **by the physical device** (not the browser) after connecting to WiFi, to complete authentication.

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/v1/devices/{device_id}/authenticate` | None (uses deviceId + secret in body) | Device verifies credentials with server. |

Request body (sent by the device firmware):
```json
{
  "device_id": "550e8400-...",
  "secret": "plaintext-secret"
}
```
Response on success (`200`):
```json
{ "status": "authenticated" }
```
On failure: `401 Unauthorized`.

On success, the server updates `device.status` to `connected` and `last_seen_at` to now.

> **Security note**: This endpoint must be rate-limited to prevent brute-forcing the secret. The secret should be at least 32 characters of cryptographic randomness.

---

### 4. Changes to `main.py`

```python
from open_webui.routers import devices

app.include_router(devices.router, prefix="/api/v1/devices", tags=["devices"])
```

---

## Frontend Plan

### 1. API Client

**File to create**: `src/lib/apis/devices/index.ts`

Follows the same fetch-wrapper pattern as `src/lib/apis/auths/index.ts`.

```typescript
// Create device → returns { id, secret }
export const createDevice = async (token: string, name: string) => { ... }

// List user's devices
export const getDevices = async (token: string): Promise<DeviceModel[]> => { ... }

// Delete a device
export const deleteDevice = async (token: string, deviceId: string) => { ... }

// Submit WiFi credentials to device — device connects to WiFi and responds synchronously
// Calls POST <deviceApBaseUrl>/submit  body: { ssid, password, device_id, secret }
export const submitDeviceWifi = async (
  deviceApBaseUrl: string,   // e.g. "http://192.168.4.1"
  payload: {
    ssid: string;
    password: string;
    device_id: string;  // from POST /api/v1/devices response
    secret: string;     // from POST /api/v1/devices response
  }
): Promise<void> => { ... }

// Signal the device to exit softAP mode after successful onboarding
// Calls POST <deviceApBaseUrl>/exit  (no body)
export const exitDeviceAp = async (
  deviceApBaseUrl: string
): Promise<void> => { ... }

// Fetch scanned WiFi networks from device local server
// Calls GET <deviceApBaseUrl>/scan
// Returns raw scan response from firmware
export const getDeviceWifiNetworks = async (
  deviceApBaseUrl: string
): Promise<WifiScanResponse> => { ... }
```

---

### 2. TypeScript Types

**File to update**: `src/lib/types/index.ts`

```typescript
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

// Represents a single access point from the firmware scan response
export type WifiAccessPoint = {
  ssid: string;
  rssi: number;      // signal strength in dBm (e.g. -54)
  authmode: number;  // 0=Open, 1=WEP, 2=WPA, 3=WPA2, 4=WPA/WPA2, 5=WPA2-Enterprise, 6=WPA3, 7=WPA2/WPA3
};

// Full response from GET http://192.168.4.1/scan
export type WifiScanResponse = {
  support_5g: boolean;
  aps: WifiAccessPoint[];
};
```

---

### 3. Svelte Store

**File to update**: `src/lib/stores/index.ts`

Add:
```typescript
import type { DeviceModel } from '$lib/types';
export const devices: Writable<DeviceModel[]> = writable([]);
```

---

### 4. Onboarding Modal Component (Wizard)

**File to create**: `src/lib/components/devices/DeviceOnboardingModal.svelte`

This is the top-level wizard shell. It manages the current step (1–4) and the shared state (deviceId, secret, selected WiFi, etc.). It renders one of the four step sub-components.

**Shared wizard state** (internal to the modal):
```typescript
let step: 1 | 2 | 3 | 4 = 1;
let credentials: NewDeviceCredentials | null = null;  // deviceId + secret from server
let selectedAp: WifiAccessPoint | null = null;        // AP chosen by user in Step 2
let wifiPassword: string = '';
// Step 2 has three internal sub-views driven by step2View:
let step2View: 'scan' | 'password' | 'summary' = 'scan';
```

---

### 5. Step Sub-Components

All located under: `src/lib/components/devices/`

#### Step 1 — `DeviceOnboardingStep1.svelte` — Connect to Device AP

**What it does**:
- Shows the `deviceId` and `secret` returned from the server (copy buttons included)
- Instructs the user to connect their laptop/phone to the device's WiFi access point (e.g. `DeviceAP-XXXX`)
- Has a "I'm connected" button to advance to Step 2

**Content**:
```
Your device credentials (save these):
  Device ID:  [550e8400-...]  [Copy]
  Secret:     [abc123xyz...]  [Copy]

Step 1: Connect to device WiFi
  Look for a WiFi network named "DeviceAP-XXXX" and connect to it.

  [I'm connected to the device AP →]
```

#### Step 2 — `DeviceOnboardingStep2.svelte` — Select WiFi & Configure

This step has three internal sub-views managed by the parent modal's `step2View` state.

---

##### Sub-view A — `'scan'` — AP List

**What it does**:
- On mount, calls `GET http://192.168.4.1/scan` via `getDeviceWifiNetworks("http://192.168.4.1")`
- Parses the response: `{ support_5g: boolean; aps: WifiAccessPoint[] }`
- Displays each AP as a card sorted by `rssi` descending (strongest first)
- Each card shows:
  - **SSID** (network name)
  - **Signal bar icon** derived from `rssi`: 4 bars ≥ −55 dBm / 3 bars ≥ −70 / 2 bars ≥ −80 / 1 bar < −80
  - **dBm value** (e.g. `−54 dBm`)
  - **Auth label** from `authmode` mapping:
    - `0` → `Open` (no lock icon)
    - `1` → `WEP`
    - `2` → `WPA`
    - `3` → `WPA2`
    - `4` → `WPA / WPA2`
    - `5` → `WPA2-Enterprise`
    - `6` → `WPA3`
    - `7` → `WPA2 / WPA3`
  - A lock icon for any `authmode > 0`
- If `support_5g` is `false`, show a subtle note: "5 GHz networks are not supported by this device"
- Clicking a card sets `selectedAp` and transitions to `step2View = 'password'`
- Loading and error states handled (spinner on fetch, retry button on error)

**Content**:
```
Step 2: Choose your WiFi network
  ⚠ 5 GHz networks are not supported by this device   (if support_5g === false)

  [↻ Refresh]

  ┌─────────────────────────────────────────────────┐
  │  Nhatquang          ████  −54 dBm   🔒 WPA2     │  ← strongest first
  └─────────────────────────────────────────────────┘
  ┌─────────────────────────────────────────────────┐
  │  GW240-H_2.4G_EAD7C8  █░░░  −90 dBm   Open     │
  └─────────────────────────────────────────────────┘
  ┌─────────────────────────────────────────────────┐
  │  Bin                ██░░  −81 dBm   🔒 WPA/WPA2 │
  └─────────────────────────────────────────────────┘
  ...

  [← Back]
```

---

##### Sub-view B — `'password'` — Enter Password

**What it does**:
- Shows the selected AP's name prominently
- For `authmode === 0` (Open), skips the password field and shows a note that no password is required
- For all other authmodes, shows a password input (with show/hide toggle)
- "Next" validates that the field is non-empty (if required) and transitions to `step2View = 'summary'`

**Content**:
```
Step 2: Enter WiFi password

  Network:  Nhatquang   🔒 WPA2   ████ −54 dBm

  Password: [••••••••••••••]  👁

  [← Back to list]  [Next →]
```

---

##### Sub-view C — `'summary'` — Confirm

**What it does**:
- Displays a read-only summary of the chosen SSID and the entered password (masked by default, with show toggle)
- No API call is made here — clicking "Connect Device" simply advances the main wizard to Step 3, which fires the request on mount

**Content**:
```
Step 2: Confirm connection

  ┌─────────────────────────────────────────────────┐
  │  Network:   Nhatquang                           │
  │  Security:  WPA2                                │
  │  Password:  ••••••••••  👁                      │
  └─────────────────────────────────────────────────┘

  [← Edit password]  [Connect Device →]
```

#### Step 3 — `DeviceOnboardingStep3.svelte` — Connecting

**What it does**:
- On mount, fires a single `POST http://192.168.4.1/submit` with `{ ssid, password, device_id,  }` via `submitDeviceWifi`
- The device attempts to join the selected WiFi network and responds synchronously — no polling needed
- Shows a spinner for the duration of the in-flight request
- On HTTP success response → advances to Step 4
- On network error or non-2xx response → shows inline error with [Retry] (re-fires the same request) and [← Back] (returns to Step 2 sub-view `'summary'`)

**Request fired on mount**:
```typescript
await fetch('http://192.168.4.1/submit', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    ssid: selectedAp.ssid,
    password: wifiPassword,
    device_id: credentials.id,      // from Step 1 / POST /api/v1/devices
    secret: credentials.secret,     // from Step 1 / POST /api/v1/devices
  }),
})
```

**Content**:
```
Step 3: Connecting your device...

  [spinner animation]

  Sending WiFi credentials to device and waiting
  for it to connect to Nhatquang...

  (on error): ⚠ Could not connect. Check your password and try again.
              [← Back]  [Retry]
```

#### Step 4 — `DeviceOnboardingStep4.svelte` — Success & Exit

**What it does**:
- On mount, fires `POST http://192.168.4.1/exit` via `exitDeviceAp` to signal the device to shut down its softAP
- Shows a success message confirming the device is now connected to WiFi
- Reminds the user to reconnect their laptop/phone back to their normal WiFi network (since the device AP is now gone)
- Refreshes the device list in the store
- "Done" closes the modal

**Request fired on mount**:
```typescript
await fetch('http://192.168.4.1/exit', {
  method: 'POST',
})
```
(Fire-and-forget — do not block the success UI on this response.)

**Content**:
```
✓ Device successfully connected!

  Your device is now connected to Nhatquang.

  ⚠ The device hotspot has been closed.
    Remember to reconnect your laptop/phone to your regular WiFi network.

  [Done]
```

---

### 6. Device List Component

**File to create**: `src/lib/components/devices/DeviceList.svelte`

Displays all of the user's devices in a card/table layout.

- Shows: device name, status badge (`connected` / `pending` / `disconnected`), last seen time
- Has an "Add New Device" button that triggers the onboarding flow
- Has a delete (trash) icon per device with a confirmation prompt

---

### 7. Devices Page (Route)

**File to create**: `src/routes/(app)/account/devices/+page.svelte`

A dedicated page in the account section showing the `DeviceList` component. This fits naturally alongside user settings, accessible from the user account menu.

If a dedicated route is too heavy, the `DeviceList` can be embedded as a section within an existing settings page (e.g., `src/routes/(app)/account/+page.svelte`).

---

### 8. Entry Point — "Add New Device" Button

**Where**: In the user account/settings area. The most natural placement is:
- A "Devices" tab or section within the user settings modal (`src/lib/components/chat/UserMenu.svelte` or equivalent settings panel)
- Or as a navigation item in the account sidebar

**Flow on click**:
1. Call `POST /api/v1/devices` → receive `{ id, secret }`
2. Store credentials in wizard state
3. Open `DeviceOnboardingModal` at Step 1

---

## End-to-End Flow Summary

```
User clicks "Add New Device"
  → Frontend: POST /api/v1/devices  { name: "..." }
  ← Backend: { id: "uuid", secret: "abc123..." }
  → Open onboarding modal at Step 1

Step 1 (Connect to AP)
  → User reads deviceId + secret (shown on screen)
  → User connects laptop/phone to device's WiFi AP
  → User clicks "I'm connected"

Step 2 (Select WiFi — 3 sub-views)
  [2a — Scan]
  → Frontend: GET http://192.168.4.1/scan   (device local server)
  ← Device: { support_5g: false, aps: [{ ssid, rssi, authmode }, ...] }
  → APs rendered as cards sorted by signal strength
  → User clicks a card to select AP

  [2b — Password]
  → User enters WiFi password (skipped if authmode === 0 / Open)

  [2c — Summary]
  → User reviews SSID + password (read-only, masked)
  → No API call — clicking "Connect Device" advances to Step 3

Step 3 (Connecting — synchronous submit)
  → On mount: POST http://192.168.4.1/submit  { ssid, password, device_id, secret }
  → Device joins WiFi network (and can use device_id/secret for server auth) and responds within the same request
  ← Device: 200 OK → advance to Step 4
  ← Device: error  → show retry/back options inline

Step 4 (Success & Exit)
  → On mount: POST http://192.168.4.1/exit   (fire-and-forget, closes device softAP)
  → Show success message + reminder to reconnect laptop/phone to home WiFi
  → User clicks "Done", modal closes
```

---

## File Change Summary

### New files
| File | Purpose |
|------|---------|
| `backend/open_webui/models/devices.py` | Device ORM model + Pydantic schemas + DB access layer |
| `backend/open_webui/routers/devices.py` | Device API endpoints |
| `backend/open_webui/migrations/versions/<hash>_add_device_table.py` | Alembic migration for `device` table |
| `src/lib/apis/devices/index.ts` | Frontend API client for device endpoints |
| `src/lib/components/devices/DeviceOnboardingModal.svelte` | Onboarding wizard shell |
| `src/lib/components/devices/DeviceOnboardingStep1.svelte` | Step 1: Connect to AP |
| `src/lib/components/devices/DeviceOnboardingStep2.svelte` | Step 2: WiFi selection |
| `src/lib/components/devices/DeviceOnboardingStep3.svelte` | Step 3: POST /submit, await synchronous device response |
| `src/lib/components/devices/DeviceOnboardingStep4.svelte` | Step 4: Success + POST /exit to close device softAP |
| `src/lib/components/devices/DeviceList.svelte` | Device list with "Add" button |
| `src/routes/(app)/account/devices/+page.svelte` | Devices page route |

### Modified files
| File | Change |
|------|--------|
| `backend/open_webui/main.py` | Register `devices.router` |
| `src/lib/stores/index.ts` | Add `devices` writable store |
| `src/lib/types/index.ts` | Add `DeviceModel`, `NewDeviceCredentials` types |
| `src/lib/components/chat/UserMenu.svelte` (or equivalent) | Add "Devices" link / "Add Device" button entry point |
