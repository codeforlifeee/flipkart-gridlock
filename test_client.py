import numpy as np
import cv2
import traceback

from fastapi.testclient import TestClient
from backend.main import app

def test():
    print("Testing /api/analyze with TestClient...")
    
    # Let's create an image that will trigger helmet and seatbelt violations
    image = np.zeros((1080, 1920, 3), dtype=np.uint8)
    image[:, :] = (100, 100, 100)
    cv2.imwrite("dummy_test.jpg", image)
    
    client = TestClient(app)
    
    print("Sending POST request...")
    try:
        with open("dummy_test.jpg", "rb") as f:
            response = client.post("/api/analyze", files={"file": ("dummy_test.jpg", f, "image/jpeg")})
            
        print("Status code:", response.status_code)
        if response.status_code != 200:
            print("Response text:", response.text)
        else:
            print("Success!")
            data = response.json()
            print(f"Violations found: {data.get('violations_found')}")
    except Exception as e:
        print("Exception during request:")
        traceback.print_exc()

if __name__ == "__main__":
    test()
