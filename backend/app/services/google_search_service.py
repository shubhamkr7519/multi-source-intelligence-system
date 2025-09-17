"""
Enhanced Web Search Service using Google Custom Search API
Provides Perplexity-style search capabilities with intelligent result processing
"""

import os
import requests
import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse, quote_plus
import json
from datetime import datetime, timedelta
import re
from bs4 import BeautifulSoup
import time
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SearchResult:
    """Structured search result"""
    title: str
    url: str
    snippet: str
    content: str = ""
    relevance_score: float = 0.0
    source_type: str = "web"
    published_date: Optional[str] = None
    domain: str = ""
    word_count: int = 0
    financial_relevance: float = 0.0

class GoogleSearchService:
    """Enhanced web search service using Google Custom Search API"""
    
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
        self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        
        # Financial domain preferences for better results
        self.financial_domains = [
            "rbi.org.in", "sebi.gov.in", "nseindia.com", "bseindia.com",
            "moneycontrol.com", "economictimes.indiatimes.com", "livemint.com",
            "business-standard.com", "financialexpress.com", "bloombergquint.com",
            "reuters.com", "bloomberg.com", "wsj.com", "ft.com", "cnbc.com"
        ]
        
        # Content extraction settings
        self.max_content_length = 3000
        self.min_content_length = 100
        self.timeout = 10
        
        # Session for HTTP requests
        self.session = None
        
        if not self.api_key or not self.search_engine_id:
            logger.warning("Google Search API credentials not found. Using fallback search.")
            self.use_fallback = True
        else:
            self.use_fallback = False
            logger.info("✅ Google Custom Search API initialized")
    
    async def search(self, query: str, num_results: int = 10, 
                    include_content: bool = True, 
                    financial_focus: bool = True) -> List[SearchResult]:
        """
        Perform intelligent web search with content extraction
        
        Args:
            query: Search query
            num_results: Number of results to return
            include_content: Whether to extract full content from URLs
            financial_focus: Whether to prioritize financial domains
            
        Returns:
            List of SearchResult objects
        """
        try:
            if self.use_fallback:
                return await self._fallback_search(query, num_results)
            
            # Enhance query for better financial results
            enhanced_query = self._enhance_query(query, financial_focus)
            
            # Perform Google search
            search_results = await self._google_search(enhanced_query, num_results)
            
            if not search_results:
                logger.warning("No search results found")
                return []
            
            # Process and rank results
            processed_results = await self._process_search_results(
                search_results, query, include_content, financial_focus
            )
            
            # Sort by relevance and financial focus
            processed_results.sort(
                key=lambda x: (x.relevance_score + x.financial_relevance), 
                reverse=True
            )
            
            logger.info(f"✅ Found {len(processed_results)} relevant results for: {query}")
            return processed_results[:num_results]
            
        except Exception as e:
            logger.error(f"❌ Error in search: {e}")
            return await self._fallback_search(query, num_results)
    
    async def _google_search(self, query: str, num_results: int) -> List[Dict[str, Any]]:
        """Perform Google Custom Search API request"""
        try:
            params = {
                'key': self.api_key,
                'cx': self.search_engine_id,
                'q': query,
                'num': min(num_results, 10),  # Google API limit
                'safe': 'medium',
                'lr': 'lang_en',  # English results
                'sort': 'date'  # Sort by date for recent results
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('items', [])
                    else:
                        logger.error(f"Google Search API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Google Search API request failed: {e}")
            return []
    
    async def _process_search_results(self, results: List[Dict[str, Any]], 
                                    query: str, include_content: bool,
                                    financial_focus: bool) -> List[SearchResult]:
        """Process and enhance search results"""
        processed_results = []
        
        for result in results:
            try:
                # Extract basic information
                title = result.get('title', '')
                url = result.get('link', '')
                snippet = result.get('snippet', '')
                
                # Create SearchResult object
                search_result = SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    domain=self._extract_domain(url)
                )
                
                # Calculate relevance scores
                search_result.relevance_score = self._calculate_relevance(query, title, snippet)
                search_result.financial_relevance = self._calculate_financial_relevance(
                    title, snippet, search_result.domain
                )
                
                # Extract full content if requested
                if include_content:
                    content = await self._extract_content(url)
                    if content:
                        search_result.content = content
                        search_result.word_count = len(content.split())
                
                # Add published date if available
                if 'pagemap' in result and 'metatags' in result['pagemap']:
                    metatags = result['pagemap']['metatags'][0]
                    search_result.published_date = metatags.get('article:published_time')
                
                processed_results.append(search_result)
                
            except Exception as e:
                logger.error(f"Error processing result {result.get('link', '')}: {e}")
                continue
        
        return processed_results
    
    async def _extract_content(self, url: str) -> str:
        """Extract main content from webpage"""
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_content(html)
                    else:
                        logger.warning(f"Failed to fetch {url}: {response.status}")
                        return ""
                        
        except Exception as e:
            logger.warning(f"Error extracting content from {url}: {e}")
            return ""
    
    def _parse_content(self, html: str) -> str:
        """Parse HTML and extract main content"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Try to find main content
            main_content = (
                soup.find('main') or 
                soup.find('article') or 
                soup.find('div', class_=re.compile(r'content|main|body|post|article'))
            )
            
            if main_content:
                text = main_content.get_text(separator=' ', strip=True)
            else:
                text = soup.get_text(separator=' ', strip=True)
            
            # Clean and limit text
            text = re.sub(r'\s+', ' ', text)
            text = text[:self.max_content_length]
            
            return text if len(text) >= self.min_content_length else ""
            
        except Exception as e:
            logger.error(f"Error parsing HTML: {e}")
            return ""
    
    def _enhance_query(self, query: str, financial_focus: bool) -> str:
        """Enhance search query for better results"""
        enhanced = query
        
        if financial_focus:
            # Add financial context if not present
            financial_terms = ['finance', 'financial', 'banking', 'payments', 'fintech']
            if not any(term in query.lower() for term in financial_terms):
                enhanced = f"{query} finance financial"
        
        # Add site preferences for financial domains
        if financial_focus and len(self.financial_domains) > 0:
            site_restriction = " OR ".join([f"site:{domain}" for domain in self.financial_domains[:3]])
            enhanced = f"({enhanced}) ({site_restriction})"
        
        return enhanced
    
    def _calculate_relevance(self, query: str, title: str, snippet: str) -> float:
        """Calculate relevance score between query and result"""
        query_words = set(query.lower().split())
        title_words = set(title.lower().split())
        snippet_words = set(snippet.lower().split())
        
        # Calculate Jaccard similarity for title and snippet
        title_similarity = len(query_words.intersection(title_words)) / len(query_words.union(title_words)) if query_words.union(title_words) else 0
        snippet_similarity = len(query_words.intersection(snippet_words)) / len(query_words.union(snippet_words)) if query_words.union(snippet_words) else 0
        
        # Weight title more heavily
        return (title_similarity * 0.7) + (snippet_similarity * 0.3)
    
    def _calculate_financial_relevance(self, title: str, snippet: str, domain: str) -> float:
        """Calculate financial relevance score"""
        financial_keywords = [
            'finance', 'financial', 'banking', 'payment', 'fintech', 'upi', 'wallet',
            'transaction', 'investment', 'trading', 'stock', 'mutual fund', 'loan',
            'credit', 'debit', 'account', 'deposit', 'withdrawal', 'settlement',
            'compliance', 'kyc', 'aml', 'rbi', 'sebi', 'regulatory'
        ]
        
        text = f"{title} {snippet}".lower()
        domain_score = 1.0 if domain in self.financial_domains else 0.0
        
        keyword_matches = sum(1 for keyword in financial_keywords if keyword in text)
        keyword_score = min(keyword_matches / 5.0, 1.0)  # Normalize to 0-1
        
        return (domain_score * 0.6) + (keyword_score * 0.4)
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            return urlparse(url).netloc
        except:
            return ""
    
    async def _fallback_search(self, query: str, num_results: int) -> List[SearchResult]:
        """Fallback search when Google API is not available"""
        logger.info("Using fallback search method")
        
        # Use predefined financial sources for demo
        fallback_urls = [
            "https://en.wikipedia.org/wiki/Digital_wallet",
            "https://en.wikipedia.org/wiki/Unified_Payments_Interface",
            "https://en.wikipedia.org/wiki/Mobile_payment",
            "https://en.wikipedia.org/wiki/Financial_technology",
            "https://en.wikipedia.org/wiki/Online_banking"
        ]
        
        results = []
        for url in fallback_urls[:num_results]:
            try:
                content = await self._extract_content(url)
                if content:
                    result = SearchResult(
                        title=f"Financial Information - {self._extract_domain(url)}",
                        url=url,
                        snippet=content[:200] + "...",
                        content=content,
                        relevance_score=0.7,
                        financial_relevance=0.8,
                        domain=self._extract_domain(url),
                        word_count=len(content.split())
                    )
                    results.append(result)
            except Exception as e:
                logger.error(f"Error in fallback search for {url}: {e}")
                continue
        
        return results
    
    async def search_financial_news(self, query: str, days_back: int = 7) -> List[SearchResult]:
        """Search for recent financial news"""
        try:
            # Add time-based query enhancement
            date_filter = f"after:{datetime.now() - timedelta(days=days_back):%Y-%m-%d}"
            news_query = f"{query} {date_filter} news"
            
            return await self.search(news_query, num_results=5, financial_focus=True)
            
        except Exception as e:
            logger.error(f"Error searching financial news: {e}")
            return []
    
    async def search_regulatory_info(self, query: str) -> List[SearchResult]:
        """Search for regulatory and compliance information"""
        try:
            regulatory_query = f"{query} RBI SEBI regulatory compliance guidelines"
            return await self.search(regulatory_query, num_results=5, financial_focus=True)
            
        except Exception as e:
            logger.error(f"Error searching regulatory info: {e}")
            return []
    
    def get_search_summary(self, results: List[SearchResult]) -> Dict[str, Any]:
        """Generate summary of search results"""
        if not results:
            return {"total_results": 0, "summary": "No results found"}
        
        total_results = len(results)
        avg_relevance = sum(r.relevance_score for r in results) / total_results
        avg_financial_relevance = sum(r.financial_relevance for r in results) / total_results
        
        domains = [r.domain for r in results if r.domain]
        unique_domains = len(set(domains))
        
        return {
            "total_results": total_results,
            "avg_relevance": round(avg_relevance, 2),
            "avg_financial_relevance": round(avg_financial_relevance, 2),
            "unique_domains": unique_domains,
            "top_domains": list(set(domains))[:5],
            "summary": f"Found {total_results} results with {unique_domains} unique sources"
        }

# Global instance
google_search_service = GoogleSearchService()
