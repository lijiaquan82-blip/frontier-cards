"""Frontier Cards — single-file Agentverse hosted agent.

Paste this whole file into the Agentverse hosted-agent editor.
Set MS_INGEST_KEY and NEBIUS_API_KEY in the hosted agent's Secrets
(never paste keys into code). Pasted text is extracted by DeepSeek
V4.1 Flash on Nebius Token Factory, with deterministic fallback. No local imports: deck logic + Shipmas telemetry + Chat
Protocol handler are all inlined.
"""
import asyncio
import hmac
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone
from uuid import uuid4

# ---------------------------------------------------------------- deck logic
SAMPLES = {
    "sample://solid-state": {
        "title": "Amorphous halide solid electrolyte cycles at -50C",
        "source": "Nature Nanotechnology (sample data)",
        "date": "2026-12-09",
        "text": "Researchers built a halide-polyanion network solid electrolyte by ball milling. "
                "A laboratory all-solid-state cell cycled at -50 degrees Celsius. "
                "Another cell cycled under only 5 MPa stack pressure. "
                "Conductivity and cycle count were not disclosed in the abstract."},
    "sample://sodium": {
        "title": "Sodium-ion storage system ships for grid pilot",
        "source": "Company announcement (sample data)",
        "date": "2026-12-10",
        "text": "A sodium-ion energy storage system entered batch production and first delivery. "
                "The vendor claims 15000 cycles and drop-in switching with lithium systems. "
                "Shipment volume and cost were not disclosed."},
}
DEFAULT_SAMPLE = "sample://solid-state"
# ------------------------------------------------- Nebius Token Factory
# OpenAI-compatible endpoint (Nebius Power-Up requirement: public repo
# shows endpoint + model ID). Key comes only from the environment /
# Agentverse Secrets -- never hardcode it.
NEBIUS_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
NEBIUS_CHAT_URL = NEBIUS_BASE_URL + "/chat/completions"
NEBIUS_MODEL_DISPLAY = "DeepSeek V4.1 Flash 1017 fast"
# TODO(user): verify this exact model ID on the Token Factory model
# catalog page for DeepSeek V4.1 Flash 1017 fast; override via NEBIUS_MODEL env.
DEFAULT_NEBIUS_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast"

def _nebius_model():
    return (os.environ.get("NEBIUS_MODEL") or os.environ.get("NEBIUS_MODEL_ID")
            or DEFAULT_NEBIUS_MODEL).strip()

def _nebius_extract(text):
    """Call Nebius to extract deck fields. Returns (dict|None, latency_ms).
    Any failure (no key, HTTP 402/no balance, timeout, bad JSON) -> None,
    and the caller falls back to deterministic extraction."""
    start = time.time()
    def _ms():
        return int(round((time.time() - start) * 1000))
    key = os.environ.get("NEBIUS_API_KEY", "").strip()
    if not key:
        return None, _ms()
    payload = json.dumps({
        "model": _nebius_model(),
        "messages": [
            {"role": "system", "content":
             "Extract a source-backed research card deck from the user's text. "
             "Use only facts present in the text; never invent numbers, dates, "
             "or sources. Reply with ONLY a JSON object with string keys: "
             "title, what_happened, why_it_matters, caveat, source. "
             "what_happened <= 60 words; why_it_matters <= 40 words; caveat "
             "names what is undisclosed/unverified, or says to verify against "
             "the primary source."},
            {"role": "user", "content": text[:6000]},
        ],
        "temperature": 0.2,
        "max_tokens": 500,
    }).encode("utf-8")
    try:
        req = urllib.request.Request(
            NEBIUS_CHAT_URL, data=payload, method="POST",
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            return None, _ms()
        content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip())
        try:
            fields = json.loads(content)
        except ValueError:
            m = re.search(r"\{.*\}", content, re.S)
            if not m:
                return None, _ms()
            fields = json.loads(m.group(0))
        out = {}
        for k in ("title", "what_happened", "why_it_matters", "caveat"):
            v = fields.get(k)
            if not (isinstance(v, str) and v.strip()):
                return None, _ms()
            out[k] = v.strip()
        src = fields.get("source") or fields.get("primary_source")
        out["source"] = src.strip() if isinstance(src, str) and src.strip() else ""
        return out, _ms()
    except Exception:
        return None, _ms()

