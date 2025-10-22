#!/usr/bin/env python3
"""
AI Testing Assistant - Python API Client
Simple version for testing
"""

import requests
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TestConfig:
    """Test configuration"""
    target_url: str
    business_requirements: str = ""
    e2e_flows: str = ""
    username: Optional[str] = None
    password: Optional[str] = None


class AITestingClient:
    """Python client for AI Testing Assistant API"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def check_health(self) -> bool:
        """Check if service is running"""
        try:
            response = self.session.get(f"{self.base_url}/")
            return response.status_code == 200
        except:
            return False

    def run_full_test(self, config: TestConfig, timeout: int = 300):
        """Run complete testing pipeline"""
        request_data = {
            'targetUrl': config.target_url,
            'businessRequirements': config.business_requirements,
            'e2eFlows': config.e2e_flows
        }

        if config.username and config.password:
            request_data['credentials'] = {
                'username': config.username,
                'password': config.password
            }

        response = self.session.post(
            f"{self.base_url}/api/run-full-test",
            json=request_data,
            timeout=timeout
        )

        response.raise_for_status()
        return response.json()


# Example usage
if __name__ == "__main__":
    print("AI Testing Assistant - API Client\n")

    client = AITestingClient()

    # Check if service is running
    if not client.check_health():
        print("❌ Service is not running!")
        print("Start it with: python app.py")
        exit(1)

    print("✅ Service is running\n")

    # Example test
    config = TestConfig(
        target_url="https://example.com",
        business_requirements="Test homepage loads successfully",
        e2e_flows="1. Navigate to homepage\n2. Verify page loads"
    )

    print(f"🚀 Starting test for {config.target_url}...\n")

    try:
        result = client.run_full_test(config)
        print("✅ Test completed!")
        print(f"Results: {json.dumps(result, indent=2)}")
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
