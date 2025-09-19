import requests
import json

# Base URL
BASE_URL = "http://127.0.0.1:8000/api"

def test_login():
    """Test login API"""
    print("🔐 Testing Login API...")
    
    url = f"{BASE_URL}/auth/login/"
    data = {
        "username": "elfyldrm",
        "password": "Elfyldrm2024!"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Login successful!")
            print(f"User: {result['user']['username']}")
            print(f"Role: {result['user']['role']}")
            return result['access']  # Return the access token
        else:
            print(f"❌ Login failed: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_users_api(token):
    """Test users API with authentication"""
    print("\n👥 Testing Users API...")
    
    url = f"{BASE_URL}/users/"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Users API successful!")
            print(f"Found {len(result['results'])} users")
        else:
            print(f"❌ Users API failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_tasks_api(token):
    """Test tasks API with authentication"""
    print("\n📋 Testing Tasks API...")
    
    url = f"{BASE_URL}/tasks/"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Tasks API successful!")
            print(f"Found {len(result['results'])} tasks")
        else:
            print(f"❌ Tasks API failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print("🚀 Testing Intern Tracking API")
    print("=" * 40)
    
    # Test login
    token = test_login()
    
    if token:
        # Test other APIs with token
        test_users_api(token)
        test_tasks_api(token)
    else:
        print("❌ Cannot test other APIs without valid token")

if __name__ == "__main__":
    main() 