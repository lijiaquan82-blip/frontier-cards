#!/usr/bin/env python3
"""Print registration placeholders / readiness. No account creation, no network.
With uagents installed + AGENT_SEED set, prints the real agent1q address."""
import os
seed = os.getenv("AGENT_SEED", "")
address = ""
if seed:
    try:
        from uagents import Agent
        address = Agent(name="frontier-cards", seed=seed).address
    except Exception as e:
        print(f"(uagents not available: {e})")
print("Agent name:        frontier-cards")
print(f"Agent address:     {address or '<blank until AGENT_SEED set + uagents installed>'}")
print("Agentverse profile:" + (f" https://agentverse.ai/agents/details/{address}/profile" if address else " <blank>"))
print("ASI:One direct:    " + (f"https://asi1.ai/ai/{address}" if address else "<blank; use @handle once indexed>"))
print("Next: python3 agent.py -> open Agent Inspector URL -> Connect -> Mailbox (Chat Protocol on).")
