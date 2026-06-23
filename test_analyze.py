from fastapi.testclient import TestClient
from backend.main import app
import numpy as np
import cv2

client = TestClient(app)

def test_analyze():
    # Create a dummy image
    img = np.zeros((1080, 1920, 3), dtype=np.uint8)
    cv2.imwrite("dummy.jpg", img)
    
    with open("dummy.jpg", "rb") as f:
        response = client.post("/api/analyze", files={"file": ("dummy.jpg", f, "image/jpeg")})
        
    print("STATUS CODE:", response.status_code)
    try:
        print("RESPONSE:", response.json())
    except:
        print("TEXT:", response.text)

if __name__ == "__main__":
    test_analyze()
