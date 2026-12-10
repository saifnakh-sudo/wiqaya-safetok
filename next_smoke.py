import os,subprocess,sys,time,urllib.request,tempfile
from playwright.sync_api import sync_playwright,expect
def main():
    with tempfile.TemporaryDirectory() as tmp:
        env=dict(os.environ,WIQAYA_ACCOUNT_DB=tmp+"/accounts.db");env.pop("OPENAI_API_KEY",None)
        server=subprocess.Popen([sys.executable,"app.py"],env=env)
        try:
            for _ in range(50):
                try:urllib.request.urlopen("http://127.0.0.1:5000/",timeout=1).close();break
                except OSError:time.sleep(.2)
            with sync_playwright() as p:
                browser=p.chromium.launch()
                for width,height in [(1440,900),(390,844)]:
                    page=browser.new_page(viewport={"width":width,"height":height})
                    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                    page.route("**/*",lambda r:r.continue_() if r.request.url.startswith("http://127.0.0.1:5000/") else r.abort())
                    page.goto("http://127.0.0.1:5000/")
                    page.locator('.nav-link[data-target="dashboard"]').click()
                    expect(page.locator(".dash-card")).to_have_count(4)
                    page.screenshot(path=f"browser-evidence/{width}-dashboard.png",full_page=True)
                    page.locator('.nav-link[data-target="stories"]').click()
                    expect(page.locator("video")).to_be_visible()
                    page.wait_for_function("document.querySelector('video').readyState >= 1")
                    assert page.locator("video").evaluate("v=>v.duration")>=19
                    page.screenshot(path=f"browser-evidence/{width}-stories.png",full_page=True)
                    page.locator('.nav-link[data-target="account"]').click()
                    page.locator('input[autocomplete="username"]').fill(f"demo_{width}")
                    page.locator('input[autocomplete="current-password"]').fill("a-long-test-password")
                    page.get_by_role("button",name="Créer un compte",exact=True).click()
                    expect(page.locator("#accountRoot h2").first).to_have_text(f"demo_{width}")
                    page.locator("#accountRoot input[type=checkbox]").check()
                    expect(page.locator(".rank-list")).to_contain_text(f"demo_{width}")
                    page.locator('[data-action="language"][data-target="ar"]').click()
                    expect(page.locator("html")).to_have_attribute("dir","rtl")
                    page.screenshot(path=f"browser-evidence/{width}-community.png",full_page=True)
                    assert not errors,errors
                    page.close()
                    print(f"Next edition {width}x{height}: PASS")
                browser.close()
        finally:server.terminate();server.wait(timeout=10)
if __name__=="__main__":main()
