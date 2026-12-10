import os,subprocess,sys,time,urllib.request,tempfile
from playwright.sync_api import sync_playwright,expect
def ready(video):
    for _ in range(150):
        if video.evaluate("v=>v.readyState")>=1:return
        time.sleep(.1)
    raise AssertionError("Video metadata did not load")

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
                    page=browser.new_page(viewport={"width":width,"height":height},accept_downloads=True)
                    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                    page.route("**/*",lambda r:r.continue_() if r.request.url.startswith("http://127.0.0.1:5000/") else r.abort())
                    page.goto("http://127.0.0.1:5000/")
                    page.locator('.nav-link[data-target="dashboard"]').click()
                    expect(page.locator(".dash-card")).to_have_count(4)
                    page.screenshot(path=f"browser-evidence/{width}-dashboard.png",full_page=True)
                    page.locator('.nav-link[data-target="stories"]').click()
                    expect(page.locator("video")).to_be_visible()
                    video=page.locator("video")
                    ready(video)
                    assert video.evaluate("v=>v.duration")>=19
                    video.evaluate("v=>v.play()")
                    expect(video).to_have_js_property("paused",False)
                    page.wait_for_timeout(700)
                    assert video.evaluate("v=>v.currentTime")>0
                    video.evaluate("v=>v.pause()")
                    page.screenshot(path=f"browser-evidence/{width}-stories.png",full_page=True)
                    for _ in range(2):
                        page.get_by_role("button",name="Suivante",exact=True).click()
                        ready(page.locator("video"))
                    page.locator('[data-action="language"][data-target="ar"]').click()
                    ready(page.locator("video"))
                    page.locator('[data-action="language"][data-target="fr"]').click()
                    page.locator('.nav-link[data-target="account"]').click()
                    page.locator('input[autocomplete="username"]').fill(f"demo_{width}")
                    page.locator('input[autocomplete="current-password"]').fill("a-long-test-password")
                    page.get_by_role("button",name="Créer un compte",exact=True).click()
                    expect(page.locator("#accountRoot h2").first).to_have_text(f"demo_{width}")
                    page.locator("#accountRoot input[type=checkbox]").check()
                    expect(page.locator(".rank-list")).to_contain_text(f"demo_{width}")
                    with page.expect_download() as exported:
                        page.get_by_role("link",name="Exporter mes données de compte").click()
                    assert exported.value.suggested_filename=="wiqaya-account.json"
                    page.get_by_placeholder("Mot de passe actuel").fill("a-long-test-password")
                    page.get_by_placeholder("Nouveau mot de passe").fill("another-long-test-password")
                    page.get_by_role("button",name="Mettre à jour",exact=True).click()
                    expect(page.locator("#accountRoot")).to_contain_text("autres sessions fermées")
                    page.locator('[data-action="language"][data-target="ar"]').click()
                    expect(page.locator("html")).to_have_attribute("dir","rtl")
                    page.screenshot(path=f"browser-evidence/{width}-community.png",full_page=True)
                    assert not errors,errors
                    page.close()
                    print(f"Next edition {width}x{height}: PASS")
                browser.close()
        finally:server.terminate();server.wait(timeout=10)
if __name__=="__main__":main()
