import unittest
from fastapi.testclient import TestClient

import app as app_module
from model_engine import LocalLLM
from tools import build_tool_context, get_system_info, list_workspace_files, read_workspace_file, search_in_files


class TestWorkspaceTools(unittest.TestCase):
    def test_system_info(self):
        info = get_system_info()
        self.assertIn("os", info)
        self.assertGreaterEqual(info["cpu_count"], 1)

    def test_list_and_read_files(self):
        files = list_workspace_files()
        self.assertIn("app.py", files)
        content = read_workspace_file("requirements.txt")
        self.assertIn("fastapi", content.lower())

    def test_path_traversal_blocked(self):
        res = read_workspace_file("../outside.txt")
        self.assertIn("Access denied", res)

    def test_search_in_files(self):
        hits = search_in_files("FastAPI")
        self.assertTrue(len(hits) > 0)

    def test_token_budgeted_context(self):
        ctx = build_tool_context("check app.py and tools.py", max_total_chars=1500)
        self.assertIn("[Real-Time System Info]", ctx)
        self.assertLessEqual(len(ctx), 2200)


class TestModelAndAPI(unittest.TestCase):
    def test_local_llm_init(self):
        llm = LocalLLM()
        self.assertTrue(len(llm.model_name) > 0)
        self.assertIsInstance(llm.is_ready(), bool)

    def test_fastapi_endpoints(self):
        client = TestClient(app_module.app)
        self.assertEqual(client.get("/").status_code, 200)
        health = client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ready")
        files_resp = client.get("/api/tools/files")
        self.assertEqual(files_resp.status_code, 200)
        self.assertIn("app.py", files_resp.json()["files"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
