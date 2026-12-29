import json
import tempfile
import unittest
from pathlib import Path

from scripts.blacklight import load_source, summarize


class BlacklightTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.scans = self.root / "in_blacklight_json"
        self.scans.mkdir()
        self.listing = self.root / "in_gov_domain_list.csv"
        self.listing.write_text("url,name\nhttps://example.in/Unit/A/,Original\n")
        self.cards = [
            {"cardType": "ddg_join_ads", "bigNumber": 2},
            {"cardType": "cookies", "bigNumber": 0},
            {"cardType": "ga", "testEventsFound": True},
            {"cardType": "key_logging", "testEventsFound": False},
            {"cardType": "session_recorders", "testEventsFound": False},
            {"cardType": "fb_pixel_events", "testEventsFound": False},
            {"cardType": "canvas_fingerprinters", "testEventsFound": False},
        ]

    def save(self, filename, uri="http://example.in/unit/a"):
        scan = {
            "uri_ins": uri,
            "uri_dest": "https://other.in",
            "status": "success",
            "groups": [{"cards": self.cards}],
        }
        (self.scans / filename).write_text(json.dumps(scan))

    def test_requested_url_and_thresholds(self):
        self.save("unrelated.json")
        (self.scans / "pending.json").write_text('{"status":"in-progress"}')
        rows, coverage = load_source("in", self.root)
        self.assertEqual(
            coverage, dict(listed_keys=1, files=2, successful=1, matched=1)
        )
        self.assertEqual(rows.name.tolist(), ["Original"])
        table = summarize(rows)
        self.assertEqual(table.loc["Ad Trackers", ">=2"], "100.0%")
        self.assertEqual(table.loc["Google Analytics Remarketing", ">=1"], "100.0%")
        self.assertEqual(table.loc["Google Analytics Remarketing", ">=2"], "--")

    def test_different_paths_and_repeated_listings(self):
        self.listing.write_text(
            "url,name\nhttps://example.in/unit/a,First\n"
            "http://example.in/unit/a,Second\n"
            "https://example.in/unit_a,Other\n"
        )
        self.save("one.json")
        self.save("two.json", "https://example.in/unit_a")
        rows, _ = load_source("in", self.root)
        self.assertEqual(rows.name.tolist(), ["First", "Other"])

    def test_missing_card_is_not_a_negative(self):
        self.cards.pop()
        self.save("one.json")
        with self.assertRaisesRegex(ValueError, "canvas_fingerprinting"):
            load_source("in", self.root)

    def test_unmatched_scan(self):
        self.save("one.json", "http://wrong.in")
        with self.assertRaisesRegex(ValueError, "unlinked"):
            load_source("in", self.root)

    def test_duplicate_scan(self):
        self.save("one.json")
        self.save("two.json")
        with self.assertRaisesRegex(ValueError, "not unique"):
            load_source("in", self.root)
