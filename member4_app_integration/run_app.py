"""Run the local API and Streamlit together, including in a container."""

import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    def stop(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    port = os.environ.get("PORT", "8501")
    commands = [
        [sys.executable, "-m", "uvicorn", "member4_app_integration.src.api.main:app",
         "--host", "127.0.0.1", "--port", "8000"],
        [sys.executable, "-m", "streamlit", "run",
         "member4_app_integration/app/main.py", "--server.address", "0.0.0.0",
         "--server.port", port, "--server.headless", "true"],
    ]
    processes = []
    try:
        for command in commands:
            processes.append(subprocess.Popen(command, cwd=ROOT))
        while all(process.poll() is None for process in processes):
            time.sleep(0.5)
        return next((process.returncode for process in processes if process.poll() is not None), 1) or 1
    except KeyboardInterrupt:
        return 0
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    raise SystemExit(main())
