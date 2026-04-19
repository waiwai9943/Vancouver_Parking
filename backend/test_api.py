import requests
try:
    req = requests.get('http://127.0.0.1:8000/api/parking/spots?limit=5', timeout=5)
    print("Status:", req.status_code)
    print("Text:", req.text)
except Exception as e:
    print("Request failed:", e)
