import json
import sqlite3
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import server


def sample_questions():
    return [
        {
            "question": f"문제 {i}",
            "choices": ["보기 1", "보기 2", "보기 3", "보기 4"],
            "answer": 2,
            "explanation": "정답 해설",
        }
        for i in range(5)
    ]


class GenerationTests(unittest.TestCase):
    def test_review_rejects_then_accepts(self):
        questions = sample_questions()
        with patch.object(server, "ask_openai", side_effect=[
            {"questions": questions}, {"approved": False, "reason": "수준을 낮추세요"},
            {"questions": questions}, {"approved": True, "reason": "적절함"},
        ]) as api:
            result = server.generate_questions("AI", "AI 이해", "easy")
        self.assertEqual(result, questions)
        self.assertEqual(api.call_count, 4)
        self.assertEqual(api.call_args_list[2].args[1]["review_feedback"], "수준을 낮추세요")
        self.assertIn("초등학교 교사", api.call_args_list[0].args[0])

    def test_repeated_rejection_fails(self):
        questions = sample_questions()
        with patch.object(server, "ask_openai", side_effect=[
            {"questions": questions}, {"approved": False, "reason": "너무 어려움"},
            {"questions": questions}, {"approved": False, "reason": "너무 어려움"},
        ]):
            with self.assertRaises(server.AppError):
                server.generate_questions("AI", "AI 이해", "easy")

    def test_invalid_quiz_is_not_reviewed_or_accepted(self):
        questions = sample_questions()
        questions[0]["answer"] = 5
        with patch.object(server, "ask_openai", return_value={"questions": questions}) as api:
            with self.assertRaises(server.AppError):
                server.generate_questions("AI", "AI 이해", "hard")
        self.assertEqual(api.call_count, 2)

    def test_missing_key_gives_clear_error(self):
        with patch.dict(server.os.environ, {"OPENAI_API_KEY": ""}):
            with self.assertRaisesRegex(server.AppError, "OPENAI_API_KEY"):
                server.ask_openai("instructions", {}, "test", {})


class HttpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_patch = patch.object(server, "DB_PATH", Path(self.temp.name) / "test.db")
        self.db_patch.start()
        server.init_db()
        self.httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.httpd.server_port}"

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join()
        self.db_patch.stop()
        self.temp.cleanup()

    def post(self, payload, content_type="application/json"):
        request = urllib.request.Request(
            self.url + "/api/sets",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": content_type},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, json.load(error)

    def test_generate_save_and_retrieve(self):
        with patch.object(server, "generate_questions", return_value=sample_questions()) as generate:
            status, result = self.post({"subject": " AI ", "topic": " AI 이해 ", "level": "medium"})
        self.assertEqual(status, 201)
        generate.assert_called_once_with("AI", "AI 이해", "medium")
        with urllib.request.urlopen(self.url + "/api/sets") as response:
            sets = json.load(response)["sets"]
        self.assertEqual(sets[0]["id"], result["id"])
        self.assertEqual(sets[0]["questions"], sample_questions())
        self.assertEqual(sets[0]["level"], "medium")

    def test_invalid_input_and_failed_generation_do_not_save(self):
        for payload, content_type in [
            ({"subject": "AI", "topic": "이해", "level": "other"}, "application/json"),
            ({"subject": " ", "topic": "이해", "level": "easy"}, "application/json"),
            ({"subject": "AI", "topic": "이해", "level": "easy"}, "text/plain"),
        ]:
            self.assertEqual(self.post(payload, content_type)[0], 400)
        with patch.object(server, "generate_questions", side_effect=server.AppError("검토 실패")):
            status, result = self.post({"subject": "AI", "topic": "이해", "level": "easy"})
        self.assertEqual(status, 502)
        self.assertEqual(result["error"], "검토 실패")
        self.assertEqual(server.read_sets(), [])

    def test_index_is_served(self):
        with urllib.request.urlopen(self.url + "/") as response:
            self.assertIn("나의 난이도 선택하기", response.read().decode("utf-8"))

    def test_pages_and_api_are_public_even_if_old_credentials_are_set(self):
        credentials = {"APP_USERNAME": "learner", "APP_PASSWORD": "a-long-test-password"}
        with patch.dict(server.os.environ, credentials):
            for path in ("/", "/api/sets"):
                with urllib.request.urlopen(self.url + path) as response:
                    self.assertEqual(response.status, 200)

    def test_limit_counts_failed_generation_but_not_invalid_input(self):
        payload = {"subject": "AI", "topic": "이해", "level": "easy"}
        self.assertEqual(self.post({**payload, "level": "invalid"})[0], 400)
        with patch.object(server, "generate_questions", side_effect=server.AppError("검토 실패")) as generate:
            for _ in range(12):
                self.assertEqual(self.post(payload)[0], 502)
            status, result = self.post(payload)
        self.assertEqual(status, 429)
        self.assertIn("12회", result["error"])
        self.assertEqual(generate.call_count, 12)

    def test_daily_limit_is_atomic_and_resets_next_day(self):
        with ThreadPoolExecutor(max_workers=20) as executor:
            results = list(executor.map(lambda _: server.reserve_generation(), range(20)))
        self.assertEqual(sum(results), 12)
        with closing(sqlite3.connect(server.DB_PATH)) as db, db:
            db.execute("UPDATE generation_usage SET day = date('now', '-1 day')")
        self.assertTrue(server.reserve_generation())
        with closing(sqlite3.connect(server.DB_PATH)) as db:
            self.assertEqual(db.execute("SELECT count FROM generation_usage").fetchall(), [(1,)])


if __name__ == "__main__":
    unittest.main()
