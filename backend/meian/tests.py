from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIClient

from .providers import ProviderError


class PublicDemoTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()
        self.config = patch("meian.services.llm_configured", return_value=False)
        self.config.start()
        self.addCleanup(self.config.stop)

    def chat(self, question, **kwargs):
        response = self.client.post("/api/chat/", {"question": question, **kwargs}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"answer", "confidence", "warning", "route", "sources"})
        return response.json()

    def test_source_and_followup(self):
        question = "你和梅庵有什么关系？"
        first = self.chat(question)
        followup = self.chat("具体说说", history=[
            {"role": "user", "content": question},
            {"role": "assistant", "content": first["answer"]},
        ])
        self.assertEqual(first["sources"][0]["title"], "梅庵与团二大")
        self.assertEqual(first["sources"], followup["sources"])

    def test_character_isolation(self):
        response = self.chat("What do you study?", character="echo")
        self.assertIn("North Ridge", response["answer"])
        self.assertIn("fiction", response["sources"][0]["source_name"])
        self.assertFalse(self.chat("What do you study?")["sources"])
        self.assertEqual(self.client.get("/api/model/?character=echo").json()["model_url"], "/assets/models/echo.glb")

    def test_missing_exact_detail(self):
        response = self.chat("你的父亲叫什么名字？")
        self.assertTrue(response["route"]["need_refusal"])
        self.assertFalse(response["sources"])

    def test_provider_retries_without_false_warning(self):
        with patch("meian.services.llm_configured", return_value=True), patch(
            "meian.services.generate", side_effect=ProviderError
        ) as generate:
            response = self.chat("你怎么看今天的大学生活？")
        self.assertEqual(generate.call_count, 2)
        self.assertEqual(response["route"]["question_type"], "provider_error")
        self.assertEqual(response["warning"], "")

    def test_live_adapter_receives_selected_character_and_evidence(self):
        with patch("meian.services.llm_configured", return_value=True), patch(
            "meian.services.generate", return_value="I study the night sky."
        ) as generate:
            response = self.chat("What do you study?", character="echo")
        self.assertIn("North Ridge Observatory", generate.call_args.args[0])
        self.assertEqual(response["route"]["question_type"], "grounded")

    def test_speech_success_fallback_and_failure(self):
        for result, status, content_type in [
            (b"mock-audio", 200, "audio/mpeg"),
            (None, 200, "application/json"),
            (ProviderError(), 502, "application/json"),
        ]:
            with self.subTest(status=status, content_type=content_type), patch("meian.views.synthesize") as provider:
                if isinstance(result, Exception):
                    provider.side_effect = result
                else:
                    provider.return_value = result
                response = self.client.post("/api/speech/", {"text": "Hello", "character": "echo"}, format="json")
                self.assertEqual(response.status_code, status)
                self.assertTrue(response["content-type"].startswith(content_type))
                self.assertEqual(provider.call_args.args[1]["name"], "Echo")

    def test_invalid_inputs(self):
        for value in ("", 12, "x" * 1001):
            self.assertEqual(self.client.post("/api/chat/", {"question": value}, format="json").status_code, 400)
        self.assertEqual(self.client.get("/api/model/?character=missing").status_code, 404)
