"""
API Test Agent - API endpoint testing specialist
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

import requests
import anthropic

class APITestAgent:
    """Specialized agent for API endpoint testing"""
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.client = anthropic.Anthropic(api_key=claude_api_key)
        self.logger = logging.getLogger(__name__)
        
        self.test_results = []
        self.api_endpoints = []
    
    async def analyze_endpoints(self, endpoints: List[Dict]) -> List[Dict[str, Any]]:
        """
        Analyze API endpoints and generate comprehensive test cases
        
        Args:
            endpoints: List of discovered API endpoints
            
        Returns:
            List of API test cases
        """
        self.logger.info(f"Analyzing {len(endpoints)} API endpoints")
        
        test_cases = []
        
        for endpoint in endpoints:
            # Generate tests for each endpoint
            endpoint_tests = await self._generate_endpoint_tests(endpoint)
            test_cases.extend(endpoint_tests)
        
        self.logger.info(f"Generated {len(test_cases)} API test cases")
        return test_cases
    
    async def _generate_endpoint_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate comprehensive tests for a single endpoint"""
        tests = []
        
        url = endpoint.get('url', '')
        method = endpoint.get('method', 'GET')
        
        # Basic connectivity test
        connectivity_test = {
            'id': f"api_connectivity_{len(tests)}",
            'name': f"API Connectivity: {method} {url}",
            'type': 'api_connectivity',
            'priority': 'high',
            'tags': ['api', 'connectivity'],
            'endpoint': url,
            'method': method,
            'headers': {'Content-Type': 'application/json'},
            'expected_status': [200, 201, 204],
            'timeout': 30
        }
        tests.append(connectivity_test)
        
        # Method-specific tests
        if method.upper() == 'GET':
            tests.extend(await self._generate_get_tests(endpoint))
        elif method.upper() == 'POST':
            tests.extend(await self._generate_post_tests(endpoint))
        elif method.upper() == 'PUT':
            tests.extend(await self._generate_put_tests(endpoint))
        elif method.upper() == 'DELETE':
            tests.extend(await self._generate_delete_tests(endpoint))
        
        # Security tests
        tests.extend(await self._generate_security_tests(endpoint))
        
        # Performance tests
        tests.extend(await self._generate_performance_tests(endpoint))
        
        return tests
    
    async def _generate_get_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate GET endpoint tests"""
        tests = []
        url = endpoint.get('url', '')
        
        # Valid GET request
        valid_get = {
            'id': f"api_get_valid_{len(tests)}",
            'name': f"GET Valid: {url}",
            'type': 'api_get',
            'priority': 'high',
            'tags': ['api', 'get'],
            'endpoint': url,
            'method': 'GET',
            'headers': {'Accept': 'application/json'},
            'expected_status': [200],
            'expected_response_time': 5000,
            'validate_json': True
        }
        tests.append(valid_get)
        
        # GET with query parameters
        query_test = {
            'id': f"api_get_query_{len(tests)}",
            'name': f"GET with Query: {url}",
            'type': 'api_get_query',
            'priority': 'medium',
            'tags': ['api', 'get', 'query'],
            'endpoint': url,
            'method': 'GET',
            'params': {'limit': 10, 'offset': 0},
            'headers': {'Accept': 'application/json'},
            'expected_status': [200],
            'validate_json': True
        }
        tests.append(query_test)
        
        return tests
    
    async def _generate_post_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate POST endpoint tests"""
        tests = []
        url = endpoint.get('url', '')
        
        # Valid POST request
        valid_post = {
            'id': f"api_post_valid_{len(tests)}",
            'name': f"POST Valid: {url}",
            'type': 'api_post',
            'priority': 'high',
            'tags': ['api', 'post'],
            'endpoint': url,
            'method': 'POST',
            'headers': {'Content-Type': 'application/json'},
            'data': await self._generate_sample_data(endpoint),
            'expected_status': [200, 201, 204],
            'validate_json': True
        }
        tests.append(valid_post)
        
        # POST with invalid data
        invalid_post = {
            'id': f"api_post_invalid_{len(tests)}",
            'name': f"POST Invalid Data: {url}",
            'type': 'api_post_invalid',
            'priority': 'medium',
            'tags': ['api', 'post', 'validation'],
            'endpoint': url,
            'method': 'POST',
            'headers': {'Content-Type': 'application/json'},
            'data': await self._generate_invalid_data(endpoint),
            'expected_status': [400, 422],
            'validate_error_response': True
        }
        tests.append(invalid_post)
        
        # POST with missing required fields
        missing_fields_post = {
            'id': f"api_post_missing_{len(tests)}",
            'name': f"POST Missing Fields: {url}",
            'type': 'api_post_missing',
            'priority': 'medium',
            'tags': ['api', 'post', 'validation'],
            'endpoint': url,
            'method': 'POST',
            'headers': {'Content-Type': 'application/json'},
            'data': {},
            'expected_status': [400, 422],
            'validate_error_response': True
        }
        tests.append(missing_fields_post)
        
        return tests
    
    async def _generate_put_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate PUT endpoint tests"""
        tests = []
        url = endpoint.get('url', '')
        
        # Valid PUT request
        valid_put = {
            'id': f"api_put_valid_{len(tests)}",
            'name': f"PUT Valid: {url}",
            'type': 'api_put',
            'priority': 'high',
            'tags': ['api', 'put'],
            'endpoint': url,
            'method': 'PUT',
            'headers': {'Content-Type': 'application/json'},
            'data': await self._generate_sample_data(endpoint),
            'expected_status': [200, 204],
            'validate_json': True
        }
        tests.append(valid_put)
        
        return tests
    
    async def _generate_delete_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate DELETE endpoint tests"""
        tests = []
        url = endpoint.get('url', '')
        
        # Valid DELETE request
        valid_delete = {
            'id': f"api_delete_valid_{len(tests)}",
            'name': f"DELETE Valid: {url}",
            'type': 'api_delete',
            'priority': 'high',
            'tags': ['api', 'delete'],
            'endpoint': url,
            'method': 'DELETE',
            'headers': {'Accept': 'application/json'},
            'expected_status': [200, 204, 404],
            'validate_json': True
        }
        tests.append(valid_delete)
        
        return tests
    
    async def _generate_security_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate security-focused API tests"""
        tests = []
        url = endpoint.get('url', '')
        method = endpoint.get('method', 'GET')
        
        # SQL Injection test
        sql_injection = {
            'id': f"api_security_sql_{len(tests)}",
            'name': f"Security SQL Injection: {method} {url}",
            'type': 'api_security',
            'priority': 'high',
            'tags': ['api', 'security', 'sql_injection'],
            'endpoint': url,
            'method': method,
            'headers': {'Content-Type': 'application/json'},
            'data': await self._generate_sql_injection_payloads(),
            'expected_status': [400, 422, 500],
            'validate_no_sql_errors': True
        }
        tests.append(sql_injection)
        
        # XSS test
        xss_test = {
            'id': f"api_security_xss_{len(tests)}",
            'name': f"Security XSS: {method} {url}",
            'type': 'api_security',
            'priority': 'high',
            'tags': ['api', 'security', 'xss'],
            'endpoint': url,
            'method': method,
            'headers': {'Content-Type': 'application/json'},
            'data': await self._generate_xss_payloads(),
            'expected_status': [400, 422],
            'validate_no_xss': True
        }
        tests.append(xss_test)
        
        # Authentication bypass test
        auth_bypass = {
            'id': f"api_security_auth_{len(tests)}",
            'name': f"Security Auth Bypass: {method} {url}",
            'type': 'api_security',
            'priority': 'critical',
            'tags': ['api', 'security', 'authentication'],
            'endpoint': url,
            'method': method,
            'headers': {},  # No auth headers
            'expected_status': [401, 403],
            'validate_auth_required': True
        }
        tests.append(auth_bypass)
        
        return tests
    
    async def _generate_performance_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate performance-focused API tests"""
        tests = []
        url = endpoint.get('url', '')
        method = endpoint.get('method', 'GET')
        
        # Response time test
        response_time = {
            'id': f"api_performance_time_{len(tests)}",
            'name': f"Performance Response Time: {method} {url}",
            'type': 'api_performance',
            'priority': 'medium',
            'tags': ['api', 'performance'],
            'endpoint': url,
            'method': method,
            'headers': {'Accept': 'application/json'},
            'expected_status': [200],
            'max_response_time': 2000,
            'validate_response_time': True
        }
        tests.append(response_time)
        
        # Load test (multiple concurrent requests)
        load_test = {
            'id': f"api_performance_load_{len(tests)}",
            'name': f"Performance Load Test: {method} {url}",
            'type': 'api_performance',
            'priority': 'medium',
            'tags': ['api', 'performance', 'load'],
            'endpoint': url,
            'method': method,
            'headers': {'Accept': 'application/json'},
            'expected_status': [200],
            'concurrent_requests': 10,
            'max_response_time': 5000,
            'validate_load_performance': True
        }
        tests.append(load_test)
        
        return tests
    
    async def _generate_sample_data(self, endpoint: Dict) -> Dict:
        """Generate sample data for API requests"""
        # This would be enhanced with actual form field analysis
        return {
            'name': 'Test Item',
            'description': 'Test Description',
            'email': 'test@example.com',
            'status': 'active'
        }
    
    async def _generate_invalid_data(self, endpoint: Dict) -> Dict:
        """Generate invalid data for validation testing"""
        return {
            'name': '',  # Empty required field
            'description': 'x' * 10000,  # Too long
            'email': 'invalid-email',  # Invalid format
            'status': 'invalid_status'  # Invalid value
        }
    
    async def _generate_sql_injection_payloads(self) -> List[str]:
        """Generate SQL injection test payloads"""
        return [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "1' UNION SELECT * FROM users --",
            "admin'--",
            "' OR 1=1 --"
        ]
    
    async def _generate_xss_payloads(self) -> List[str]:
        """Generate XSS test payloads"""
        return [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "';alert('XSS');//"
        ]
    
    async def run_test_suite(self, test_suite: List[Dict], base_url: str) -> List[Dict]:
        """
        Execute API test suite
        
        Args:
            test_suite: List of API test cases
            base_url: Base URL for testing
            
        Returns:
            Test results with detailed information
        """
        self.logger.info(f"Running {len(test_suite)} API tests")
        
        results = []
        
        for test in test_suite:
            test_result = await self._run_single_api_test(test, base_url)
            results.append(test_result)
        
        self.logger.info(f"API test suite completed: {len(results)} tests executed")
        return results
    
    async def _run_single_api_test(self, test: Dict, base_url: str) -> Dict[str, Any]:
        """Execute a single API test"""
        test_id = test['id']
        test_name = test['name']
        
        self.logger.info(f"Running API test: {test_name}")
        
        test_result = {
            'id': test_id,
            'name': test_name,
            'type': test['type'],
            'priority': test['priority'],
            'tags': test['tags'],
            'status': 'pending',
            'duration': 0,
            'error': None,
            'response': None,
            'response_time': 0,
            'status_code': None,
            'headers': None
        }
        
        start_time = time.time()
        
        try:
            # Prepare request
            url = test['endpoint']
            if not url.startswith('http'):
                url = f"{base_url.rstrip('/')}/{url.lstrip('/')}"
            
            method = test.get('method', 'GET').upper()
            headers = test.get('headers', {})
            data = test.get('data')
            params = test.get('params')
            
            # Make request
            response = await self._make_request(
                method, url, headers, data, params, test.get('timeout', 30)
            )
            
            # Record response details
            test_result['status_code'] = response.status_code
            test_result['headers'] = dict(response.headers)
            test_result['response_time'] = response.elapsed.total_seconds() * 1000
            
            # Validate response
            await self._validate_response(test, response, test_result)
            
            test_result['status'] = 'passed'
            self.logger.info(f"✅ API test passed: {test_name}")
            
        except Exception as e:
            test_result['status'] = 'failed'
            test_result['error'] = str(e)
            self.logger.error(f"❌ API test failed: {test_name} - {str(e)}")
        
        finally:
            test_result['duration'] = int((time.time() - start_time) * 1000)
        
        return test_result
    
    async def _make_request(self, method: str, url: str, headers: Dict, 
                          data: Any, params: Dict, timeout: int):
        """Make HTTP request with proper error handling"""
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=data, timeout=timeout)
            elif method == 'PUT':
                response = requests.put(url, headers=headers, json=data, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            return response
            
        except requests.exceptions.Timeout:
            raise Exception(f"Request timeout after {timeout} seconds")
        except requests.exceptions.ConnectionError:
            raise Exception("Connection error - endpoint may be unreachable")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    async def _validate_response(self, test: Dict, response, test_result: Dict):
        """Validate API response against test expectations"""
        # Check status code
        expected_status = test.get('expected_status', [200])
        if response.status_code not in expected_status:
            raise Exception(f"Expected status {expected_status}, got {response.status_code}")
        
        # Check response time
        max_time = test.get('max_response_time', 5000)
        if test_result['response_time'] > max_time:
            raise Exception(f"Response time {test_result['response_time']}ms exceeds limit {max_time}ms")
        
        # Validate JSON response
        if test.get('validate_json'):
            try:
                json_data = response.json()
                test_result['response'] = json_data
            except ValueError:
                raise Exception("Response is not valid JSON")
        
        # Validate error response
        if test.get('validate_error_response'):
            if response.status_code < 400:
                raise Exception("Expected error response but got success status")
        
        # Security validations
        if test.get('validate_no_sql_errors'):
            response_text = response.text.lower()
            sql_error_indicators = ['sql error', 'mysql error', 'syntax error', 'database error']
            for indicator in sql_error_indicators:
                if indicator in response_text:
                    raise Exception(f"SQL error detected in response: {indicator}")
        
        if test.get('validate_no_xss'):
            response_text = response.text
            if '<script>' in response_text or 'javascript:' in response_text:
                raise Exception("XSS vulnerability detected in response")
        
        if test.get('validate_auth_required'):
            if response.status_code not in [401, 403]:
                raise Exception("Authentication should be required but endpoint allowed access")
