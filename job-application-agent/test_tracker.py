import unittest
from tracker import canonical, change, connect, reserve


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.n = reserve(self.db, "Example", "AI Engineer", "https://example.org/job/1")

    def test_duplicate_title(self):
        with self.assertRaises(ValueError):
            reserve(self.db, "EXAMPLE", "AI-Engineer", "https://example.org/2")

    def test_mirror_url(self):
        with self.assertRaises(ValueError):
            reserve(self.db, "Example", "AI", "https://www.example.org/job/1/?utm_source=board")

    def test_separate_listings(self):
        self.assertNotEqual(canonical("https://example.org/?id=2"), canonical("https://example.org/?id=1"))

    def test_no_private_links(self):
        for url in ["https://example.org/?token=demo", "http://example.org", "https://user@example.org"]:
            with self.assertRaises(ValueError):
                canonical(url)

    def test_no_unconfirmed_success(self):
        with self.assertRaises(ValueError):
            change(self.db, self.n, "confirmed", "no receipt")

    def test_uncertain_submission(self):
        for state in ("ready", "sending", "unknown"):
            change(self.db, self.n, state, "test")
        with self.assertRaises(ValueError):
            change(self.db, self.n, "sending", "retry")
        change(self.db, self.n, "confirmed", "receipt arrived")
        with self.assertRaises(ValueError):
            change(self.db, self.n, "ready", "duplicate")

    def test_failure_can_be_reviewed(self):
        for state in ("blocked", "ready", "sending", "failed", "ready"):
            change(self.db, self.n, state, "reviewed")

    def test_prior_submission_locked(self):
        change(self.db, self.n, "prior", "prior receipt")
        with self.assertRaises(ValueError):
            change(self.db, self.n, "ready", "again")
