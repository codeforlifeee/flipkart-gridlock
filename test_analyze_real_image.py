import requests

def run_test():
    print("Sending real image to /api/analyze...")
    try:
        # We will use one of the val images from the dataset or just a dummy image with people in it if we don't have one.
        # Actually, let's just use val_batch0_pred.jpg which is what I used in test_e2e.py
        with open("val_batch0_pred.jpg", "rb") as f:
            resp = requests.post("http://localhost:8000/api/analyze", files={"file": ("val_batch0_pred.jpg", f, "image/jpeg")})
        print(f"Status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"Error: {resp.text}")
        else:
            print("Success!")
            print(f"Violations found: {resp.json().get('violations_found')}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    run_test()
