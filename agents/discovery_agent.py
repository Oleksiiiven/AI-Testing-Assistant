"""
Discovery Agent - Deep website scanning and mapping
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from urllib.parse import urljoin, urlparse
import logging

from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
import anthropic

class DiscoveryAgent:
    """Deeply scans website to build comprehensive site map"""
    
    def __init__(self, claude_api_key: str):
        self.claude_api_key = claude_api_key
        self.client = anthropic.Anthropic(api_key=claude_api_key)
        self.logger = logging.getLogger(__name__)
        
        self.visited_urls: Set[str] = set()
        self.site_map = {
            'pages': [],
            'navigation': [],
            'forms': [],
            'buttons': [],
            'filters': [],
            'uploads': [],
            'tables': [],
            'workflows': [],
            'api_endpoints': []
        }
    
    async def scan_website(self, start_url: str, max_depth: int = 3, 
                          credentials: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Recursively scan website and build detailed map
        
        Args:
            start_url: Starting URL for scanning
            max_depth: Maximum crawl depth
            credentials: Optional login credentials
            
        Returns:
            Comprehensive site map with all discovered elements
        """
        self.logger.info(f"Starting deep scan of {start_url} (max_depth: {max_depth})")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            try:
                # Start with login if credentials provided
                if credentials:
                    await self._handle_authentication(context, credentials, start_url)
                
                # Crawl all pages
                await self._crawl_pages(context, start_url, max_depth)
                
                # Analyze workflows with Claude AI
                await self._analyze_workflows()
                
                # Detect API endpoints
                await self._detect_api_endpoints()
                
                self.logger.info(f"Scan complete. Found {len(self.site_map['pages'])} pages")
                return self.site_map
                
            finally:
                await browser.close()
    
    async def _crawl_pages(self, context, start_url: str, max_depth: int):
        """Crawl pages recursively"""
        to_visit = [(start_url, 0)]
        
        while to_visit:
            url, depth = to_visit.pop(0)
            
            if depth > max_depth or url in self.visited_urls:
                continue
                
            self.visited_urls.add(url)
            self.logger.info(f"Scanning page {url} (depth: {depth})")
            
            try:
                page = await context.new_page()
                await page.goto(url, wait_until='networkidle', timeout=30000)
                
                # Wait for SPAs to load
                await page.wait_for_timeout(5000)
                
                # Extract page information
                page_info = await self._extract_page_info(page, url)
                self.site_map['pages'].append(page_info)
                
                # Find new links to crawl
                if depth < max_depth:
                    new_links = await self._extract_links(page, url)
                    for link in new_links:
                        if link not in self.visited_urls:
                            to_visit.append((link, depth + 1))
                
                await page.close()
                
            except Exception as e:
                self.logger.warning(f"Failed to scan {url}: {str(e)}")
    
    async def _extract_page_info(self, page: Page, url: str) -> Dict[str, Any]:
        """Extract comprehensive page information"""
        try:
            # Get page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Basic page info
            title = await page.title()
            screenshot_path = f"screenshots/page_{len(self.site_map['pages'])}_{int(time.time())}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            
            page_info = {
                'url': url,
                'title': title,
                'screenshot': screenshot_path,
                'elements': [],
                'forms': [],
                'buttons': [],
                'links': [],
                'tables': [],
                'filters': [],
                'uploads': []
            }
            
            # Extract interactive elements
            await self._extract_forms(page, soup, page_info)
            await self._extract_buttons(page, soup, page_info)
            await self._extract_links(page, soup, page_info)
            await self._extract_tables(page, soup, page_info)
            await self._extract_filters(page, soup, page_info)
            await self._extract_uploads(page, soup, page_info)
            
            return page_info
            
        except Exception as e:
            self.logger.error(f"Failed to extract page info for {url}: {str(e)}")
            return {'url': url, 'title': 'Error', 'error': str(e)}
    
    async def _extract_forms(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract all forms and their fields"""
        forms = soup.find_all('form')
        
        for i, form in enumerate(forms):
            form_data = {
                'id': form.get('id', f'form_{i}'),
                'action': form.get('action', ''),
                'method': form.get('method', 'GET'),
                'fields': [],
                'validation': []
            }
            
            # Extract form fields
            inputs = form.find_all(['input', 'select', 'textarea'])
            for input_elem in inputs:
                field_data = {
                    'type': input_elem.get('type', input_elem.name),
                    'name': input_elem.get('name', ''),
                    'id': input_elem.get('id', ''),
                    'placeholder': input_elem.get('placeholder', ''),
                    'required': input_elem.has_attr('required'),
                    'pattern': input_elem.get('pattern', ''),
                    'min': input_elem.get('min', ''),
                    'max': input_elem.get('max', '')
                }
                form_data['fields'].append(field_data)
            
            # Detect validation rules
            form_data['validation'] = await self._detect_form_validation(page, form)
            
            page_info['forms'].append(form_data)
            self.site_map['forms'].append({
                'page_url': page_info['url'],
                **form_data
            })
    
    async def _extract_buttons(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract all buttons and their actions"""
        buttons = soup.find_all(['button', 'input[type="button"]', 'input[type="submit"]'])
        
        for i, button in enumerate(buttons):
            button_data = {
                'text': button.get_text(strip=True) or button.get('value', ''),
                'type': button.get('type', 'button'),
                'id': button.get('id', f'button_{i}'),
                'class': button.get('class', []),
                'onclick': button.get('onclick', ''),
                'selector': await self._generate_selector(button)
            }
            
            page_info['buttons'].append(button_data)
            self.site_map['buttons'].append({
                'page_url': page_info['url'],
                **button_data
            })
    
    async def _extract_links(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract navigation links"""
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href')
            if href and not href.startswith('#') and not href.startswith('javascript:'):
                full_url = urljoin(page.url, href)
                
                link_data = {
                    'text': link.get_text(strip=True),
                    'href': full_url,
                    'selector': await self._generate_selector(link)
                }
                
                page_info['links'].append(link_data)
                self.site_map['navigation'].append({
                    'page_url': page_info['url'],
                    **link_data
                })
    
    async def _extract_tables(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract table information"""
        tables = soup.find_all('table')
        
        for i, table in enumerate(tables):
            headers = []
            thead = table.find('thead')
            if thead:
                headers = [th.get_text(strip=True) for th in thead.find_all('th')]
            
            table_data = {
                'id': table.get('id', f'table_{i}'),
                'headers': headers,
                'sortable': 'sortable' in table.get('class', []),
                'filterable': bool(table.find('input[type="search"]')),
                'pagination': bool(table.find('.pagination'))
            }
            
            page_info['tables'].append(table_data)
            self.site_map['tables'].append({
                'page_url': page_info['url'],
                **table_data
            })
    
    async def _extract_filters(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract filter elements"""
        filters = soup.find_all(['select', 'input[type="checkbox"]', 'input[type="radio"]'])
        
        for filter_elem in filters:
            filter_data = {
                'type': filter_elem.name,
                'name': filter_elem.get('name', ''),
                'id': filter_elem.get('id', ''),
                'options': []
            }
            
            if filter_elem.name == 'select':
                options = filter_elem.find_all('option')
                filter_data['options'] = [
                    {'value': opt.get('value', ''), 'text': opt.get_text(strip=True)}
                    for opt in options
                ]
            
            page_info['filters'].append(filter_data)
            self.site_map['filters'].append({
                'page_url': page_info['url'],
                **filter_data
            })
    
    async def _extract_uploads(self, page: Page, soup: BeautifulSoup, page_info: Dict):
        """Extract file upload inputs"""
        uploads = soup.find_all('input', type='file')
        
        for upload in uploads:
            upload_data = {
                'id': upload.get('id', ''),
                'name': upload.get('name', ''),
                'accept': upload.get('accept', ''),
                'multiple': upload.has_attr('multiple'),
                'selector': await self._generate_selector(upload)
            }
            
            page_info['uploads'].append(upload_data)
            self.site_map['uploads'].append({
                'page_url': page_info['url'],
                **upload_data
            })
    
    async def _detect_form_validation(self, page: Page, form) -> List[str]:
        """Detect form validation rules"""
        validation_rules = []
        
        # Check for HTML5 validation attributes
        inputs = form.find_all('input')
        for input_elem in inputs:
            if input_elem.has_attr('required'):
                validation_rules.append(f"Required field: {input_elem.get('name', 'unnamed')}")
            
            if input_elem.get('type') == 'email':
                validation_rules.append(f"Email validation: {input_elem.get('name', 'unnamed')}")
            
            if input_elem.get('pattern'):
                validation_rules.append(f"Pattern validation: {input_elem.get('name', 'unnamed')} - {input_elem.get('pattern')}")
        
        return validation_rules
    
    async def _generate_selector(self, element) -> str:
        """Generate CSS selector for element"""
        if element.get('id'):
            return f"#{element.get('id')}"
        elif element.get('class'):
            classes = ' '.join(element.get('class'))
            return f".{classes.replace(' ', '.')}"
        else:
            return element.name
    
    async def _analyze_workflows(self):
        """Use Claude AI to identify user workflows"""
        if not self.site_map['pages']:
            return
        
        # Prepare data for Claude analysis
        pages_summary = []
        for page in self.site_map['pages'][:10]:  # Limit to first 10 pages
            pages_summary.append({
                'url': page['url'],
                'title': page['title'],
                'forms_count': len(page.get('forms', [])),
                'buttons_count': len(page.get('buttons', [])),
                'tables_count': len(page.get('tables', []))
            })
        
        prompt = f"""
        Analyze this website structure and identify common user workflows:
        
        Pages: {json.dumps(pages_summary, indent=2)}
        Forms: {len(self.site_map['forms'])}
        Buttons: {len(self.site_map['buttons'])}
        Tables: {len(self.site_map['tables'])}
        
        Identify these workflow types:
        1. Authentication flows (login/register/logout)
        2. CRUD operations (Create, Read, Update, Delete)
        3. Search and filter workflows
        4. Multi-step processes
        5. File upload/download flows
        6. Navigation patterns
        
        Return JSON format with workflow name, description, and steps.
        """
        
        try:
            response = await self._call_claude_with_fallback(prompt)
            workflows = json.loads(response)
            self.site_map['workflows'] = workflows
            self.logger.info(f"Identified {len(workflows)} workflows")
        except Exception as e:
            self.logger.warning(f"Failed to analyze workflows: {str(e)}")
    
    async def _detect_api_endpoints(self):
        """Detect API endpoints from network requests"""
        # This would be implemented by monitoring network requests
        # For now, we'll look for common API patterns in forms
        api_endpoints = []
        
        for form in self.site_map['forms']:
            action = form.get('action', '')
            if action and ('/api/' in action or action.endswith('.json')):
                api_endpoints.append({
                    'url': action,
                    'method': form.get('method', 'POST'),
                    'form_id': form.get('id')
                })
        
        self.site_map['api_endpoints'] = api_endpoints
    
    async def _handle_authentication(self, context, credentials: Dict, start_url: str):
        """Handle login if credentials provided"""
        try:
            page = await context.new_page()
            await page.goto(start_url)
            
            # Look for login form
            login_form = await page.query_selector('form')
            if login_form:
                # Fill login form
                username_field = await page.query_selector('input[type="email"], input[name*="user"], input[name*="login"]')
                password_field = await page.query_selector('input[type="password"]')
                
                if username_field and password_field:
                    await username_field.fill(credentials.get('username', ''))
                    await password_field.fill(credentials.get('password', ''))
                    
                    # Submit form
                    submit_button = await page.query_selector('button[type="submit"], input[type="submit"]')
                    if submit_button:
                        await submit_button.click()
                        await page.wait_for_load_state('networkidle')
            
            await page.close()
            self.logger.info("Authentication completed")
            
        except Exception as e:
            self.logger.warning(f"Authentication failed: {str(e)}")
    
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
                    max_tokens=8192,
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
