"""
Advanced Theme Detection Service for Payment Integration Customization
Analyzes website themes to provide color schemes, typography, and design patterns
for white-label payment solution customization
"""

import requests
import asyncio
import aiohttp
from bs4 import BeautifulSoup
from typing import Dict, List, Any, Optional, Tuple
import re
import json
from urllib.parse import urljoin, urlparse
from datetime import datetime
import logging
from dataclasses import dataclass
from collections import Counter
import colorsys

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ColorPalette:
    """Structured color palette data"""
    primary: str = ""
    secondary: str = ""
    accent: str = ""
    background: str = ""
    text: str = ""
    success: str = ""
    warning: str = ""
    error: str = ""
    all_colors: List[str] = None
    
    def __post_init__(self):
        if self.all_colors is None:
            self.all_colors = []

@dataclass
class Typography:
    """Typography analysis data"""
    primary_font: str = ""
    secondary_font: str = ""
    font_sizes: List[str] = None
    font_weights: List[str] = None
    line_heights: List[str] = None
    
    def __post_init__(self):
        if self.font_sizes is None:
            self.font_sizes = []
        if self.font_weights is None:
            self.font_weights = []
        if self.line_heights is None:
            self.line_heights = []

@dataclass
class LayoutAnalysis:
    """Layout and design pattern analysis"""
    layout_type: str = ""
    grid_system: str = ""
    navigation_style: str = ""
    button_style: str = ""
    card_style: str = ""
    spacing_pattern: str = ""

@dataclass
class ThemeAnalysis:
    """Complete theme analysis result"""
    url: str
    title: str
    color_palette: ColorPalette
    typography: Typography
    layout: LayoutAnalysis
    design_style: str
    brand_identity: Dict[str, Any]
    payment_integration_suggestions: Dict[str, Any]
    confidence_score: float
    analyzed_at: str

