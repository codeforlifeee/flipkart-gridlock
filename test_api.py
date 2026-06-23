import requests
import sys

def test():
    print("Testing /api/violations...")
    try:
        r = requests.get("http://localhost:8000/api/violations")
        print("STATUS:", r.status_code)
        if r.status_code != 200:
            print(r.text)
        else:
            print("OK, returning", len(r.json().get('violations', [])), "violations")
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test()
