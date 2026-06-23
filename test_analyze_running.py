import requests
import cv2
import numpy as np

def run_test():
    # Create dummy image
    img = np.zeros((1080, 1920, 3), dtype=np.uint8)
    cv2.imwrite("dummy2.jpg", img)
    
    print("Sending request to /api/analyze...")
    try:
        with open("dummy2.jpg", "rb") as f:
            resp = requests.post("http://localhost:8000/api/analyze", files={"file": ("dummy2.jpg", f, "image/jpeg")})
        print(f"Status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error: {resp.text}")
        else:
            print("Success!")
            print(resp.json())
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    run_test()
