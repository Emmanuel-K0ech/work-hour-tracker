import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.config import APP_ACCESS_KEY
from app.rate_limit import (
    RateLimiter,
    general_limiter,
    ai_minute_limiter,
    ai_daily_limiter,
    ai_execution_lock
)


class TestRateLimit(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

        self.headers = {
            "Authorization": f"Bearer {APP_ACCESS_KEY}"
        }

        self.reset_limits()

    def tearDown(self):
        self.reset_limits()
        self.client.close()

    def reset_limits(self):
        for limiter in [
            general_limiter,
            ai_minute_limiter,
            ai_daily_limiter
        ]:
            with limiter.lock:
                limiter.requests.clear()

    @patch("app.main.get_entries")
    def test_general_limit(self, mock_entries):
        mock_entries.return_value = {
            "success": True,
            "data": []
        }

        for _ in range(60):
            response = self.client.get(
                "/entries",
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/entries",
            headers=self.headers
        )

        self.assertEqual(response.status_code, 429)
        self.assertIn("Retry-After", response.headers)

    def test_unauthorized_requests(self):
        response = self.client.get("/entries")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(len(general_limiter.requests), 0)

    @patch("app.main.process_message")
    def test_ai_minute_limit(self, mock_ai):
        mock_ai.return_value = {
            "success": True,
            "message": "Test response"
        }

        for _ in range(5):
            response = self.client.post(
                "/agent",
                headers=self.headers,
                json={"message": "Hello"}
            )

            self.assertEqual(response.status_code, 200)

        response = self.client.post(
            "/agent",
            headers=self.headers,
            json={"message": "Hello"}
        )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(mock_ai.call_count, 5)

    @patch("app.main.process_message")
    def test_ai_daily_limit(self, mock_ai):
        for _ in range(100):
            ai_daily_limiter.check()

        response = self.client.post(
            "/agent",
            headers=self.headers,
            json={"message": "Hello"}
        )

        self.assertEqual(response.status_code, 429)
        mock_ai.assert_not_called()

    @patch("app.main.process_message")
    def test_simultaneous_ai_requests(self, mock_ai):
        ai_execution_lock.acquire()

        try:
            response = self.client.post(
                "/agent",
                headers=self.headers,
                json={"message": "Hello"}
            )

            self.assertEqual(response.status_code, 429)
            mock_ai.assert_not_called()

        finally:
            ai_execution_lock.release()

    @patch("app.rate_limit.monotonic")
    def test_rate_limit_expiration(self, mock_time):
        limiter = RateLimiter(limit=1, window=60)

        mock_time.return_value = 100
        limiter.check()

        mock_time.return_value = 161
        limiter.check()

        self.assertEqual(len(limiter.requests), 1)

    @patch("app.main.process_message")
    def test_ai_lock_released_after_failure(self, mock_ai):
        mock_ai.side_effect = RuntimeError("Test failure")

        with self.assertRaises(RuntimeError):
            self.client.post(
                "/agent",
                headers=self.headers,
                json={"message": "Hello"}
            )

        acquired = ai_execution_lock.acquire(blocking=False)

        try:
            self.assertTrue(acquired)
        finally:
            if acquired:
                ai_execution_lock.release()


if __name__ == "__main__":
    unittest.main(verbosity=2)
