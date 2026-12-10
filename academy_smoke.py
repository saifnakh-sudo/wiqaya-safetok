from browser_smoke import main as original_main
import os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright, expect
def main():
    subprocess.run([sys.executable,"seed_database.py"],check=True) if not os.path.exists("wiqaya.db") else None
    env=dict(os.environ);env.pop("OPENAI_API_KEY",None)
    server=subprocess.Popen([sys.executable,"app.py"],env=env)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen("http://127.0.0.1:5000/",timeout=1).close();break
            except OSError:time.sleep(.2)
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width,height in [(1440,900),(390,844)]:
                page=browser.new_page(viewport={"width":width,"height":height})
                page.route("**/*",lambda r:r.continue_() if r.request.url.startswith("http://127.0.0.1:5000/") else r.abort())
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto("http://127.0.0.1:5000/")
                page.locator('.nav-link[data-target="academy"]').click()
                expect(page.locator(".ac-card")).to_have_count(12)
                page.get_by_role("searchbox").fill("Sauvegardes")
                expect(page.locator(".ac-card")).to_have_count(1)
                page.get_by_role("searchbox").fill("zzzz-no-result")
                expect(page.locator(".ac-card")).to_have_count(0)
                page.get_by_role("searchbox").fill("")
                expect(page.locator(".ac-card")).to_have_count(12)
                page.locator(".ac-assess input").first.check()
                page.reload()
                page.locator('.nav-link[data-target="academy"]').click()
                expect(page.locator(".ac-assess input").first).to_be_checked()
                page.locator(".ac-card button").first.click()
                page.locator(".ac-option").first.click()
                expect(page.locator(".ac-feedback")).to_be_visible()
                page.get_by_role("button",name="Continuer",exact=True).click()
                expect(page.locator(".ac-metric").first).to_contain_text("1/12")
                page.reload();page.locator('.nav-link[data-target="academy"]').click()
                expect(page.locator(".ac-metric").first).to_contain_text("1/12")
                page.locator('[data-action="language"][data-target="ar"]').click()
                expect(page.locator("html")).to_have_attribute("dir","rtl")
                expect(page.locator(".ac-card")).to_have_count(12)
                page.get_by_role("searchbox").fill("النسخ الاحتياطية")
                expect(page.locator(".ac-card")).to_have_count(1)
                page.get_by_role("searchbox").fill("")
                expect(page.locator(".ac-assess input").first).to_be_checked()
                page.screenshot(path=f"browser-evidence/{width}-academy.png",full_page=True,animations="disabled")
                assert not errors,errors
                page.close()
                print(f"Academy {width}x{height}: PASS")
            browser.close()
    finally:
        server.terminate();server.wait(timeout=10)
if __name__=="__main__":main()
