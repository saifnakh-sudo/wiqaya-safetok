# WIQAYA Next — Release checklist

Validated baseline b9a57b7, GitHub run 48508418835: 16 backend tests, 6 Chromium browser suites, no known Python dependency vulnerabilities, media generated. Subsequent packaging changes require new CI verification.

## Local demo
- Download the complete package from the successful GitHub Actions run (artifact WIQAYA-ready-to-run).
- Extract before launching. On Windows double-click START_WINDOWS.bat; Python and internet for initial dependency installation are required.
- Alternatively use python -m pip install -r requirements.txt then python run_wiqaya.py.
- Open http://127.0.0.1:5000. No key required for demo mode. Never enter real personal identifiers.
- Verify video playback in the selected browser, scan DEMO000001, complete an Academy challenge, test account visibility and deletion using a fictional pseudonym.
- A server process restart resets the AI request counter; a project budget is not a hard billing cap.

## Before internet deployment
- TLS with secure session cookies, production WSGI, shared request throttling, durable database and backups, abuse handling, account recovery, privacy and retention policy, cross-browser accessibility assessment, dependency pinning and deployment review.
- Do not expose Flask development server. Account passwords should be unique; no real name/email required. Ranking is opt-in and instance-wide, not cheating-resistant.
- Existing legal references are informational, not legal advice. Synthetic exposure is not a real breach check.
