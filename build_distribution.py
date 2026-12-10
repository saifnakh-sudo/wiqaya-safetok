"""Build a clean competition ZIP. No databases, credentials, or test-user data."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parent
FILES=("app.py","app.js","index.html","style.css","academy.js","next.js","accounts.py","requirements.txt","seed_database.py","README.md","LICENSE","run_wiqaya.py","START_WINDOWS.bat","generate_media.py","RELEASE_CHECKLIST.md")
def main():
    media=[ROOT/"media"/f"{topic}-{lang}.{ext}" for topic in ("password","phishing","recovery") for lang in ("fr","ar") for ext in ("webm","vtt")]
    paths=[ROOT/p for p in FILES]+media
    if any(not p.is_file() or not p.stat().st_size for p in paths):
        raise RuntimeError("Distribution files missing")
    out=ROOT/"dist";out.mkdir(exist_ok=True)
    with ZipFile(out/"WIQAYA-Next.zip","w",ZIP_DEFLATED) as z:
        for p in paths:z.write(p,"WIQAYA/"+p.relative_to(ROOT).as_posix())
    print("Distribution ready: dist/WIQAYA-Next.zip")
if __name__=="__main__":main()
