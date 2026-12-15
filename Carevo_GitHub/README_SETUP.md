# Carevo — Four-language intake + browser staff handoff

This package merges the three Python/HTML files uploaded on December 13 with the prior staff handoff prototype. It preserves consent, English/Spanish/Japanese/Vietnamese intake, Gemini 2.5 Flash, bilingual/multilingual FAQ, English-only dashboard records, existing dashboard and recording JSONL data compatibility. The `data` directory is intentionally omitted so existing records are preserved.

## What happens during transfer

- Caller requests a human. Gemini classifies `STAFF`.
- Carevo asks for their name, then reads the transfer message and places the caller into a Twilio Conference (`carevo-<CallSid>`).
- The dashboard on `http://127.0.0.1:5001` shows `Waiting for staff` with `Connect to patient` beside the caller summary.
- Staff clicks Connect, allows microphone access, and enters the same conference through Twilio Voice JavaScript SDK.
- The staff can speak to the caller. When the staff leaves the conference, Twilio sends the patient call back to `/transfer/finished`, and Carevo marks the intake complete.

The standard appointment workflow still SAVES the request and ends the call. Staff transfer is triggered by an explicitly recognized `STAFF` intent, not by every appointment request.

## Before installing (Windows PowerShell 5.1)

1. Stop Flask and Dashboard using `Ctrl+C` in their PowerShell windows. Leave ngrok running if convenient.
2. Back up your original `app.py`, `dashboard.py`, `templates/dashboard.html`, and `clinic_info.json`.
3. Replace those four files with the four from this ZIP. **Do not overwrite your `data/` directory or `.venv/`.**
4. Your `clinic_info.json` might have custom edits. Compare before replacing it; the version here is the 11-item four-language FAQ shipped in the prior prototype.

## Twilio Console settings

- TwiML App `Carevo-Staff-Voice` (SID `AP...`) → Voice Request URL = `https://rack-tadpole-glacial.ngrok-free.dev/staff/join` (HTTP POST).
- Keep the existing incoming Carevo test route at `https://rack-tadpole-glacial.ngrok-free.dev/voice`.
- If ngrok Forwarding hostname changes, update BOTH the TwiML App URL and the Flask PUBLIC_BASE_URL.

## Environment variables

You already saved `TWILIO_API_KEY_SID` (SK...), `TWILIO_API_KEY_SECRET`, and `TWILIO_TWIML_APP_SID` (AP...). Two more are required:

- `TWILIO_ACCOUNT_SID` (AC...): account ID shown on the Console homepage; this is *not* your API Key SID.
- `TWILIO_AUTH_TOKEN`: the **account Auth Token**, available from Twilio Console under account settings. It is not the API Key Secret. This is needed to verify webhook signatures on the new endpoints.

To save SID securely without printing it:

```powershell
$sid = Read-Host 'Paste Twilio Account SID'
[Environment]::SetEnvironmentVariable('TWILIO_ACCOUNT_SID', $sid.Trim(), 'User')
Remove-Variable sid
```

To save the account Auth Token securely:

```powershell
$secure = Read-Host 'Paste Twilio Account Auth Token' -AsSecureString
$plain = [System.Net.NetworkCredential]::new('', $secure).Password
[Environment]::SetEnvironmentVariable('TWILIO_AUTH_TOKEN', $plain, 'User')
Remove-Variable secure, plain
```

Never copy token/secret values into chat, logs, screenshots, or source control.

## Twilio browser Voice SDK (required)

Twilio Voice JS SDK 2.x is distributed as an npm package (not by the old Twilio CDN); this ZIP cannot include the SDK binary. Install Node.js/npm if `npm --version` is not recognized, then use PowerShell in the Carevo folder:

```powershell
npm install --no-save @twilio/voice-sdk
New-Item -ItemType Directory -Force .\static | Out-Null
Copy-Item .\node_modules\@twilio\voice-sdk\dist\twilio.min.js .\static\twilio.min.js
```

Check that `static/twilio.min.js` exists before trying to connect.

## Starting — three PowerShell windows

**1: Flask + Gemini, port 5000**

```powershell
cd 'C:\path\to\carevo_mvp'
.\.venv\Scripts\Activate.ps1
$env:PUBLIC_BASE_URL = 'https://rack-tadpole-glacial.ngrok-free.dev'
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable('GEMINI_API_KEY','User')
$env:TWILIO_AUTH_TOKEN = [Environment]::GetEnvironmentVariable('TWILIO_AUTH_TOKEN','User')
$env:SAVE_DEMO_REQUESTS = '1'
python app.py
```

**2: Staff Dashboard, port 5001**

```powershell
cd 'C:\path\to\carevo_mvp'
.\.venv\Scripts\Activate.ps1
'TWILIO_ACCOUNT_SID','TWILIO_API_KEY_SID','TWILIO_API_KEY_SECRET','TWILIO_TWIML_APP_SID' | ForEach-Object {
  [Environment]::SetEnvironmentVariable($_,[Environment]::GetEnvironmentVariable($_,'User'),'Process')
}
python dashboard.py
```

**3: ngrok**

```powershell
ngrok http 5000
```

Dashboard URL: `http://127.0.0.1:5001`

## Test

1. Start a test call via the existing Twilio method, consent, and choose a language.
2. Say, `I want to speak to a staff member.` and then provide a name.
3. The caller hears a hold message; dashboard shows `Waiting for staff`.
4. Click `Connect to patient`, grant microphone access, and speak with the caller.
5. End the staff call. Confirm final record in dashboard.

## Test status and limitations

- A live Twilio Conference and browser staff handoff test was completed on December 13, 2026. Further end-to-end testing is required.
- Staff can connect only while the Flask process retains the call session (in-memory). Restarting Flask during an active call loses it.
- Dashboard token endpoint is bound to localhost and has no user authentication. Do not expose it through ngrok or a public reverse proxy.
- Appointment calls are automatically handed off after collecting the caller's name and preferred time. STAFF requests are handed off after collecting the name.
- Calls / SDK use incur Twilio usage charges after upgrading. Keep recharge off if you do not want automatic top-ups.
- Existing demo remains a prototype; additional controls are necessary before any production use.
