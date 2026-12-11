import os
import tempfile
import unittest
import json
from types import SimpleNamespace
from unittest.mock import patch
import app as module
import seed_database as seed

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.original = module.DB_PATH
        module.DB_PATH = seed.DB_PATH = os.path.join(cls.tmp.name, "demo.db")
        seed.main()
        module.app.config["TESTING"] = True
    @classmethod
    def tearDownClass(cls):
        module.DB_PATH = seed.DB_PATH = cls.original
        cls.tmp.cleanup()
    def setUp(self):
        module.limits.clear()
        self.client = module.app.test_client()
    def scan(self):
        return self.client.post("/api/scan", json={"query":"DEMO000001","type":"cin"})
    def test_assets(self):
        for path in ("/","/static/css/style.css","/static/js/app.js"):
            self.assertEqual(self.client.get(path).status_code, 200)
    def test_csp(self):
        res = self.client.get("/")
        self.assertIn("script-src 'self';",res.headers["Content-Security-Policy"])
        self.assertNotIn(b"onclick=",res.data)
    def test_scan(self):
        res = self.scan()
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json["found"])
        self.assertTrue(res.json["synthetic"])
        self.assertNotIn("city", res.json["breaches"][0])
        self.assertEqual(res.headers["Cache-Control"], "no-store")
    def test_email(self):
        res = self.client.post("/api/scan", json={"query":"demo000001@example.invalid","type":"email"})
        self.assertTrue(res.json["found"])
    def test_invalid(self):
        for payload in ([], {"query":3}, {"query":"AB123456"}, {"query":"x@gmail.com","type":"email"}):
            self.assertEqual(self.client.post("/api/scan", json=payload).status_code,400)
        self.assertEqual(self.client.post("/api/scan",data="x").status_code,415)
    def test_signed_profile(self):
        for endpoint in ("protection-plan","phishing-simulator"):
            self.assertEqual(self.client.post("/api/"+endpoint,json={"profile_token":"forged"}).status_code,400)
            token=self.scan().json["profile_token"]
            with patch.object(module,"OPENAI_API_KEY",""):
                res=self.client.post("/api/"+endpoint,json={"profile_token":token})
            self.assertEqual(res.status_code,200)
            self.assertEqual(res.json["mode"],"demo")
    def test_balanced_demo(self):
        token = self.scan().json["profile_token"]
        with patch.object(module,"OPENAI_API_KEY",""):
            result = self.client.post("/api/phishing-simulator",json={"profile_token":token}).json
        self.assertEqual({s["is_scam"] for s in result["scenarios"]["scenarios"]}, {True,False})
    def test_ai_budget(self):
        with patch.object(module,"OPENAI_API_KEY","test-placeholder"), patch.object(module,"AI_CALL_LIMIT",1), patch.object(module,"ai_calls",0):
            self.assertTrue(module.reserve_ai_call())
            self.assertFalse(module.reserve_ai_call())
    def test_unlimited_ai_survives_previous_caps(self):
        with patch.object(module,"OPENAI_API_KEY","test-placeholder"), patch.object(module,"AI_CALL_LIMIT",None), patch.object(module,"ai_calls",1000):
            for _ in range(200):
                self.assertTrue(module.reserve_ai_call())
            self.assertEqual(module.ai_calls,1200)
    def test_ai_limit_configuration_preserves_demo_mode(self):
        self.assertIsNone(module.parse_ai_call_limit(" unlimited "))
        self.assertEqual(module.parse_ai_call_limit("0"),0)
        self.assertEqual(module.parse_ai_call_limit("4"),4)
        self.assertEqual(module.parse_ai_call_limit("500"),500)
        with patch.object(module,"OPENAI_API_KEY","test-placeholder"), patch.object(module,"AI_CALL_LIMIT",0), patch.object(module,"ai_calls",0):
            self.assertFalse(module.reserve_ai_call())
    def test_personalized_fallback(self):
        bank = module.demo_plan("fr", {"all_exposed_categories":["bank_account"]})
        no_bank = module.demo_plan("fr", {"all_exposed_categories":["email"]})
        self.assertIn("Surveiller les opérations", [x["title"] for x in bank["steps"]])
        self.assertNotIn("Surveiller les opérations", [x["title"] for x in no_bank["steps"]])
    def test_provider_success_without_paid_requests(self):
        token = self.scan().json["profile_token"]
        for endpoint, field, content in (("protection-plan", "plan", module.demo_plan("fr")), ("phishing-simulator", "scenarios", module.demo_scenarios("fr"))):
            response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(content)))])
            with patch.object(module, "reserve_ai_call", return_value=True), patch.object(module, "get_openai_client") as provider:
                provider.return_value.chat.completions.create.return_value = response
                result = self.client.post("/api/" + endpoint, json={"profile_token": token})
                self.assertEqual(result.json["mode"], "ai")
                self.assertTrue(result.json[field])
                prompt = str(provider.return_value.chat.completions.create.call_args.kwargs["messages"])
                self.assertNotIn("DEMO000001", prompt)
                self.assertNotIn(token, prompt)
    def test_provider_failure_falls_back_without_disclosing_errors(self):
        token = self.scan().json["profile_token"]
        for endpoint in ("protection-plan", "phishing-simulator"):
            with patch.object(module, "reserve_ai_call", return_value=True), patch.object(module, "get_openai_client", side_effect=RuntimeError("private-provider-detail")):
                result = self.client.post("/api/" + endpoint, json={"profile_token": token, "language": "ar"})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json["mode"], "demo")
                self.assertNotIn("private-provider-detail", result.get_data(as_text=True))
    def test_configuration_fallback_reasons(self):
        token = self.scan().json["profile_token"]
        for key, cap, used, reason in (("", 4, 0, "missing_key"), ("test-placeholder", 0, 0, "disabled"), ("test-placeholder", 4, 4, "call_limit")):
            for endpoint in ("protection-plan", "phishing-simulator"):
                with patch.object(module, "OPENAI_API_KEY", key), patch.object(module, "AI_CALL_LIMIT", cap), patch.object(module, "ai_calls", used), patch.object(module, "get_openai_client") as provider:
                    result = self.client.post("/api/" + endpoint, json={"profile_token": token})
                    self.assertEqual(result.json["mode_reason"], reason)
                    self.assertEqual(result.json["mode"], "demo")
                    provider.assert_not_called()
    def test_provider_errors_have_safe_actionable_reasons(self):
        token = self.scan().json["profile_token"]
        cases = [(ModuleNotFoundError("private-provider-detail", name="openai"), "sdk_missing"), (TimeoutError("private-provider-detail"), "timeout")]
        for status, code, reason in ((401, None, "authentication"), (403, None, "access_denied"), (404, None, "model_unavailable"), (429, "insufficient_quota", "quota"), (429, "api_key_spend_limit_exceeded", "quota"), (429, None, "rate_limit"), (400, None, "invalid_request"), (503, None, "provider_unavailable")):
            error = RuntimeError("private-provider-detail")
            error.status_code, error.code = status, code
            cases.append((error, reason))
        for error, reason in cases:
            for endpoint in ("protection-plan", "phishing-simulator"):
                module.limits.clear()
                with patch.object(module, "reserve_ai_call", return_value=True), patch.object(module, "get_openai_client", side_effect=error):
                    result = self.client.post("/api/" + endpoint, json={"profile_token": token})
                    self.assertEqual(result.status_code, 200)
                    self.assertEqual(result.json["mode_reason"], reason)
                    self.assertNotIn("private-provider-detail", result.get_data(as_text=True))
    def test_invalid_ai_output_is_explained(self):
        token = self.scan().json["profile_token"]
        response = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="private-provider-detail"))])
        for endpoint in ("protection-plan", "phishing-simulator"):
            with patch.object(module, "reserve_ai_call", return_value=True), patch.object(module, "get_openai_client") as provider:
                provider.return_value.chat.completions.create.return_value = response
                result = self.client.post("/api/" + endpoint, json={"profile_token": token})
                self.assertEqual(result.json["mode_reason"], "invalid_response")
                self.assertNotIn("private-provider-detail", result.get_data(as_text=True))
    def test_stats(self):
        self.assertEqual(self.client.get("/api/stats").json["total_records"],5000)
    def test_rate_limit(self):
        for _ in range(8):
            self.client.post("/api/protection-plan",json={})
        self.assertEqual(self.client.post("/api/protection-plan",json={}).status_code,429)
    def test_oversize(self):
        self.assertEqual(self.client.post("/api/scan",json={"query":"x"*20000}).status_code,413)

if __name__ == "__main__":
    unittest.main()
