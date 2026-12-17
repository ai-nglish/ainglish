import unittest
from unittest.mock import Mock

from ainglish.client import AinglishClient


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        self.client = AinglishClient(use_env=False)
        self.client.get = Mock()

    def test_usage_is_not_standing(self):
        for n in (None, 0, 2):
            reading = {"recent_usage": n}
            self.client.get.return_value = {"entries": [{"current": reading}], "historical_entries": []}
            self.assertIs(self.client.adoption_trends()["entries"][0]["current"], reading)
            self.client.get.assert_called_with("/api/v1/adoption/trends")

    def test_receipt_keeps_integrity_and_validates_path(self):
        for bad in (None, 1, "a" * 11, "f" * 65, "a" * 12 + "/../", "g" * 12, "a" * 12 + "\n"):
            with self.assertRaises(ValueError):
                self.client.adoption_snapshot(bad)
        self.client.get.assert_not_called()
        self.client.get.return_value = {"integrity": {"matches": False}}
        for digest in ("A" * 12, "F" * 64):
            self.assertFalse(self.client.adoption_snapshot(digest)["integrity"]["matches"])
            self.client.get.assert_called_with("/api/v1/adoption/snapshots/" + digest.lower())
