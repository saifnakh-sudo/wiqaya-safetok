# WIQAYA — Unified Edition

Apprendre · Prévenir · Se protéger · Se rétablir

A bilingual citizen cybersecurity prototype combining the validated WIQAYA post-breach modules with a newly reconstructed SAFETOK-inspired Academy. Original SAFETOK source and videos were unavailable; the twelve lessons are newly authored interactive stories. Local points, badges and milestones remain separate from optional server-side rankings.

## Run locally

```sh
python -m pip install -r requirements.txt
python seed_database.py
python app.py
```
Open http://127.0.0.1:5000. Use only DEMO000001 or demo000001@example.invalid. All exposure data is synthetic; no real breach is verified. Risk scores are illustrative. Optional OPENAI_API_KEY is read from the server environment only. GitHub Actions uses no API key in this repository. Default paid request cap inherited from original: 20 per process, not a billing limit. Academy requires no paid API. Local progress can be reset.

## Validation
Python unittest, JS syntax, pip-audit, Chromium desktop/mobile original workflow and integrated Academy smoke test. No claim of production certification. Original source imported from wiqaya commit 5ca6035b0d1ec6e1bd528138b632ad7fa65028e8. Existing copyright retained. New repository public as created by owner.

## Next edition (development branch)
Dashboard, 12 bilingual lessons in three paths, 3 original silent motion-card videos in each language (20 seconds each), pseudonymous accounts and an opt-in leaderboard shared across users of the same server. Generate videos before running: install FFmpeg and DejaVu fonts on Linux, `pip install Pillow`, then `python generate_media.py`. CI generates and uploads video files. No audio or real footage. Account scores are awarded once per correct answer by the server; quiz answers are public educational content, not cheating-resistant. Local progress and account progress are separate. Users can withdraw from rankings or delete accounts. For HTTPS set WIQAYA_HTTPS=1; do not publicly deploy the Flask development server. Production requires TLS, shared rate limiting, backups, account recovery and a separate deployment security review. No paid API requests in CI.

## Ready-to-run package
Download the **WIQAYA-ready-to-run** artifact from a successful GitHub Actions run. It contains a ZIP with all six videos and captions already generated, so no FFmpeg or Pillow installation is required for normal use. Extract the inner ZIP and on Windows run START_WINDOWS.bat, or install requirements and run `python run_wiqaya.py`. The first dependency installation needs internet; the educational videos and demo modules do not need paid AI. The GitHub workflow artifacts expire after their retention period; regenerate from source with CI or generate_media.py. See RELEASE_CHECKLIST.md. No secrets or account database are included.

## Account privacy and resilience
Pseudonymous accounts support minimal JSON data export and password changes that revoke other sessions. The export never includes password hashes or session tokens. An invalid AI call-limit configuration disables paid requests. CI remains offline-provider only. These are local prototype safeguards, not production security certification.
