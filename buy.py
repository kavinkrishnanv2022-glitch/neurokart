import requests

# 1. SETUP
url = "http://localhost:8003/order"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJrYXZpbiIsImV4cCI6MTc2NTU0ODY4MX0.pUXv9h_qHVlRpVZTiQJaosBlj8rKhZy1jXnpwOqRrfw"  # <--- PUT YOUR TOKEN INSIDE THESE QUOTES

# 2. PREPARE DATA
payload = {
    "product_id": 5,
    "quantity": 1
}

# 3. PREPARE HEADERS (The Critical Part)
# We construct the header exactly how the server wants it
headers = {
    "Authorization": f"Bearer {token}",  # Adds the 'Bearer ' prefix automatically
    "Content-Type": "application/json"
}

# 4. SEND REQUEST
print(f"🚀 Sending order to {url}...")
try:
    response = requests.post(url, json=payload, headers=headers)
    
    # 5. CHECK RESULT
    if response.status_code == 200:
        print("\n✅ SUCCESS!")
        print("Server Response:", response.json())
    else:
        print(f"\n❌ FAILED (Status {response.status_code})")
        print("Error Message:", response.text)
        
except Exception as e:
    print(f"\n❌ CRITICAL ERROR: {e}")
    print("Is the Order Service running on Port 8003?")