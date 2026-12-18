#!/usr/bin/env python3
"""Frontier Cards Fetch.ai / ASI:One specialist.

Offline:  python3 agent.py --local-test "sample://sodium"
Live:     pip install -r requirements.txt && python3 agent.py
          (needs AGENT_SEED in .env; see README registration checklist)

Handler contract (per starter): acknowledge immediately, finish <20s
one real structured task, clean fallback. Pasted text is extracted
by DeepSeek V4.1 Flash on Nebius Token Factory (frontier.py,
https://api.tokenfactory.nebius.com/v1, 15s timeout) when
NEBIUS_API_KEY is set; otherwise deterministic fallback, labelled
in the reply footer with model name + latency.
"""
import os, sys, time, pathlib
def _load_env():
    p=pathlib.Path(__file__).with_name(".env")
    if p.exists():
        for line in p.read_text().splitlines():
            line=line.strip()
            if line and not line.startswith("#") and "=" in line:
                k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip())
_load_env()
from frontier import build_deck, deck_to_text

ACK = "Got it — building your source-backed card deck now…"

def handle_message(text: str, sender: str = "local") -> dict:
    """Pure handler, testable offline. Returns ack + final reply + elapsed."""
    start = time.time()
    try:
        reply = deck_to_text(build_deck(text))
    except Exception as e:  # clean fallback, never hang
        reply = ("I couldn't build a deck from that. Paste the paper/announcement text "
                 f"(title on line 1, Source: ... on line 2) and I'll retry. ({type(e).__name__})")
    try:
        from fetch_users_ping import ping
        if sender != "local" and text.strip():
            ping(sender, channel="fetch")
    except Exception:
        pass
    return {"ack": ACK, "reply": reply, "elapsed_s": round(time.time() - start, 3)}

def run_live():  # pragma: no cover - needs uAgents + real seed
    from uagents import Agent, Context, Model
    from uagents_core.contrib.protocols.chat import (
        ChatMessage, ChatAcknowledgement, TextContent, chat_protocol_spec)
    from datetime import datetime, timezone
    from uuid import uuid4
    seed = os.getenv("AGENT_SEED", "")
    if not seed:
        raise SystemExit("Set AGENT_SEED in .env first (see README). Never commit it.")
    agent = Agent(name="frontier-cards", seed=seed, mailbox=True)
    protocol = __import__("uagents").Protocol(spec=chat_protocol_spec)

    @protocol.on_message(ChatMessage)
    async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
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
    print(f"Frontier Cards agent address: {agent.address}")
    agent.run()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--local-test":
        r = handle_message(" ".join(sys.argv[2:]) or "sample://solid-state")
        print(r["ack"]); print(r["reply"]); print(f"[{r['elapsed_s']}s]")
    else:
        run_live()
