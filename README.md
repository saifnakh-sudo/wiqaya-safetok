# WIQAYA — Unified Edition

Apprendre · Prévenir · Se protéger · Se rétablir

A bilingual citizen cybersecurity prototype combining the validated WIQAYA post-breach modules with a newly reconstructed SAFETOK-inspired Academy. Original SAFETOK source and videos were unavailable; the eight lessons are newly authored interactive stories. Local points, badges and milestones are not a global leaderboard.

## Run locally

```sh
python -m pip install -r requirements.txt
python seed_database.py
python app.py
```
Open http://127.0.0.1:5000. Use only DEMO000001 or demo000001@example.invalid. All exposure data is synthetic; no real breach is verified. Risk scores are illustrative. Optional OPENAI_API_KEY is read from the server environment only. GitHub Actions uses no API key in this repository. Default paid request cap inherited from original: 20 per process, not a billing limit. Academy requires no paid API. Local progress can be reset.

## Validation
Python unittest, JS syntax, pip-audit, Chromium desktop/mobile original workflow and integrated Academy smoke test. No claim of production certification. Original source imported from wiqaya commit 5ca6035b0d1ec6e1bd528138b632ad7fa65028e8. Existing copyright retained. New repository public as created by owner.
