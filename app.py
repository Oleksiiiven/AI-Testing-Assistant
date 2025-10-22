#!/usr/bin/env python3
"""
AI Testing Assistant - Fixed Version with Proper Test Generation and Reporting
"""

import os
import json
import asyncio
import logging
import base64
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from playwright.async_api import async_playwright
from anthropic import Anthropic
from dotenv import load_dotenv

# RAG Components
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_milvus import Milvus
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)


# ============================================================================
# RAG SYSTEM
# ============================================================================

class RequirementsRAG:
    """RAG system with LangChain"""

    def __init__(self, embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.embed_model = embed_model
        self.embedding = HuggingFaceEmbeddings(model_name=embed_model)
        self.vectorstore = None
        self.logger = logging.getLogger(__name__)

    def process_requirements(self, requirements_text: str, e2e_flows: str = "") -> Dict[str, Any]:
        """Process requirements with RAG"""
        try:
            self.logger.info("[RAG] Processing requirements with vector embeddings")

            docs = []
            if requirements_text:
                docs.append(Document(
                    page_content=requirements_text,
                    metadata={"source": "business_requirements", "type": "requirements"}
                ))
            if e2e_flows:
                docs.append(Document(
                    page_content=e2e_flows,
                    metadata={"source": "e2e_flows", "type": "flows"}
                ))

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                separators=["\n\n", "\n", ". ", " ", ""]
            )

            splits = text_splitter.split_documents(docs)
            self.logger.info(f"[RAG] Created {len(splits)} chunks")

            if splits:
                self.vectorstore = Milvus.from_documents(
                    documents=splits,
                    embedding=self.embedding,
                    collection_name="requirements_store",
                    connection_args={"uri": "./milvus_requirements.db"},
                    drop_old=True
                )

            return {"success": True, "chunks": len(splits)}

        except Exception as e:
            self.logger.error(f"[RAG] Error: {str(e)}")
            return {"success": False, "error": str(e)}

    def query_requirements(self, query: str, top_k: int = 5) -> List[Dict]:
        """Query vector store"""
        if not self.vectorstore:
            return []

        try:
            retriever = self.vectorstore.as_retriever(search_kwargs={"k": top_k})
            results = retriever.invoke(query)
            return [{"content": doc.page_content} for doc in results]
        except Exception as e:
            self.logger.error(f"[RAG] Query error: {str(e)}")
            return []


# ============================================================================
# ENHANCED AI TESTING ASSISTANT
# ============================================================================

