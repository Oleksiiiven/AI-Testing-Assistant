#!/usr/bin/env python3
"""
Test the URL parameter fix
"""
import requests
import json

def test_analyze():
    """Test the analyze endpoint with the correct parameters"""
    
    # Test data that matches what the frontend sends
    test_data = {
        "claudeApiKey": "test-key-123",
        "target_url": "https://example.com",
        "test_type": "ui"
    }
    
    print("Testing analyze endpoint with frontend data format...")
    print(f"Sending data: {test_data}")
    
    try:
        response = requests.post("http://localhost:5000/api/analyze", 
                               json=test_data)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ SUCCESS: Analyze endpoint works!")
        elif response.status_code == 400:
            print("❌ Still getting 400 error - check logs for details")
        else:
            print(f"⚠️  Unexpected status code: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - make sure the app is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_analyze()
