import requests
import subprocess
import time
import os
import signal

def test_backend_starts_and_basic_routes_work():
    print("\n=== CI TEST: Starting backend ===")

    python_path = os.path.join(".venv", "bin", "python3")

    process = subprocess.Popen(
        [python_path, "-m", "uvicorn", "mySearchEngine.app:app", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Attendre que le backend démarre réellement
    for _ in range(40):
        try:
            r = requests.get("http://127.0.0.1:8001/")
            if r.status_code == 200:
                break
        except:
            pass
        time.sleep(0.25)
    else:
        process.kill()
        raise RuntimeError("Backend did not start in time")

    print("→ Backend is UP!")

    # Tests de routes
    r = requests.get("http://127.0.0.1:8001/")
    assert r.status_code == 200
    assert "message" in r.json()

    r = requests.get("http://127.0.0.1:8001/search?q=test")
    assert r.status_code == 200
    assert "results" in r.json()

    # Fermer le serveur sans bloquer la CI
    try:
        process.terminate()  # SIGTERM
        process.wait(timeout=2)
    except Exception:
        process.kill()       # SIGKILL

    print("=== Backend stopped ===")
