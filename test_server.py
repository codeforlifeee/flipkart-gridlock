import numpy as np
import cv2
import subprocess
import time
import requests
import sys

def test():
    # Create dummy image
    img = np.zeros((1080, 1920, 3), dtype=np.uint8)
    cv2.imwrite("dummy.jpg", img)
    
    # Start server
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8080"])
    
    # Wait until it's ready
    ready = False
    for i in range(60):
        try:
            r = requests.get("http://localhost:8080/api/status")
            if r.status_code == 200:
                ready = True
                break
        except:
            time.sleep(1)
            
    if not ready:
        print("Server failed to start")
        proc.terminate()
        return

    print("Server ready! Sending analyze request...")
    try:
        with open("dummy.jpg", "rb") as f:
            resp = requests.post("http://localhost:8080/api/analyze", files={"file": ("dummy.jpg", f, "image/jpeg")})
            print("STATUS:", resp.status_code)
            try:
                print(resp.json())
            except:
                print(resp.text)
    finally:
        proc.terminate()

if __name__ == "__main__":
    test()
