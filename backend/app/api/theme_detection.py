"""
Theme Detection API for Payment Integration Customization
Provides endpoints for analyzing website themes and generating payment integration suggestions
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, HttpUrl
from typing import Dict, Any, Optional
from app.services.theme_detection_service import theme_detection_service, ThemeAnalysis
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/theme-detection", tags=["theme-detection"])

class ThemeDetectionRequest(BaseModel):
    """Request model for theme detection"""
    url: str
    include_payment_suggestions: bool = True
    include_color_analysis: bool = True
    include_typography_analysis: bool = True
    include_layout_analysis: bool = True

class ThemeDetectionResponse(BaseModel):
    """Response model for theme detection"""
    success: bool
    url: str
    title: str
    confidence_score: float
    color_palette: Dict[str, Any]
    typography: Dict[str, Any]
    layout: Dict[str, Any]
    design_style: str
    brand_identity: Dict[str, Any]
    payment_integration_suggestions: Optional[Dict[str, Any]] = None
    analyzed_at: str
    error_message: Optional[str] = None

class ThemePreviewRequest(BaseModel):
    """Request model for theme preview generation"""
    url: str
    preview_type: str = "payment_button"  # payment_button, payment_form, success_message, error_message

class ThemePreviewResponse(BaseModel):
    """Response model for theme preview"""
    success: bool
    preview_type: str
    css_styles: Dict[str, str]
    html_preview: str
    integration_code: str

@router.post("/analyze", response_model=ThemeDetectionResponse)
async def analyze_website_theme(request: ThemeDetectionRequest):
    """
    Analyze website theme for payment integration customization
    
    This endpoint analyzes a website's theme including colors, typography, layout,
    and design patterns to provide suggestions for customizing payment integration
    to match the client's brand aesthetics.
    """
    try:
        logger.info(f"🎨 Starting theme analysis for: {request.url}")
        
        # Perform theme analysis
        theme_analysis = await theme_detection_service.analyze_website_theme(request.url)
        
        # Build response
        response_data = {
            "success": True,
            "url": theme_analysis.url,
            "title": theme_analysis.title,
            "confidence_score": theme_analysis.confidence_score,
            "analyzed_at": theme_analysis.analyzed_at,
            "design_style": theme_analysis.design_style
        }
        
        # Include color analysis if requested
        if request.include_color_analysis:
            response_data["color_palette"] = {
                "primary": theme_analysis.color_palette.primary,
                "secondary": theme_analysis.color_palette.secondary,
                "accent": theme_analysis.color_palette.accent,
                "background": theme_analysis.color_palette.background,
                "text": theme_analysis.color_palette.text,
                "success": theme_analysis.color_palette.success,
                "warning": theme_analysis.color_palette.warning,
                "error": theme_analysis.color_palette.error,
                "all_colors": theme_analysis.color_palette.all_colors
            }
        
        # Include typography analysis if requested
        if request.include_typography_analysis:
            response_data["typography"] = {
                "primary_font": theme_analysis.typography.primary_font,
                "secondary_font": theme_analysis.typography.secondary_font,
                "font_sizes": theme_analysis.typography.font_sizes,
                "font_weights": theme_analysis.typography.font_weights,
                "line_heights": theme_analysis.typography.line_heights
            }
        
        # Include layout analysis if requested
        if request.include_layout_analysis:
            response_data["layout"] = {
                "layout_type": theme_analysis.layout.layout_type,
                "grid_system": theme_analysis.layout.grid_system,
                "navigation_style": theme_analysis.layout.navigation_style,
                "button_style": theme_analysis.layout.button_style,
                "card_style": theme_analysis.layout.card_style,
                "spacing_pattern": theme_analysis.layout.spacing_pattern
            }
        
        # Include brand identity
        response_data["brand_identity"] = theme_analysis.brand_identity
        
        # Include payment integration suggestions if requested
        if request.include_payment_suggestions:
            response_data["payment_integration_suggestions"] = theme_analysis.payment_integration_suggestions
        
        logger.info(f"✅ Theme analysis completed for {request.url} (confidence: {theme_analysis.confidence_score:.2f})")
        
        return ThemeDetectionResponse(**response_data)
        
    except Exception as e:
        logger.error(f"❌ Error in theme analysis: {e}")
        return ThemeDetectionResponse(
            success=False,
            url=request.url,
            title="",
            confidence_score=0.0,
            color_palette={},
            typography={},
            layout={},
            design_style="",
            brand_identity={},
            analyzed_at="",
            error_message=str(e)
        )

@router.post("/preview", response_model=ThemePreviewResponse)
async def generate_theme_preview(request: ThemePreviewRequest):
    """
    Generate a preview of how payment components would look with the detected theme
    
    This endpoint creates a visual preview of payment integration components
    styled according to the analyzed website theme.
    """
    try:
        logger.info(f"🎨 Generating theme preview for: {request.url} (type: {request.preview_type})")
        
        # Analyze theme first
        theme_analysis = await theme_detection_service.analyze_website_theme(request.url)
        
        # Generate preview based on type
        if request.preview_type == "payment_button":
            css_styles, html_preview, integration_code = _generate_payment_button_preview(theme_analysis)
        elif request.preview_type == "payment_form":
            css_styles, html_preview, integration_code = _generate_payment_form_preview(theme_analysis)
        elif request.preview_type == "success_message":
            css_styles, html_preview, integration_code = _generate_success_message_preview(theme_analysis)
        elif request.preview_type == "error_message":
            css_styles, html_preview, integration_code = _generate_error_message_preview(theme_analysis)
        else:
            raise ValueError(f"Unsupported preview type: {request.preview_type}")
        
        return ThemePreviewResponse(
            success=True,
            preview_type=request.preview_type,
            css_styles=css_styles,
            html_preview=html_preview,
            integration_code=integration_code
        )
        
    except Exception as e:
        logger.error(f"❌ Error generating theme preview: {e}")
        return ThemePreviewResponse(
            success=False,
            preview_type=request.preview_type,
            css_styles={},
            html_preview="",
            integration_code=""
        )

@router.get("/color-suggestions")
async def get_color_suggestions(primary_color: str = "#007bff"):
    """
    Get color suggestions for payment integration based on a primary color
    
    This endpoint provides a complementary color palette for payment integration
    based on the provided primary color.
    """
    try:
        # Generate complementary colors
        suggestions = _generate_color_suggestions(primary_color)
        
        return {
            "success": True,
            "primary_color": primary_color,
            "suggestions": suggestions
        }
        
    except Exception as e:
        logger.error(f"❌ Error generating color suggestions: {e}")
        return {
            "success": False,
            "primary_color": primary_color,
            "suggestions": {},
            "error": str(e)
        }

def _generate_payment_button_preview(theme_analysis: ThemeAnalysis) -> tuple:
    """Generate payment button preview"""
    suggestions = theme_analysis.payment_integration_suggestions
    button_style = suggestions['payment_button_style']
    
    css_styles = {
        "background-color": button_style['background_color'],
        "color": button_style['text_color'],
        "border-radius": button_style['border_radius'],
        "font-family": button_style['font_family'],
        "font-size": button_style['font_size'],
        "font-weight": button_style['font_weight'],
        "padding": "12px 24px",
        "border": "none",
        "cursor": "pointer",
        "transition": "all 0.3s ease"
    }
    
    html_preview = f"""
    <button class="payment-button" style="{_css_dict_to_string(css_styles)}">
        Pay Now
    </button>
    """
    
    integration_code = f"""
    .payment-button {{
        {_css_dict_to_string(css_styles)}
    }}
    
    .payment-button:hover {{
        opacity: 0.9;
        transform: translateY(-2px);
    }}
    """
    
    return css_styles, html_preview, integration_code

def _generate_payment_form_preview(theme_analysis: ThemeAnalysis) -> tuple:
    """Generate payment form preview"""
    suggestions = theme_analysis.payment_integration_suggestions
    form_style = suggestions['payment_form_style']
    
    css_styles = {
        "background-color": form_style['background_color'],
        "border": f"1px solid {form_style['border_color']}",
        "color": form_style['text_color'],
        "border-radius": form_style['border_radius'],
        "font-family": form_style['font_family'],
        "padding": "12px",
        "width": "100%",
        "box-sizing": "border-box"
    }
    
    html_preview = f"""
    <div class="payment-form" style="max-width: 400px; margin: 20px auto;">
        <input type="text" placeholder="Card Number" style="{_css_dict_to_string(css_styles)}">
        <input type="text" placeholder="Expiry Date" style="{_css_dict_to_string(css_styles)}">
        <input type="text" placeholder="CVV" style="{_css_dict_to_string(css_styles)}">
    </div>
    """
    
    integration_code = f"""
    .payment-form input {{
        {_css_dict_to_string(css_styles)}
        margin-bottom: 10px;
    }}
    
    .payment-form input:focus {{
        outline: none;
        border-color: {theme_analysis.color_palette.primary};
        box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25);
    }}
    """
    
    return css_styles, html_preview, integration_code

def _generate_success_message_preview(theme_analysis: ThemeAnalysis) -> tuple:
    """Generate success message preview"""
    suggestions = theme_analysis.payment_integration_suggestions
    success_style = suggestions['success_message_style']
    
    css_styles = {
        "background-color": success_style['background_color'],
        "color": success_style['text_color'],
        "border-radius": success_style['border_radius'],
        "padding": "16px",
        "margin": "10px 0",
        "font-family": theme_analysis.typography.primary_font
    }
    
    html_preview = f"""
    <div class="success-message" style="{_css_dict_to_string(css_styles)}">
        ✅ Payment successful! Your transaction has been completed.
    </div>
    """
    
    integration_code = f"""
    .success-message {{
        {_css_dict_to_string(css_styles)}
    }}
    """
    
    return css_styles, html_preview, integration_code

def _generate_error_message_preview(theme_analysis: ThemeAnalysis) -> tuple:
    """Generate error message preview"""
    suggestions = theme_analysis.payment_integration_suggestions
    error_style = suggestions['error_message_style']
    
    css_styles = {
        "background-color": error_style['background_color'],
        "color": error_style['text_color'],
        "border-radius": error_style['border_radius'],
        "padding": "16px",
        "margin": "10px 0",
        "font-family": theme_analysis.typography.primary_font
    }
    
    html_preview = f"""
    <div class="error-message" style="{_css_dict_to_string(css_styles)}">
        ❌ Payment failed. Please check your details and try again.
    </div>
    """
    
    integration_code = f"""
    .error-message {{
        {_css_dict_to_string(css_styles)}
    }}
    """
    
    return css_styles, html_preview, integration_code

def _generate_color_suggestions(primary_color: str) -> Dict[str, str]:
    """Generate complementary color suggestions"""
    # This is a simplified color suggestion algorithm
    # In a real implementation, you'd use proper color theory
    
    suggestions = {
        "primary": primary_color,
        "secondary": _adjust_color_brightness(primary_color, 0.8),
        "accent": _adjust_color_brightness(primary_color, 1.2),
        "background": "#ffffff",
        "text": "#333333",
        "success": "#28a745",
        "warning": "#ffc107",
        "error": "#dc3545"
    }
    
    return suggestions

def _adjust_color_brightness(hex_color: str, factor: float) -> str:
    """Adjust color brightness by a factor"""
    # Simplified implementation
    if factor > 1:
        return "#007bff"  # Brighter blue
    else:
        return "#0056b3"  # Darker blue

def _css_dict_to_string(css_dict: Dict[str, str]) -> str:
    """Convert CSS dictionary to string"""
    return "; ".join([f"{key}: {value}" for key, value in css_dict.items()])
