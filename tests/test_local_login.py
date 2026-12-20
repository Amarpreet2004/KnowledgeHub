"""Exercise demo sign-in, session isolation and role boundaries."""

import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from knowledgehub.api.main import app
from knowledgehub.config.settings import get_settings
from knowledgehub.core.local_auth import COOKIE_NAME


class LocalLoginTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"ENVIRONMENT": "local", "CLAIMS_ENV": "local"})
        self.env.start()
        get_settings.cache_clear()

    def tearDown(self):
        get_settings.cache_clear()
        self.env.stop()

    def test_officer_session_and_sign_out(self):
        with TestClient(app) as client:
            spoofed = {"X-Authenticated-Role": "claims_reviewer", "X-Authenticated-User-ID": "reviewer"}
            self.assertEqual(client.get("/workspace/context", headers=spoofed).status_code, 401)
            self.assertEqual(client.post("/auth/login", json={"username": "officer", "password": "wrong"}).status_code, 401)
            response = client.post("/auth/login", json={"username": "officer", "password": "Officer123!"})
            self.assertEqual(response.status_code, 200)
            self.assertIn("HttpOnly", response.headers["set-cookie"])
            self.assertIn("SameSite=strict", response.headers["set-cookie"])
            token = client.cookies.get(COOKIE_NAME)
            context = client.get("/workspace/context", headers=spoofed).json()
            self.assertEqual(context["role"], "claims_officer")
            self.assertEqual(client.get("/reviews/pending", headers=spoofed).status_code, 403)
            self.assertEqual(client.get("/workflow/tracking").status_code, 403)
            self.assertEqual(client.post("/auth/logout").status_code, 200)
            self.assertEqual(client.get("/workspace/context", headers={"Cookie": f"{COOKIE_NAME}={token}"}).status_code, 401)

    def test_reviewer_cannot_assess_or_chat(self):
        with TestClient(app) as client:
            response = client.post("/auth/login", json={"username": "reviewer", "password": "Reviewer123!"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(client.get("/workspace/context").json()["role"], "claims_reviewer")
            self.assertEqual(client.get("/reviews/pending").status_code, 200)
            self.assertEqual(client.get("/workflow/tracking").status_code, 200)
            self.assertEqual(client.get("/claims/available").status_code, 403)
            self.assertEqual(client.post("/claims/CLM-1004/assessment").status_code, 403)
            self.assertEqual(client.post("/chat", json={"session_id": "test-session", "question": "Policy?"}).status_code, 403)

    def test_cross_origin_and_production_demo_login_are_rejected(self):
        with TestClient(app) as client:
            response = client.post("/auth/login", headers={"Origin": "https://example.com"},
                                   json={"username": "officer", "password": "Officer123!"})
            self.assertEqual(response.status_code, 403)
            with patch.dict(os.environ, {"ENVIRONMENT": "production"}):
                get_settings.cache_clear()
                self.assertEqual(client.post("/auth/login", json={"username": "officer", "password": "Officer123!"}).status_code, 403)
            get_settings.cache_clear()


if __name__ == "__main__":
    unittest.main()
