#!/usr/bin/env python3
"""
AI Testing Assistant - Setup Script
Automated setup and installation script
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_header(text: str):
    """Print formatted header with emojis"""
    print(f"\n{'='*60}")
    print(f"🚀 {text}")
    print(f"{'='*60}")

def print_step(step: str, emoji: str = "📝"):
    """Print step with emoji"""
    print(f"\n{emoji} {step}")

def print_success(text: str):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text: str):
    """Print error message"""
    print(f"❌ {text}")

def print_warning(text: str):
    """Print warning message"""
    print(f"⚠️  {text}")

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    print_step("Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_error(f"Python 3.8+ required. Current version: {version.major}.{version.minor}")
        print("Please upgrade Python and try again.")
        sys.exit(1)
    
    print_success(f"Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def create_directory_structure():
    """Create project directory structure"""
    print_step("Creating directory structure...")
    
    directories = [
        'templates',
        'static',
        'logs',
        'test-results',
        'playwright/.cache'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   📁 Created: {directory}")
    
    print_success("Directory structure created")

def create_env_file():
    """Create .env file if it doesn't exist"""
    print_step("Setting up environment file...")
    
    env_file = Path('.env')
    if env_file.exists():
        print_warning(".env file already exists, skipping creation")
        return
    
    env_content = """# AI Testing Assistant Configuration
CLAUDE_API_KEY=your-api-key-here
FLASK_ENV=development
FLASK_DEBUG=True
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print_success(".env file created")
    print_warning("Please update CLAUDE_API_KEY in .env file with your actual API key")

def install_dependencies():
    """Install Python dependencies"""
    print_step("Installing Python dependencies...")
    
    try:
        # Check if pip is available
        subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                      check=True, capture_output=True)
        
        # Install requirements
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        
        print_success("Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to install dependencies: {e}")
        return False
    except FileNotFoundError:
        print_error("pip not found. Please install pip and try again.")
        return False

def install_playwright_browsers():
    """Install Playwright browsers"""
    print_step("Installing Playwright browsers...")
    
    try:
        # Install Playwright browsers
        subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'], 
                      check=True)
        
        print_success("Playwright browsers installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Failed to install Playwright browsers: {e}")
        print_warning("You can install them manually later with: playwright install chromium")
        return False

def create_example_files():
    """Create example files for testing"""
    print_step("Creating example files...")
    
    # Create example test configuration
    example_config = {
        "test_suites": [
            {
                "name": "API Tests",
                "type": "api",
                "base_url": "https://jsonplaceholder.typicode.com",
                "tests": [
                    {
                        "name": "Get Posts",
                        "method": "GET",
                        "endpoint": "/posts",
                        "expected_status": 200
                    },
                    {
                        "name": "Create Post",
                        "method": "POST",
                        "endpoint": "/posts",
                        "payload": {
                            "title": "Test Post",
                            "body": "Test Body",
                            "userId": 1
                        },
                        "expected_status": 201
                    }
                ]
            },
            {
                "name": "UI Tests",
                "type": "ui",
                "base_url": "https://example.com",
                "tests": [
                    {
                        "name": "Page Load",
                        "description": "Verify page loads successfully"
                    },
                    {
                        "name": "Heading Check",
                        "description": "Check for main heading"
                    }
                ]
            }
        ]
    }
    
    with open('example_config.json', 'w') as f:
        import json
        json.dump(example_config, f, indent=2)
    
    print_success("Example configuration file created: example_config.json")
    
    # Create sample test script
    sample_script = '''#!/usr/bin/env python3
"""
Sample test script for AI Testing Assistant
"""

import asyncio
from quick_test import QuickTester

async def run_sample_tests():
    """Run sample tests"""
    tester = QuickTester()
    
    print("Running sample API tests...")
    await tester.test_jsonplaceholder_api()
    
    print("\\nRunning sample UI tests...")
    await tester.test_example_com_ui()

if __name__ == "__main__":
    asyncio.run(run_sample_tests())
'''
    
    with open('sample_tests.py', 'w') as f:
        f.write(sample_script)
    
    print_success("Sample test script created: sample_tests.py")

def check_installation():
    """Check if installation was successful"""
    print_step("Verifying installation...")
    
    # Check if required files exist
    required_files = [
        'app.py',
        'quick_test.py',
        'requirements.txt',
        '.env',
        'templates/index.html'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print_error(f"Missing files: {', '.join(missing_files)}")
        return False
    
    # Check if dependencies can be imported
    try:
        import flask
        import playwright
        import anthropic
        import requests
        import bs4
        print_success("All required modules can be imported")
    except ImportError as e:
        print_error(f"Import error: {e}")
        return False
    
    print_success("Installation verification completed")
    return True

def display_next_steps():
    """Display next steps for the user"""
    print_header("Setup Complete! Next Steps")
    
    print("\n📋 To get started:")
    print("1. Update your Claude API key in .env file")
    print("2. Run the Flask server: python app.py")
    print("3. Open http://localhost:5000 in your browser")
    print("4. Or run quick tests: python quick_test.py")
    
    print("\n🔧 Available commands:")
    print("   python app.py              # Start Flask web server")
    print("   python quick_test.py       # Run command-line tests")
    print("   python sample_tests.py     # Run sample tests")
    print("   playwright install         # Install additional browsers")
    
    print("\n📚 Documentation:")
    print("   - README.md                # Complete documentation")
    print("   - example_config.json      # Example test configuration")
    
    print("\n🌐 Test URLs:")
    print("   - API: https://jsonplaceholder.typicode.com")
    print("   - UI:  https://example.com")
    
    print("\n💡 Tips:")
    print("   - Use the web interface for interactive testing")
    print("   - Use quick_test.py for automated testing")
    print("   - Check logs/ directory for detailed logs")
    print("   - Customize test cases in the web interface")

def main():
    """Main setup function"""
    print_header("AI Testing Assistant Setup")
    print("This script will set up the AI Testing Assistant project")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directory structure
    create_directory_structure()
    
    # Create .env file
    create_env_file()
    
    # Install dependencies
    if not install_dependencies():
        print_error("Setup failed at dependency installation")
        sys.exit(1)
    
    # Install Playwright browsers
    install_playwright_browsers()
    
    # Create example files
    create_example_files()
    
    # Verify installation
    if not check_installation():
        print_error("Installation verification failed")
        sys.exit(1)
    
    # Display next steps
    display_next_steps()
    
    print_header("Setup Complete! 🎉")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed with error: {e}")
        sys.exit(1)