class AITestingAssistant:
    """Enhanced Assistant with detailed reporting and screenshots"""

    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.rag = RequirementsRAG()
        self.logs = []
        self.test_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def log(self, message: str, level: str = "INFO"):
        """Add log entry"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = {
            'timestamp': timestamp,
            'message': message,
            'level': level.lower()
        }
        self.logs.append(log_entry)
        logger.info(message)

    async def analyze_web_page(self, url: str) -> Dict[str, Any]:
        """Analyze web page with improved element extraction"""
        self.log(f"[DISCOVERY] Analyzing {url}")

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()

                await page.goto(url, wait_until='domcontentloaded', timeout=60000)
                await page.wait_for_timeout(5000)

                structure = {
                    'title': await page.title(),
                    'url': url,
                    'buttons': [],
                    'inputs': [],
                    'links': [],
                    'navigation': []
                }

                # Extract buttons with better text handling
                buttons_found = await page.evaluate('''() => {
                    const buttons = [];
                    const selectors = ['button', '[role="button"]', 'input[type="submit"]', 'input[type="button"]', 'a.button', '[onclick]'];

                    selectors.forEach(selector => {
                        document.querySelectorAll(selector).forEach((el, idx) => {
                            const text = el.textContent?.trim() || el.value || el.getAttribute('aria-label') || '';
                            const id = el.id || '';
                            const className = el.className || '';
                            const tag = el.tagName.toLowerCase();

                            if (text && text.length < 100 && text.length > 0) {
                                buttons.push({
                                    text: text,
                                    id: id,
                                    class: className,
                                    tag: tag,
                                    selector: id ? `#${id}` : (text ? `${tag}:has-text("${text.substring(0, 30)}")` : `${tag}.${className.split(' ')[0]}`)
                                });
                            }
                        });
                    });

                    return buttons.slice(0, 30);
                }''')

                # Extract input fields
                inputs_found = await page.evaluate('''() => {
                    const inputs = [];
                    document.querySelectorAll('input, textarea, select').forEach(el => {
                        const type = el.type || el.tagName.toLowerCase();
                        const placeholder = el.placeholder || '';
                        const name = el.name || '';
                        const id = el.id || '';
                        const label = el.labels?.[0]?.textContent || '';

                        inputs.push({
                            type: type,
                            name: name,
                            id: id,
                            placeholder: placeholder,
                            label: label,
                            selector: id ? `#${id}` : (name ? `[name="${name}"]` : `input[type="${type}"]`)
                        });
                    });

                    return inputs.slice(0, 20);
                }''')

                # Extract links
                links_found = await page.evaluate('''() => {
                    const links = [];
                    document.querySelectorAll('a[href]').forEach(el => {
                        const text = el.textContent?.trim() || '';
                        const href = el.href || '';

                        if (text && text.length < 100 && href) {
                            links.push({
                                text: text,
                                href: href
                            });
                        }
                    });

                    return links.slice(0, 30);
                }''')

                structure['buttons'] = buttons_found
                structure['inputs'] = inputs_found
                structure['links'] = links_found

                await browser.close()

                self.log(
                    f"[DISCOVERY] Found {len(structure['buttons'])} buttons, {len(structure['inputs'])} inputs, {len(structure['links'])} links")

                return {
                    'url': url,
                    'title': structure['title'],
                    'elements': structure,
                    'status': 'success'
                }

        except Exception as e:
            self.log(f"[ERROR] Discovery failed: {str(e)}", "ERROR")
            return {
                'url': url,
                'title': 'Error',
                'elements': {'buttons': [], 'links': [], 'inputs': [], 'navigation': []},
                'error': str(e),
                'status': 'error'
            }

    async def generate_test_cases(self, analysis_data: Dict, requirements: str, flows: str) -> List[Dict]:
        """Generate detailed test cases with improved JSON parsing"""
        self.log("[AI] Generating detailed test cases with RAG")

        # Process with RAG
        self.rag.process_requirements(requirements, flows)

        # Query RAG
        requirements_context = ""
        if self.rag.vectorstore:
            relevant_docs = self.rag.query_requirements("test scenarios user flows critical paths", top_k=5)
            requirements_context = "\n".join([doc["content"] for doc in relevant_docs])
            self.log(f"[RAG] Retrieved {len(relevant_docs)} relevant chunks")

        elements = analysis_data.get('elements', {})
        buttons = elements.get('buttons', [])[:20]
        inputs = elements.get('inputs', [])[:15]
        links = elements.get('links', [])[:15]

        prompt = f"""Generate comprehensive test cases for web application testing.

TARGET APPLICATION:
- URL: {analysis_data.get('url')}
- Title: {analysis_data.get('title')}

DISCOVERED ELEMENTS:
Buttons: {json.dumps([{'text': b['text'], 'selector': b['selector']} for b in buttons], indent=2)}
Inputs: {json.dumps([{'type': i['type'], 'label': i['label'], 'selector': i['selector']} for i in inputs], indent=2)}

BUSINESS REQUIREMENTS:
{requirements[:1000] if requirements else "No specific requirements provided"}

E2E FLOWS:
{flows[:1000] if flows else "No specific flows provided"}

RELEVANT CONTEXT FROM RAG:
{requirements_context[:800]}

Generate 15-20 DETAILED test cases covering:
1. Core user workflows (navigation, search, forms)
2. UI interaction (buttons, links, inputs)
3. Validation scenarios
4. Happy paths and edge cases

