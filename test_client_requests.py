import subprocess
import time
import requests
import cv2
import numpy as np

def run_test():
    # Create dummy image
    img = np.zeros((1080, 1920, 3), dtype=np.uint8)
    cv2.imwrite("dummy.jpg", img)
    
    # Start server
    print("Starting server...")
    server = subprocess.Popen(["python", "backend/main.py"])
    time.sleep(7)  # Wait for startup
    
    try:
        print("Sending request...")
        with open("dummy.jpg", "rb") as f:
            resp = requests.post("http://localhost:8000/api/analyze", files={"file": ("dummy.jpg", f, "image/jpeg")})
        print(f"Status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error: {resp.text}")
        else:
            print("Success!")
    finally:
        server.terminate()
        server.wait()

if __name__ == "__main__":
    run_test()
