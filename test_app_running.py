#!/usr/bin/env python3
"""
Test if the app is running and responding
"""
import requests
import time

def test_app():
    """Test if the app is running"""
    print("🧪 Testing if AI Testing Assistant is running...")
    
    # Wait a moment for the app to start
    time.sleep(2)
    
    try:
        # Test the main page
        response = requests.get("http://localhost:5000", timeout=5)
        
        if response.status_code == 200:
            print("✅ App is running successfully!")
            print(f"📱 Status Code: {response.status_code}")
            print(f"📄 Response Length: {len(response.text)} characters")
            
            # Check if it's the right page
            if "AI Testing Assistant" in response.text:
                print("✅ Correct page content detected!")
            else:
                print("⚠️  Page content might be different than expected")
                
            return True
        else:
            print(f"❌ App returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to app - is it running on http://localhost:5000?")
        return False
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_analyze_endpoint():
    """Test the analyze endpoint"""
    print("\n🧪 Testing analyze endpoint...")
    
    try:
        # Test data that matches what the frontend sends
        test_data = {
            "claudeApiKey": "test-key-123",
            "target_url": "https://example.com",
            "test_type": "ui"
        }
        
        response = requests.post("http://localhost:5000/api/analyze", 
                               json=test_data, 
                               timeout=10)
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Analyze endpoint working!")
            return True
        elif response.status_code == 400:
            print("⚠️  Analyze endpoint returned 400 - might be missing API key")
            print(f"Response: {response.text}")
            return False
        else:
            print(f"❌ Analyze endpoint failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing analyze endpoint: {e}")
        return False

if __name__ == "__main__":
    print("🚀 AI Testing Assistant - Connection Test")
    print("=" * 50)
    
    # Test if app is running
    app_running = test_app()
    
    if app_running:
        # Test the analyze endpoint
        endpoint_working = test_analyze_endpoint()
        
        if endpoint_working:
            print("\n🎉 ALL TESTS PASSED!")
            print("✅ The app is running and the analyze endpoint is working!")
            print("🌐 Open your browser to: http://localhost:5000")
        else:
            print("\n⚠️  App is running but analyze endpoint has issues")
            print("💡 Try entering a valid Claude API key in the web interface")
    else:
        print("\n❌ App is not running or not accessible")
        print("💡 Make sure to run: python app.py")
