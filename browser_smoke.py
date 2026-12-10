"""Offline-provider browser smoke tests at desktop and mobile viewport sizes."""
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright, expect

def main():
    Path("browser-evidence").mkdir(exist_ok=True)
    subprocess.run([sys.executable, "seed_database.py"], check=True)
    env = dict(os.environ)
    env.pop("OPENAI_API_KEY", None)
    server = subprocess.Popen([sys.executable, "app.py"], env=env)
    try:
        for _ in range(50):
            try:
                with urllib.request.urlopen("http://127.0.0.1:5000/", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.2)
        else:
            raise RuntimeError("Local server did not start")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width, height in [(1440,900),(390,844)]:
                context = browser.new_context(viewport={"width":width,"height":height}, accept_downloads=True)
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith("http://127.0.0.1:5000/") else route.abort())
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto("http://127.0.0.1:5000/")
                page.screenshot(path=f"browser-evidence/{width}-landing.png", full_page=True, animations="disabled")
                page.locator(".btn-hero").click()
                page.locator("#scanInput").fill("DEMO000001")
                page.locator("#scanBtn").click()
                expect(page.locator(".recovery-roadmap")).to_be_visible()
                page.locator(".recovery-task input").first.check()
                page.screenshot(path=f"browser-evidence/{width}-recovery.png", full_page=True, animations="disabled")
                expect(page.locator(".recovery-roadmap progress")).to_have_attribute("value","1")
                with page.expect_download() as download:
                    page.locator(".recovery-roadmap button").click()
                assert download.value.suggested_filename == "wiqaya-recovery-demo.txt"
                page.locator('[data-action="language"][data-target="ar"]').click()
                expect(page.locator("html")).to_have_attribute("dir","rtl")
                expect(page.locator(".recovery-task input").first).to_be_checked()
                page.locator('[data-action="language"][data-target="fr"]').click()
                page.locator(".scan-actions [data-target=plan]").click()
                expect(page.locator(".plan-step").first).to_be_visible()
                page.screenshot(path=f"browser-evidence/{width}-plan.png", full_page=True, animations="disabled")
                page.evaluate("showScreen('phishing')")
                expect(page.locator(".scenario").first).to_be_visible()
                page.locator('[data-action="quiz"][data-index="0"][data-answer="true"]').click()
                expect(page.locator("#phishScoreVal")).to_have_text("1/4")
                page.screenshot(path=f"browser-evidence/{width}-quiz.png", full_page=True, animations="disabled")
                assert not errors, errors
                context.close()
                print(f"Browser smoke test {width}x{height}: PASS")
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)

if __name__ == "__main__":
    main()
