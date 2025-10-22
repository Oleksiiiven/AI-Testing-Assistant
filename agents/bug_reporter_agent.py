"""
Bug Reporter Agent - Auto-creates bug tickets from failed tests
"""
import asyncio
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

import anthropic

class BugReporterAgent:
    """Automatically creates professional bug tickets from failed tests"""
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.client = anthropic.Anthropic(api_key=claude_api_key)
        self.logger = logging.getLogger(__name__)
        
        # Ensure output directories exist
        os.makedirs('bug-tickets/json', exist_ok=True)
        os.makedirs('bug-tickets/markdown', exist_ok=True)
        os.makedirs('bug-tickets/csv', exist_ok=True)
    
    async def create_bug_tickets(self, failed_tests: List[Dict], site_map: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create professional bug tickets from failed tests
        
        Args:
            failed_tests: List of failed test results
            site_map: Site map for context
            
        Returns:
            Bug tickets in multiple formats
        """
        self.logger.info(f"Creating bug tickets for {len(failed_tests)} failed tests")
        
        bug_tickets = []
        
        for test in failed_tests:
            bug_ticket = await self._create_single_bug_ticket(test, site_map)
            bug_tickets.append(bug_ticket)
        
        # Export in multiple formats
        export_results = await self._export_bug_tickets(bug_tickets)
        
        return {
            'tickets': bug_tickets,
            'export_paths': export_results,
            'summary': {
                'total_tickets': len(bug_tickets),
                'critical_priority': len([t for t in bug_tickets if t['priority'] == 'critical']),
                'high_priority': len([t for t in bug_tickets if t['priority'] == 'high']),
                'medium_priority': len([t for t in bug_tickets if t['priority'] == 'medium']),
                'low_priority': len([t for t in bug_tickets if t['priority'] == 'low'])
            }
        }
    
    async def _create_single_bug_ticket(self, failed_test: Dict, site_map: Dict) -> Dict[str, Any]:
        """Create a single bug ticket from failed test"""
        test_name = failed_test.get('name', 'Unknown Test')
        error_message = failed_test.get('error', 'Test failed without specific error')
        test_type = failed_test.get('type', 'unknown')
        priority = failed_test.get('priority', 'medium')
        
        # Determine bug priority based on test priority and error type
        bug_priority = await self._calculate_bug_priority(priority, error_message, test_type)
        
        # Generate bug title
        bug_title = f"[AUTO-BUG] {test_name} - {self._extract_error_type(error_message)}"
        
        # Generate comprehensive bug description
        bug_description = await self._generate_bug_description(failed_test, site_map)
        
        # Collect evidence
        evidence = await self._collect_evidence(failed_test)
        
        # Generate steps to reproduce
        steps_to_reproduce = await self._generate_steps_to_reproduce(failed_test)
        
        # Determine labels
        labels = await self._determine_labels(test_type, error_message, failed_test)
        
        bug_ticket = {
            'id': f"BUG_{int(time.time())}_{failed_test.get('id', 'unknown')}",
            'title': bug_title,
            'description': bug_description,
            'priority': bug_priority,
            'labels': labels,
            'environment': {
                'test_id': failed_test.get('id', ''),
                'test_type': test_type,
                'test_priority': priority,
                'timestamp': datetime.now().isoformat(),
                'duration': failed_test.get('duration', 0)
            },
            'steps_to_reproduce': steps_to_reproduce,
            'expected_result': await self._determine_expected_result(test_type),
            'actual_result': error_message,
            'evidence': evidence,
            'technical_details': {
                'error_message': error_message,
                'test_selector': failed_test.get('selectors', {}),
                'page_url': failed_test.get('selectors', {}).get('page_url', ''),
                'browser_info': 'Chrome/Playwright',
                'test_framework': 'AI Testing Assistant'
            }
        }
        
        return bug_ticket
    
    async def _calculate_bug_priority(self, test_priority: str, error_message: str, test_type: str) -> str:
        """Calculate bug priority based on multiple factors"""
        # Base priority from test priority
        priority_map = {
            'critical': 4,
            'high': 3,
            'medium': 2,
            'low': 1
        }
        
        base_priority = priority_map.get(test_priority, 2)
        
        # Adjust based on error type
        error_indicators = {
            'critical': ['crash', 'timeout', 'connection refused', '500 error', 'authentication failed'],
            'high': ['validation error', 'form submission failed', 'navigation failed'],
            'medium': ['element not found', 'assertion failed', 'timeout'],
            'low': ['cosmetic', 'minor', 'warning']
        }
        
        error_lower = error_message.lower()
        for priority, indicators in error_indicators.items():
            for indicator in indicators:
                if indicator in error_lower:
                    if priority == 'critical':
                        return 'critical'
                    elif priority == 'high' and base_priority >= 2:
                        return 'high'
                    elif priority == 'medium' and base_priority >= 1:
                        return 'medium'
        
        # Adjust based on test type
        if test_type in ['workflow', 'e2e']:
            base_priority = min(base_priority + 1, 4)
        elif test_type in ['form', 'authentication']:
            base_priority = min(base_priority + 1, 4)
        
        # Convert back to string
        priority_strings = {4: 'critical', 3: 'high', 2: 'medium', 1: 'low'}
        return priority_strings.get(base_priority, 'medium')
    
    def _extract_error_type(self, error_message: str) -> str:
        """Extract error type from error message"""
        error_lower = error_message.lower()
        
        if 'timeout' in error_lower:
            return 'Timeout Error'
        elif 'not found' in error_lower or 'element' in error_lower:
            return 'Element Not Found'
        elif 'validation' in error_lower:
            return 'Validation Error'
        elif 'network' in error_lower or 'connection' in error_lower:
            return 'Network Error'
        elif 'javascript' in error_lower or 'js' in error_lower:
            return 'JavaScript Error'
        elif 'assertion' in error_lower:
            return 'Assertion Failed'
        else:
            return 'Test Failure'
    
    async def _generate_bug_description(self, failed_test: Dict, site_map: Dict) -> str:
        """Generate comprehensive bug description using Claude AI"""
        test_name = failed_test.get('name', 'Unknown Test')
        error_message = failed_test.get('error', 'Test failed')
        test_type = failed_test.get('type', 'unknown')
        page_url = failed_test.get('selectors', {}).get('page_url', '')
        
        prompt = f"""
        Create a professional bug report description for a failed automated test.
        
        Test Details:
        - Test Name: {test_name}
        - Test Type: {test_type}
        - Error Message: {error_message}
        - Page URL: {page_url}
        - Test Priority: {failed_test.get('priority', 'medium')}
        
        Please create a clear, professional bug description that includes:
        1. A brief summary of what went wrong
        2. The impact on user experience
        3. Any relevant technical context
        4. Suggested severity level
        
        Keep it concise but informative for developers.
        """
        
        try:
            response = await self._call_claude_with_fallback(prompt)
            return response.strip()
        except Exception as e:
            self.logger.warning(f"Failed to generate AI description: {str(e)}")
            return f"Automated test '{test_name}' failed with error: {error_message}"
    
    async def _collect_evidence(self, failed_test: Dict) -> Dict[str, Any]:
        """Collect all available evidence for the bug"""
        evidence = {
            'screenshots': failed_test.get('screenshots', []),
            'video': failed_test.get('video'),
            'console_errors': [],
            'network_logs': [],
            'page_html': None
        }
        
        # Add console errors if available
        if 'console_errors' in failed_test:
            evidence['console_errors'] = failed_test['console_errors']
        
        # Add network logs if available
        if 'network_logs' in failed_test:
            evidence['network_logs'] = failed_test['network_logs']
        
        # Add page HTML if available
        if 'page_html' in failed_test:
            evidence['page_html'] = failed_test['page_html']
        
        return evidence
    
    async def _generate_steps_to_reproduce(self, failed_test: Dict) -> List[str]:
        """Generate steps to reproduce the bug"""
        steps = failed_test.get('steps_executed', [])
        
        if not steps:
            # Generate generic steps based on test type
            test_type = failed_test.get('type', 'unknown')
            if test_type == 'navigation':
                steps = [
                    "Navigate to the page",
                    "Click on the navigation link",
                    "Verify the page loads"
                ]
            elif test_type == 'form':
                steps = [
                    "Navigate to the form page",
                    "Fill out the form fields",
                    "Submit the form"
                ]
            elif test_type == 'button':
                steps = [
                    "Navigate to the page",
                    "Click the button",
                    "Verify the expected action occurs"
                ]
            else:
                steps = [
                    "Execute the test steps",
                    "Verify the expected behavior"
                ]
        
        return steps
    
    async def _determine_expected_result(self, test_type: str) -> str:
        """Determine expected result based on test type"""
        expected_results = {
            'navigation': 'Page should load successfully and display the expected content',
            'form': 'Form should submit successfully and show confirmation or redirect',
            'button': 'Button should execute its intended action without errors',
            'filter': 'Filter should apply correctly and update the results',
            'search': 'Search should return relevant results',
            'workflow': 'Complete workflow should execute without errors',
            'api': 'API should return expected response with correct status code'
        }
        
        return expected_results.get(test_type, 'Test should complete successfully without errors')
    
    async def _determine_labels(self, test_type: str, error_message: str, failed_test: Dict) -> List[str]:
        """Determine appropriate labels for the bug ticket"""
        labels = ['automated-test']
        
        # Add test type label
        if test_type:
            labels.append(f'{test_type}-bug')
        
        # Add UI-related labels
        if test_type in ['navigation', 'button', 'form', 'filter']:
            labels.append('ui-bug')
        
        # Add priority-based labels
        priority = failed_test.get('priority', 'medium')
        labels.append(f'priority-{priority}')
        
        # Add error-type labels
        error_lower = error_message.lower()
        if 'timeout' in error_lower:
            labels.append('timeout')
        elif 'validation' in error_lower:
            labels.append('validation')
        elif 'network' in error_lower:
            labels.append('network')
        elif 'javascript' in error_lower:
            labels.append('javascript')
        
        # Add workflow labels
        if test_type == 'workflow':
            labels.append('e2e-bug')
        
        return labels
    
    async def _export_bug_tickets(self, bug_tickets: List[Dict]) -> Dict[str, str]:
        """Export bug tickets in multiple formats"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_paths = {}
        
        # Export JSON
        json_path = f'bug-tickets/json/bug_tickets_{timestamp}.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(bug_tickets, f, indent=2, ensure_ascii=False)
        export_paths['json'] = json_path
        
        # Export Markdown
        markdown_path = f'bug-tickets/markdown/bug_tickets_{timestamp}.md'
        markdown_content = await self._generate_markdown_export(bug_tickets)
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        export_paths['markdown'] = markdown_path
        
        # Export CSV
        csv_path = f'bug-tickets/csv/bug_tickets_{timestamp}.csv'
        csv_content = await self._generate_csv_export(bug_tickets)
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        export_paths['csv'] = csv_path
        
        return export_paths
    
    async def _generate_markdown_export(self, bug_tickets: List[Dict]) -> str:
        """Generate Markdown export of bug tickets"""
        markdown = f"# Bug Tickets Report\n\n"
        markdown += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        markdown += f"Total Tickets: {len(bug_tickets)}\n\n"
        
        for i, ticket in enumerate(bug_tickets, 1):
            markdown += f"## {i}. {ticket['title']}\n\n"
            markdown += f"**Priority:** {ticket['priority']}\n"
            markdown += f"**Labels:** {', '.join(ticket['labels'])}\n\n"
            markdown += f"### Description\n{ticket['description']}\n\n"
            markdown += f"### Steps to Reproduce\n"
            for j, step in enumerate(ticket['steps_to_reproduce'], 1):
                markdown += f"{j}. {step}\n"
            markdown += f"\n### Expected Result\n{ticket['expected_result']}\n\n"
            markdown += f"### Actual Result\n{ticket['actual_result']}\n\n"
            markdown += f"### Technical Details\n"
            markdown += f"- Error: {ticket['technical_details']['error_message']}\n"
            markdown += f"- Page URL: {ticket['technical_details']['page_url']}\n"
            markdown += f"- Test ID: {ticket['environment']['test_id']}\n\n"
            markdown += "---\n\n"
        
        return markdown
    
    async def _generate_csv_export(self, bug_tickets: List[Dict]) -> str:
        """Generate CSV export of bug tickets"""
        csv_lines = [
            "ID,Title,Priority,Labels,Description,Steps to Reproduce,Expected Result,Actual Result,Error Message,Page URL,Test ID"
        ]
        
        for ticket in bug_tickets:
            steps = " | ".join(ticket['steps_to_reproduce'])
            labels = ", ".join(ticket['labels'])
            
            csv_line = [
                ticket['id'],
                f'"{ticket["title"]}"',
                ticket['priority'],
                f'"{labels}"',
                f'"{ticket["description"]}"',
                f'"{steps}"',
                f'"{ticket["expected_result"]}"',
                f'"{ticket["actual_result"]}"',
                f'"{ticket["technical_details"]["error_message"]}"',
                ticket['technical_details']['page_url'],
                ticket['environment']['test_id']
            ]
            csv_lines.append(",".join(csv_line))
        
        return "\n".join(csv_lines)
    
    async def _call_claude_with_fallback(self, prompt: str) -> str:
        """Try multiple Claude models until one works"""
        models = [
            "claude-3-5-sonnet-20241022",
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-2.1"
        ]
        
        for model in models:
            try:
                message = self.client.messages.create(
                    model=model,
                    max_tokens=4096,
                    messages=[{"role": "user", "content": prompt}]
                )
                self.logger.info(f'✅ Using Claude model: {model}')
                return message.content[0].text
            except Exception as e:
                if "404" in str(e) or "not_found" in str(e):
                    self.logger.warning(f'⚠️ Model {model} not available, trying next...')
                    continue
                else:
                    raise
        
        raise Exception("No Claude models available. Check your API key and plan.")
