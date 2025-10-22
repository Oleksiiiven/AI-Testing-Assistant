#!/usr/bin/env python3
"""
Startup script for AI Testing Assistant Multi-Agent System
Handles missing dependencies gracefully
"""
import sys
import os
import warnings

# Suppress warnings for missing optional dependencies
warnings.filterwarnings("ignore", category=ImportWarning)

def check_dependencies():
    """Check which dependencies are available"""
    available = {}
    missing = {}
    
    # Core dependencies
    core_deps = {
        'flask': 'Flask web framework',
        'flask_cors': 'Flask CORS support',
        'anthropic': 'Claude AI client',
        'playwright': 'Browser automation',
        'requests': 'HTTP client',
        'bs4': 'HTML parsing',
        'dotenv': 'Environment variables'
    }
    
    # Optional dependencies
    optional_deps = {
        'pdfkit': 'PDF generation',
        'jinja2': 'HTML templating',
        'PIL': 'Image processing',
        'pandas': 'Data analysis',
        'matplotlib': 'Charts',
        'reportlab': 'PDF generation (alternative)',
        'pytest': 'Testing framework'
    }
    
    print("🔍 Checking dependencies...")
    
    # Check core dependencies
    print("\n📦 Core Dependencies:")
    for dep, description in core_deps.items():
        try:
            __import__(dep)
            available[dep] = description
            print(f"  ✅ {dep} - {description}")
        except ImportError:
            missing[dep] = description
            print(f"  ❌ {dep} - {description} (REQUIRED)")
    
    # Check optional dependencies
    print("\n📦 Optional Dependencies:")
    for dep, description in optional_deps.items():
        try:
            __import__(dep)
            available[dep] = description
            print(f"  ✅ {dep} - {description}")
        except ImportError:
            missing[dep] = description
            print(f"  ⚠️  {dep} - {description} (optional)")
    
    return available, missing

def main():
    """Main startup function"""
    print("🚀 AI Testing Assistant - Multi-Agent System")
    print("=" * 50)
    
    # Check dependencies
    available, missing = check_dependencies()
    
    # Check if core dependencies are missing
    core_missing = [dep for dep in missing.keys() if dep in ['flask', 'flask_cors', 'anthropic', 'playwright', 'requests', 'bs4', 'dotenv']]
    
    if core_missing:
        print(f"\n❌ Missing required dependencies: {', '.join(core_missing)}")
        print("Please install them with: pip install flask flask-cors anthropic playwright requests beautifulsoup4 python-dotenv")
        return False
    
    # Check optional dependencies
    optional_missing = [dep for dep in missing.keys() if dep not in core_missing]
    
    if optional_missing:
        print(f"\n⚠️  Missing optional dependencies: {', '.join(optional_missing)}")
        print("Some advanced features may be limited.")
        print("To install them: pip install pdfkit jinja2 pillow pandas matplotlib reportlab pytest")
    
    print("\n🎉 Starting AI Testing Assistant...")
    
    # Set environment variables for graceful fallbacks
    os.environ['PDFKIT_AVAILABLE'] = 'pdfkit' in available
    os.environ['JINJA2_AVAILABLE'] = 'jinja2' in available
    os.environ['PIL_AVAILABLE'] = 'PIL' in available
    os.environ['PANDAS_AVAILABLE'] = 'pandas' in available
    os.environ['MATPLOTLIB_AVAILABLE'] = 'matplotlib' in available
    
    # Import and run the app
    try:
        from app import app
        print("✅ Application loaded successfully!")
        print("🌐 Starting server at http://localhost:5000")
        print("Press Ctrl+C to stop")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"❌ Failed to start application: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