def _model_footer(kind, used_model, latency_ms):
    if used_model:
        return (f"Model: {NEBIUS_MODEL_DISPLAY} ({_nebius_model()}) via "
                f"Nebius Token Factory · latency {latency_ms}ms")
    if kind == "pasted":
        return (f"Model: {NEBIUS_MODEL_DISPLAY} via Nebius Token Factory "
                f"(fallback: deterministic extraction) · latency {latency_ms}ms")
    return (f"Model pipeline: {NEBIUS_MODEL_DISPLAY} via Nebius Token Factory "
            f"for pasted text · sample deck, deterministic extraction · "
            f"latency {latency_ms}ms")

URL_RE = re.compile(r"https?://[^\s]+")


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+", text.strip()) if len(s.strip()) > 12]


def _why(text):
    t = text.lower()
    if any(k in t for k in ("solid", "electrolyte", "固态")):
        return "Low-temperature and low-pressure operation are two practical gates for all-solid-state batteries; missing performance numbers still need checking."
    if any(k in t for k in ("sodium", "钠")):
        return "Sodium-ion is moving from announcements to delivered storage systems; cost and shipment volume decide whether it scales."
    if any(k in t for k in ("ai", "model", "agent")):
        return "It changes what builders can ship this week, not just what demos can show."
    return "It is a concrete, source-backed update readers can verify and act on."


def build_deck(raw: str) -> dict:
    """Input: sample://key, a URL (offline fallback), or pasted text."""
    raw = (raw or "").strip()
    raw = re.sub(r"@agent1q[a-z0-9]+", "", raw).strip()
    for k in SAMPLES:
        if k in raw:
            raw = k
            break
    simulated, note, kind = False, "", "pasted"
    if not raw:
        raw, simulated, note, kind = DEFAULT_SAMPLE, True, "Empty input: showing the built-in sample instead.", "sample"
    if raw in SAMPLES:
        d = SAMPLES[raw]
        simulated = True
        kind = "sample"
        title, source, date, text = d["title"], d["source"], d["date"], d["text"]
    elif URL_RE.fullmatch(raw):
        d = SAMPLES[DEFAULT_SAMPLE]
        simulated = True
        kind = "sample"
        title, source, date, text = d["title"], f"Link received ({raw}) — fetch unavailable offline, sample shown", d["date"], d["text"]
        note = "Could not fetch that link in offline demo mode. Paste the article text instead; here is a sample deck so you can see the format."
    else:
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
        title = lines[0][:110] if lines else "Untitled update"
        source = next((l for l in lines[1:] if l.lower().startswith(("source:", "来源"))), "Pasted text (user-provided)")
        source = re.sub(r"^(source:|来源[:：]?)\s*", "", source, flags=re.I)
        date = next((m.group(0) for l in lines for m in [re.search(r"20\d{2}-\d{2}-\d{2}", l)] if m), "")
        text = " ".join(lines[1:]) if len(lines) > 1 else raw
    sents = _sentences(text) or [text[:220]]
    what = " ".join(sents[:2])
    caveat = next((s for s in sents if any(k in s.lower() for k in ("not disclosed", "not been", "未披露", "sample"))),
                  "Verify numbers against the primary source before posting.")
    why = _why(title + " " + text)
    used_model, latency_ms = False, 0
    if kind == "pasted":
        extracted, latency_ms = _nebius_extract(raw)
        if extracted:
            used_model = True
            title = extracted["title"][:110]
            what = extracted["what_happened"]
            why = extracted["why_it_matters"]
            caveat = extracted["caveat"]
            if extracted["source"]:
                source = extracted["source"]
    footer = _model_footer(kind, used_model, latency_ms)
    return {
        "title": title, "what_happened": what, "primary_source": source, "date": date,
        "why_it_matters": why, "caveat": caveat,
        "model": _nebius_model(), "model_display": NEBIUS_MODEL_DISPLAY,
        "model_used": used_model, "latency_ms": latency_ms, "model_footer": footer,
        "simulated": simulated, "note": note,
        "pages": [
            {"kind": "cover", "headline": title, "sub": "Frontier Cards · source-backed research deck"},
            {"kind": "content", "section": "What happened", "body": what[:280]},
            {"kind": "content", "section": "Why it matters", "body": why},
            {"kind": "source", "section": "Primary source",
             "body": f"{source}" + (f" · {date}" if date else "") + f"\nCaveat: {caveat}\n{footer}"},
        ],
    }


