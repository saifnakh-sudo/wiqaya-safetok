"""Check AI status presentation with local fixtures; never call a provider."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from smoke_support import start_server


def fixture_handler(payload):
    def fulfill(route):
        route.fulfill(json=payload)
    return fulfill


def main():
    server, base_url = start_server()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"))
            for width, height in ((1440,900),(390,844)):
                context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base_url) else route.abort())
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(base_url)
                page.locator('.btn-hero').click()
                page.locator('#scanInput').fill('DEMO000001')
                page.locator('#scanBtn').click()
                expect(page.locator('.recovery-roadmap')).to_be_visible()
                client = page.request
                profile = client.post(base_url+'api/scan', data={"query":"DEMO000001","type":"cin"}).json()
                plan = client.post(base_url+'api/protection-plan', data={"profile_token":profile['profile_token']}).json()
                quiz = client.post(base_url+'api/phishing-simulator', data={"profile_token":profile['profile_token']}).json()
                for endpoint, fixture, container in (("protection-plan",plan,"planContent"),("phishing-simulator",quiz,"phishingContent")):
                    current = dict(fixture)
                    page.route('**/api/'+endpoint, fixture_handler(current))
                    for reason in ('sdk_missing','authentication','quota','call_limit'):
                        current.update(mode='demo',mode_reason=reason)
                        fn = 'generateProtectionPlan' if endpoint == 'protection-plan' else 'generatePhishingScenarios'
                        page.evaluate('() => showScreen("'+('plan' if endpoint == 'protection-plan' else 'phishing')+'")')
                        page.evaluate('() => '+fn+'()')
                        expect(page.locator('#'+container+' .ai-status')).to_have_attribute('data-reason',reason)
                        expect(page.locator('#'+container+' .ai-status span')).not_to_be_empty()
                    current.update(mode='ai')
                    current.pop('mode_reason',None)
                    page.evaluate('() => '+fn+'()')
                    expect(page.locator('#'+container+' .ai-status')).to_have_text('Contenu généré par IA')
                    current.update(mode='demo',mode_reason='sdk_missing')
                    page.locator('[data-action="language"][data-target="ar"]').click()
                    expect(page.locator('#'+container+' .ai-status span')).to_contain_text('OpenAI')
                    expect(page.locator('html')).to_have_attribute('dir','rtl')
                    page.locator('[data-action="language"][data-target="fr"]').click()
                    expect(page.locator('#'+container+' .ai-status')).to_have_attribute('data-reason','sdk_missing')
                assert not errors, errors
                assert page.evaluate('() => document.documentElement.scrollWidth <= innerWidth')
                Path('browser-evidence').mkdir(exist_ok=True)
                page.screenshot(path=f'browser-evidence/{width}-ai-diagnostics.png',full_page=True,animations='disabled')
                context.close()
                print(f'AI diagnostics {width}x{height}: PASS (mocked provider responses)',flush=True)
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == '__main__':
    main()
