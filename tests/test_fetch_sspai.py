import datetime
import importlib.util
import io
import json
import pathlib
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock


SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "fetch_sspai.py"
SPEC = importlib.util.spec_from_file_location("fetch_sspai", SCRIPT)
fetch_sspai = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetch_sspai)


def ts(day, hour=12):
    return int(datetime.datetime.fromisoformat(
        f"{day}T{hour:02d}:00:00+08:00").timestamp())


def article(article_id, day, likes, comments, title):
    return {
        "id": article_id,
        "title": title,
        "author": {"nickname": "tester"},
        "released_time": ts(day),
        "like_count": likes,
        "comment_count": comments,
        "summary": f"{title} summary",
    }


class FetchSspaiTest(unittest.TestCase):
    def run_main(self, argv, pages):
        calls = []

        def fake_fetch_page(limit, offset):
            calls.append((limit, offset))
            return pages.get(offset, [])

        out = io.StringIO()
        with mock.patch.object(fetch_sspai, "fetch_page", fake_fetch_page), \
                mock.patch.object(sys, "argv", ["fetch_sspai.py", *argv]), \
                redirect_stdout(out):
            fetch_sspai.main()
        return out.getvalue(), calls

    def test_pagination_uses_actual_page_length(self):
        pages = {
            0: [article(1, "2026-07-31", 1, 0, "new")],
            1: [article(2, "2026-07-30", 1, 0, "newer")],
            2: [article(3, "2026-07-29", 34, 7, "target")],
            3: [article(4, "2026-07-28", 1, 0, "old")],
        }

        output, calls = self.run_main(
            ["--date", "2026-07-29", "--top", "1", "--json"], pages)
        payload = json.loads(output)

        self.assertEqual([call[1] for call in calls], [0, 1, 2, 3])
        self.assertEqual(payload["total_on_date"], 1)
        self.assertEqual(payload["articles"][0]["title"], "target")

    def test_ranks_by_likes_then_comments(self):
        pages = {
            0: [
                article(1, "2026-07-29", 10, 1, "low comments"),
                article(2, "2026-07-29", 10, 9, "high comments"),
                article(3, "2026-07-29", 11, 0, "more likes"),
                article(4, "2026-07-28", 99, 99, "old"),
            ],
        }

        output, _ = self.run_main(
            ["--date", "2026-07-29", "--top", "3", "--json"], pages)
        titles = [a["title"] for a in json.loads(output)["articles"]]

        self.assertEqual(titles, ["more likes", "high comments", "low comments"])

    def test_empty_result_is_valid_json(self):
        output, _ = self.run_main(
            ["--date", "2026-07-29", "--json"],
            {0: [article(1, "2026-07-28", 1, 0, "old")]})
        payload = json.loads(output)

        self.assertEqual(payload["total_on_date"], 0)
        self.assertEqual(payload["articles"], [])

    def test_invalid_arguments_exit_without_traceback(self):
        err = io.StringIO()
        with mock.patch.object(sys, "argv", [
                "fetch_sspai.py", "--date", "not-a-date"]), \
                redirect_stderr(err), self.assertRaises(SystemExit) as raised:
            fetch_sspai.main()

        self.assertEqual(raised.exception.code, 2)
        self.assertIn("must be YYYY-MM-DD", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_positive_integer_options_are_required(self):
        err = io.StringIO()
        with mock.patch.object(sys, "argv", [
                "fetch_sspai.py", "--date", "2026-07-29", "--top", "0"]), \
                redirect_stderr(err), self.assertRaises(SystemExit) as raised:
            fetch_sspai.main()

        self.assertEqual(raised.exception.code, 2)
        self.assertIn("positive integer", err.getvalue())


if __name__ == "__main__":
    unittest.main()
