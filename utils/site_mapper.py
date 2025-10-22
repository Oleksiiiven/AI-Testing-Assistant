"""
Site Mapper - Website structure analyzer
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

class SiteMapper:
    """Advanced website structure analyzer"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.visited_urls: Set[str] = set()
        self.site_structure = {
            'pages': [],
            'relationships': [],
            'navigation_hierarchy': [],
            'form_flows': [],
            'user_journeys': []
        }
    
    async def analyze_site_structure(self, start_url: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Analyze complete website structure and relationships
        
        Args:
            start_url: Starting URL for analysis
            max_depth: Maximum crawl depth
            
        Returns:
            Comprehensive site structure analysis
        """
        self.logger.info(f"Analyzing site structure for {start_url}")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            
            try:
                # Phase 1: Basic crawling
                await self._crawl_site_structure(context, start_url, max_depth)
                
                # Phase 2: Analyze relationships
                await self._analyze_page_relationships()
                
                # Phase 3: Build navigation hierarchy
                await self._build_navigation_hierarchy()
                
                # Phase 4: Identify form flows
                await self._identify_form_flows()
                
                # Phase 5: Map user journeys
                await self._map_user_journeys()
                
                self.logger.info(f"Site structure analysis complete. Found {len(self.site_structure['pages'])} pages")
                return self.site_structure
                
            finally:
                await browser.close()
    
    async def _crawl_site_structure(self, context, start_url: str, max_depth: int):
        """Crawl website and build basic structure"""
        to_visit = [(start_url, 0, None)]  # (url, depth, parent_url)
        
        while to_visit:
            url, depth, parent_url = to_visit.pop(0)
            
            if depth > max_depth or url in self.visited_urls:
                continue
                
            self.visited_urls.add(url)
            self.logger.info(f"Analyzing page {url} (depth: {depth})")
            
            try:
                page = await context.new_page()
                await page.goto(url, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(3000)  # Wait for dynamic content
                
                # Extract page information
                page_info = await self._extract_page_structure(page, url, depth)
                self.site_structure['pages'].append(page_info)
                
                # Record relationship
                if parent_url:
                    self.site_structure['relationships'].append({
                        'from': parent_url,
                        'to': url,
                        'depth': depth,
                        'type': 'navigation'
                    })
                
                # Find new links to crawl
                if depth < max_depth:
                    new_links = await self._extract_navigation_links(page, url)
                    for link in new_links:
                        if link not in self.visited_urls:
                            to_visit.append((link, depth + 1, url))
                
                await page.close()
                
            except Exception as e:
                self.logger.warning(f"Failed to analyze {url}: {str(e)}")
    
    async def _extract_page_structure(self, page: Page, url: str, depth: int) -> Dict[str, Any]:
        """Extract detailed page structure information"""
        try:
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Basic page info
            title = await page.title()
            
            page_info = {
                'url': url,
                'title': title,
                'depth': depth,
                'timestamp': datetime.now().isoformat(),
                'navigation_elements': [],
                'forms': [],
                'interactive_elements': [],
                'content_sections': [],
                'metadata': {}
            }
            
            # Extract navigation elements
            nav_elements = await self._extract_navigation_elements(soup)
            page_info['navigation_elements'] = nav_elements
            
            # Extract forms
            forms = await self._extract_forms(soup)
            page_info['forms'] = forms
            
            # Extract interactive elements
            interactive = await self._extract_interactive_elements(soup)
            page_info['interactive_elements'] = interactive
            
            # Extract content sections
            sections = await self._extract_content_sections(soup)
            page_info['content_sections'] = sections
            
            # Extract metadata
            metadata = await self._extract_page_metadata(soup)
            page_info['metadata'] = metadata
            
            return page_info
            
        except Exception as e:
            self.logger.error(f"Failed to extract page structure for {url}: {str(e)}")
            return {'url': url, 'title': 'Error', 'error': str(e)}
    
    async def _extract_navigation_elements(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract navigation elements and their hierarchy"""
        nav_elements = []
        
        # Find main navigation
        nav_selectors = ['nav', '.navigation', '.nav', '.menu', '.navbar']
        
        for selector in nav_selectors:
            nav = soup.select_one(selector)
            if nav:
                links = nav.find_all('a', href=True)
                for link in links:
                    nav_elements.append({
                        'text': link.get_text(strip=True),
                        'href': link.get('href'),
                        'level': self._determine_nav_level(link),
                        'parent': self._find_parent_nav_item(link)
                    })
        
        return nav_elements
    
    async def _extract_forms(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract form information and relationships"""
        forms = []
        
        for form in soup.find_all('form'):
            form_data = {
                'id': form.get('id', ''),
                'action': form.get('action', ''),
                'method': form.get('method', 'GET'),
                'fields': [],
                'submit_buttons': [],
                'validation_rules': []
            }
            
            # Extract form fields
            for field in form.find_all(['input', 'select', 'textarea']):
                field_data = {
                    'type': field.get('type', field.name),
                    'name': field.get('name', ''),
                    'id': field.get('id', ''),
                    'required': field.has_attr('required'),
                    'placeholder': field.get('placeholder', ''),
                    'validation': self._extract_field_validation(field)
                }
                form_data['fields'].append(field_data)
            
            # Extract submit buttons
            submit_buttons = form.find_all(['button[type="submit"]', 'input[type="submit"]'])
            for button in submit_buttons:
                form_data['submit_buttons'].append({
                    'text': button.get_text(strip=True) or button.get('value', ''),
                    'type': button.get('type', 'button')
                })
            
            forms.append(form_data)
        
        return forms
    
    async def _extract_interactive_elements(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract interactive elements like buttons, dropdowns, etc."""
        interactive = []
        
        # Buttons
        buttons = soup.find_all('button')
        for button in buttons:
            interactive.append({
                'type': 'button',
                'text': button.get_text(strip=True),
                'id': button.get('id', ''),
                'class': button.get('class', []),
                'onclick': button.get('onclick', ''),
                'data_attributes': self._extract_data_attributes(button)
            })
        
        # Dropdowns/Selects
        selects = soup.find_all('select')
        for select in selects:
            options = [{'value': opt.get('value', ''), 'text': opt.get_text(strip=True)} 
                      for opt in select.find_all('option')]
            interactive.append({
                'type': 'select',
                'name': select.get('name', ''),
                'id': select.get('id', ''),
                'options': options,
                'multiple': select.has_attr('multiple')
            })
        
        # Modals/Dialogs
        modals = soup.find_all(['[role="dialog"]', '.modal', '.dialog'])
        for modal in modals:
            interactive.append({
                'type': 'modal',
                'id': modal.get('id', ''),
                'class': modal.get('class', []),
                'trigger': self._find_modal_trigger(modal)
            })
        
        return interactive
    
    async def _extract_content_sections(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract content sections and their hierarchy"""
        sections = []
        
        # Main content areas
        content_selectors = ['main', '.content', '.main-content', 'article', 'section']
        
        for selector in content_selectors:
            elements = soup.select(selector)
            for element in elements:
                sections.append({
                    'type': 'content',
                    'tag': element.name,
                    'class': element.get('class', []),
                    'id': element.get('id', ''),
                    'heading': self._extract_section_heading(element),
                    'content_length': len(element.get_text(strip=True))
                })
        
        return sections
    
    async def _extract_page_metadata(self, soup: BeautifulSoup) -> Dict:
        """Extract page metadata and SEO information"""
        metadata = {}
        
        # Title
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.get_text(strip=True)
        
        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            metadata['description'] = meta_desc.get('content', '')
        
        # Meta keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords:
            metadata['keywords'] = meta_keywords.get('content', '')
        
        # Language
        html_tag = soup.find('html')
        if html_tag:
            metadata['language'] = html_tag.get('lang', '')
        
        # Viewport
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if viewport:
            metadata['viewport'] = viewport.get('content', '')
        
        return metadata
    
    def _determine_nav_level(self, link) -> int:
        """Determine navigation level based on element hierarchy"""
        level = 0
        parent = link.parent
        while parent:
            if parent.name in ['ul', 'ol']:
                level += 1
            parent = parent.parent
        return level
    
    def _find_parent_nav_item(self, link) -> Optional[str]:
        """Find parent navigation item"""
        parent = link.parent
        while parent:
            if parent.name == 'li':
                parent_link = parent.find('a')
                if parent_link:
                    return parent_link.get_text(strip=True)
            parent = parent.parent
        return None
    
    def _extract_field_validation(self, field) -> List[str]:
        """Extract validation rules from form field"""
        validation = []
        
        if field.has_attr('required'):
            validation.append('required')
        if field.get('type') == 'email':
            validation.append('email')
        if field.get('pattern'):
            validation.append(f"pattern:{field.get('pattern')}")
        if field.get('min'):
            validation.append(f"min:{field.get('min')}")
        if field.get('max'):
            validation.append(f"max:{field.get('max')}")
        
        return validation
    
    def _extract_data_attributes(self, element) -> Dict[str, str]:
        """Extract data attributes from element"""
        data_attrs = {}
        for attr, value in element.attrs.items():
            if attr.startswith('data-'):
                data_attrs[attr] = value
        return data_attrs
    
    def _find_modal_trigger(self, modal) -> Optional[str]:
        """Find element that triggers the modal"""
        modal_id = modal.get('id')
        if modal_id:
            # Look for elements with data-target or aria-controls
            trigger = modal.find_parent().find(attrs={'data-target': f'#{modal_id}'})
            if not trigger:
                trigger = modal.find_parent().find(attrs={'aria-controls': modal_id})
            if trigger:
                return trigger.get_text(strip=True)
        return None
    
    def _extract_section_heading(self, element) -> Optional[str]:
        """Extract heading from content section"""
        heading = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if heading:
            return heading.get_text(strip=True)
        return None
    
    async def _extract_navigation_links(self, page: Page, current_url: str) -> List[str]:
        """Extract navigation links from page"""
        links = []
        
        # Get all internal links
        link_elements = await page.query_selector_all('a[href]')
        
        for element in link_elements:
            href = await element.get_attribute('href')
            if href:
                full_url = urljoin(current_url, href)
                if self._is_internal_link(full_url, current_url):
                    links.append(full_url)
        
        return list(set(links))  # Remove duplicates
    
    def _is_internal_link(self, link_url: str, current_url: str) -> bool:
        """Check if link is internal to the same domain"""
        try:
            link_domain = urlparse(link_url).netloc
            current_domain = urlparse(current_url).netloc
            return link_domain == current_domain or link_domain == ''
        except:
            return False
    
    async def _analyze_page_relationships(self):
        """Analyze relationships between pages"""
        # This would implement relationship analysis logic
        # For now, we'll use the basic relationships collected during crawling
        pass
    
    async def _build_navigation_hierarchy(self):
        """Build navigation hierarchy from collected data"""
        hierarchy = []
        
        # Group pages by depth
        pages_by_depth = {}
        for page in self.site_structure['pages']:
            depth = page.get('depth', 0)
            if depth not in pages_by_depth:
                pages_by_depth[depth] = []
            pages_by_depth[depth].append(page)
        
        # Build hierarchy
        for depth in sorted(pages_by_depth.keys()):
            level_pages = pages_by_depth[depth]
            hierarchy.append({
                'level': depth,
                'pages': level_pages
            })
        
        self.site_structure['navigation_hierarchy'] = hierarchy
    
    async def _identify_form_flows(self):
        """Identify form submission flows"""
        form_flows = []
        
        for page in self.site_structure['pages']:
            for form in page.get('forms', []):
                if form.get('action'):
                    form_flows.append({
                        'source_page': page['url'],
                        'form_id': form.get('id', ''),
                        'action': form.get('action', ''),
                        'method': form.get('method', 'GET'),
                        'fields': form.get('fields', [])
                    })
        
        self.site_structure['form_flows'] = form_flows
    
    async def _map_user_journeys(self):
        """Map common user journeys through the site"""
        journeys = []
        
        # Identify potential user journeys based on page types and forms
        for page in self.site_structure['pages']:
            page_type = self._classify_page_type(page)
            
            if page_type == 'landing':
                journeys.append({
                    'name': 'Homepage to Product',
                    'start': page['url'],
                    'type': 'marketing'
                })
            elif page_type == 'form':
                journeys.append({
                    'name': 'Form Submission Flow',
                    'start': page['url'],
                    'type': 'conversion'
                })
            elif page_type == 'dashboard':
                journeys.append({
                    'name': 'User Dashboard Access',
                    'start': page['url'],
                    'type': 'user_management'
                })
        
        self.site_structure['user_journeys'] = journeys
    
    def _classify_page_type(self, page: Dict) -> str:
        """Classify page type based on content and structure"""
        url = page.get('url', '').lower()
        title = page.get('title', '').lower()
        
        if any(keyword in url for keyword in ['login', 'signin', 'auth']):
            return 'authentication'
        elif any(keyword in url for keyword in ['dashboard', 'admin', 'panel']):
            return 'dashboard'
        elif any(keyword in url for keyword in ['form', 'submit', 'contact']):
            return 'form'
        elif any(keyword in url for keyword in ['product', 'item', 'detail']):
            return 'product'
        elif any(keyword in url for keyword in ['search', 'filter', 'list']):
            return 'search'
        elif url.endswith('/') or 'home' in url or 'index' in url:
            return 'landing'
        else:
            return 'content'
