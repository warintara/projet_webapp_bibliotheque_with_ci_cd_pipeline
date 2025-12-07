import requests
import subprocess
import time
import os
import signal


def test_backend_starts_and_basic_routes_work():
    print("\n=== CI TEST: Starting backend ===")

    python_path = os.path.abspath(".venv/bin/python3")
    backend_dir = os.path.abspath("mySearchEngine")

    # Lancer uvicorn depuis mySearchEngine/
    process = subprocess.Popen(
        [python_path, "-m", "uvicorn", "app:app", "--port", "8001"],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Attendre que le backend démarre (max 90s)
    for _ in range(180):
        try:
            r = requests.get("http://127.0.0.1:8001/")
            if r.status_code == 200:
                break
        except:
            pass
        time.sleep(0.5)
    else:
        process.kill()
        raise RuntimeError("Backend did not start")

    print("→ Backend is UP!")

    # Test GET /
    r = requests.get("http://127.0.0.1:8001/")
    assert r.status_code == 200

    # Test GET /search
    r = requests.get("http://127.0.0.1:8001/search?q=test")
    assert r.status_code == 200
    assert "results" in r.json()

    # Arrêter proprement
    try:
        process.terminate()
        process.wait(timeout=5)
    except:
        process.kill()

    print("=== Backend stopped ===")

    # ❌ NE PLUS APPELER LE SERVEUR APRÈS L’ARRÊT
    # Avant il y avait une requête ici → provoquer l’erreur
