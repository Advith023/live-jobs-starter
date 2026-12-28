"""Run with: python3 -m unittest discover tests"""
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fetch_jobs as fj  # noqa: E402

CONFIG = {"title": "Test", "companies": [{"name": "Acme", "system": "greenhouse", "board": "acme"}]}
GREENHOUSE = {"jobs": [{"title": "Data Analyst", "location": {"name": "London, UK"}, "absolute_url": "https://x/1", "first_published": "2026-12-01"},
                       {"title": "Engineer", "location": {"name": None}, "absolute_url": "https://x/2"},
                       {"title": "Bad link", "location": None, "absolute_url": "javascript:alert(1)"}]}
LEVER = [{"text": "Designer", "hostedUrl": "https://x/3", "createdAt": 1790179597896, "workplaceType": "remote",
          "categories": {"location": "Paris", "allLocations": ["Paris", "Berlin"]}}]


def before(days, **job):
    when = (fj.NOW - timedelta(days=days)).isoformat()
    return {"updated": when, "jobs": [{"company": "Acme", "title": "Old", "url": "https://x/old", "location": "", **job}]}


class Readers(unittest.TestCase):
    def test_greenhouse_copes_with_blank_locations(self):
        with mock.patch.object(fj, "get_json", return_value=GREENHOUSE):
            out = fj.build(CONFIG, {})
        self.assertEqual([j["title"] for j in out["jobs"]], ["Data Analyst", "Engineer"])

    def test_lever(self):
        with mock.patch.object(fj, "get_json", return_value=LEVER):
            j = fj.lever("acme")[0]
        self.assertEqual((j["title"], j["location"], j["remote"], j["posted"][:4]), ("Designer", "Paris / Berlin", True, "2026"))


class Places(unittest.TestCase):
    def test_whole_places_only(self):
        self.assertFalse(fj.place_matches("Sydney, New South Wales", ["Wales"]))
        self.assertTrue(fj.place_matches("Cardiff, Wales", ["wales"]))
        self.assertTrue(fj.place_matches("Berlin / London, UK", ["London"]))
        self.assertTrue(fj.place_matches("Anywhere", []))
        self.assertTrue(fj.place_matches("Remote - South Korea", ["South Korea"]))
        self.assertTrue(fj.place_matches("Remote US", ["Remote"], remote=True))

    def test_newest_first_across_time_zones(self):
        early, late = "2026-12-01T20:00:00-05:00", "2026-12-02T00:30:00+00:00"  # early is really 01:00 on 2 December
        self.assertGreater(fj.job("a", "", "", early)["posted"], fj.job("b", "", "", late)["posted"])


class Config(unittest.TestCase):
    def test_a_typing_mistake_names_the_line(self):
        with self.assertRaises(fj.BadConfig) as caught:
            fj.read_config('{\n "title": "Test"\n "companies": []\n}')
        self.assertIn("line 3", str(caught.exception))
        self.assertEqual(caught.exception.line, 3)

    def test_missing_details_are_named(self):
        with self.assertRaisesRegex(fj.BadConfig, "number 1.*missing: board"):
            fj.read_config('{"title": "Test", "companies": [{"name": "Acme", "system": "lever"}]}')

    def test_the_included_config_is_fine(self):
        self.assertTrue(fj.read_config(fj.CONFIG.read_text(encoding="utf-8"))["companies"])

    def test_problems_show_up_on_the_github_run(self):
        with mock.patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}), mock.patch("builtins.print") as said, \
                mock.patch.object(fj, "get_json", side_effect=fj.Unreachable("board not found")):
            fj.build(CONFIG, {})
        self.assertTrue(any(str(c.args[0]).startswith("::warning") and "Acme" in c.args[0] for c in said.call_args_list))


class Failures(unittest.TestCase):
    def run_with(self, previous, **reply):
        with mock.patch.object(fj, "get_json", **reply):
            return fj.build(CONFIG, previous)

    def test_a_failure_keeps_the_last_known_jobs(self):
        out = self.run_with(before(1), side_effect=fj.Unreachable("HTTP 503"))
        self.assertEqual([j["title"] for j in out["jobs"]], ["Old"])
        self.assertTrue(out["jobs"][0]["last_seen"])
        self.assertEqual(out["problems"], [{"company": "Acme", "reason": "HTTP 503", "kept": 1}])

    def test_but_not_for_ever(self):
        self.assertEqual(self.run_with(before(4), side_effect=fj.Unreachable("HTTP 503"))["jobs"], [])
        first_seen = (fj.NOW - timedelta(days=4)).isoformat()
        self.assertEqual(self.run_with(before(1, last_seen=first_seen), side_effect=fj.Unreachable("x"))["jobs"], [])

    def test_an_empty_board_really_is_empty(self):
        out = self.run_with(before(1), return_value={"jobs": []})
        self.assertEqual((out["jobs"], out["problems"]), ([], []))

    def test_a_strange_reply_is_a_failure(self):
        self.assertEqual(self.run_with({}, return_value={"error": "maintenance"})["problems"][0]["company"], "Acme")


if __name__ == "__main__":
    unittest.main()
