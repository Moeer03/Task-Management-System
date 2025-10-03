import subprocess
import sys
import time

def run_backend():
    # Removed --reload to avoid process respawn issues
    return subprocess.Popen([
        sys.executable, 
        "-m", "uvicorn", 
        "main:app", 
        "--host", "127.0.0.1", 
        "--port", "8000"
    ])

def run_frontend():
    return subprocess.Popen([
        sys.executable, 
        "-m", "streamlit", 
        "run", "frontend/app.py", 
        "--server.port", "8501"
    ])

if __name__ == "__main__":
    backend = run_backend()
    time.sleep(2)  # give backend time to boot
    frontend = run_frontend()

    try:
        backend.wait()
        frontend.wait()
    except KeyboardInterrupt:
        backend.terminate()
        frontend.terminate()
