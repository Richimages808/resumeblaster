
import requests

url = "https://api-uqnuo6sbyq-uc.a.run.app/api/"
try:
    resp = requests.get(url)
    print(f"URL: {url}")
    print(f"Status: {resp.status_code}")
    print(f"Body: {resp.text}")
except Exception as e:
    print(f"Failed: {e}")