CRITICAL REQUIREMENTS:
- Use ONLY the selectors from DISCOVERED ELEMENTS above
- Each step MUST have explicit expected results
- Include verification steps
- Be specific about what to test

Return ONLY valid JSON array (no markdown, no explanations):
[
  {{
    "id": "TC001",
    "name": "Verify homepage loads correctly",
    "priority": "high",
    "category": "functional",
    "description": "Validate that homepage loads with all key elements visible",
    "preconditions": ["Browser is open", "User has internet connection"],
    "steps": [
      {{
        "step_number": 1,
        "action": "navigate",
        "selector": "",
        "description": "Navigate to homepage",
        "input_data": "",
        "expected_result": "Homepage loads successfully",
        "verification": "Page title is visible and correct"
      }},
      {{
        "step_number": 2,
        "action": "verify",
        "selector": "button:has-text('Search')",
        "description": "Verify Search button is visible",
        "input_data": "",
        "expected_result": "Search button is displayed on page",
        "verification": "Search button element is visible and enabled",
        "condition": "visible"
      }}
    ],
    "expected_outcome": "Homepage displays correctly with all interactive elements",
    "postconditions": ["User can interact with page elements"]
  }}
]

IMPORTANT: Return ONLY the JSON array, no additional text."""

        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=16000,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text.strip()

            # Remove markdown code blocks if present
            if content.startswith('```'):
                content = content.split('```')[1]
                if content.startswith('json'):
                    content = content[4:]
                content = content.strip()

            # Find JSON array
            json_start = content.find('[')
            json_end = content.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                json_str = content[json_start:json_end]
                test_cases = json.loads(json_str)

                # Validate test cases
                valid_tests = []
                for tc in test_cases:
                    if isinstance(tc, dict) and 'steps' in tc and tc['steps']:
                        valid_tests.append(tc)

                self.log(f"[AI] Generated {len(valid_tests)} valid test cases")
                return valid_tests if valid_tests else self._create_fallback_tests(elements)
            else:
                self.log("[WARN] No valid JSON found in response, using fallback", "WARNING")
                return self._create_fallback_tests(elements)

        except json.JSONDecodeError as e:
            self.log(f"[ERROR] JSON parsing failed: {str(e)}", "ERROR")
            return self._create_fallback_tests(elements)
        except Exception as e:
            self.log(f"[ERROR] Test generation failed: {str(e)}", "ERROR")
            return self._create_fallback_tests(elements)

    def _create_fallback_tests(self, elements: Dict) -> List[Dict]:
        """Create comprehensive fallback tests"""
        tests = []

        # Button tests
        for idx, btn in enumerate(elements.get('buttons', [])[:10], 1):
            tests.append({
                "id": f"TC{idx:03d}",
                "name": f"Click {btn['text']} button",
                "priority": "medium",
                "category": "ui",
                "description": f"Verify {btn['text']} button is clickable and functional",
                "preconditions": ["Page is loaded"],
                "steps": [
                    {
                        "step_number": 1,
                        "action": "verify",
                        "selector": btn['selector'],
                        "description": f"Verify {btn['text']} button is visible",
                        "expected_result": "Button is visible on page",
                        "verification": "Button element is present and visible",
                        "condition": "visible"
                    },
                    {
                        "step_number": 2,
                        "action": "click",
                        "selector": btn['selector'],
                        "description": f"Click {btn['text']} button",
                        "expected_result": "Button responds to click",
                        "verification": "No error occurs and page responds"
                    }
                ],
                "expected_outcome": f"{btn['text']} button works correctly",
                "postconditions": ["Button action completed"]
            })

        # Input field tests
        for idx, inp in enumerate(elements.get('inputs', [])[:5], len(tests) + 1):
            if inp['type'] not in ['submit', 'button', 'hidden']:
                tests.append({
                    "id": f"TC{idx:03d}",
                    "name": f"Test {inp.get('label') or inp['type']} input",
                    "priority": "high",
                    "category": "functional",
                    "description": f"Verify {inp.get('label') or inp['type']} input field accepts data",
                    "preconditions": ["Page is loaded"],
                    "steps": [
                        {
                            "step_number": 1,
                            "action": "verify",
                            "selector": inp['selector'],
                            "description": f"Verify input field is visible",
                            "expected_result": "Input field is visible and enabled",
                            "verification": "Input element is present",
                            "condition": "visible"
                        },
                        {
                            "step_number": 2,
                            "action": "type",
                            "selector": inp['selector'],
                            "description": f"Enter test data into {inp.get('label') or inp['type']} field",
                            "input_data": "test123",
                            "expected_result": "Input accepts text entry",
                            "verification": "Text appears in input field"
                        }
                    ],
                    "expected_outcome": "Input field functions correctly",
                    "postconditions": ["Data entered in field"]
                })

        # Link tests
        for idx, link in enumerate(elements.get('links', [])[:5], len(tests) + 1):
            if link['href'] and not link['href'].startswith('javascript:'):
                tests.append({
                    "id": f"TC{idx:03d}",
                    "name": f"Navigate via {link['text'][:30]} link",
                    "priority": "low",
                    "category": "navigation",
                    "description": f"Verify {link['text']} link navigation",
                    "preconditions": ["Page is loaded"],
                    "steps": [
                        {
                            "step_number": 1,
                            "action": "verify",
                            "selector": f"a:has-text('{link['text'][:30]}')",
                            "description": f"Verify {link['text']} link is visible",
                            "expected_result": "Link is visible",
                            "verification": "Link element is present",
                            "condition": "visible"
                        }
                    ],
                    "expected_outcome": "Link is accessible",
                    "postconditions": ["Link verified"]
                })

        self.log(f"[FALLBACK] Created {len(tests)} fallback test cases")
        return tests

    async def run_tests(self, test_cases: List[Dict], url: str) -> List[Dict]:
        """Execute tests with detailed step tracking"""
        self.log(f"[EXECUTOR] Running {len(test_cases)} tests with screenshot capture")
        results = []

        for test_case in test_cases:
            try:
                result = await self._run_single_test_detailed(test_case, url)
                results.append(result)
            except Exception as e:
                self.log(f"[ERROR] Test {test_case.get('id')} crashed: {str(e)}", "ERROR")
                results.append({
                    **test_case,
                    'status': 'error',
                    'duration': 0,
                    'failed_step': 0,
                    'error_message': str(e),
                    'step_results': [],
                    'screenshots': [],
                    'timestamp': datetime.now().isoformat()
                })

        passed = len([r for r in results if r.get('status') == 'passed'])
        self.log(f"[EXECUTOR] Completed: {passed}/{len(results)} passed")

        return results

    async def _run_single_test_detailed(self, test_case: Dict, url: str) -> Dict:
        """Execute single test with detailed tracking"""
        test_id = test_case.get('id', 'UNKNOWN')
        self.log(f"[RUN] {test_id}: {test_case['name']}")

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            page = await context.new_page()

            start_time = datetime.now()
            step_results = []
            screenshots = []
            failed_step = None
            error_message = None

            try:
                # Navigate to URL
                await page.goto(url, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(2000)

                # Execute each step
                for step in test_case.get('steps', []):
                    step_num = step.get('step_number', 0)
                    action = step.get('action')
                    selector = step.get('selector', '')

                    step_start = datetime.now()
                    step_status = 'passed'
                    step_error = None
                    step_screenshot = None

                    try:
                        if action == 'navigate':
                            # Already navigated
                            pass

                        elif action == 'click':
                            if selector:
                                await page.wait_for_selector(selector, timeout=5000, state='visible')
                                await page.click(selector, timeout=5000)
                                await page.wait_for_timeout(1000)

                        elif action == 'type':
                            if selector:
                                await page.wait_for_selector(selector, timeout=5000, state='visible')
                                await page.fill(selector, step.get('input_data', ''))
                                await page.wait_for_timeout(500)

                        elif action == 'verify':
                            condition = step.get('condition', 'visible')
                            if selector:
                                if condition == 'visible':
                                    is_visible = await page.is_visible(selector)
                                    if not is_visible:
                                        raise Exception(f"Element not visible: {selector}")
                                elif condition == 'text':
                                    expected = step.get('expected_result', '')
                                    text = await page.text_content(selector)
                                    if expected not in text:
                                        raise Exception(f"Text not found: {expected}")

                        elif action == 'wait':
                            await page.wait_for_timeout(step.get('timeout', 2000))

                        step_status = 'passed'
                        self.log(f"[STEP] {test_id} Step {step_num}: PASSED")

                    except Exception as e:
                        step_status = 'failed'
                        step_error = str(e)
                        failed_step = step_num
                        error_message = f"Step {step_num} failed: {str(e)}"

                        # Capture screenshot on failure
                        screenshot_filename = f"{self.test_session_id}_{test_id}_step{step_num}_failed.png"
                        screenshot_path = f"screenshots/{screenshot_filename}"
                        await page.screenshot(path=screenshot_path, full_page=False)
                        step_screenshot = screenshot_filename
                        screenshots.append(screenshot_filename)

                        self.log(f"[FAILED] {test_id} Step {step_num}: {step_error}", "ERROR")

                    step_duration = (datetime.now() - step_start).total_seconds() * 1000

                    step_result = {
                        'step_number': step_num,
                        'action': action,
                        'selector': selector,
                        'description': step.get('description', ''),
                        'expected_result': step.get('expected_result', ''),
                        'status': step_status,
                        'duration': int(step_duration),
                        'error': step_error,
                        'screenshot': step_screenshot,
                        'timestamp': datetime.now().isoformat()
                    }

                    step_results.append(step_result)

                    # Stop on failure
                    if step_status == 'failed':
                        break

                # Final screenshot
                final_filename = f"{self.test_session_id}_{test_id}_final.png"
                final_path = f"screenshots/{final_filename}"
                await page.screenshot(path=final_path, full_page=False)
                screenshots.append(final_filename)

                duration = (datetime.now() - start_time).total_seconds() * 1000
                await browser.close()

                overall_status = 'passed' if failed_step is None else 'failed'

                return {
                    **test_case,
                    'status': overall_status,
                    'duration': int(duration),
                    'step_results': step_results,
                    'failed_step': failed_step,
                    'error_message': error_message,
                    'screenshots': screenshots,
                    'total_steps': len(test_case.get('steps', [])),
                    'passed_steps': len([s for s in step_results if s['status'] == 'passed']),
                    'timestamp': datetime.now().isoformat()
                }

            except Exception as e:
                duration = (datetime.now() - start_time).total_seconds() * 1000

                # Capture error screenshot
                try:
                    error_filename = f"{self.test_session_id}_{test_id}_error.png"
                    error_path = f"screenshots/{error_filename}"
                    await page.screenshot(path=error_path, full_page=False)
                    screenshots.append(error_filename)
                except:
                    pass

                await browser.close()

                return {
                    **test_case,
                    'status': 'failed',
                    'duration': int(duration),
                    'step_results': step_results,
                    'failed_step': 0,
                    'error_message': f"Test execution failed: {str(e)}",
                    'screenshots': screenshots,
                    'total_steps': len(test_case.get('steps', [])),
                    'passed_steps': len([s for s in step_results if s['status'] == 'passed']),
                    'timestamp': datetime.now().isoformat()
                }

    async def generate_report(self, results: List[Dict], requirements: str) -> Dict:
        """Generate comprehensive test report"""
        self.log("[REPORTER] Generating detailed report")

        total = len(results)
        passed = len([r for r in results if r.get('status') == 'passed'])
        failed = total - passed

        # Step statistics
        total_steps = sum(r.get('total_steps', 0) for r in results)
        passed_steps = sum(r.get('passed_steps', 0) for r in results)

        summary = {
            'total_tests': total,
            'passed': passed,
            'failed': failed,
            'pass_rate': round((passed / total * 100), 2) if total > 0 else 0,
            'total_duration': sum(r.get('duration', 0) for r in results),
            'avg_duration': round(sum(r.get('duration', 0) for r in results) / total, 2) if total > 0 else 0,
            'total_steps': total_steps,
            'passed_steps': passed_steps,
            'step_pass_rate': round((passed_steps / total_steps * 100), 2) if total_steps > 0 else 0
        }

        # Critical failures
        critical_failures = [r for r in results if r.get('status') == 'failed' and r.get('priority') == 'high']

        # AI insights
        insights = await self._generate_insights(summary, critical_failures, requirements)

        self.log(f"[REPORT] Generated report: {passed}/{total} tests passed ({summary['pass_rate']}%)")

        return {
            'session_id': self.test_session_id,
            'summary': summary,
            'insights': insights,
            'detailed_results': results,
            'critical_failures': len(critical_failures),
            'test_coverage': {
                'requirements_covered': len(requirements.split('\n')) if requirements else 0,
                'unique_tests': len(set(r.get('id') for r in results)),
                'categories': list(set(r.get('category', 'unknown') for r in results))
            },
            'timestamp': datetime.now().isoformat()
        }

    async def _generate_insights(self, summary: Dict, failures: List, requirements: str) -> Dict:
        """Generate AI-powered insights"""
        prompt = f"""Analyze test execution results and provide actionable insights.

