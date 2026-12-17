"""Cross-platform launcher starting FastAPI backend (:8000) and Streamlit UI (:8501)."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
VENV_SITE = ROOT / ".venv" / "Lib" / "site-packages"
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable


def main() -> None:
    env = os.environ.copy()
    if VENV_SITE.exists():
        existing_pp = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = f"{VENV_SITE}{os.pathsep}{ROOT}" + (f"{os.pathsep}{existing_pp}" if existing_pp else "")

    backend_cmd = [PY, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"]
    frontend_cmd = [PY, "-m", "streamlit", "run", "frontend/app.py", "--server.port", "8501"]

    print("Starting RecallOps AI FastAPI backend on http://127.0.0.1:8000 ...")
    backend_proc = subprocess.Popen(backend_cmd, cwd=str(ROOT), env=env)
    time.sleep(2.0)

    print("Starting RecallOps AI Streamlit UI on http://127.0.0.1:8501 ...")
    frontend_proc = subprocess.Popen(frontend_cmd, cwd=str(ROOT), env=env)

    try:
        while True:
            if backend_proc.poll() is not None:
                print("Backend exited; shutting down frontend.")
                frontend_proc.terminate()
                break
            if frontend_proc.poll() is not None:
                print("Frontend exited; shutting down backend.")
                backend_proc.terminate()
                break
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\nStopping RecallOps AI...")
        frontend_proc.terminate()
        backend_proc.terminate()


if __name__ == "__main__":
    main()
