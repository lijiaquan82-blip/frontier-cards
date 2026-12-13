# Frontier Cards — Merry Shipmas Fetch.ai project

A hireable research agent that turns a paper / company announcement link
(or pasted text) into a **source-backed visual card deck**: cover →
what happened → why it matters → primary source + caveat. Built for
students and tech creators who publish research updates (the builder's own
weekly AI / battery digests are the first real use case).

Challenge: Fetch.ai **Get your agent hired** (Main). Optional Power-Up:
Nebius open models (not yet wired; deterministic core needs no LLM).

> Note: Merry Shipmas MCP (`ms_next_step`) was not available in the build
> environment, so this was built locally without it. Re-check `ms_next_step`
> before submission. The starter prompt's default "train finder" idea was
> ignored in favour of Frontier Cards, per the created project.

## One-line example prompt (ASI:One)

`Turn this into a card deck: <paste paper/announcement text, title on line 1, Source: ... on line 2>`

Try offline: `sample://sodium`

## Run the browser demo (single command, no login, stdlib only)

```bash
cd ~/workspace/merry-shipmas/frontier-cards
python3 demo.py        # http://127.0.0.1:8765
```

Editable example, visible 3:4 card deck, sample/fallback buttons.
Sample data is labelled simulated; a bare URL in offline mode returns the
alternate path (paste-text instruction + sample deck) instead of hanging.

## Test offline

```bash
python3 -m unittest discover -s tests -v
python3 agent.py --local-test "sample://sodium"
python3 register_stub.py
```

Covers success (sample), changed input (pasted text), failure/alternate
(unreachable link, empty input), handler ack + <20s, telemetry hash shape.

## Agentverse registration (Jaquan does this; nothing created yet)

1. `cp .env.example .env`; generate a seed:
   `python3 -c "import secrets; print(secrets.token_hex(24))"` → `AGENT_SEED=...`
   Keep it private; never commit `.env`.
2. `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. `python3 register_stub.py` → prints real `agent1q...` address + profile URL.
4. `python3 agent.py` → open the Agent Inspector URL printed in terminal →
   **Connect → Mailbox** with Chat Protocol enabled.
5. Add an Agentverse Profile README/description (use the one-liner above +
   example prompt) so ASI:One indexes the agent early.
6. Test in Inspector / ASI:One using the direct `agent1q...` address first
   (handle may still be indexing); confirm reply <15s.
7. Paste the public Agentverse profile URL into
   `app.merryshipmas.com/ms/build`, click **Connect your app**, copy
   `MS_PROJECT_ID` / `MS_INGEST_KEY` (and ingest URL if shown) into `.env`.
8. Keep the agent online for peer tests/judging: a local mailbox process
   stops when the laptop sleeps — deploy this folder (Railway/Render/Fly/
   Agentverse Hosted) once local test passes. **Not deployed yet.**

Identifiers (fill after registration — intentionally blank now):

- Agent address: ``
- Agentverse profile URL: `` (`https://agentverse.ai/agents/details/<address>/profile`)
- ASI:One direct link: `` (`https://asi1.ai/ai/<handle-or-address>`)

## Telemetry (`fetch_users_ping.py`)

`agent.handle_message` calls `ping(sender, channel="fetch")` only on real
user text turns. It sends a non-blocking POST with
`hashed_person_id = u_<24 hex>` = HMAC-SHA256(project_id, sender)[:24],
signed with `MS_INGEST_KEY`. Raw addresses/message text are never sent.
No-ops until `MS_PROJECT_ID`, `MS_INGEST_KEY`, `MS_INGEST_URL` are set.

## 30-second judge walkthrough

1. (0–10s) Open demo, click **Try sodium sample** → 4-card deck appears:
   cover, what happened, why it matters, source + caveat.
2. (10–20s) Paste a real announcement (title line 1, `Source:` line 2) →
   deck rebuilds from changed input; caveat is extracted, not hidden.
3. (20–30s) In ASI:One, send the one-line prompt to the agent → immediate
   ack, structured deck back in <20s. Same core (`frontier.py`) powers both.

## Files

- `frontier.py` — deterministic extraction + deck builder (sample data, fallback)
- `demo.py` + `static/index.html` — browser demo
- `agent.py` — uAgents Chat Protocol adapter + offline `--local-test`
- `fetch_users_ping.py` — HMAC telemetry helper
- `register_stub.py` — address/profile printer (no account creation)
- `tests/test_frontier.py` — offline tests

Card structure mirrors the builder's existing 1080×1440 digest card system
(cover/content/source pages); PNG rendering via that script is a later step,
kept out to stay self-contained.

## Unverified / next steps for Jaquan

- [ ] Nebius Power-Up: add in app + public GitHub repo URL (required by Nebius card)
- [ ] Agentverse registration + Mailbox connect + ASI:One live test (<15s)
- [ ] Fill identifiers above; paste profile URL into `/ms/build`; set MS_* env
- [ ] Deploy agent so it stays online for judging; add public HTTPS demo link in My Project
- [ ] Real link fetching / LLM extraction (Nebius or OpenAI key) — currently deterministic + paste-text
- [ ] Give 2 reviews, receive 2, log 1 feedback-driven change; submit before
      Sat 19 Dec 23:59 PT (Sun 20 Dec 15:59 Beijing)
- [ ] Confirm whether $100 OpenAI credits apply to online builders (chat suggested in-person SF check-in)
