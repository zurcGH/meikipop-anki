
import requests
import json

API_URL = "http://127.0.0.1:19633"

def try_endpoint(method, path, json_data=None):
    url = f"{API_URL}{path}"
    print(f"\n--- Trying {method} {path} ---")
    if json_data:
        print(f"Data: {json_data}")
    try:
        response = requests.request(method, url, json=json_data, timeout=2)
        print(f"Status: {response.status_code}")
        try:
            print(f"Body: {json.dumps(response.json(), indent=2, ensure_ascii=False)[:500]}...") 
        except:
            print(f"Body (Text): {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # 1. Version check (might reveal something?)
    try_endpoint("POST", "/yomitanVersion")
    
    # 2. Check root
    try_endpoint("GET", "/")
    
    # 3. Check for specific deinflection option in termEntries
    # Guessing parameter names...
    payloads = [
        {"term": "食べました", "deinflect": True},
        {"term": "食べました", "deinflection": True},
        {"term": "食べました", "includeDeinflection": True},
        {"term": "食べました", "calculateDeinflection": True},
        {"term": "食べました", "options": {"deinflect": True}},
        {"term": "食べました", "deinflectionreasons": True}
    ]
    for p in payloads:
        try_endpoint("POST", "/termEntries", p)

    # 4. Check for dedicated deinflect endpoint ?
    try_endpoint("POST", "/deinflect", {"term": "食べました"})
    try_endpoint("GET", "/deinflect?term=食べました")
