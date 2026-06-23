import subprocess
import time
import requests

def run_test():
    print("Starting server...")
    server = subprocess.Popen(["python", "-m", "uvicorn", "backend.main:app", "--port", "8000"])
    time.sleep(7)
    
    try:
        print("Sending request to /api/violations...")
        resp = requests.get("http://localhost:8000/api/violations")
        print(f"Status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error: {resp.text}")
        else:
            print("Success!")
    except Exception as e:
        print(f"Exception: {e}")
    finally:
        server.terminate()
        server.wait()

if __name__ == "__main__":
    run_test()
