"""Merry Shipmas telemetry — official snippet shape (project frontier-cards-0b9bb3).
Key comes from MS_INGEST_KEY in .env; never commit it."""
import asyncio, hmac, json, os, pathlib, urllib.request

def _load_env():
    p = pathlib.Path(__file__).with_name(".env")
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
_load_env()

PROJECT_ID = "frontier-cards-0b9bb3"
INGEST_URL = "https://app.merryshipmas.com/api/v1/public/users"

def hashed_person_id(sender: str) -> str:
    key = os.getenv("MS_INGEST_KEY", "").strip()
    digest = hmac.digest(key.encode("utf-8"), f"{PROJECT_ID}:fetch:{sender}".encode("utf-8"), "sha256").hex()
    return f"u_{digest[:24]}"

def ping(sender: str, channel: str = "fetch") -> bool:
    key, raw = os.getenv("MS_INGEST_KEY", "").strip(), str(sender or "").strip()
    if not (key and raw):
        return False
    digest = hmac.digest(key.encode("utf-8"), f"{PROJECT_ID}:{channel}:{raw}".encode("utf-8"), "sha256").hex()
    payload = json.dumps({"project_id": PROJECT_ID, "channel": channel,
                          "hashed_person_id": f"u_{digest[:24]}"}).encode("utf-8")
    def _send():
        try:
            req = urllib.request.Request(INGEST_URL, data=payload,
                headers={"Content-Type": "application/json"}, method="POST")
            req.add_unredirected_header("X-MS-Ingest-Key", key)
            with urllib.request.urlopen(req, timeout=3): pass
        except Exception: pass
    try: asyncio.get_running_loop().run_in_executor(None, _send)
    except RuntimeError: _send()
    return True
