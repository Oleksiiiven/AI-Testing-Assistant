"""
Master Orchestrator - Coordinates all testing agents
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

from .discovery_agent import DiscoveryAgent
from .ui_test_agent import UITestAgent
from .api_test_agent import APITestAgent
from .report_agent import ReportAgent
from .bug_reporter_agent import BugReporterAgent

class MasterOrchestrator:
    """Master coordinator for all testing agents"""
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.logger = logging.getLogger(__name__)
        
        # Initialize all agents
        self.discovery_agent = DiscoveryAgent(claude_api_key)
        self.ui_test_agent = UITestAgent(claude_api_key)
        self.api_test_agent = APITestAgent(claude_api_key)
        self.report_agent = ReportAgent(claude_api_key)
        self.bug_reporter_agent = BugReporterAgent(claude_api_key)
        
        self.session_id = None
        self.site_map = None
        self.test_results = None
        
    async def deep_analyze_website(self, start_url: str, max_depth: int = 3, 
                                 credentials: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Comprehensive website analysis using all agents
        
        Args:
            start_url: Starting URL for analysis
            max_depth: Maximum crawl depth
            credentials: Optional login credentials
            
        Returns:
            Complete site analysis with workflows and test recommendations
        """
        self.session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.logger.info(f"Starting deep analysis for {start_url}")
        
        try:
            # Phase 1: Discovery - Deep website scanning
            self.logger.info("Phase 1: Running Discovery Agent...")
            self.site_map = await self.discovery_agent.scan_website(
                start_url, max_depth, credentials
            )
            
            # Phase 2: Generate comprehensive test suite
            self.logger.info("Phase 2: Generating test suite...")
            test_suite = await self.ui_test_agent.generate_tests(self.site_map)
            
            # Phase 3: API analysis if endpoints found
            api_tests = []
            if self.site_map.get('api_endpoints'):
                self.logger.info("Phase 3: Analyzing API endpoints...")
                api_tests = await self.api_test_agent.analyze_endpoints(
                    self.site_map['api_endpoints']
                )
            
            return {
                'session_id': self.session_id,
                'site_map': self.site_map,
                'test_suite': test_suite,
                'api_tests': api_tests,
                'analysis_summary': {
                    'total_pages': len(self.site_map.get('pages', [])),
                    'total_forms': len(self.site_map.get('forms', [])),
                    'total_buttons': len(self.site_map.get('buttons', [])),
                    'total_workflows': len(self.site_map.get('workflows', [])),
                    'ui_tests_generated': len(test_suite),
                    'api_tests_generated': len(api_tests)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Deep analysis failed: {str(e)}")
            raise
    
    async def run_comprehensive_tests(self, test_suite: List[Dict], 
                                   base_url: str, 
                                   record_videos: bool = True) -> Dict[str, Any]:
        """
        Execute comprehensive test suite with recording
        
        Args:
            test_suite: List of test cases to execute
            base_url: Base URL for testing
            record_videos: Whether to record videos
            
        Returns:
            Test results with artifacts
        """
        self.logger.info(f"Running {len(test_suite)} tests with recording: {record_videos}")
        
        try:
            # Execute UI tests
            ui_results = await self.ui_test_agent.run_test_suite(
                test_suite, base_url, record_videos
            )
            
            # Execute API tests if any
            api_results = []
            if hasattr(self, 'api_tests') and self.api_tests:
                api_results = await self.api_test_agent.run_test_suite(
                    self.api_tests, base_url
                )
            
            self.test_results = {
                'ui_results': ui_results,
                'api_results': api_results,
                'summary': {
                    'total_tests': len(test_suite) + len(api_results),
                    'passed': ui_results['passed'] + len([r for r in api_results if r['status'] == 'passed']),
                    'failed': ui_results['failed'] + len([r for r in api_results if r['status'] == 'failed']),
                    'duration': ui_results.get('duration', 0)
                }
            }
            
            return self.test_results
            
        except Exception as e:
            self.logger.error(f"Test execution failed: {str(e)}")
            raise
    
    async def generate_professional_report(self, output_formats: List[str] = None) -> Dict[str, str]:
        """
        Generate professional test reports
        
        Args:
            output_formats: List of formats ['html', 'pdf', 'json', 'junit']
            
        Returns:
            Dictionary with report file paths
        """
        if not self.test_results:
            raise ValueError("No test results available. Run tests first.")
        
        if not output_formats:
            output_formats = ['html', 'pdf', 'json']
        
        self.logger.info(f"Generating reports in formats: {output_formats}")
        
        try:
            reports = await self.report_agent.create_comprehensive_report(
                self.test_results, 
                self.site_map,
                output_formats
            )
            
            return reports
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {str(e)}")
            raise
    
    async def export_bug_tickets(self, failed_tests: List[Dict]) -> Dict[str, Any]:
        """
        Export bug tickets from failed tests
        
        Args:
            failed_tests: List of failed test results
            
        Returns:
            Bug tickets in multiple formats
        """
        self.logger.info(f"Creating bug tickets for {len(failed_tests)} failed tests")
        
        try:
            bug_tickets = await self.bug_reporter_agent.create_bug_tickets(
                failed_tests, self.site_map
            )
            
            return bug_tickets
            
        except Exception as e:
            self.logger.error(f"Bug ticket creation failed: {str(e)}")
            raise
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get current session summary"""
        return {
            'session_id': self.session_id,
            'site_map_available': self.site_map is not None,
            'test_results_available': self.test_results is not None,
            'agents_initialized': {
                'discovery': self.discovery_agent is not None,
                'ui_test': self.ui_test_agent is not None,
                'api_test': self.api_test_agent is not None,
                'report': self.report_agent is not None,
                'bug_reporter': self.bug_reporter_agent is not None
            }
        }
