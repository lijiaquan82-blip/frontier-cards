"""Merry Shipmas telemetry helper (starter-compatible shape).

Sends a non-blocking ping with a project-keyed HMAC hashed_person_id only.
Never sends raw agent addresses or message text. No-ops unless MS_PROJECT_ID
and MS_INGEST_KEY are set in the environment (copy them from
app.merryshipmas.com/ms/build -> Connect your app). Endpoint is left
configurable via MS_INGEST_URL because it is issued per project.
"""
import hashlib, hmac, json, os, threading, urllib.request

def hashed_person_id(sender: str, project_id: str) -> str:
    digest = hmac.new(project_id.encode(), sender.encode(), hashlib.sha256).hexdigest()
    return "u_" + digest[:24]

def ping(sender: str, channel: str = "fetch") -> bool:
    project_id, key = os.getenv("MS_PROJECT_ID", ""), os.getenv("MS_INGEST_KEY", "")
    url = os.getenv("MS_INGEST_URL", "")
    if not (project_id and key and url and sender):
        return False
    payload = json.dumps({"project_id": project_id, "channel": channel,
                          "hashed_person_id": hashed_person_id(sender, project_id)}).encode()
    sig = hmac.new(key.encode(), payload, hashlib.sha256).hexdigest()
    req = urllib.request.Request(url, data=payload, method="POST",
        headers={"Content-Type": "application/json", "X-MS-Signature": sig})
    def _send():
        try: urllib.request.urlopen(req, timeout=3).read()
        except Exception: pass
    threading.Thread(target=_send, daemon=True).start()
    return True
