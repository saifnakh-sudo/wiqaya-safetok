"""One bounded request per AI module. Never print credentials or generated content."""
import os
import sys
import tempfile
import app as module
import seed_database as seed

def main():
    if not os.environ.get("OPENAI_API_KEY"):
        print("Live smoke test: secret unavailable")
        return 1
    with tempfile.TemporaryDirectory() as directory:
        module.DB_PATH = seed.DB_PATH = os.path.join(directory, "demo.db")
        seed.main()
        client = module.app.test_client()
        scan = client.post("/api/scan", json={"query": "DEMO000001", "type": "cin"})
        if scan.status_code != 200 or not scan.json.get("profile_token"):
            print("Live smoke test: scan failed")
            return 1
        token = scan.json["profile_token"]
        success = True
        for endpoint, key in (("protection-plan", "plan"), ("phishing-simulator", "scenarios")):
            result = client.post("/api/" + endpoint, json={"profile_token": token, "language": "fr"})
            body = result.get_json(silent=True) or {}
            passed = result.status_code == 200 and body.get("mode") == "ai" and bool(body.get(key))
            print(endpoint + ": " + ("PASS (live AI)" if passed else "FAIL (live AI unavailable or invalid response)"))
            success = success and passed
        return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
