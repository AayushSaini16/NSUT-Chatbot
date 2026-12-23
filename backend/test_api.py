"""Optional API tests with a simulated model. Requires httpx and FastAPI."""

import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import app as api


class TestAPI(unittest.TestCase):
    def test_api(self):
        order = []
        with patch.object(
            api.bot, "load_generator", side_effect=lambda: order.append("model")
        ), patch.object(
            api.bot, "load_retriever", side_effect=lambda: order.append("search")
        ), patch.object(
            api.bot, "answer_question", return_value=("OK", ["a", "a"])
        ) as answer, TestClient(
            api.app
        ) as client:
            self.assertEqual(order, ["model", "search"])
            self.assertEqual(client.get("/health").json(), {"status": "ready"})
            for bad in [
                {},
                {"question": 3},
                {"question": " "},
                {"question": "x" * 1001},
            ]:
                self.assertEqual(client.post("/chat", json=bad).status_code, 422)
            answer.assert_not_called()
            body = {"question": " test "}
            self.assertEqual(
                client.post("/chat", json=body).json(),
                {"answer": "OK", "sources": ["a"]},
            )
            answer.assert_called_once_with("test")
            with api.slot:
                self.assertEqual(client.post("/chat", json=body).status_code, 503)
            answer.side_effect = RuntimeError("internal")
            with patch.object(api.log, "exception"):
                failed = client.post("/chat", json=body)
            self.assertEqual(failed.status_code, 500)
            self.assertNotIn("internal", failed.text)
            answer.side_effect = None
            self.assertEqual(client.post("/chat", json=body).status_code, 200)
            for origin, code in [
                ("http://localhost:5173", 200),
                ("http://127.0.0.1:5173", 200),
                ("https://example.org", 400),
            ]:
                pre = client.options(
                    "/chat",
                    headers={
                        "Origin": origin,
                        "Access-Control-Request-Method": "POST",
                        "Access-Control-Request-Headers": "content-type",
                    },
                )
                self.assertEqual(pre.status_code, code)


if __name__ == "__main__":
    unittest.main()
