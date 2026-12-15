# Carevo – Multilingual AI receptionist (English staff dashboard)

## Changes
- Retains AI-use consent (1 agree / 2 decline) before language selection.
- Language menu: 1 English, 2 Spanish, 3 Japanese, 4 Vietnamese.
- Twilio speech recognition: en-US / es-ES / ja-JP / vi-VN (`experimental_conversations`).
- Twilio TTS: Japanese/ Vietnamese use explicitly specified Google standard voices; English and Spanish use existing account language mapping.
- `clinic_info.json`: the same 11 FAQ entries, each with English, Spanish, Japanese and Vietnamese approved responses.
- Gemini 2.5 Flash classifies every patient utterance and returns a short English translation plus English/romanized name and appointment preference.
- Staff-facing fields (`request_summary`, `fictional_name`, `preferred_time`, `intent`, stages) are written in English. Dashboard UI remains in English. Language field identifies the caller's language.
- Gemini failure does not cause non-English text to be silently stored as English. The request is marked for translation review instead.

## Windows start-up (PowerShell 5.1)

**Terminal 3 – ngrok**: `ngrok http 5000`. Confirm the forwarding URL; the existing domain may remain unchanged.

**Terminal 1 – Flask** (run from the Carevo folder, with `.venv` already created):

```powershell
.\.venv\Scripts\Activate.ps1
$env:PUBLIC_BASE_URL = "https://rack-tadpole-glacial.ngrok-free.dev"
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable("GEMINI_API_KEY", "User")
$env:SAVE_DEMO_REQUESTS = "1"
python app.py
```

**Terminal 2 – Dashboard**:

```powershell
.\.venv\Scripts\Activate.ps1
python dashboard.py
```

Dashboard: http://127.0.0.1:5001

Twilio custom TwiML URL: `${PUBLIC_BASE_URL}/voice` (the actual current ngrok base URL plus `/voice`).

## Installation
Back up the current `app.py` and `clinic_info.json`, then replace BOTH with this version. Keep the existing `data` directory and existing dashboard files. The ZIP also includes unchanged dashboard files for convenience.

## Test sentences
- Japanese language (3): 「来週の金曜日に予約を取りたいです。」 Name: 「山田太郎です。」
- Vietnamese language (4): "Tôi muốn đặt lịch hẹn vào thứ Sáu tuần tới." Name: "Tôi tên là Nguyễn Văn An."
- FAQ Japanese: 「無料の駐車場はありますか？」
- FAQ Vietnamese: "Phòng khám có bãi đỗ xe miễn phí không?"
- Dashboard expected: English intent `APPOINTMENT`, English request summary, English preferred time (e.g. `next Friday`), Latin-script name.

## Known constraints
- Actual Twilio language-voice synthesis, STT accuracy, Gemini translation and free-trial account availability need end-to-end telephone verification.
- Standard voices can have Twilio usage costs depending on plan and trial balance. This ZIP does not switch to premium/generative voices.
- The previously existing appointment completion flow remains unchanged: if `next Friday` is extracted it may finish intake without separately asking for a time of day.
- Staff handoff is implemented using Twilio Conference and the browser dashboard. Appointment calls are handed off when a name and preferred time have been collected.
