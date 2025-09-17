"""
Web Scraping Service for Theme Analysis and Content Extraction
Handles web scraping, theme detection, and content analysis
"""

import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
import json
from datetime import datetime
import time


class WebScraperService:
    """Web scraping service for theme analysis and content extraction"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        print("✅ Web Scraper Service initialized")
    
    async def scrape_website(self, url: str) -> Dict[str, Any]:
        """Scrape website and analyze theme"""
        try:
            # Validate URL
            if not self._is_valid_url(url):
                return {
                    "success": False,
                    "error": "Invalid URL format"
                }
            
            # Fetch webpage with longer timeout
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract content
            content = self._extract_content(soup)
            
            # Analyze theme
            theme = self._analyze_theme(soup, content)
            
            # Extract relevant information
            info = self._extract_financial_info(soup, content)
            
            return {
                "success": True,
                "url": url,
                "title": content.get('title', ''),
                "content": content.get('text', ''),
                "theme": theme,
                "financial_info": info,
                "scraped_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Error scraping {url}: {e}")
            return {
                "success": False,
                "error": str(e),
                "url": url
            }
    
    async def search_web(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search the web for relevant information"""
        try:
            # Use reliable sites that are likely to work for demo purposes
            financial_sites = [
                "https://en.wikipedia.org/wiki/Digital_wallet",
                "https://en.wikipedia.org/wiki/Contactless_payment",
                "https://en.wikipedia.org/wiki/Mobile_payment",
                "https://www.example.com",  # Simple test site
                "https://httpbin.org/html"  # Test HTML response
            ]

            results = []
            for site in financial_sites[:max_results]:
                try:
                    print(f"🔍 Attempting to scrape: {site}")
                    result = await self.scrape_website(site)
                    if result["success"] and result.get("content"):
                        # For demo purposes, include all successful scrapes
                        # In production, you'd use proper relevance filtering
                        result["relevance"] = 0.8  # Mock relevance score for demo
                        results.append(result)
                        print(f"✅ Added result from {site} (demo mode - relevance filtering disabled)")
                    else:
                        print(f"❌ Failed to scrape {site}: {result.get('error', 'Unknown error')}")
                except Exception as e:
                    print(f"❌ Error scraping {site}: {e}")
                    continue

            # Sort by relevance
            results.sort(key=lambda x: x.get("relevance", 0), reverse=True)
            print(f"🎯 Found {len(results)} relevant results")
            return results[:max_results]
            
        except Exception as e:
            print(f"❌ Error in web search: {e}")
            return []
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _extract_content(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract main content from webpage"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else ""
        
        # Get main content
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile(r'content|main|body'))
        
        if main_content:
            text = main_content.get_text(separator=' ', strip=True)
        else:
            text = soup.get_text(separator=' ', strip=True)
        
        # Clean up text
        text = re.sub(r'\s+', ' ', text)
        text = text[:5000]  # Limit content length
        
        return {
            "title": title_text,
            "text": text
        }
    
    def _analyze_theme(self, soup: BeautifulSoup, content: Dict[str, str]) -> Dict[str, Any]:
        """Analyze website theme (colors, design elements)"""
        theme = {
            "colors": self._extract_colors(soup),
            "design_style": self._analyze_design_style(soup),
            "layout_type": self._analyze_layout(soup),
            "financial_focus": self._detect_financial_focus(content["text"])
        }
        
        return theme
    
    def _extract_colors(self, soup: BeautifulSoup) -> List[str]:
        """Extract color scheme from CSS and inline styles"""
        colors = set()
        
        # Look for CSS color properties
        style_tags = soup.find_all('style')
        for style in style_tags:
            if style.string:
                # Extract color values from CSS
                color_matches = re.findall(r'color:\s*([^;]+)', style.string)
                colors.update(color_matches)
                
                background_matches = re.findall(r'background-color:\s*([^;]+)', style.string)
                colors.update(background_matches)
        
        # Look for inline styles
        elements_with_style = soup.find_all(attrs={"style": True})
        for element in elements_with_style:
            style = element.get('style', '')
            color_matches = re.findall(r'color:\s*([^;]+)', style)
            colors.update(color_matches)
            
            background_matches = re.findall(r'background-color:\s*([^;]+)', style)
            colors.update(background_matches)
        
        # Clean and filter colors
        clean_colors = []
        for color in colors:
            color = color.strip().lower()
            if color and not color.startswith('var(') and len(color) > 2:
                clean_colors.append(color)
        
        return list(set(clean_colors))[:10]  # Return top 10 unique colors
    
    def _analyze_design_style(self, soup: BeautifulSoup) -> str:
        """Analyze overall design style"""
        # Check for common design frameworks
        if soup.find('link', href=re.compile(r'bootstrap')):
            return "Bootstrap-based"
        elif soup.find('link', href=re.compile(r'tailwind')):
            return "Tailwind CSS"
        elif soup.find('link', href=re.compile(r'material')):
            return "Material Design"
        else:
            return "Custom design"
    
    def _analyze_layout(self, soup: BeautifulSoup) -> str:
        """Analyze layout structure"""
        # Check for common layout patterns
        if soup.find('nav'):
            return "Navigation-based layout"
        elif soup.find('aside'):
            return "Sidebar layout"
        elif soup.find('main') and soup.find('header'):
            return "Header-main layout"
        else:
            return "Simple layout"
    
    def _detect_financial_focus(self, text: str) -> Dict[str, Any]:
        """Detect financial focus areas"""
        financial_keywords = {
            "payments": ["payment", "upi", "wallet", "transaction", "gateway"],
            "banking": ["bank", "account", "deposit", "loan", "credit"],
            "fintech": ["fintech", "digital", "mobile", "app", "platform"],
            "compliance": ["compliance", "regulation", "kyc", "aml", "rbi"],
            "investment": ["investment", "trading", "portfolio", "stocks", "mutual fund"]
        }
        
        text_lower = text.lower()
        focus_areas = {}
        
        for area, keywords in financial_keywords.items():
            count = sum(1 for keyword in keywords if keyword in text_lower)
            if count > 0:
                focus_areas[area] = count
        
        return focus_areas
    
    def _extract_financial_info(self, soup: BeautifulSoup, content: Dict[str, str]) -> Dict[str, Any]:
        """Extract financial-specific information"""
        text = content["text"]
        
        # Look for financial data patterns
        info = {
            "upis_mentioned": re.findall(r'@\w+', text),
            "banks_mentioned": re.findall(r'\b(SBI|HDFC|ICICI|Axis|Kotak|PNB|Bank)\b', text, re.IGNORECASE),
            "amounts_mentioned": re.findall(r'₹[\d,]+|\$\d+|\d+\s*(lakh|crore|thousand)', text, re.IGNORECASE),
            "dates_mentioned": re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text),
            "contact_info": re.findall(r'\b\d{10}\b|\b[\w\.-]+@[\w\.-]+\.\w+\b', text)
        }
        
        return info
    
    def _calculate_relevance(self, query: str, content: str) -> float:
        """Calculate relevance score between query and content"""
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())
        
        if not query_words:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = query_words.intersection(content_words)
        union = query_words.union(content_words)
        
        if not union:
            return 0.0
        
        return len(intersection) / len(union)