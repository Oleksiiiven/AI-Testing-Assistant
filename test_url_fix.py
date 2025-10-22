#!/usr/bin/env python3
"""
Test script to verify the URL parameter fix
"""
import requests
import json

def test_analyze_endpoint():
    """Test the analyze endpoint with different URL parameter names"""
    
    base_url = "http://localhost:5000"
    
    # Test with 'targetUrl' parameter (original)
    print("Testing with 'targetUrl' parameter...")
    try:
        response = requests.post(f"{base_url}/api/analyze", 
                               json={"targetUrl": "https://example.com", "testType": "ui"})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ 'targetUrl' parameter works")
        else:
            print(f"❌ 'targetUrl' failed: {response.text}")
    except Exception as e:
        print(f"❌ Error testing 'targetUrl': {e}")
    
    # Test with 'url' parameter (new)
    print("\nTesting with 'url' parameter...")
    try:
        response = requests.post(f"{base_url}/api/analyze", 
                               json={"url": "https://example.com", "testType": "ui"})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ 'url' parameter works")
        else:
            print(f"❌ 'url' failed: {response.text}")
    except Exception as e:
        print(f"❌ Error testing 'url': {e}")
    
    # Test deep-analyze endpoint
    print("\nTesting deep-analyze endpoint...")
    try:
        response = requests.post(f"{base_url}/api/deep-analyze", 
                               json={"url": "https://example.com"})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ deep-analyze endpoint works")
        else:
            print(f"❌ deep-analyze failed: {response.text}")
    except Exception as e:
        print(f"❌ Error testing deep-analyze: {e}")

if __name__ == "__main__":
    print("🧪 Testing URL parameter fix...")
    print("Make sure the app is running on http://localhost:5000")
    print("=" * 50)
    test_analyze_endpoint()
