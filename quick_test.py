#!/usr/bin/env python3
import requests
import time

print("🧪 Testing AI Testing Assistant...")
time.sleep(2)

try:
    response = requests.get("http://localhost:5000", timeout=5)
    if response.status_code == 200:
        print("✅ App is running successfully!")
        print("🌐 Open your browser to: http://localhost:5000")
        print("📱 The app should be accessible now!")
    else:
        print(f"❌ App returned status: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")
    print("💡 Make sure the app is running with: python app.py")