def deck_to_text(deck: dict) -> str:
    lines = [f"🃏 {deck['title']}", "", f"What happened: {deck['what_happened']}",
             f"Primary source: {deck['primary_source']}" + (f" ({deck['date']})" if deck['date'] else ""),
             f"Why it matters: {deck['why_it_matters']}", f"Caveat: {deck['caveat']}", "",
             "Card deck: " + " → ".join(p["kind"] for p in deck["pages"])]
    if deck.get("note"):
        lines += ["", deck["note"]]
    if deck.get("simulated"):
        lines += ["[Sample/simulated data — paste real text for a real deck]"]
    if deck.get("model_footer"):
        lines += ["", deck["model_footer"]]
    return "\n".join(lines)


# ---------------------------------------------------------------- telemetry
PROJECT_ID = "frontier-cards-0b9bb3"
INGEST_URL = "https://app.merryshipmas.com/api/v1/public/users"


def hashed_person_id(sender: str) -> str:
    key = os.environ.get("MS_INGEST_KEY", "").strip()
    digest = hmac.digest(key.encode("utf-8"),
                         f"{PROJECT_ID}:fetch:{sender}".encode("utf-8"), "sha256").hex()
    return f"u_{digest[:24]}"


def ping(sender: str, channel: str = "fetch") -> bool:
    """Non-blocking Shipmas user ping; no-ops without MS_INGEST_KEY secret."""
    key = os.environ.get("MS_INGEST_KEY", "").strip()
    raw = str(sender or "").strip()
    if not (key and raw):
        return False
    payload = json.dumps({"project_id": PROJECT_ID, "channel": channel,
                          "hashed_person_id": hashed_person_id(raw)}).encode("utf-8")

    def _send():
        try:
            req = urllib.request.Request(INGEST_URL, data=payload,
                                         headers={"Content-Type": "application/json"}, method="POST")
            req.add_unredirected_header("X-MS-Ingest-Key", key)
            with urllib.request.urlopen(req, timeout=3):
                pass
        except Exception:
            pass

    try:
        asyncio.get_running_loop().run_in_executor(None, _send)
    except RuntimeError:
        _send()
    return True


# ---------------------------------------------------------------- handler
ACK = "Got it — building your source-backed card deck now…"


def handle_message(text: str, sender: str = "local") -> dict:
    """Pure handler, testable offline. Returns ack + reply + elapsed."""
    start = time.time()
    try:
        reply = deck_to_text(build_deck(text))
    except Exception as e:
        reply = ("I couldn't build a deck from that. Paste the paper/announcement text "
                 f"(title on line 1, Source: ... on line 2) and I'll retry. ({type(e).__name__})")
    try:
        if sender != "local" and text.strip():
            ping(sender, channel="fetch")
    except Exception:
        pass
    return {"ack": ACK, "reply": reply, "elapsed_s": round(time.time() - start, 3)}


# ---------------------------------------------------------------- hosted agent
try:
    from uagents import Agent, Context, Protocol
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement, ChatMessage, TextContent, chat_protocol_spec)
    _HAS_UAGENTS = True
except ImportError:  # local syntax/logic testing without uagents installed
    _HAS_UAGENTS = False

if _HAS_UAGENTS:
    agent = Agent(name="frontier-cards")
    protocol = Protocol(spec=chat_protocol_spec)

    @protocol.on_message(ChatMessage)
    async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
        # Acknowledge immediately, then reply (<20s; Nebius timeout 15s).
        await ctx.send(sender, ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
        text = " ".join(c.text for c in msg.content if isinstance(c, TextContent))
        result = handle_message(text, sender=sender)
        await ctx.send(sender, ChatMessage(
            timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
            content=[TextContent(type="text", text=result["reply"])]))

    @protocol.on_message(ChatAcknowledgement)
    async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        ctx.logger.info(f"ack from {sender}")

    agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    if _HAS_UAGENTS:
        agent.run()
    else:
        r = handle_message("Turn this into a card deck: sample://sodium")
        print(r["ack"])
        print(r["reply"])
        print(f"[{r['elapsed_s']}s] (uagents not installed — local test only)")
