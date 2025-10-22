"""
Flow Executor - E2E flow execution engine
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

from playwright.async_api import async_playwright, Browser, Page

class FlowExecutor:
    """E2E flow execution engine for complex user journeys"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.execution_results = []
    
    async def execute_flow(self, flow_definition: Dict, base_url: str, 
                          record_video: bool = True) -> Dict[str, Any]:
        """
        Execute a complete E2E flow
        
        Args:
            flow_definition: Flow definition with steps
            base_url: Base URL for testing
            record_video: Whether to record video
            
        Returns:
            Flow execution results
        """
        flow_name = flow_definition.get('name', 'Unknown Flow')
        self.logger.info(f"Executing flow: {flow_name}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            
            # Create context with video recording
            context_options = {
                'viewport': {'width': 1920, 'height': 1080},
                'record_video_dir': 'test-results/flow-videos' if record_video else None
            }
            
            context = await browser.new_context(**context_options)
            page = await context.new_page()
            
            flow_result = {
                'flow_name': flow_name,
                'flow_id': flow_definition.get('id', ''),
                'status': 'pending',
                'duration': 0,
                'steps_executed': [],
                'steps_failed': [],
                'screenshots': [],
                'video': None,
                'error': None,
                'start_time': datetime.now().isoformat(),
                'end_time': None
            }
            
            start_time = time.time()
            
            try:
                # Execute flow steps
                await self._execute_flow_steps(page, flow_definition, base_url, flow_result)
                
                flow_result['status'] = 'passed'
                self.logger.info(f"✅ Flow completed successfully: {flow_name}")
                
            except Exception as e:
                flow_result['status'] = 'failed'
                flow_result['error'] = str(e)
                self.logger.error(f"❌ Flow failed: {flow_name} - {str(e)}")
                
                # Take error screenshot
                error_screenshot = f"test-results/flow-screenshots/{flow_name}_error_{int(time.time())}.png"
                await page.screenshot(path=error_screenshot, full_page=True)
                flow_result['screenshots'].append(error_screenshot)
            
            finally:
                flow_result['duration'] = int((time.time() - start_time) * 1000)
                flow_result['end_time'] = datetime.now().isoformat()
                
                if record_video:
                    video_path = f"test-results/flow-videos/{flow_name}_{int(time.time())}.webm"
                    await page.video().save_as(video_path)
                    flow_result['video'] = video_path
                
                await context.close()
                await browser.close()
            
            return flow_result
    
    async def _execute_flow_steps(self, page: Page, flow_definition: Dict, 
                                 base_url: str, flow_result: Dict):
        """Execute individual flow steps"""
        steps = flow_definition.get('steps', [])
        
        for i, step in enumerate(steps):
            step_name = step.get('name', f'Step {i+1}')
            step_type = step.get('type', 'action')
            
            self.logger.info(f"Executing step {i+1}: {step_name}")
            
            try:
                # Take screenshot before step
                step_screenshot = f"test-results/flow-screenshots/{flow_definition.get('name', 'flow')}_step_{i+1}_{int(time.time())}.png"
                await page.screenshot(path=step_screenshot, full_page=True)
                flow_result['screenshots'].append(step_screenshot)
                
                # Execute step based on type
                if step_type == 'navigate':
                    await self._execute_navigate_step(page, step, base_url)
                elif step_type == 'click':
                    await self._execute_click_step(page, step)
                elif step_type == 'fill':
                    await self._execute_fill_step(page, step)
                elif step_type == 'upload':
                    await self._execute_upload_step(page, step)
                elif step_type == 'verify':
                    await self._execute_verify_step(page, step)
                elif step_type == 'wait':
                    await self._execute_wait_step(page, step)
                elif step_type == 'hover':
                    await self._execute_hover_step(page, step)
                elif step_type == 'select':
                    await self._execute_select_step(page, step)
                elif step_type == 'scroll':
                    await self._execute_scroll_step(page, step)
                else:
                    await self._execute_generic_step(page, step)
                
                # Record successful step
                flow_result['steps_executed'].append({
                    'step_number': i + 1,
                    'name': step_name,
                    'type': step_type,
                    'status': 'passed',
                    'timestamp': datetime.now().isoformat()
                })
                
            except Exception as e:
                # Record failed step
                flow_result['steps_failed'].append({
                    'step_number': i + 1,
                    'name': step_name,
                    'type': step_type,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
                
                # Take error screenshot
                error_screenshot = f"test-results/flow-screenshots/{flow_definition.get('name', 'flow')}_step_{i+1}_error_{int(time.time())}.png"
                await page.screenshot(path=error_screenshot, full_page=True)
                flow_result['screenshots'].append(error_screenshot)
                
                # If step is critical, fail the entire flow
                if step.get('critical', False):
                    raise Exception(f"Critical step failed: {step_name} - {str(e)}")
                
                self.logger.warning(f"Step failed (non-critical): {step_name} - {str(e)}")
    
    async def _execute_navigate_step(self, page: Page, step: Dict, base_url: str):
        """Execute navigation step"""
        url = step.get('url', '')
        if not url.startswith('http'):
            url = f"{base_url.rstrip('/')}/{url.lstrip('/')}"
        
        await page.goto(url, wait_until='networkidle', timeout=30000)
        await page.wait_for_timeout(2000)  # Wait for dynamic content
    
    async def _execute_click_step(self, page: Page, step: Dict):
        """Execute click step"""
        selector = step.get('selector', '')
        if not selector:
            raise ValueError("Click step requires selector")
        
        await page.click(selector)
        await page.wait_for_timeout(1000)  # Wait for action to complete
    
    async def _execute_fill_step(self, page: Page, step: Dict):
        """Execute form fill step"""
        selector = step.get('selector', '')
        value = step.get('value', '')
        
        if not selector:
            raise ValueError("Fill step requires selector")
        
        await page.fill(selector, value)
        await page.wait_for_timeout(500)
    
    async def _execute_upload_step(self, page: Page, step: Dict):
        """Execute file upload step"""
        selector = step.get('selector', '')
        file_path = step.get('file_path', '')
        
        if not selector or not file_path:
            raise ValueError("Upload step requires selector and file_path")
        
        await page.set_input_files(selector, file_path)
        await page.wait_for_timeout(1000)
    
    async def _execute_verify_step(self, page: Page, step: Dict):
        """Execute verification step"""
        verification_type = step.get('verification_type', 'element_exists')
        selector = step.get('selector', '')
        expected_value = step.get('expected_value', '')
        
        if verification_type == 'element_exists':
            if not await page.query_selector(selector):
                raise Exception(f"Element not found: {selector}")
        
        elif verification_type == 'text_contains':
            element = await page.query_selector(selector)
            if not element:
                raise Exception(f"Element not found: {selector}")
            
            text = await element.text_content()
            if expected_value not in text:
                raise Exception(f"Expected text '{expected_value}' not found in element")
        
        elif verification_type == 'url_contains':
            current_url = page.url
            if expected_value not in current_url:
                raise Exception(f"Expected URL part '{expected_value}' not found in current URL")
        
        elif verification_type == 'count':
            elements = await page.query_selector_all(selector)
            expected_count = int(expected_value)
            if len(elements) != expected_count:
                raise Exception(f"Expected {expected_count} elements, found {len(elements)}")
        
        await page.wait_for_timeout(500)
    
    async def _execute_wait_step(self, page: Page, step: Dict):
        """Execute wait step"""
        wait_time = step.get('wait_time', 1000)  # Default 1 second
        await page.wait_for_timeout(wait_time)
    
    async def _execute_hover_step(self, page: Page, step: Dict):
        """Execute hover step"""
        selector = step.get('selector', '')
        if not selector:
            raise ValueError("Hover step requires selector")
        
        await page.hover(selector)
        await page.wait_for_timeout(500)
    
    async def _execute_select_step(self, page: Page, step: Dict):
        """Execute select dropdown step"""
        selector = step.get('selector', '')
        value = step.get('value', '')
        
        if not selector:
            raise ValueError("Select step requires selector")
        
        await page.select_option(selector, value)
        await page.wait_for_timeout(500)
    
    async def _execute_scroll_step(self, page: Page, step: Dict):
        """Execute scroll step"""
        direction = step.get('direction', 'down')
        amount = step.get('amount', 500)
        
        if direction == 'down':
            await page.evaluate(f"window.scrollBy(0, {amount})")
        elif direction == 'up':
            await page.evaluate(f"window.scrollBy(0, -{amount})")
        elif direction == 'to_element':
            selector = step.get('selector', '')
            if selector:
                await page.scroll_into_view_if_needed(selector)
        
        await page.wait_for_timeout(500)
    
    async def _execute_generic_step(self, page: Page, step: Dict):
        """Execute generic step"""
        action = step.get('action', '')
        
        if action == 'press_key':
            key = step.get('key', 'Enter')
            await page.keyboard.press(key)
        elif action == 'type':
            text = step.get('text', '')
            await page.keyboard.type(text)
        elif action == 'evaluate':
            script = step.get('script', '')
            await page.evaluate(script)
        
        await page.wait_for_timeout(500)
    
    async def execute_multiple_flows(self, flows: List[Dict], base_url: str, 
                                   record_videos: bool = True) -> List[Dict]:
        """Execute multiple flows in sequence"""
        results = []
        
        for flow in flows:
            result = await self.execute_flow(flow, base_url, record_videos)
            results.append(result)
        
        return results
    
    async def execute_flows_parallel(self, flows: List[Dict], base_url: str, 
                                    max_concurrent: int = 3) -> List[Dict]:
        """Execute multiple flows in parallel with concurrency limit"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def execute_with_semaphore(flow):
            async with semaphore:
                return await self.execute_flow(flow, base_url, record_videos=True)
        
        tasks = [execute_with_semaphore(flow) for flow in flows]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return valid results
        valid_results = [r for r in results if not isinstance(r, Exception)]
        return valid_results
    
    def create_flow_from_steps(self, name: str, steps: List[Dict], 
                             description: str = '') -> Dict:
        """Create a flow definition from individual steps"""
        return {
            'id': f"flow_{int(time.time())}",
            'name': name,
            'description': description,
            'created_at': datetime.now().isoformat(),
            'steps': steps
        }
    
    def add_step_to_flow(self, flow: Dict, step: Dict) -> Dict:
        """Add a step to an existing flow"""
        flow['steps'].append(step)
        flow['updated_at'] = datetime.now().isoformat()
        return flow
    
    def validate_flow(self, flow: Dict) -> List[str]:
        """Validate flow definition and return any errors"""
        errors = []
        
        if not flow.get('name'):
            errors.append("Flow must have a name")
        
        if not flow.get('steps'):
            errors.append("Flow must have at least one step")
        
        for i, step in enumerate(flow.get('steps', [])):
            step_errors = self._validate_step(step, i + 1)
            errors.extend(step_errors)
        
        return errors
    
    def _validate_step(self, step: Dict, step_number: int) -> List[str]:
        """Validate individual step"""
        errors = []
        
        if not step.get('type'):
            errors.append(f"Step {step_number} must have a type")
        
        step_type = step.get('type', '')
        
        if step_type in ['click', 'hover', 'verify'] and not step.get('selector'):
            errors.append(f"Step {step_number} ({step_type}) requires a selector")
        
        if step_type == 'fill' and (not step.get('selector') or not step.get('value')):
            errors.append(f"Step {step_number} (fill) requires selector and value")
        
        if step_type == 'upload' and (not step.get('selector') or not step.get('file_path')):
            errors.append(f"Step {step_number} (upload) requires selector and file_path")
        
        if step_type == 'navigate' and not step.get('url'):
            errors.append(f"Step {step_number} (navigate) requires a URL")
        
        return errors
