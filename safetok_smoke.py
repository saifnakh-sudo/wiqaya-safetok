"""Exercise genuine content, local media, persistence and failure states without AI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright, expect
from smoke_support import start_server

CONTENT = json.loads(Path("safetok-content.json").read_text(encoding="utf-8"))


def main():
    Path("browser-evidence").mkdir(exist_ok=True)
    if not Path("wiqaya.db").exists():
        subprocess.run([sys.executable, "seed_database.py"], check=True)
    server, base_url = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"))
            for width, height in [(1440, 1000), (390, 844), (320, 740)]:
                context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True, reduced_motion="reduce")
                external, errors, failed = [], [], []
                def route_request(route):
                    if route.request.url.startswith(base_url):
                        route.continue_()
                    else:
                        external.append(route.request.url)
                        route.abort()
                context.route("**/*", route_request)
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("response", lambda response: failed.append((response.status, response.url)) if response.url.startswith(base_url) and response.status >= 400 else None)
                page.goto(base_url)
                page.locator('[data-screen="academy"]').click()
                expect(page.locator(".st-video-card")).to_have_count(11)
                expect(page.locator("#st-quiz-metric")).to_have_text("0/23")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Page overflows horizontally"
                # Check actual media where privately installed; CI explicitly tests absence.
                status = page.request.get(base_url + "api/safetok/media").json()["videos"]
                if all(status.values()):
                    for video in CONTENT["videos"]:
                        page.locator(f'[data-video="{video["id"]}"]').click()
                        film = page.locator(".st-player video")
                        page.wait_for_function("() => document.querySelector('.st-player video')?.readyState >= 1")
                        assert film.evaluate("v => v.duration > 0 && v.error === null")
                    page.locator('[data-video="short1"]').click()
                    film = page.locator(".st-player video")
                    film.evaluate("v => { v.muted = true; return v.play(); }")
                    page.wait_for_function("() => document.querySelector('.st-player video').currentTime > 0.3")
                    film.evaluate("v => { v.pause(); v.currentTime = v.duration - .3; return v.play(); }")
                    expect(page.locator("#st-watch-metric")).to_have_text("1/11")
                    # A duplicate ended event must never award extra points.
                    film.dispatch_event("ended")
                    expect(page.locator("#st-points-metric")).to_have_text("25")
                    film.evaluate("v => new Promise(resolve => { v.pause(); v.addEventListener('seeked', () => resolve(), {once:true}); v.currentTime = Math.min(15, v.duration / 2); })")
                else:
                    expect(page.locator(".st-player")).to_contain_text("Vidéo locale non installée")
                page.evaluate("() => scrollTo({top:0,behavior:'instant'})")
                page.screenshot(path=f"browser-evidence/{width}-safetok-shorts.png", full_page=True)
                page.locator('[data-tab="quizzes"]').focus()
                page.keyboard.press("Enter")
                expect(page.locator(".st-question")).to_have_count(23)
                first = page.locator('[data-question="quiz1"]')
                first.locator("button").nth(1).click()
                expect(first.locator(".st-feedback")).to_contain_text("Réessayez")
                expect(page.locator("#st-quiz-metric")).to_have_text("0/23")
                for group in CONTENT["groups"]:
                    details = page.locator("details").filter(has=page.locator(f'[data-question="{group["questions"][0]["id"]}"]'))
                    if not details.evaluate("e => e.open"):
                        details.locator("summary").click()
                    for question in group["questions"]:
                        card = page.locator(f'[data-question="{question["id"]}"]')
                        card.locator("button").nth(question["answer"]).click()
                        expect(card.locator("button").first).to_be_disabled()
                expect(page.locator("#st-quiz-metric")).to_have_text("23/23")
                expect(page.locator("#st-progress")).to_have_attribute("value", "23")
                page.evaluate("() => scrollTo({top:0,behavior:'instant'})")
                page.screenshot(path=f"browser-evidence/{width}-safetok-quizzes.png", full_page=True)
                page.reload()
                page.locator('[data-screen="academy"]').click()
                expect(page.locator("#st-quiz-metric")).to_have_text("23/23")
                page.locator('[data-tab="badges"]').click()
                expect(page.locator(".st-badge.earned")).to_have_count(2)
                page.locator('[data-tab="ranking"]').click()
                expect(page.locator(".st-ranking li")).to_have_count(4)
                expect(page.locator(".st-ranking li").filter(has_text="Vous")).to_contain_text("100%")
                page.locator('[data-tab="tips"]').click()
                expect(page.locator(".st-tip")).to_have_count(10)
                page.locator('[data-action="language"][data-target="ar"]').click()
                expect(page.locator("#academyRoot")).to_have_attribute("dir", "rtl")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "RTL page overflows"
                page.screenshot(path=f"browser-evidence/{width}-safetok-arabic.png", full_page=True)
                page.get_by_role("button", name="Original · EN", exact=True).click()
                expect(page.locator("#academyRoot")).to_have_attribute("lang", "en")
                expect(page.locator("#st-panel")).to_contain_text("Tips, do’s & don’ts.")
                with page.expect_download() as download:
                    page.get_by_role("button", name="Export progress", exact=True).click()
                result = json.loads(Path(download.value.path()).read_text(encoding="utf-8"))
                assert len(result["quizzesSolved"]) == 23
                assert not any(key in result for key in ("profile_token", "email", "cin"))
                page.once("dialog", lambda dialog: dialog.accept())
                page.get_by_role("button", name="Reset progress", exact=True).click()
                expect(page.locator("#st-quiz-metric")).to_have_text("0/23")
                assert not errors, errors
                assert not failed, failed
                assert not external, external
                context.close()
                print(f"SAFETOK {width}x{height}: PASS; private videos installed={all(status.values())}", flush=True)
            # Public checkout: no media fetches or broken players when videos are absent.
            context = browser.new_context()
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base_url) else route.abort())
            context.route("**/api/safetok/media", lambda route: route.fulfill(json={"videos": {v["filename"]: False for v in CONTENT["videos"]}}))
            page = context.new_page()
            page.goto(base_url)
            page.locator('[data-screen="academy"]').click()
            expect(page.locator(".st-player")).to_contain_text("Vidéo locale non installée")
            expect(page.locator("video")).to_have_count(0)
            page.locator('[data-tab="quizzes"]').click()
            expect(page.locator(".st-question")).to_have_count(23)
            context.close()
            # Damaged local progress and unavailable storage remain usable.
            context = browser.new_context()
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base_url) else route.abort())
            context.add_init_script("localStorage.setItem('wiqaya-safetok-v1','{broken'); Storage.prototype.setItem = function(){throw new Error('storage disabled')}")
            page = context.new_page()
            page.goto(base_url)
            page.locator('[data-screen="academy"]').click()
            page.locator('[data-tab="quizzes"]').click()
            page.locator('[data-question="quiz1"] button').first.click()
            expect(page.locator("#st-quiz-metric")).to_have_text("1/23")
            page.locator('[data-tab="badges"]').click()
            expect(page.locator(".st-notice")).to_contain_text("Stockage indisponible")
            context.close()
            browser.close()
            print("Missing media and corrupted/blocked local storage: PASS")
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
