import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import ConfigurationError
from app.main import app
from app.rag import ingestion


class BackendApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health_is_available_without_api_keys(self):
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "",
                "GROQ_API_KEY": "",
                "GROQ_MODEL": "",
            },
        ):
            response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_chat_without_documents_does_not_call_external_services(self):
        with patch("app.api.chat.retrieve_context", return_value=""):
            response = self.client.post(
                "/api/chat",
                json={"question": "What is the cancellation policy?"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["context"], "")
        self.assertIn("couldn't find relevant information", response.json()["answer"])

    def test_blank_question_is_rejected(self):
        response = self.client.post("/api/chat", json={"question": "   "})

        self.assertEqual(response.status_code, 422)

    def test_non_pdf_upload_is_rejected(self):
        response = self.client.post(
            "/api/documents/upload",
            files={"file": ("invalid.pdf", b"not a pdf", "application/pdf")},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Invalid PDF file.")

    def test_missing_gemini_key_is_reported_when_embedding_is_requested(self):
        ingestion._get_gemini_client.cache_clear()
        try:
            with patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
                with self.assertRaises(ConfigurationError):
                    ingestion._get_gemini_client()
        finally:
            ingestion._get_gemini_client.cache_clear()

    def test_embeddings_use_the_configured_dimension(self):
        embedding_values = [0.1] * ingestion.EMBEDDING_DIMENSION
        client = SimpleNamespace(
            models=SimpleNamespace(
                embed_content=unittest.mock.Mock(
                    return_value=SimpleNamespace(
                        embeddings=[SimpleNamespace(values=embedding_values)]
                    )
                )
            )
        )
        with patch.object(ingestion, "_get_gemini_client", return_value=client):
            embeddings = ingestion.generate_embeddings(["hotel policy"])

        self.assertEqual(len(embeddings), 1)
        self.assertEqual(len(embeddings[0]), ingestion.EMBEDDING_DIMENSION)


if __name__ == "__main__":
    unittest.main()
