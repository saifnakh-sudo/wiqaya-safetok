# WIQAYA

Apprendre · Prévenir · Se protéger · Se rétablir

WIQAYA combines learning and incident-response exercises in a navy and emerald interface. The scanner, AI protection plan, defensive phishing simulator, recovery checklist and downloadable recovery report remain available. Scanner records are synthetic; this prototype does not verify real breaches.

## Included

| Learning feature | Integrated behavior |
| --- | --- |
| 11 original MP4 videos | Local collection, one player at a time, seeking, native audio controls, completion tracking |
| 23 questions across 6 topics | Original IDs, English questions, choices and answer ordering retained; French/Arabic versions, explanations, retries and persistent scores |
| 10 advice cards | Original English available; French/Arabic guidance clarifies HTTPS, VPN and sender-verification limitations |
| 3 achievement cards | Badges calculated from actual local learning progress |
| Ranking screen | Original fictional profiles clearly labeled; your quiz completion replaces random progress |
| Dark/light original pages | Same educational content, restyled with WIQAYA colors and locally hosted typography |
| Existing WIQAYA Academy | All 8 bilingual stories and recommendations retained under **Parcours WIQAYA** |

Learning progress stays in this browser. Export and reset are available. French/Arabic interface, Arabic RTL layout, and **Original · EN** for the English learning content. No Academy accounts, analytics, paid AI calls or external font/CDN requests.

## Run on Windows

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed_database.py
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Try `DEMO000001` or `demo000001@example.invalid`. Do not enter real personal information. If a database already exists, the seed script refuses to overwrite it; skip that step. `WIQAYA_PORT` selects another local port if 5000 is occupied.

## Restore the original videos locally

**Videos are excluded from GitHub because publication rights are unconfirmed.** Every quiz, tip, badge, ranking and story remains available without them, with an installation message instead of broken players.

```powershell
.\.venv\Scripts\python.exe import_media.py "C:\path\to\Safetok.rar"
```

The importer pins the exact archive SHA-256, checks its entries, and verifies all 11 video sizes and hashes before copying to ignored `private_media/safetok/`. It runs no archive scripts. It requires a RAR-capable `tar` such as Windows' bundled bsdtar. Alternatively pass the extracted **Safetok** folder; this verifies every video too. Linux users with GNU tar should use a separately extracted folder.

Restart the app or choose **Actualiser les médias** after importing. `WIQAYA_MEDIA_DIR` can point to another local folder. Do not publish or publicly deploy the media until rights are established. The project license does not grant rights to third-party videos. `short12.mp4` was absent from the archive and is not fabricated.

## Optional AI

For the prepared presentation environment, run `.\LANCER_WIQAYA_IA.cmd`. It asks for the API key through a masked private prompt, replaces only the identified local WIQAYA server, and starts without a total application request cap. It checks the actual protection-plan and phishing interfaces with at most two provider requests. No key is saved to a file or passed in process arguments. The existing server remains available until a non-empty key is entered. This launcher uses the Playwright package and Chromium already installed in the prepared environment; on a new computer install the browser-test dependencies listed below first. Check the launcher without requests using `powershell -NoProfile -File .\START_WIQAYA_AI.ps1 -Check`.

Use `.\RUN_WIQAYA.cmd` in the project terminal to launch with the prepared Python environment. It prefers the project's `.venv`, then the adjacent prepared `.venv`, and checks that Flask and OpenAI are installed. It preserves the API key and explicit request limit from the current terminal; no key is written to disk. `RUN_WIQAYA.cmd --check` verifies dependencies without starting the server or sending API requests. The default launcher port is 5050 and its default total allowance is unlimited.

AI fallback messages now identify missing credentials, a disabled/exhausted request allowance, a missing OpenAI package, authentication, account spending/credit limits, temporary rate limits, model access, network failures and invalid provider output. Only fixed explanatory messages are shown; raw provider errors and keys are never included. After correcting terminal variables, stop and restart the server, refresh the browser, and run a fresh synthetic scan.

Free demonstration mode works without `OPENAI_API_KEY`. A server-side key enables the existing provider modules. Keep keys out of source and exports. Set `WIQAYA_AI_CALL_LIMIT=0` to force free fallback even if a key exists. WIQAYA_AI_CALL_LIMIT=unlimited removes the total application cap. A positive integer can optionally set a per-process cap, while zero explicitly disables provider calls. API account billing and provider rate limits still apply. Provider retries remain disabled. The Academy never calls the AI provider.

## Validation

```powershell
python -m unittest -v
node --check app.js
node --check academy.js
node --check wiqaya-academy.js
python -m pip install playwright pip-audit
python -m playwright install chromium
python browser_smoke.py
python academy_smoke.py
python wiqaya_smoke.py
python -m pip_audit -r requirements.txt
```

Browser tests start isolated local servers and remove provider credentials. They cover desktop/mobile scanner and recovery workflows, all WIQAYA quizzes, existing stories, Arabic/English content, progress, keyboard activation, downloads, absent media and unavailable storage. With privately installed videos, they also load metadata for all 11 and exercise actual playback, seeking and completion. CI runs without private media or provider keys. Screenshots go to ignored `browser-evidence/` and CI artifacts. An existing Chromium installation can be selected with `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH`.

See [the source inventory and review](docs/SAFETOK_INTEGRATION.md) and [third-party notices](THIRD_PARTY_NOTICES.md). This is an educational prototype; live provider output, physical mobile devices, production hosting and comprehensive accessibility certification are outside the validated scope.
