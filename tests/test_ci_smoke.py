import os
import subprocess
import requests
import time
import signal
import pathlib

def test_backend_starts_and_basic_routes_work():
    print("\n=== CI TEST: Starting backend ===")

    python_path = os.path.abspath(".venv/bin/python3")
    backend_dir = os.path.abspath("mySearchEngine")

    # ACTIVE CI MODE
    env = os.environ.copy()
    env["CI_MODE"] = "true"

    process = subprocess.Popen(
        [python_path, "-m", "uvicorn", "mySearchEngine.app:app", "--port", "8001"],
        cwd=os.path.abspath("."),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True
    )

    for _ in range(160):
        try:
            if requests.get("http://127.0.0.1:8001/").status_code == 200:
                break
        except:
            pass
        time.sleep(0.5)
    else:
        print("\n=== BACKEND STDOUT ===")
        print(process.stdout.read())
        print("\n=== BACKEND STDERR ===")
        print(process.stderr.read())
        process.kill()
        raise RuntimeError("Backend did not start")

    print("→ Backend is UP!")

    r = requests.get("http://127.0.0.1:8001/")
    assert r.status_code == 200

    r = requests.get("http://127.0.0.1:8001/search?q=test")
    assert r.status_code == 200

    process.terminate()
    try:
        process.wait(timeout=3)
    except:
        process.kill()

    print("=== Backend stopped ===")
