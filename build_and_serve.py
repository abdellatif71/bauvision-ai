#!/usr/bin/env python3
"""Build the PWA and serve it together with the FastAPI backend."""

from pathlib import Path
import shutil
import subprocess


PROJECT_ROOT = Path(__file__).resolve().parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
FRONTEND_DIST = FRONTEND_DIR / "dist"
BACKEND_DIR = PROJECT_ROOT / "backend"
BACKEND_STATIC = BACKEND_DIR / "static"


def main() -> None:
    subprocess.run(["npm", "run", "build"], cwd=FRONTEND_DIR, check=True)

    if not FRONTEND_DIST.is_dir():
        raise RuntimeError("Frontend build produced no dist directory")

    if BACKEND_STATIC.exists():
        shutil.rmtree(BACKEND_STATIC)
    shutil.copytree(FRONTEND_DIST, BACKEND_STATIC)

    backend_python = BACKEND_DIR / ".venv" / "bin" / "python"
    python_executable = backend_python if backend_python.is_file() else shutil.which("python3") or "python3"
    subprocess.run(
        [str(python_executable), "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=BACKEND_DIR,
        check=True,
    )


if __name__ == "__main__":
    main()
