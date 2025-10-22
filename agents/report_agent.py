"""
Report Agent - Professional HTML/PDF reports with charts
"""
import asyncio
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except ImportError:
    PDFKIT_AVAILABLE = False

try:
    from jinja2 import Template
    JINJA2_AVAILABLE = True
except ImportError:
    JINJA2_AVAILABLE = False

import anthropic

class ReportAgent:
    """Generates professional test reports in multiple formats"""
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.client = anthropic.Anthropic(api_key=claude_api_key)
        self.logger = logging.getLogger(__name__)
        
        # Ensure output directories exist
        os.makedirs('reports/html', exist_ok=True)
        os.makedirs('reports/pdf', exist_ok=True)
        os.makedirs('reports/json', exist_ok=True)
        os.makedirs('reports/junit', exist_ok=True)
    
    async def create_comprehensive_report(self, test_results: Dict[str, Any], 
                                        site_map: Dict[str, Any],
                                        output_formats: List[str] = None) -> Dict[str, str]:
        """
        Generate comprehensive test reports in multiple formats
        
        Args:
            test_results: Test execution results
            site_map: Site map from discovery
            output_formats: List of formats ['html', 'pdf', 'json', 'junit']
            
        Returns:
            Dictionary with report file paths
        """
        if not output_formats:
            output_formats = ['html', 'pdf', 'json']
        
        self.logger.info(f"Generating reports in formats: {output_formats}")
        
        # Prepare report data
        report_data = await self._prepare_report_data(test_results, site_map)
        
        reports = {}
        
        # Generate HTML report
        if 'html' in output_formats:
            html_path = await self._generate_html_report(report_data)
            reports['html'] = html_path
        
        # Generate PDF report
        if 'pdf' in output_formats:
            pdf_path = await self._generate_pdf_report(report_data)
            reports['pdf'] = pdf_path
        
        # Generate JSON report
        if 'json' in output_formats:
            json_path = await self._generate_json_report(report_data)
            reports['json'] = json_path
        
        # Generate JUnit XML report
        if 'junit' in output_formats:
            junit_path = await self._generate_junit_report(report_data)
            reports['junit'] = junit_path
        
        self.logger.info(f"Generated {len(reports)} report formats")
        return reports
    
    async def _prepare_report_data(self, test_results: Dict, site_map: Dict) -> Dict[str, Any]:
        """Prepare comprehensive report data"""
        # Calculate summary statistics
        ui_results = test_results.get('ui_results', {})
        api_results = test_results.get('api_results', [])
        
        total_tests = ui_results.get('total', 0) + len(api_results)
        passed_tests = ui_results.get('passed', 0) + len([r for r in api_results if r.get('status') == 'passed'])
        failed_tests = ui_results.get('failed', 0) + len([r for r in api_results if r.get('status') == 'failed'])
        
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Calculate coverage metrics
        total_pages = len(site_map.get('pages', []))
        tested_pages = len(set([test.get('page_url', '') for test in ui_results.get('tests', [])]))
        page_coverage = (tested_pages / total_pages * 100) if total_pages > 0 else 0
        
        total_forms = len(site_map.get('forms', []))
        tested_forms = len([test for test in ui_results.get('tests', []) if test.get('type') == 'form'])
        form_coverage = (tested_forms / total_forms * 100) if total_forms > 0 else 0
        
        # Prepare failed tests with details
        failed_tests_detailed = []
        for test in ui_results.get('tests', []):
            if test.get('status') == 'failed':
                failed_tests_detailed.append({
                    'name': test.get('name', ''),
                    'error': test.get('error', ''),
                    'duration': test.get('duration', 0),
                    'screenshots': test.get('screenshots', []),
                    'video': test.get('video'),
                    'steps': test.get('steps_executed', []),
                    'type': test.get('type', ''),
                    'priority': test.get('priority', '')
                })
        
        # Calculate test duration
        total_duration = ui_results.get('duration', 0)
        duration_formatted = f"{total_duration // 1000}s {total_duration % 1000}ms"
        
        return {
            'app_name': 'AI Testing Assistant',
            'test_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_duration': duration_formatted,
            'total_tests': total_tests,
            'passed_count': passed_tests,
            'failed_count': failed_tests,
            'pass_rate': round(pass_rate, 1),
            'coverage': round(page_coverage, 1),
            'page_coverage': round(page_coverage, 1),
            'form_coverage': round(form_coverage, 1),
            'failed_tests': failed_tests_detailed,
            'all_tests': ui_results.get('tests', []),
            'site_map': site_map,
            'summary': {
                'total_pages': total_pages,
                'tested_pages': tested_pages,
                'total_forms': total_forms,
                'tested_forms': tested_forms,
                'total_buttons': len(site_map.get('buttons', [])),
                'total_workflows': len(site_map.get('workflows', []))
            }
        }
    
    async def _generate_html_report(self, report_data: Dict) -> str:
        """Generate professional HTML report with charts"""
        template_path = 'reports/templates/report_template.html'
        
        # Load template
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
        else:
            template_content = await self._get_default_html_template()
        
        if JINJA2_AVAILABLE:
            template = Template(template_content)
            html_content = template.render(**report_data)
        else:
            # Fallback: simple string replacement
            html_content = template_content
            for key, value in report_data.items():
                if isinstance(value, (str, int, float)):
                    html_content = html_content.replace(f'{{{{{key}}}}}', str(value))
        
        # Save HTML report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        html_path = f'reports/html/test_report_{timestamp}.html'
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"HTML report generated: {html_path}")
        return html_path
    
    async def _generate_pdf_report(self, report_data: Dict) -> str:
        """Generate PDF report from HTML"""
        if not PDFKIT_AVAILABLE:
            self.logger.warning("PDF generation not available - pdfkit not installed")
            # Fallback to HTML
            return await self._generate_html_report(report_data)
        
        try:
            # First generate HTML
            html_path = await self._generate_html_report(report_data)
            
            # Convert to PDF
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            pdf_path = f'reports/pdf/test_report_{timestamp}.pdf'
            
            options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'no-outline': None,
                'enable-local-file-access': None
            }
            
            pdfkit.from_file(html_path, pdf_path, options=options)
            
            self.logger.info(f"PDF report generated: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            self.logger.error(f"PDF generation failed: {str(e)}")
            # Fallback to HTML
            return await self._generate_html_report(report_data)
    
    async def _generate_json_report(self, report_data: Dict) -> str:
        """Generate JSON report for programmatic access"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_path = f'reports/json/test_report_{timestamp}.json'
        
        # Add metadata
        report_data['metadata'] = {
            'generated_at': datetime.now().isoformat(),
            'version': '1.0',
            'format': 'json'
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"JSON report generated: {json_path}")
        return json_path
    
    async def _generate_junit_report(self, report_data: Dict) -> str:
        """Generate JUnit XML report for CI/CD integration"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        junit_path = f'reports/junit/test_report_{timestamp}.xml'
        
        # Generate JUnit XML
        junit_xml = await self._create_junit_xml(report_data)
        
        with open(junit_path, 'w', encoding='utf-8') as f:
            f.write(junit_xml)
        
        self.logger.info(f"JUnit XML report generated: {junit_path}")
        return junit_path
    
    async def _create_junit_xml(self, report_data: Dict) -> str:
        """Create JUnit XML format"""
        total_tests = report_data['total_tests']
        failures = report_data['failed_count']
        time_seconds = report_data['total_duration'].split('s')[0]
        
        xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<testsuites>
  <testsuite name="AI Testing Assistant" tests="{total_tests}" failures="{failures}" time="{time_seconds}">
'''
        
        # Add individual test cases
        for test in report_data.get('all_tests', []):
            test_name = test.get('name', 'Unknown Test')
            test_duration = test.get('duration', 0) / 1000  # Convert to seconds
            status = test.get('status', 'unknown')
            
            if status == 'failed':
                error_message = test.get('error', 'Test failed')
                xml += f'''    <testcase name="{test_name}" time="{test_duration}">
      <failure message="{error_message}">{error_message}</failure>
    </testcase>
'''
            else:
                xml += f'''    <testcase name="{test_name}" time="{test_duration}">
    </testcase>
'''
        
        xml += '''  </testsuite>
</testsuites>'''
        
        return xml
    
    async def _get_default_html_template(self) -> str:
        """Get default HTML template if custom template doesn't exist"""
        return '''<!DOCTYPE html>
<html>
<head>
  <title>Test Report - {{app_name}}</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    /* Professional styling like Cypress/Playwright reports */
    body { 
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
      background: #f5f5f5; 
      margin: 0;
      padding: 0;
    }
    .container { 
      max-width: 1400px; 
      margin: 0 auto; 
      padding: 20px; 
    }
    .header { 
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
      color: white; 
      padding: 40px; 
      border-radius: 8px; 
      margin-bottom: 30px;
      text-align: center;
    }
    .header h1 {
      margin: 0 0 10px 0;
      font-size: 2.5em;
    }
    .header p {
      margin: 0;
      opacity: 0.9;
      font-size: 1.1em;
    }
    .stats { 
      display: grid; 
      grid-template-columns: repeat(4, 1fr); 
      gap: 20px; 
      margin-bottom: 30px; 
    }
    .stat-card { 
      background: white; 
      padding: 24px; 
      border-radius: 8px; 
      box-shadow: 0 2px 8px rgba(0,0,0,0.1);
      text-align: center;
    }
    .stat-card h3 {
      margin: 0 0 8px 0;
      font-size: 2.5em;
      font-weight: bold;
    }
    .stat-card p {
      margin: 0;
      color: #666;
      font-size: 1.1em;
    }
    .chart-container { 
      background: white; 
      padding: 24px; 
      border-radius: 8px; 
      margin-bottom: 30px;
      text-align: center;
    }
    .chart-container h2 {
      margin: 0 0 20px 0;
      color: #333;
    }
    .test-result { 
      background: white; 
      padding: 20px; 
      border-radius: 8px; 
      margin-bottom: 12px;
      border-left: 4px solid #10b981;
    }
    .test-result.failed { 
      border-left-color: #ef4444; 
    }
    .test-result h3 {
      margin: 0 0 12px 0;
      color: #333;
    }
    .test-result p {
      margin: 8px 0;
      color: #666;
    }
    .screenshot { 
      max-width: 100%; 
      border-radius: 4px; 
      margin-top: 12px; 
      cursor: pointer;
      border: 1px solid #ddd;
    }
    .video-player { 
      width: 100%; 
      margin-top: 12px;
      border-radius: 4px;
    }
    details {
      margin-top: 12px;
    }
    summary {
      cursor: pointer;
      font-weight: bold;
      color: #333;
    }
    .coverage-metrics {
      background: white;
      padding: 24px;
      border-radius: 8px;
      margin-bottom: 30px;
    }
    .coverage-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin-top: 20px;
    }
    .coverage-item {
      text-align: center;
      padding: 16px;
      background: #f8f9fa;
      border-radius: 6px;
    }
    .coverage-item h4 {
      margin: 0 0 8px 0;
      color: #333;
    }
    .coverage-item .percentage {
      font-size: 2em;
      font-weight: bold;
      color: #10b981;
    }
    .export-buttons {
      text-align: center;
      margin: 30px 0;
    }
    .export-btn {
      display: inline-block;
      padding: 12px 24px;
      margin: 0 8px;
      background: #667eea;
      color: white;
      text-decoration: none;
      border-radius: 6px;
      font-weight: bold;
    }
    .export-btn:hover {
      background: #5a6fd8;
    }
  </style>
