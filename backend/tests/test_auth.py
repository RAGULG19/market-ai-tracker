"""Tests for the authentication-free (public) API surface.

The Auth0 requirement was removed entirely: every tracker data route and the
AI chat endpoint must respond without any Authorization header.
"""
import unittest
from unittest.mock import patch

import app as backend


class PublicRouteTests(unittest.TestCase):
    """Every route must accept unauthenticated requests (no Bearer header)."""

    def setUp(self):
        self.client = backend.app.test_client()

    def test_health_remains_public(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_search_works_without_token(self):
        with patch.object(
            backend.search, "search_symbols", return_value=[{"symbol": "TCS.NS"}]
        ):
            response = self.client.get("/search?q=TCS")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["results"][0]["symbol"], "TCS.NS")

    def test_watchlists_work_without_token(self):
        response = self.client.get("/watchlists")
        self.assertEqual(response.status_code, 200)
        self.assertIn("watchlists", response.get_json())

    def test_quote_route_rejects_bad_symbol_without_auth_error(self):
        response = self.client.get("/quote/%20")
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())
        self.assertNotIn("Authentication", response.get_json()["error"])

    def test_ai_chat_accepts_request_without_token(self):
        def fake_chat(message, **kwargs):
            self.assertEqual(message, "Explain RSI")
            self.assertEqual(kwargs["portfolio"], [])
            return {
                "reply": "RSI measures recent momentum.",
                "language": "en",
                "data_used": [],
                "tools_used": [],
                "unavailable": [],
            }

        with patch("services.ai_assistant.chat", side_effect=fake_chat):
            response = self.client.post(
                "/ai/chat",
                json={"message": "Explain RSI"},
                headers={"Authorization": ""},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["language"], "en")

    def test_ai_chat_portfolio_is_sanitized_and_never_shared(self):
        """Caller-supplied holdings must be validated before use."""
        captured = {}

        def fake_chat(message, portfolio=None, **kwargs):
            captured["portfolio"] = portfolio
            return {"reply": "ok", "language": "en"}

        with patch("services.ai_assistant.chat", side_effect=fake_chat):
            response = self.client.post(
                "/ai/chat",
                json={
                    "message": "Review my holdings",
                    "portfolio": [
                        {"symbol": "TCS", "quantity": 10, "buyPrice": 100},
                        {"symbol": "BAD SYMBOL!", "quantity": 1, "buyPrice": 1},
                        {"symbol": "AAPL", "quantity": -5, "buyPrice": 100},
                        "not-a-dict",
                    ],
                },
            )
        self.assertEqual(response.status_code, 200)
        # Only the valid holding survives; malformed entries are dropped.
        self.assertEqual(
            captured["portfolio"],
            [{"symbol": "TCS.NS", "quantity": 10.0, "buy_price": 100.0}],
        )

    def test_ai_provider_failure_is_safe(self):
        from services.ai_assistant import ProviderUnavailable

        with patch("services.ai_assistant.chat", side_effect=ProviderUnavailable()):
            response = self.client.post(
                "/ai/chat", json={"message": "Explain RSI"}
            )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.get_json(),
            {"error": "Sorry, I couldn't process that right now. Please try again."},
        )

    def test_cors_allows_configured_origin_but_not_arbitrary_origin(self):
        allowed_origin = backend.CORS_ORIGINS.split(",")[0].strip()
        allowed = self.client.options(
            "/search",
            headers={
                "Origin": allowed_origin,
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertEqual(
            allowed.headers.get("Access-Control-Allow-Origin"), allowed_origin
        )

        denied = self.client.options(
            "/search",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertIsNone(denied.headers.get("Access-Control-Allow-Origin"))


if __name__ == "__main__":
    unittest.main()
