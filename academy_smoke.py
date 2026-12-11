from smoke_support import start_server
import os, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
def main():
    Path("browser-evidence").mkdir(exist_ok=True)
    subprocess.run([sys.executable,"seed_database.py"],check=True) if not os.path.exists("wiqaya.db") else None
    server, base_url = start_server()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"))
            for width,height in [(1440,900),(390,844)]:
                page=browser.new_page(viewport={"width":width,"height":height})
                page.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base_url) else r.abort())
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(base_url)
                page.locator('.nav-link[data-target="academy"]').click()
                page.locator('[data-tab="stories"]').click()
                expect(page.locator(".ac-card")).to_have_count(8)
                page.locator(".ac-card button").first.click()
                page.locator(".ac-option").first.click()
                expect(page.locator(".ac-feedback")).to_be_visible()
                page.get_by_role("button",name="Continuer",exact=True).click()
                expect(page.locator("#storiesRoot .ac-metric").first).to_contain_text("1/8")
                page.reload();page.locator('.nav-link[data-target="academy"]').click()
                page.locator('[data-tab="stories"]').click()
                expect(page.locator("#storiesRoot .ac-metric").first).to_contain_text("1/8")
                page.locator('[data-action="language"][data-target="ar"]').click()
                expect(page.locator("html")).to_have_attribute("dir","rtl")
                expect(page.locator(".ac-card")).to_have_count(8)
                page.screenshot(path=f"browser-evidence/{width}-academy.png",full_page=True,animations="disabled")
                assert not errors,errors
                page.close()
                print(f"Academy {width}x{height}: PASS")
            browser.close()
    finally:
        server.terminate();server.wait(timeout=10)
if __name__=="__main__":main()