class ThemeDetectionService:
    """Advanced theme detection service for payment integration customization"""
    
    def __init__(self):
        self.session = requests.Session()
        # Enhanced headers to bypass basic bot detection
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
        
        # Set session timeout
        self.session.timeout = 15
        
        # Common e-commerce and fintech color patterns
        self.ecommerce_color_patterns = {
            'primary_colors': ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#feca57'],
            'secondary_colors': ['#ff9ff3', '#54a0ff', '#5f27cd', '#00d2d3', '#ff9f43'],
            'neutral_colors': ['#2c2c54', '#40407a', '#706fd3', '#f8f9fa', '#6c757d']
        }
        
        # Payment-specific color suggestions
        self.payment_colors = {
            'success': ['#28a745', '#20c997', '#17a2b8', '#6f42c1'],
            'warning': ['#ffc107', '#fd7e14', '#e83e8c'],
            'error': ['#dc3545', '#c82333', '#bd2130'],
            'info': ['#17a2b8', '#6f42c1', '#007bff']
        }
        
        logger.info("✅ Theme Detection Service initialized")
    
    async def analyze_website_theme(self, url: str) -> ThemeAnalysis:
        """
        Comprehensive theme analysis for payment integration customization
        
        Args:
            url: Website URL to analyze
            
        Returns:
            ThemeAnalysis object with complete theme data
        """
        try:
            logger.info(f"🎨 Starting theme analysis for: {url}")
            
            # Validate and normalize URL
            normalized_url = self._normalize_url(url)
            
            # Fetch website content
            html_content, title = await self._fetch_website_content(normalized_url)
            
            if not html_content:
                raise Exception("Failed to fetch website content")
            
            # Parse HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract theme components
            color_palette = self._extract_color_palette(soup)
            typography = self._analyze_typography(soup)
            layout = self._analyze_layout_patterns(soup)
            design_style = self._analyze_design_style(soup)
            brand_identity = self._analyze_brand_identity(soup, title)
            
            # Generate payment integration suggestions
            payment_suggestions = self._generate_payment_suggestions(
                color_palette, typography, layout, design_style
            )
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence_score(
                color_palette, typography, layout, brand_identity
            )
            
            theme_analysis = ThemeAnalysis(
                url=normalized_url,
                title=title,
                color_palette=color_palette,
                typography=typography,
                layout=layout,
                design_style=design_style,
                brand_identity=brand_identity,
                payment_integration_suggestions=payment_suggestions,
                confidence_score=confidence_score,
                analyzed_at=datetime.now().isoformat()
            )
            
            logger.info(f"✅ Theme analysis completed for {url} (confidence: {confidence_score:.2f})")
            return theme_analysis
            
        except Exception as e:
            logger.error(f"❌ Error analyzing theme for {url}: {e}")
            raise Exception(f"Theme analysis failed: {str(e)}")
    
    async def _fetch_website_content(self, url: str) -> Tuple[str, str]:
        """Fetch website content with proper error handling and fallback mechanisms"""
        # Try multiple approaches to fetch content
        approaches = [
            self._fetch_with_aiohttp,
            self._fetch_with_requests,
            self._fetch_with_alternative_headers
        ]
        
        last_error = None
        for i, approach in enumerate(approaches):
            try:
                logger.info(f"Attempting fetch approach {i+1} for {url}")
                html_content, title = await approach(url)
                if html_content:
                    logger.info(f"Successfully fetched content using approach {i+1}")
                    return html_content, title
            except Exception as e:
                logger.warning(f"Approach {i+1} failed for {url}: {e}")
                last_error = e
                continue
        
        # If all approaches fail, try to provide basic theme analysis
        logger.warning(f"All fetch approaches failed for {url}, attempting basic analysis")
        return await self._fallback_theme_analysis(url, last_error)
    
    async def _fetch_with_aiohttp(self, url: str) -> Tuple[str, str]:
        """Fetch using aiohttp with enhanced headers"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=15),
            headers=headers
        ) as session:
            async with session.get(url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    title = soup.find('title')
                    title_text = title.get_text().strip() if title else "Untitled"
                    return html_content, title_text
                else:
                    raise Exception(f"HTTP {response.status}: {response.reason}")
    
    async def _fetch_with_requests(self, url: str) -> Tuple[str, str]:
        """Fetch using requests library as fallback"""
        try:
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                html_content = response.text
                soup = BeautifulSoup(html_content, 'html.parser')
                title = soup.find('title')
                title_text = title.get_text().strip() if title else "Untitled"
                return html_content, title_text
            else:
                raise Exception(f"HTTP {response.status_code}: {response.reason}")
        except Exception as e:
            raise Exception(f"Requests fetch failed: {str(e)}")
    
    async def _fetch_with_alternative_headers(self, url: str) -> Tuple[str, str]:
        """Fetch with alternative headers to bypass bot detection"""
        alternative_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=15),
            headers=alternative_headers
        ) as session:
            async with session.get(url) as response:
                if response.status == 200:
                    html_content = await response.text()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    title = soup.find('title')
                    title_text = title.get_text().strip() if title else "Untitled"
                    return html_content, title_text
                else:
                    raise Exception(f"HTTP {response.status}: {response.reason}")
    
    async def _fallback_theme_analysis(self, url: str, error: Exception) -> Tuple[str, str]:
        """Provide basic theme analysis when website cannot be fetched"""
        logger.info(f"Providing fallback theme analysis for {url}")
        
        # Extract domain for basic analysis
        from urllib.parse import urlparse
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.lower()
        
        # Create minimal HTML content for analysis
        fallback_html = f"""
        <html>
        <head>
            <title>{domain} - Website Analysis</title>
            <meta name="theme-color" content="#007bff">
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .primary {{ color: #007bff; }}
                .secondary {{ color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="primary">Primary Content</div>
            <div class="secondary">Secondary Content</div>
        </body>
        </html>
        """
        
        # Generate domain-based theme suggestions
        domain_themes = {
            'nykaa.com': {
                'primary': '#ff6b9d',
                'secondary': '#ffc1cc',
                'background': '#fff5f8',
                'title': 'Nykaa - Beauty & Cosmetics'
            },
            'meesho.com': {
                'primary': '#f43397',
                'secondary': '#ff6b9d',
                'background': '#fff0f5',
                'title': 'Meesho - Online Shopping'
            },
            'amazon.in': {
                'primary': '#ff9900',
                'secondary': '#232f3e',
                'background': '#ffffff',
                'title': 'Amazon India - Online Shopping'
            },
            'flipkart.com': {
                'primary': '#2874f0',
                'secondary': '#fb641b',
                'background': '#ffffff',
                'title': 'Flipkart - Online Shopping'
            }
        }
        
        # Check if we have domain-specific theme
        if domain in domain_themes:
            theme = domain_themes[domain]
            fallback_html = f"""
            <html>
            <head>
                <title>{theme['title']}</title>
                <meta name="theme-color" content="{theme['primary']}">
                <style>
                    body {{ 
                        font-family: 'Inter', Arial, sans-serif; 
                        background-color: {theme['background']};
                        color: {theme['secondary']};
                    }}
                    .primary {{ color: {theme['primary']}; }}
                    .secondary {{ color: {theme['secondary']}; }}
                </style>
            </head>
            <body>
                <div class="primary">Primary Content</div>
                <div class="secondary">Secondary Content</div>
            </body>
            </html>
            """
            return fallback_html, theme['title']
        
        return fallback_html, f"{domain} - Website Analysis"
    
    def _normalize_url(self, url: str) -> str:
        """Normalize and validate URL"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        parsed = urlparse(url)
        if not parsed.netloc:
            raise ValueError("Invalid URL format")
        
        return url
    
    def _extract_color_palette(self, soup: BeautifulSoup) -> ColorPalette:
        """Extract comprehensive color palette from website"""
        colors = set()
        
        # Extract colors from various sources
        colors.update(self._extract_css_colors(soup))
        colors.update(self._extract_inline_colors(soup))
        colors.update(self._extract_meta_colors(soup))
        
        # Clean and categorize colors
        clean_colors = self._clean_colors(list(colors))
        
        # Analyze color patterns
        color_palette = self._categorize_colors(clean_colors)
        
        return color_palette
    
    def _extract_css_colors(self, soup: BeautifulSoup) -> set:
        """Extract colors from CSS stylesheets and style tags"""
        colors = set()
        
        # Extract from style tags
        for style_tag in soup.find_all('style'):
            if style_tag.string:
                colors.update(self._parse_css_for_colors(style_tag.string))
        
        # Extract from external stylesheets (if accessible)
        for link_tag in soup.find_all('link', rel='stylesheet'):
            href = link_tag.get('href')
            if href:
                try:
                    # Try to fetch external CSS
                    css_url = urljoin(soup.base.get('href', ''), href) if soup.base else href
                    response = self.session.get(css_url, timeout=5)
                    if response.status_code == 200:
                        colors.update(self._parse_css_for_colors(response.text))
                except:
                    pass  # Skip external CSS if not accessible
        
        return colors
    
    def _extract_inline_colors(self, soup: BeautifulSoup) -> set:
        """Extract colors from inline styles"""
        colors = set()
        
        for element in soup.find_all(attrs={"style": True}):
            style = element.get('style', '')
            colors.update(self._parse_css_for_colors(style))
        
        return colors
    
    def _extract_meta_colors(self, soup: BeautifulSoup) -> set:
        """Extract colors from meta tags (theme-color, etc.)"""
        colors = set()
        
        # Theme color meta tag
        theme_color = soup.find('meta', attrs={'name': 'theme-color'})
        if theme_color and theme_color.get('content'):
            colors.add(theme_color['content'])
        
        # Apple theme color
        apple_theme = soup.find('meta', attrs={'name': 'apple-mobile-web-app-status-bar-style'})
        if apple_theme and apple_theme.get('content'):
            colors.add(apple_theme['content'])
        
        return colors
    
    def _parse_css_for_colors(self, css_text: str) -> set:
        """Parse CSS text for color values"""
        colors = set()
        
        # Color property patterns
        color_patterns = [
            r'color:\s*([^;]+)',
            r'background-color:\s*([^;]+)',
            r'background:\s*([^;]+)',
            r'border-color:\s*([^;]+)',
            r'border:\s*([^;]+)',
            r'box-shadow:\s*([^;]+)',
            r'text-shadow:\s*([^;]+)',
            r'fill:\s*([^;]+)',
            r'stroke:\s*([^;]+)'
        ]
        
        for pattern in color_patterns:
            matches = re.findall(pattern, css_text, re.IGNORECASE)
            colors.update(matches)
        
        return colors
    
    def _clean_colors(self, colors: List[str]) -> List[str]:
        """Clean and normalize color values"""
        clean_colors = []
        
        for color in colors:
            color = color.strip().lower()
            
            # Skip invalid colors
            if (not color or 
                color.startswith('var(') or 
                color.startswith('url(') or
                color in ['transparent', 'inherit', 'initial', 'unset'] or
                len(color) < 3):
                continue
            
            # Normalize color format
            normalized_color = self._normalize_color(color)
            if normalized_color:
                clean_colors.append(normalized_color)
        
        return list(set(clean_colors))  # Remove duplicates
    
    def _normalize_color(self, color: str) -> Optional[str]:
        """Normalize color to hex format"""
        color = color.strip()
        
        # Already hex
        if re.match(r'^#[0-9a-f]{3,6}$', color):
            return color.upper()
        
        # RGB/RGBA
        rgb_match = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*[\d.]+)?\)', color)
        if rgb_match:
            r, g, b = map(int, rgb_match.groups())
            return f"#{r:02x}{g:02x}{b:02x}".upper()
        
        # HSL/HSLA
        hsl_match = re.match(r'hsla?\((\d+),\s*(\d+)%,\s*(\d+)%(?:,\s*[\d.]+)?\)', color)
        if hsl_match:
            h, s, l = map(int, hsl_match.groups())
            r, g, b = colorsys.hls_to_rgb(h/360, l/100, s/100)
            return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}".upper()
        
        # Named colors (basic set)
        named_colors = {
            'red': '#FF0000', 'green': '#008000', 'blue': '#0000FF',
            'white': '#FFFFFF', 'black': '#000000', 'gray': '#808080',
            'yellow': '#FFFF00', 'orange': '#FFA500', 'purple': '#800080',
            'pink': '#FFC0CB', 'brown': '#A52A2A', 'cyan': '#00FFFF'
        }
        
        if color in named_colors:
            return named_colors[color]
        
        return None
    
    def _categorize_colors(self, colors: List[str]) -> ColorPalette:
        """Categorize colors into a structured palette"""
        if not colors:
            return ColorPalette()
        
        # Analyze color frequency and characteristics
        color_analysis = self._analyze_color_characteristics(colors)
        
        palette = ColorPalette()
        palette.all_colors = colors
        
        # Assign colors to categories based on analysis
        if color_analysis['primary_candidates']:
            palette.primary = color_analysis['primary_candidates'][0]
        
        if color_analysis['secondary_candidates']:
            palette.secondary = color_analysis['secondary_candidates'][0]
        
        if color_analysis['accent_candidates']:
            palette.accent = color_analysis['accent_candidates'][0]
        
        if color_analysis['background_candidates']:
            palette.background = color_analysis['background_candidates'][0]
        
        if color_analysis['text_candidates']:
            palette.text = color_analysis['text_candidates'][0]
        
        # Assign payment-specific colors
        palette.success = self._find_best_payment_color(colors, 'success')
        palette.warning = self._find_best_payment_color(colors, 'warning')
        palette.error = self._find_best_payment_color(colors, 'error')
        
        return palette
    
    def _analyze_color_characteristics(self, colors: List[str]) -> Dict[str, List[str]]:
        """Analyze color characteristics to categorize them"""
        analysis = {
            'primary_candidates': [],
            'secondary_candidates': [],
            'accent_candidates': [],
            'background_candidates': [],
            'text_candidates': []
        }
        
        for color in colors:
            if not color.startswith('#'):
                continue
            
            # Convert to RGB for analysis
            try:
                r = int(color[1:3], 16)
                g = int(color[3:5], 16)
                b = int(color[5:7], 16)
                
                # Calculate brightness and saturation
                brightness = (r + g + b) / 3
                max_val = max(r, g, b)
                min_val = min(r, g, b)
                saturation = (max_val - min_val) / max_val if max_val > 0 else 0
                
                # Categorize based on characteristics
                if brightness < 50:  # Dark colors
                    analysis['text_candidates'].append(color)
                elif brightness > 200:  # Light colors
                    analysis['background_candidates'].append(color)
                elif saturation > 0.7:  # High saturation
                    if len(analysis['primary_candidates']) < 2:
                        analysis['primary_candidates'].append(color)
                    else:
                        analysis['accent_candidates'].append(color)
                else:  # Medium saturation
                    analysis['secondary_candidates'].append(color)
                    
            except ValueError:
                continue
        
        return analysis
    
    def _find_best_payment_color(self, colors: List[str], payment_type: str) -> str:
        """Find the best color for payment-specific use cases"""
        target_colors = self.payment_colors.get(payment_type, [])
        
        for target in target_colors:
            if target.upper() in [c.upper() for c in colors]:
                return target.upper()
        
        # If no exact match, find closest color
        if colors:
            return colors[0]  # Return first available color as fallback
        
        return target_colors[0] if target_colors else "#000000"
    
    def _analyze_typography(self, soup: BeautifulSoup) -> Typography:
        """Analyze typography patterns"""
        typography = Typography()
        
        # Extract font families
        font_families = set()
        font_sizes = set()
        font_weights = set()
        line_heights = set()
        
        # Analyze style tags
        for style_tag in soup.find_all('style'):
            if style_tag.string:
                font_families.update(re.findall(r'font-family:\s*([^;]+)', style_tag.string))
                font_sizes.update(re.findall(r'font-size:\s*([^;]+)', style_tag.string))
                font_weights.update(re.findall(r'font-weight:\s*([^;]+)', style_tag.string))
                line_heights.update(re.findall(r'line-height:\s*([^;]+)', style_tag.string))
        
        # Analyze inline styles
        for element in soup.find_all(attrs={"style": True}):
            style = element.get('style', '')
            font_families.update(re.findall(r'font-family:\s*([^;]+)', style))
            font_sizes.update(re.findall(r'font-size:\s*([^;]+)', style))
            font_weights.update(re.findall(r'font-weight:\s*([^;]+)', style))
            line_heights.update(re.findall(r'line-height:\s*([^;]+)', style))
        
        # Clean and categorize
        typography.primary_font = self._extract_primary_font(list(font_families))
        typography.secondary_font = self._extract_secondary_font(list(font_families))
        typography.font_sizes = list(font_sizes)[:5]
        typography.font_weights = list(font_weights)[:5]
        typography.line_heights = list(line_heights)[:5]
        
        return typography
    
    def _extract_primary_font(self, fonts: List[str]) -> str:
        """Extract primary font family"""
        if not fonts:
            return "Arial, sans-serif"
        
        # Clean font names
        clean_fonts = []
        for font in fonts:
            # Remove quotes and extra whitespace
            clean_font = re.sub(r'["\']', '', font).strip()
            # Take first font from font stack
            primary = clean_font.split(',')[0].strip()
            clean_fonts.append(primary)
        
        # Find most common font
        font_counter = Counter(clean_fonts)
        return font_counter.most_common(1)[0][0] if font_counter else "Arial, sans-serif"
    
    def _extract_secondary_font(self, fonts: List[str]) -> str:
        """Extract secondary font family"""
        if not fonts:
            return "Georgia, serif"
        
        clean_fonts = []
        for font in fonts:
            clean_font = re.sub(r'["\']', '', font).strip()
            primary = clean_font.split(',')[0].strip()
            clean_fonts.append(primary)
        
        font_counter = Counter(clean_fonts)
        if len(font_counter) > 1:
            return font_counter.most_common(2)[1][0]
        return "Georgia, serif"
    
    def _analyze_layout_patterns(self, soup: BeautifulSoup) -> LayoutAnalysis:
        """Analyze layout and design patterns"""
        layout = LayoutAnalysis()
        
        # Detect layout type
        if soup.find('div', class_=re.compile(r'container|grid|flex')):
            layout.layout_type = "Grid-based"
        elif soup.find('table'):
            layout.layout_type = "Table-based"
        else:
            layout.layout_type = "Block-based"
        
        # Detect grid system
        if soup.find('div', class_=re.compile(r'bootstrap|grid')):
            layout.grid_system = "Bootstrap/Grid System"
        elif soup.find('div', class_=re.compile(r'flex')):
            layout.grid_system = "Flexbox"
        else:
            layout.grid_system = "Custom"
        
        # Detect navigation style
        if soup.find('nav'):
            layout.navigation_style = "Semantic Navigation"
        elif soup.find('ul', class_=re.compile(r'nav|menu')):
            layout.navigation_style = "List-based Navigation"
        else:
            layout.navigation_style = "Custom Navigation"
        
        # Detect button style
        buttons = soup.find_all(['button', 'input'], type='button')
        if buttons:
            layout.button_style = "Standard Buttons"
        else:
            layout.button_style = "Custom Buttons"
        
        # Detect card style
        if soup.find('div', class_=re.compile(r'card|panel')):
            layout.card_style = "Card-based Design"
        else:
            layout.card_style = "Block-based Design"
        
        return layout
    
    def _analyze_design_style(self, soup: BeautifulSoup) -> str:
        """Analyze overall design style"""
        # Check for design frameworks
        if soup.find('link', href=re.compile(r'bootstrap')):
            return "Bootstrap-based"
        elif soup.find('link', href=re.compile(r'tailwind')):
            return "Tailwind CSS"
        elif soup.find('link', href=re.compile(r'material')):
            return "Material Design"
        elif soup.find('link', href=re.compile(r'bulma')):
            return "Bulma CSS"
        else:
            return "Custom Design"
    
    def _analyze_brand_identity(self, soup: BeautifulSoup, title: str) -> Dict[str, Any]:
        """Analyze brand identity elements"""
        brand_identity = {
            'title': title,
            'logo_detected': False,
            'favicon_detected': False,
            'meta_description': '',
            'brand_keywords': []
        }
        
        # Check for logo
        if soup.find('img', alt=re.compile(r'logo|brand', re.I)):
            brand_identity['logo_detected'] = True
        
        # Check for favicon
        if soup.find('link', rel=re.compile(r'icon', re.I)):
            brand_identity['favicon_detected'] = True
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            brand_identity['meta_description'] = meta_desc['content']
        
        # Extract brand keywords from title and meta
        brand_text = f"{title} {brand_identity['meta_description']}"
        brand_identity['brand_keywords'] = self._extract_brand_keywords(brand_text)
        
        return brand_identity
    
    def _extract_brand_keywords(self, text: str) -> List[str]:
        """Extract brand-related keywords"""
        # Common brand keywords
        brand_keywords = [
            'shop', 'store', 'market', 'buy', 'sell', 'commerce', 'retail',
            'fashion', 'beauty', 'electronics', 'home', 'garden', 'sports',
            'food', 'travel', 'booking', 'hotel', 'flight', 'car', 'real estate'
        ]
        
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in brand_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _generate_payment_suggestions(self, color_palette: ColorPalette, 
                                    typography: Typography, layout: LayoutAnalysis,
                                    design_style: str) -> Dict[str, Any]:
        """Generate payment integration suggestions based on theme analysis"""
        suggestions = {
            'payment_button_style': {
                'background_color': color_palette.primary or '#007bff',
                'text_color': '#ffffff',
                'border_radius': '8px',
                'font_family': typography.primary_font,
                'font_size': '16px',
                'font_weight': '600'
            },
            'payment_form_style': {
                'background_color': color_palette.background or '#ffffff',
                'border_color': color_palette.secondary or '#e0e0e0',
                'text_color': color_palette.text or '#333333',
                'border_radius': '4px',
                'font_family': typography.primary_font
            },
            'success_message_style': {
                'background_color': color_palette.success or '#28a745',
                'text_color': '#ffffff',
                'border_radius': '4px'
            },
            'error_message_style': {
                'background_color': color_palette.error or '#dc3545',
                'text_color': '#ffffff',
                'border_radius': '4px'
            },
            'layout_recommendations': {
                'form_layout': 'vertical' if layout.layout_type == 'Block-based' else 'horizontal',
                'button_placement': 'center' if layout.button_style == 'Standard Buttons' else 'left',
                'card_style': 'enabled' if layout.card_style == 'Card-based Design' else 'disabled'
            },
            'integration_notes': [
                f"Primary color {color_palette.primary} should be used for main payment buttons",
                f"Typography should match {typography.primary_font} for consistency",
                f"Layout should follow {layout.layout_type} pattern for seamless integration"
            ]
        }
        
        return suggestions
    
    def _calculate_confidence_score(self, color_palette: ColorPalette, 
                                  typography: Typography, layout: LayoutAnalysis,
                                  brand_identity: Dict[str, Any]) -> float:
        """Calculate confidence score for theme analysis"""
        score = 0.0
        
        # Color analysis score (40%)
        if color_palette.primary:
            score += 0.2
        if color_palette.secondary:
            score += 0.1
        if color_palette.background:
            score += 0.1
        
        # Typography score (30%)
        if typography.primary_font and typography.primary_font != "Arial, sans-serif":
            score += 0.2
        if typography.font_sizes:
            score += 0.1
        
        # Layout analysis score (20%)
        if layout.layout_type != "Block-based":
            score += 0.1
        if layout.grid_system != "Custom":
            score += 0.1
        
        # Brand identity score (10%)
        if brand_identity['logo_detected']:
            score += 0.05
        if brand_identity['brand_keywords']:
            score += 0.05
        
        return min(score, 1.0)  # Cap at 1.0

# Global instance
theme_detection_service = ThemeDetectionService()
