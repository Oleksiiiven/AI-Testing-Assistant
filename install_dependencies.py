#!/usr/bin/env python3
"""
Install dependencies for the AI Testing Assistant Multi-Agent System
"""
import subprocess
import sys

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    """Install all required dependencies"""
    print("🚀 Installing dependencies for AI Testing Assistant Multi-Agent System...")
    
    # Core dependencies that are required
    core_packages = [
        "flask==3.0.0",
        "flask-cors==4.0.0", 
        "anthropic==0.39.0",
        "playwright==1.40.0",
        "requests==2.31.0",
        "beautifulsoup4==4.12.2",
        "python-dotenv==1.0.0"
    ]
    
    # Optional dependencies for advanced features
    optional_packages = [
        "pdfkit==1.0.0",
        "jinja2==3.1.2", 
        "pillow==10.0.0",
        "pandas==2.0.0",
        "matplotlib==3.7.0",
        "reportlab==4.0.0",
        "pytest==7.4.0"
    ]
    
    print("\n📦 Installing core dependencies...")
    core_success = True
    for package in core_packages:
        if not install_package(package):
            core_success = False
    
    print("\n📦 Installing optional dependencies...")
    optional_success = True
    for package in optional_packages:
        if not install_package(package):
            optional_success = False
    
    print("\n" + "="*50)
    if core_success:
        print("✅ Core dependencies installed successfully!")
        print("🎉 AI Testing Assistant is ready to run!")
    else:
        print("❌ Some core dependencies failed to install")
        print("Please check the error messages above")
    
    if optional_success:
        print("✅ All optional dependencies installed!")
        print("🚀 Full multi-agent features available!")
    else:
        print("⚠️  Some optional dependencies failed to install")
        print("📝 Basic features will work, advanced features may be limited")
    
    print("\n🔧 To start the application, run: python app.py")
    print("🌐 Then open: http://localhost:5000")

if __name__ == "__main__":
    main()
