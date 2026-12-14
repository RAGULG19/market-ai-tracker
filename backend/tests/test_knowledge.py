"""Offline knowledge assistant tests.

The provider key is forced unset for every test: supported knowledge
questions must answer from the local knowledge base with NO provider call,
and live-data questions must never be answered from the knowledge base.
"""
import re
import unittest
from unittest.mock import patch

import app as backend
from services import ai_assistant


def chat(message, **kwargs):
    kwargs.setdefault("language", "auto")
    kwargs.setdefault("stock", None)
    kwargs.setdefault("conversation", [])
    kwargs.setdefault("portfolio", [])
    return ai_assistant.chat(message, **kwargs)


class OfflineKnowledgeTests(unittest.TestCase):
    def setUp(self):
        self._key = patch.object(ai_assistant, "AI_PROVIDER_API_KEY", "")
        self._key.start()
        self.addCleanup(self._key.stop)

    def test_01_what_is_market_ai_tracker(self):
        result = chat("What is Market AI Tracker?")
        self.assertEqual(result["source"], "offline_knowledge")
        self.assertEqual(result["topic"], "project_overview")
        self.assertIn("Yahoo Finance", result["reply"])
        self.assertIn("no account is needed", result["reply"])

    def test_02_what_technologies_does_it_use(self):
        result = chat("What technologies does it use?")
        self.assertEqual(result["topic"], "tech_stack")
        self.assertIn("React", result["reply"])
        self.assertIn("Flask", result["reply"])
        self.assertIn("scikit-learn", result["reply"])

    def test_03_how_does_stock_prediction_work(self):
        result = chat("How does stock prediction work?")
        self.assertEqual(result["topic"], "ml_prediction")
        self.assertIn("Random Forest", result["reply"])
        self.assertIn("14", result["reply"])

    def test_04_what_is_sma(self):
        result = chat("What is SMA?")
        self.assertEqual(result["topic"], "sma")
        self.assertIn("20", result["reply"])
        self.assertIn("average", result["reply"].lower())

    def test_05_explain_rsi_in_tamil(self):
        result = chat("Explain RSI in Tamil")
        self.assertEqual(result["topic"], "rsi")
        self.assertEqual(result["language"], "ta")
        self.assertTrue(re.search(r"[\u0B80-\u0BFF]", result["reply"]))

    def test_06_what_is_macd(self):
        result = chat("What is MACD?")
        self.assertEqual(result["topic"], "macd")
        self.assertIn("12", result["reply"])

    def test_07_what_is_a_buy_signal(self):
        result = chat("What is a BUY signal?")
        self.assertEqual(result["topic"], "signals")
        self.assertIn("HOLD", result["reply"])

    def test_08_how_does_portfolio_tracking_work(self):
        result = chat("How does portfolio tracking work?")
        self.assertEqual(result["topic"], "portfolio")
        self.assertIn("localStorage", result["reply"])

    def test_09_unknown_question_is_honest(self):
        result = chat("What is quantum computing?")
        self.assertEqual(result["source"], "offline_knowledge")
        self.assertIsNone(result["topic"])
        self.assertIn("What is SMA?", result["reply"])  # suggests supported questions
        self.assertNotIn("guaranteed", result["reply"].lower())

    def test_10_follow_up_inherits_topic_and_language(self):
        first = chat("What is SMA?", stock="TCS.NS")
        conversation = [
            {"role": "user", "content": "What is SMA?"},
            {"role": "assistant", "content": first["reply"]},
        ]
        result = chat("Explain more in Tamil", stock="TCS.NS", conversation=conversation)
        self.assertEqual(result["topic"], "sma")
        self.assertEqual(result["language"], "ta")
        self.assertTrue(re.search(r"[\u0B80-\u0BFF]", result["reply"]))

    def test_offline_questions_never_call_provider(self):
        with patch.object(
            ai_assistant.OpenAICompatibleProvider, "complete",
            side_effect=AssertionError("provider must not be called"),
        ):
            for question in ("What is SMA?", "Explain RSI in Tamil", "What is Market AI Tracker?"):
                result = chat(question)
                self.assertEqual(result["source"], "offline_knowledge")

    def test_tanglish_question_answered_in_tanglish(self):
        result = chat("RSI na enna?")
        self.assertEqual(result["topic"], "rsi")
        self.assertEqual(result["language"], "tanglish")
        self.assertIn("RSI", result["reply"])

    def test_live_price_question_is_not_answered_offline(self):
        with patch.object(
            ai_assistant.OpenAICompatibleProvider, "complete",
            return_value="provider reply",
        ) as complete:
            result = chat("What is the current price of TCS.NS?")
            self.assertTrue(complete.called)  # live path attempted
            self.assertEqual(result["source"], "ai_provider")

    def test_live_question_without_provider_says_unavailable(self):
        result = chat("What is the current price of TCS.NS?")
        self.assertEqual(result["source"], "offline_knowledge")
        self.assertIsNone(result["topic"])
        self.assertIn("not configured", result["reply"])
        # No fabricated price: no digits-as-price claim in the fallback.
        self.assertNotRegex(result["reply"], r"[₹$]\s*\d")

    def test_hindi_selector_falls_back_to_english_offline(self):
        result = ai_assistant.chat(
            "Explain RSI", language="hi", stock=None, conversation=[], portfolio=[]
        )
        self.assertEqual(result["topic"], "rsi")
        self.assertEqual(result["language"], "en")

    def test_flask_endpoint_serves_offline_answer_without_key(self):
        client = backend.app.test_client()
        response = client.post("/ai/chat", json={"message": "What is SMA?", "language": "auto", "stock": "TCS.NS", "conversation": [], "portfolio": []})
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["source"], "offline_knowledge")
        self.assertEqual(payload["topic"], "sma")


if __name__ == "__main__":
    unittest.main()
