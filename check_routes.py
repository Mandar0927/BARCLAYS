import requests

def check_routes():
    base_url = "http://127.0.0.1:8080"
    endpoints = [
        "/health",
        "/api/predict-risk",
        "/api/enterprise/predict_enterprise",
        "/docs"
    ]
    
    print(f"Checking routes on {base_url}...")
    for endpoint in endpoints:
        url = f"{base_url}{endpoint}"
        try:
            # Use GET for health and docs, POST for predictions
            if "predict" in endpoint:
                response = requests.post(url, json={}, timeout=2)
            else:
                response = requests.get(url, timeout=2)
            
            print(f"{endpoint}: {response.status_code}")
            if response.status_code == 404:
                print(f"  [MISSING] {endpoint} not found")
        except Exception as e:
            print(f"{endpoint}: [ERROR] {e}")

if __name__ == "__main__":
    check_routes()
