"""Give each browser run its own server port, away from any running user app."""
import os
import socket
import subprocess
import sys
import time
import urllib.request


def start_server():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env = dict(os.environ)
    env.pop("OPENAI_API_KEY", None)
    env.update(WIQAYA_PORT=str(port), WIQAYA_AI_CALL_LIMIT="0")
    process = subprocess.Popen([sys.executable, "app.py"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}/"
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Test server exited before becoming ready")
            try:
                # New-route readiness proves the current integration is being served.
                with urllib.request.urlopen(url + "api/safetok/media", timeout=1) as response:
                    if response.status == 200:
                        return process, url
            except OSError:
                time.sleep(.1)
        raise RuntimeError("Isolated test server failed to become ready")
    except BaseException:
        process.terminate()
        process.wait(timeout=10)
        raise
