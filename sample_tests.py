#!/usr/bin/env python3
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
    
    print("\nRunning sample UI tests...")
    await tester.test_example_com_ui()

if __name__ == "__main__":
    asyncio.run(run_sample_tests())
