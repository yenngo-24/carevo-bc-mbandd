"""Carevo local staff dashboard. Fictional demo data only."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template

app = Flask(__name__)
DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "demo_requests.jsonl"
PROGRESS_FILE = DATA_DIR / "intake_progress.jsonl"
ACTIVE_SECONDS = 15 * 60  # Calls without updates expire from the live list.


def read_json_lines(path):
    if not path.exists():
        return []
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue  # Ignore a partially written line.
            if isinstance(record, dict):
                records.append(record)
    return records


def read_requests():
    """Keep the existing completed records and the latest live stage per call."""
    completed = read_json_lines(DATA_FILE)[-100:][::-1]
    completed_ids = {item.get("call_id") for item in completed if item.get("call_id")}

    latest_by_id = {}
    for event in read_json_lines(PROGRESS_FILE):
        call_id = event.get("call_id")
        if call_id:
            latest_by_id[call_id] = event

    now = datetime.now(timezone.utc)
    active = []
    for event in latest_by_id.values():
        if event.get("stage") in ("Completed", "Incomplete"):
            continue
        if event.get("call_id") in completed_ids:
            continue
        try:
            updated = datetime.fromisoformat(event["updated_utc"])
            if updated.tzinfo is None:
                continue
            age = (now - updated).total_seconds()
        except (ValueError, TypeError, KeyError):
            continue
        if not 0 <= age <= ACTIVE_SECONDS:
            continue
        active.append(event)

    active.sort(key=lambda item: item.get("updated_utc", ""), reverse=True)
    return {"active": active, "completed": completed}


@app.get('/api/staff/token')
def staff_token():
    """Return a short-lived browser voice token on localhost only."""
    from twilio.jwt.access_token import AccessToken
    from twilio.jwt.access_token.grants import VoiceGrant

    fields = ['TWILIO_ACCOUNT_SID', 'TWILIO_API_KEY_SID',
              'TWILIO_API_KEY_SECRET', 'TWILIO_TWIML_APP_SID']
    cfg = {key: os.environ.get(key, '').strip() for key in fields}
    missing = [key for key in fields if not cfg[key]]
    if missing:
        return jsonify({'error': 'Missing configuration: ' + ', '.join(missing)}), 503
    token = AccessToken(cfg['TWILIO_ACCOUNT_SID'], cfg['TWILIO_API_KEY_SID'],
                        cfg['TWILIO_API_KEY_SECRET'], identity='carevo-staff-local',
                        ttl=900)
    token.add_grant(VoiceGrant(outgoing_application_sid=cfg['TWILIO_TWIML_APP_SID']))
    res = jsonify({'token': token.to_jwt().decode('utf-8') if isinstance(token.to_jwt(), bytes) else token.to_jwt()})
    res.headers['Cache-Control'] = 'no-store'
    return res


@app.get("/")
def home():
    return render_template("dashboard.html")


@app.get("/api/requests")
def requests():
    response = jsonify(read_requests())
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    # Staff dashboard is local-only, never exposed through ngrok on port 5000.
    app.run(host="127.0.0.1", port=5001, debug=False)
