import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from frontier import build_deck, deck_to_text
from agent import handle_message
from fetch_users_ping import hashed_person_id

class TestFrontier(unittest.TestCase):
    def test_success_sample(self):
        d = build_deck("sample://solid-state")
        self.assertIn("-50C", d["title"]); self.assertTrue(d["simulated"])
        self.assertEqual([p["kind"] for p in d["pages"]], ["cover","content","content","source"])
        self.assertIn("Nature Nanotechnology", d["primary_source"])
    def test_changed_input_pasted_text(self):
        d = build_deck("New AI agent framework ships\nSource: Company blog\n2026-12-13\n"
                       "The framework lets agents call real tools with structured cards. "
                       "Pricing was not disclosed.")
        self.assertEqual(d["title"], "New AI agent framework ships")
        self.assertFalse(d["simulated"]); self.assertEqual(d["date"], "2026-12-13")
        self.assertIn("not disclosed", d["caveat"].lower())
    def test_failure_link_fallback_and_empty(self):
        d = build_deck("https://example.com/unreachable-paper")
        self.assertTrue(d["simulated"]); self.assertIn("Paste the article text", d["note"])
        self.assertTrue(build_deck("")["simulated"])
    def test_handler_ack_fast(self):
        r = handle_message("sample://sodium")
        self.assertIn("building", r["ack"]); self.assertIn("Sodium-ion", r["reply"])
        self.assertLess(r["elapsed_s"], 20)
    def test_telemetry_hash_shape(self):
        h = hashed_person_id("agent1qexample", "proj123")
        self.assertTrue(h.startswith("u_")); self.assertEqual(len(h), 26)
        self.assertNotIn("agent1qexample", h)

if __name__ == "__main__":
    unittest.main(verbosity=2)
