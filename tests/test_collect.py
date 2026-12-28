import unittest, datetime as dt, collect as c
RSS = b"<rss><channel><item><title>New agent benchmark</title><link>https://x.test/a</link><pubDate>Mon, 28 Dec 2026 05:00:00 GMT</pubDate></item><item><title>No date</title><link>https://x.test/b</link></item></channel></rss>"
class T(unittest.TestCase):
    def test_parse_skips_undated_and_scores(self):
        got = c.parse(RSS, "s", "co", "evals")
        self.assertEqual(len(got), 1)
        self.assertGreater(got[0]["roles"]["eval"]["score"], 0)
    def test_merge_dedupes_and_expires(self):
        i = c.parse(RSS, "s", "co", "evals")[0]
        now = dt.datetime(2026, 12, 28, 12, tzinfo=dt.timezone.utc)
        old = dict(i, url="https://x.test/old", title="old", date="2026-01-01T00:00:00+00:00")
        self.assertEqual(len(c.merge([i, old], [i], now)), 1)
    def test_whole_word_start(self):
        self.assertEqual(c.score("storage")["eval"]["score"], 0)
if __name__ == "__main__": unittest.main()
