"""Frontier Cards core: deterministic extraction -> card deck. No network, no keys."""
import re, json
from dataclasses import dataclass, asdict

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
    """Input: sample://key, a URL (offline -> alternate path), or pasted text."""
    raw = (raw or "").strip()
    raw = re.sub(r"@agent1q[a-z0-9]+", "", raw).strip()
    for k in SAMPLES:
        if k in raw:
            raw = k; break
    simulated, note = False, ""
    if not raw:
        raw, simulated, note = DEFAULT_SAMPLE, True, "Empty input: showing the built-in sample instead."
    if raw in SAMPLES:
        d = SAMPLES[raw]; simulated = True
        title, source, date, text = d["title"], d["source"], d["date"], d["text"]
    elif URL_RE.fullmatch(raw):
        # Offline/demo path: never fetch blindly. Alternate = ask for pasted text, show sample structure.
        d = SAMPLES[DEFAULT_SAMPLE]; simulated = True
        title, source, date, text = d["title"], f"Link received ({raw}) — fetch unavailable offline, sample shown", d["date"], d["text"]
        note = "Could not fetch that link in offline demo mode. Paste the article text instead; here is a sample deck so you can see the format."
    else:
        lines = [l.strip() for l in raw.splitlines() if l.strip()]
        title = lines[0][:110] if lines else "Untitled update"
        source = next((l for l in lines[1:] if l.lower().startswith(("source:", "来源"))), "Pasted text (user-provided)")
        source = re.sub(r"^(source:|来源[:：]?)\s*", "", source, flags=re.I)
        date = next((m.group(0) for l in lines for m in [re.search(r"20\d{2}-\d{2}-\d{2}", l)] if m), "")
        body = " ".join(lines[1:]) if len(lines) > 1 else raw
        text = body
    sents = _sentences(text) or [text[:220]]
    what = " ".join(sents[:2])
    caveat = next((s for s in sents if any(k in s.lower() for k in ("not disclosed","not been","未披露","sample"))),
                  "Verify numbers against the primary source before posting.")
    deck = {
      "title": title, "what_happened": what, "primary_source": source, "date": date,
      "why_it_matters": _why(title + " " + text), "caveat": caveat,
      "simulated": simulated, "note": note,
      "pages": [
        {"kind": "cover", "headline": title, "sub": "Frontier Cards · source-backed research deck"},
        {"kind": "content", "section": "What happened", "body": what[:280]},
        {"kind": "content", "section": "Why it matters", "body": _why(title + " " + text)},
        {"kind": "source", "section": "Primary source", "body": f"{source}" + (f" · {date}" if date else "") + f"\nCaveat: {caveat}"},
      ],
    }
    return deck

def deck_to_text(deck: dict) -> str:
    lines = [f"🃏 {deck['title']}", "", f"What happened: {deck['what_happened']}",
             f"Primary source: {deck['primary_source']}" + (f" ({deck['date']})" if deck['date'] else ""),
             f"Why it matters: {deck['why_it_matters']}", f"Caveat: {deck['caveat']}", "",
             "Card deck: " + " → ".join(p["kind"] for p in deck["pages"])]
    if deck.get("note"): lines += ["", deck["note"]]
    if deck.get("simulated"): lines += ["[Sample/simulated data — paste real text for a real deck]"]
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    print(deck_to_text(build_deck(" ".join(sys.argv[1:]))))
