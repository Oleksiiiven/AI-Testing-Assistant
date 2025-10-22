#!/usr/bin/env python3
"""
Simple script to run the AI Testing Assistant
"""
import subprocess
import sys
import os

def main():
    print("🚀 Starting AI Testing Assistant...")
    
    # Check if app.py exists
    if not os.path.exists('app.py'):
        print("❌ app.py not found!")
        return
    
    # Check syntax first
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            source = f.read()
        compile(source, 'app.py', 'exec')
        print("✅ Syntax check passed")
    except SyntaxError as e:
        print(f"❌ Syntax Error in app.py:")
        print(f"Line {e.lineno}: {e.text}")
        print(f"Error: {e.msg}")
        return
    except Exception as e:
        print(f"❌ Error checking syntax: {e}")
        return
    
    # Try to run the app
    try:
        print("🌐 Starting Flask app...")
        print("📱 Open: http://localhost:5000")
        print("⏹️  Press Ctrl+C to stop")
        print("-" * 50)
        
        # Run the app
        subprocess.run([sys.executable, 'app.py'])
        
    except KeyboardInterrupt:
        print("\n👋 App stopped by user")
    except Exception as e:
        print(f"❌ Error running app: {e}")

if __name__ == "__main__":
    main()
