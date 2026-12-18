# Frontier Cards — Merry Shipmas Fetch.ai project

A hireable research agent that turns a paper / company announcement
(pasted text, or a link) into a **source-backed visual card deck**:
cover → what happened → why it matters → primary source + caveat.
Built for students, researchers and tech creators who publish research
updates — the builder's own weekly AI / battery digests are the first
real use case.

- **Live demo (no login):** https://lijiaquan82-blip.github.io/frontier-cards/
- **Hire the agent on ASI:One:** https://asi1.ai/ai/agent1qf5arq2kwf83mhr7ngsmxew4jummqd79zk4hx8ekm7ldgw4m0xrrj7et4v4
- **Agentverse profile:** https://agentverse.ai/agents/details/agent1qf5arq2kwf83mhr7ngsmxew4jummqd79zk4hx8ekm7ldgw4m0xrrj7et4v4/profile
- **Agent address:** `agent1qf5arq2kwf83mhr7ngsmxew4jummqd79zk4hx8ekm7ldgw4m0xrrj7et4v4` (Agentverse hosted, always online)

Challenge: Fetch.ai **Get your agent hired** (Main).
Power-Up: Nebius Token Factory open models (wired, see below).

## Try it in 30 seconds

1. Open the demo, click **Try sodium sample** → a 4-card deck appears:
   cover, what happened, why it matters, source + caveat.
   Sample data is labelled simulated.
2. Paste a real announcement (title on line 1, `Source: ...` on
   line 2) → the deck rebuilds from your input; the caveat is
   extracted, not hidden.
3. On ASI:One, send the agent:
   `Turn this into a card deck: <paste paper/announcement text>`
   → immediate ack, structured deck back in under 20 seconds.
   Offline sample: `sample://sodium`

## How it works

- `hosted_agent.py` — single-file Agentverse hosted agent (Chat
  Protocol + Mailbox). This is the version running at the address
  above; secrets live in Agentverse Secrets, never in code.
- `frontier.py` — extraction + deck builder shared by the demo and
  the local agent. Pasted text is extracted by an open model on
  Nebius Token Factory (`https://api.tokenfactory.nebius.com/v1`,
  model `deepseek-ai/DeepSeek-V4.1-Flash-1017-fast`, key from the
  `NEBIUS_API_KEY` environment variable only).
- **Honest fallback:** with no key/balance, on timeout, or on bad
  JSON, extraction falls back to a deterministic extractor and the
  reply footer says so, with model name and latency on every reply.
  The static GitHub Pages demo cannot hold an API key, so it runs
  the deterministic path and labels itself.
- Telemetry: real user turns send a non-blocking HMAC-SHA256-signed
  ping (`fetch_users_ping.py`); raw addresses and message text are
  never sent.

## Run locally

```bash
python3 demo.py        # http://127.0.0.1:8765, stdlib only, no login
python3 -m unittest discover -s tests -v
```

## Status

- [x] Hosted agent live on Agentverse, tested end-to-end on ASI:One
- [x] Public demo live on GitHub Pages, linked from the Shipmas project
- [x] Telemetry connected (HMAC-signed, hashed sender only)
- [x] Nebius Token Factory wired (endpoint + model ID in repo,
      footer shows model + latency, fallback labelled)
- [ ] Real Nebius token consumption — builder credit was not granted,
      so replies currently run the labelled deterministic fallback
- [ ] Bare-URL fetching (a link alone returns the paste-text path)