TEST SUMMARY:
- Total Tests: {summary['total_tests']}
- Passed: {summary['passed']}
- Failed: {summary['failed']}
- Pass Rate: {summary['pass_rate']}%
- Step Pass Rate: {summary.get('step_pass_rate', 0)}%
- Total Steps: {summary.get('total_steps', 0)}
- Passed Steps: {summary.get('passed_steps', 0)}

REQUIREMENTS:
{requirements[:600] if requirements else "No specific requirements provided"}

CRITICAL FAILURES:
{len(failures)} high-priority tests failed

Provide analysis in JSON format:
{{
  "overall_assessment": "Brief assessment of test execution results",
  "key_findings": ["finding1", "finding2", "finding3"],
  "risk_areas": ["risk1", "risk2"],
  "recommendations": ["recommendation1", "recommendation2", "recommendation3"],
  "quality_score": 7
}}

Return ONLY JSON, no additional text."""

        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2048,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text.strip()

            # Remove markdown if present
            if content.startswith('```'):
                content = content.split('```')[1]
                if content.startswith('json'):
                    content = content[4:]
                content = content.strip()

            json_start = content.find('{')
            json_end = content.rfind('}') + 1

            if json_start != -1:
                return json.loads(content[json_start:json_end])

        except Exception as e:
            self.log(f"[WARN] Insights generation failed: {str(e)}", "WARNING")

        # Fallback insights
        return {
            "overall_assessment": f"Test execution completed with {summary['pass_rate']}% pass rate",
            "key_findings": [
                f"Complete test failure with 0% pass rate across all {summary['total_tests']} test cases" if summary[
                                                                                                                 'passed'] == 0 else f"{summary['passed']} tests passed successfully",
                f"{summary.get('step_pass_rate', 0)}% of individual test steps executed successfully",
                f"Average test duration: {summary.get('avg_duration', 0)}ms"
            ],
            "risk_areas": [
                "Critical system failure - no tests passing" if summary['passed'] == 0 else "Some tests failing",
                "Potential selector or element detection issues" if summary[
                                                                        'pass_rate'] < 50 else "Minor issues detected"
            ],
            "recommendations": [
                "Halt any deployment plans and initiate immediate debugging" if summary[
                                                                                    'passed'] == 0 else "Review failed tests",
                "Conduct comprehensive root cause analysis of all failed test cases",
                "Implement emergency code review and architectural assessment",
                "Establish continuous testing pipeline to prevent future complete failures"
            ],
            "quality_score": 1 if summary['passed'] == 0 else (
                8 if summary['pass_rate'] > 90 else (5 if summary['pass_rate'] > 70 else 3))
        }


# ============================================================================
# FLASK ROUTES
# ============================================================================

assistant = None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/check-api-key')
def check_api_key():
    api_key = os.getenv('CLAUDE_API_KEY')
    return jsonify({
        'configured': bool(api_key),
        'status': 'configured' if api_key else 'missing'
    })


@app.route('/api/run-full-test', methods=['POST'])
def run_full_test():
    """Run complete testing pipeline"""
    try:
        data = request.get_json()

        api_key = os.getenv('CLAUDE_API_KEY')
        if not api_key:
            return jsonify({
                'success': False,
                'error': 'Claude API key not configured in environment'
            }), 500

        global assistant
        assistant = AITestingAssistant(api_key)

        target_url = data.get('targetUrl')
        requirements = data.get('businessRequirements', '')
        e2e_flows = data.get('e2eFlows', '')

        if not target_url:
            return jsonify({
                'success': False,
                'error': 'Target URL is required'
            }), 400

        assistant.log("[START] AI Testing Pipeline with RAG - Initializing")

        # Execute pipeline
        analysis = asyncio.run(assistant.analyze_web_page(target_url))

        if analysis.get('status') == 'error':
            return jsonify({
                'success': False,
                'error': f"Page analysis failed: {analysis.get('error')}",
                'logs': assistant.logs
            })

        test_cases = asyncio.run(assistant.generate_test_cases(analysis, requirements, e2e_flows))

        if not test_cases:
            return jsonify({
                'success': False,
                'error': 'Failed to generate test cases',
                'logs': assistant.logs
            })

        results = asyncio.run(assistant.run_tests(test_cases, target_url))
        report = asyncio.run(assistant.generate_report(results, requirements))

        assistant.log("[COMPLETE] Testing pipeline finished successfully")

        return jsonify({
            'success': True,
            'final_report': report,
            'logs': assistant.logs
        })

    except Exception as e:
        logger.error(f"Pipeline error: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': f"Pipeline execution failed: {str(e)}",
            'logs': assistant.logs if assistant else []
        }), 500


@app.route('/api/screenshot/<filename>')
def get_screenshot(filename):
    """Serve screenshot files"""
    screenshot_path = Path('screenshots') / filename
    if screenshot_path.exists():
        return send_file(screenshot_path, mimetype='image/png')
    return jsonify({'error': 'Screenshot not found'}), 404


@app.route('/api/download-report/<format>')
def download_report(format):
    """Download report in specified format"""
    if not assistant:
        return jsonify({'error': 'No test results available'}), 404

    try:
        if format == 'json':
            report_file = Path('reports') / f"test_report_{assistant.test_session_id}.json"
            # Implement JSON export
            return send_file(report_file, mimetype='application/json', as_attachment=True)
        elif format == 'html':
            # Implement HTML export
            return jsonify({'message': 'HTML export coming soon'}), 501
        else:
            return jsonify({'error': 'Unsupported format'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/logs')
def get_logs():
    """Get current execution logs"""
    if assistant:
        return jsonify({'logs': assistant.logs})
    return jsonify({'logs': []})


if __name__ == '__main__':
    # Create required directories
    Path('logs').mkdir(exist_ok=True)
    Path('videos').mkdir(exist_ok=True)
    Path('screenshots').mkdir(exist_ok=True)
    Path('reports').mkdir(exist_ok=True)

    api_key = os.getenv('CLAUDE_API_KEY')
    if not api_key:
        logger.warning("=" * 60)
        logger.warning("[WARNING] CLAUDE_API_KEY not configured in environment")
        logger.warning("Please set CLAUDE_API_KEY in your .env file")
        logger.warning("=" * 60)
    else:
        logger.info("[OK] Claude API key loaded successfully")

    logger.info("=" * 60)
    logger.info("[START] AI Testing Assistant with Enhanced Reporting")
    logger.info("[INFO] Open browser at: http://localhost:5000")
    logger.info("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=5000)
