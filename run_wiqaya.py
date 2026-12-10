"""Start the local competition edition with prepackaged videos and synthetic data."""
import os
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def main():
    os.chdir(ROOT)
    expected=[ROOT/"media"/f"{name}-{language}.{ext}" for name in ("password","phishing","recovery") for language in ("fr","ar") for ext in ("webm","vtt")]
    missing=[str(p.relative_to(ROOT)) for p in expected if not p.is_file() or p.stat().st_size==0]
    if missing:
        print("Media missing. Download the complete WIQAYA package from GitHub Actions, or run generate_media.py with Pillow and FFmpeg installed.",file=sys.stderr)
        return 1
    if not (ROOT/"wiqaya.db").is_file():
        subprocess.run([sys.executable,"seed_database.py"],check=True)
    print("WIQAYA: http://127.0.0.1:5000",flush=True)
    subprocess.run([sys.executable,"app.py"],check=True)
    return 0
if __name__=="__main__":sys.exit(main())
