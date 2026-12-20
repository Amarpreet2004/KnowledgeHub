"""Check the browser workspace and its local and gateway entry points."""

import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from knowledgehub.api.main import app
from knowledgehub.config.settings import get_settings


class HtmlWorkspaceTests(unittest.TestCase):
    def tearDown(self):
        get_settings.cache_clear()

    def test_workspace_assets_and_local_context(self):
        with patch.dict(os.environ, {"ENVIRONMENT": "local", "CLAIMS_ENV": "local"}):
            get_settings.cache_clear()
            with TestClient(app) as client:
                home = client.get("/")
                self.assertEqual(home.status_code, 200)
                self.assertIn("KnowledgeHub", home.text)
                self.assertIn("workspace.js?v=5.2", home.text)
                self.assertEqual(home.headers.get("cache-control"), "no-store")
                for asset in ("workspace.css", "workspace.js", "favicon.svg"):
                    response = client.get("/workspace-assets/" + asset)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.headers.get("cache-control"), "no-store")
                    self.assertGreater(len(response.content), 100)
                self.assertEqual(client.get("/workspace/context").status_code, 401)
                login = client.post("/auth/login", json={"username": "officer", "password": "Officer123!"})
                self.assertEqual(login.status_code, 200)
                self.assertEqual(client.get("/workspace/context").json(),
                                 {"local": True, "role": "claims_officer", "username": "officer", "revision": 5})

    def test_production_context_requires_gateway_identity(self):
        with patch.dict(os.environ, {"ENVIRONMENT": "production", "CLAIMS_ENV": "production"}):
            get_settings.cache_clear()
            with TestClient(app) as client:
                self.assertEqual(client.get("/workspace/context").status_code, 403)
                headers = {"X-Authenticated-Role": "claims_reviewer"}
                self.assertEqual(client.get("/workspace/context", headers=headers).status_code, 403)
                headers["X-Authenticated-User-ID"] = "reviewer-1"
                response = client.get("/workspace/context", headers=headers)
                self.assertEqual(response.json(), {"local": False, "role": "claims_reviewer", "username": "reviewer-1", "revision": 5})


if __name__ == "__main__":
    unittest.main()
