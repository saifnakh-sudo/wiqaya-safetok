"""Verify the real UI with at most two provider requests; never read credentials."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

OUTPUT = Path(os.environ.get("WIQAYA_AI_CHECK_DIR", "browser-evidence/ai-activation"))
OUTPUT.mkdir(parents=True, exist_ok=True)
result = {"status": "checking", "checks": [], "provider_requests_maximum": 2}


def save():
    (OUTPUT / "status.json").write_text(json.dumps(result, ensure_ascii=True, indent=2), encoding="utf-8")


def main():
    save()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"))
        try:
            page = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
            page.goto("http://127.0.0.1:5050/", wait_until="networkidle")
            page.locator(".btn-hero").click()
            page.locator("#scanInput").fill("DEMO000001")
            page.locator("#scanBtn").click()
            expect(page.locator(".recovery-roadmap")).to_be_visible()
            for target, container in (("plan", "planContent"), ("phishing", "phishingContent")):
                page.evaluate("target => showScreen(target)", target)
                status = page.locator("#" + container + " .ai-status")
                expect(status).to_be_visible(timeout=35000)
                active = "ai-active" in (status.get_attribute("class") or "").split()
                reason = status.get_attribute("data-reason")
                result["checks"].append({"module": target, "mode": "ai" if active else "demo", "reason": reason})
                page.screenshot(path=str(OUTPUT / (target + ".png")), full_page=True, animations="disabled")
                if not active:
                    result.update(status="needs_attention", reason=reason or "unknown")
                    save()
                    print(json.dumps(result, ensure_ascii=True))
                    return 2
                save()
            result["status"] = "success"
            save()
            print(json.dumps(result, ensure_ascii=True))
            return 0
        finally:
            browser.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        # Do not emit raw exceptions: retain only a safe diagnostic class.
        result.update(status="check_error", error_type=type(error).__name__)
        save()
        print(json.dumps(result, ensure_ascii=True))
        raise SystemExit(3)