</head>
<body>
  <div class="container">
    <!-- Executive Summary -->
    <div class="header">
      <h1>{{app_name}} - Test Report</h1>
      <p>{{test_date}} | Duration: {{total_duration}}</p>
    </div>
    
    <!-- Stats Cards -->
    <div class="stats">
      <div class="stat-card">
        <h3 style="color: #10b981;">{{passed_count}}</h3>
        <p>Tests Passed</p>
      </div>
      <div class="stat-card">
        <h3 style="color: #ef4444;">{{failed_count}}</h3>
        <p>Tests Failed</p>
      </div>
      <div class="stat-card">
        <h3 style="color: #3b82f6;">{{pass_rate}}%</h3>
        <p>Pass Rate</p>
      </div>
      <div class="stat-card">
        <h3 style="color: #8b5cf6;">{{coverage}}%</h3>
        <p>Coverage</p>
      </div>
    </div>
    
    <!-- Coverage Metrics -->
    <div class="coverage-metrics">
      <h2>Coverage Metrics</h2>
      <div class="coverage-grid">
        <div class="coverage-item">
          <h4>Pages Tested</h4>
          <div class="percentage">{{page_coverage}}%</div>
          <p>{{summary.tested_pages}} of {{summary.total_pages}} pages</p>
        </div>
        <div class="coverage-item">
          <h4>Forms Tested</h4>
          <div class="percentage">{{form_coverage}}%</div>
          <p>{{summary.tested_forms}} of {{summary.total_forms}} forms</p>
        </div>
        <div class="coverage-item">
          <h4>Workflows</h4>
          <div class="percentage">{{summary.total_workflows}}</div>
          <p>E2E workflows identified</p>
        </div>
      </div>
    </div>
    
    <!-- Charts -->
    <div class="chart-container">
      <h2>Test Results Overview</h2>
      <canvas id="passFailChart" width="400" height="200"></canvas>
    </div>
    
    <!-- Export Buttons -->
    <div class="export-buttons">
      <a href="#" class="export-btn" onclick="exportToPDF()">Export PDF</a>
      <a href="#" class="export-btn" onclick="exportToCSV()">Export CSV</a>
      <a href="#" class="export-btn" onclick="exportToJSON()">Export JSON</a>
    </div>
    
    <!-- Failed Tests (Priority) -->
    {% if failed_tests %}
    <h2>Failed Tests</h2>
    {% for test in failed_tests %}
    <div class="test-result failed">
      <h3>❌ {{test.name}}</h3>
      <p><strong>Error:</strong> {{test.error}}</p>
      <p><strong>Duration:</strong> {{test.duration}}ms</p>
      <p><strong>Type:</strong> {{test.type}} | <strong>Priority:</strong> {{test.priority}}</p>
      
      <details>
        <summary>Steps to Reproduce</summary>
        <ol>
          {% for step in test.steps %}
          <li>{{step}}</li>
          {% endfor %}
        </ol>
      </details>
      
      {% if test.screenshots %}
      <details>
        <summary>Screenshots ({{test.screenshots|length}})</summary>
        {% for screenshot in test.screenshots %}
        <img src="{{screenshot}}" class="screenshot" alt="Test screenshot" />
        {% endfor %}
      </details>
      {% endif %}
      
      {% if test.video %}
      <details>
        <summary>Video Recording</summary>
        <video class="video-player" controls>
          <source src="{{test.video}}" type="video/webm" />
        </video>
      </details>
      {% endif %}
    </div>
    {% endfor %}
    {% endif %}
    
    <!-- All Tests Table -->
    <h2>All Test Results</h2>
    <div style="background: white; padding: 24px; border-radius: 8px; overflow-x: auto;">
      <table style="width: 100%; border-collapse: collapse;">
        <thead>
          <tr style="background: #f8f9fa;">
            <th style="padding: 12px; text-align: left; border-bottom: 2px solid #ddd;">Test Name</th>
            <th style="padding: 12px; text-align: left; border-bottom: 2px solid #ddd;">Status</th>
            <th style="padding: 12px; text-align: left; border-bottom: 2px solid #ddd;">Type</th>
            <th style="padding: 12px; text-align: left; border-bottom: 2px solid #ddd;">Priority</th>
            <th style="padding: 12px; text-align: left; border-bottom: 2px solid #ddd;">Duration</th>
          </tr>
        </thead>
        <tbody>
          {% for test in all_tests %}
          <tr style="border-bottom: 1px solid #eee;">
            <td style="padding: 12px;">{{test.name}}</td>
            <td style="padding: 12px;">
              {% if test.status == 'passed' %}
              <span style="color: #10b981; font-weight: bold;">✅ Passed</span>
              {% else %}
              <span style="color: #ef4444; font-weight: bold;">❌ Failed</span>
              {% endif %}
            </td>
            <td style="padding: 12px;">{{test.type}}</td>
            <td style="padding: 12px;">{{test.priority}}</td>
            <td style="padding: 12px;">{{test.duration}}ms</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
    
    <script>
      // Chart.js visualization
      const ctx = document.getElementById('passFailChart').getContext('2d');
      new Chart(ctx, {
        type: 'pie',
        data: {
          labels: ['Passed', 'Failed'],
          datasets: [{
            data: [{{passed_count}}, {{failed_count}}],
            backgroundColor: ['#10b981', '#ef4444'],
            borderWidth: 2,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: {
              position: 'bottom',
              labels: {
                padding: 20,
                font: {
                  size: 14
                }
              }
            }
          }
        }
      });
      
      // Export functions
      function exportToPDF() {
        window.print();
      }
      
      function exportToCSV() {
        // Implementation for CSV export
        alert('CSV export functionality would be implemented here');
      }
      
      function exportToJSON() {
        // Implementation for JSON export
        alert('JSON export functionality would be implemented here');
      }
    </script>
  </div>
</body>
</html>'''
