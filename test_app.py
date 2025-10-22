#!/usr/bin/env python3
"""
Test script to verify the multi-agent system works without optional dependencies
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if we can import the main components"""
    try:
        print("Testing imports...")
        
        # Test basic imports
        from agents.orchestrator import MasterOrchestrator
        print("✅ MasterOrchestrator imported successfully")
        
        from agents.discovery_agent import DiscoveryAgent
        print("✅ DiscoveryAgent imported successfully")
        
        from agents.ui_test_agent import UITestAgent
        print("✅ UITestAgent imported successfully")
        
        from agents.api_test_agent import APITestAgent
        print("✅ APITestAgent imported successfully")
        
        from agents.report_agent import ReportAgent
        print("✅ ReportAgent imported successfully")
        
        from agents.bug_reporter_agent import BugReporterAgent
        print("✅ BugReporterAgent imported successfully")
        
        from utils.flow_executor import FlowExecutor
        print("✅ FlowExecutor imported successfully")
        
        print("\n🎉 All core components imported successfully!")
        print("✅ Multi-agent system is ready!")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality without API calls"""
    try:
        print("\nTesting basic functionality...")
        
        # Test orchestrator initialization (without API key)
        from agents.orchestrator import MasterOrchestrator
        print("✅ MasterOrchestrator class available")
        
        # Test report agent with fallbacks
        from agents.report_agent import ReportAgent
        print("✅ ReportAgent class available")
        
        # Test flow executor
        from utils.flow_executor import FlowExecutor
        flow_executor = FlowExecutor()
        print("✅ FlowExecutor initialized successfully")
        
        print("\n🎉 Basic functionality test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing AI Testing Assistant Multi-Agent System")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if imports_ok:
        # Test basic functionality
        functionality_ok = test_basic_functionality()
        
        if functionality_ok:
            print("\n" + "=" * 50)
            print("🎉 ALL TESTS PASSED!")
            print("✅ The multi-agent system is ready to run!")
            print("\nTo start the application:")
            print("1. Set your ANTHROPIC_API_KEY in .env file")
            print("2. Run: python app.py")
            print("3. Open: http://localhost:5000")
        else:
            print("\n❌ Functionality tests failed")
            sys.exit(1)
    else:
        print("\n❌ Import tests failed")
        sys.exit(1)
