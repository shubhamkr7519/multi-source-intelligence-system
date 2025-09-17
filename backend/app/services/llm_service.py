"""
Financial Agent LLM Service using Google Gemini API for financial text generation and analysis
"""

import logging
import os
import google.generativeai as genai
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class LLMService:
    """Financial agent service using Google Gemini API for financial analysis"""

    def __init__(self):
        self.gemini_model = None
        self.api_key = None
        self._initialize_gemini()

    def _initialize_gemini(self):
        """Initialize Google Gemini API"""
        try:
            # Load .env file to ensure environment variables are available
            load_dotenv('.env', override=True)

            # Get API key from environment
            self.api_key = os.getenv("GEMINI_API_KEY")

            if not self.api_key:
                logger.error("GEMINI_API_KEY not found in environment variables")
                logger.info("💡 Make sure your .env file contains: GEMINI_API_KEY=your_api_key_here")
                return

            # Configure Gemini API
            genai.configure(api_key=self.api_key)

            # Initialize the model
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')

            # Test the connection
            try:
                response = self.gemini_model.generate_content("Hello")
                logger.info("✅ Gemini API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to test Gemini API: {e}")
                logger.info("💡 Check if your API key is valid and has proper permissions")
                self.gemini_model = None

        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {e}")
            self.gemini_model = None
    
    def generate_response(self, query: str, context: str = "", is_financial: bool = True,
                      conversation_history: List[Dict] = None, max_iterations: int = 3) -> str:
        """Generate response using Google Gemini API with memory and iterative improvement"""

        if not self.gemini_model:
            return "Gemini API not available. Please check API key configuration."

        try:
            # Initialize conversation memory (last 20 messages)
            if conversation_history is None:
                conversation_history = []

            # Keep only last 20 messages for context
            recent_history = conversation_history[-20:] if len(conversation_history) > 20 else conversation_history

            # Build financial system prompt
            system_prompt = self._build_financial_system_prompt(context, is_financial)

            # Agent loop with condition checking
            best_response = ""
            iterations = 0

            while iterations < max_iterations:
                iterations += 1

                # Build conversation context
                conversation_context = self._build_conversation_context(
                    system_prompt, recent_history, query, best_response, iterations
                )

                # Generate response using Gemini
                response = self._generate_gemini_response(conversation_context)

                # Evaluate response quality (agent condition checking)
                if iterations == 1:
                    best_response = response  # First response is baseline
                else:
                    # Check if new response is better
                    if self._evaluate_response_quality(response, query, context):
                        best_response = response
                    else:
                        # If not better, try to improve it
                        continue

                # Check if response meets requirements (early exit condition)
                if self._check_completion_condition(response, query):
                    break

            return best_response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error: {str(e)}"

    def _build_financial_system_prompt(self, context: str, is_financial: bool) -> str:
        """Build system prompt focused on financial intelligence"""
        base_prompt = """You are a Financial Intelligence Agent specializing in payment systems, banking, and fintech.

Your expertise includes:
- Payment processing and gateways
- Banking regulations and compliance
- Financial technology trends
- Risk assessment and fraud prevention
- Regulatory compliance (RBI, PCI-DSS, AML/KYC)

Always provide accurate, professional responses focused on financial and payment industry knowledge.

When presenting information, use:
- **Bold text** for important concepts
- Tables for structured data comparisons
- Bullet points for lists
- Code blocks for technical examples
- Clear headings to organize information

Format your responses in Markdown for better readability."""

        if context:
            base_prompt += f"\n\nAdditional Context: {context}"

        if is_financial:
            base_prompt += "\n\nFocus on financial/payment industry best practices and regulations."

        return base_prompt


    def _build_conversation_context(self, system_prompt: str, history: List[Dict],
                                  current_query: str, previous_response: str, iteration: int) -> str:
        """Build conversation context for Phi-1.5 model"""
        context_parts = [system_prompt]

        # Add conversation history
        if history:
            context_parts.append("\nRecent Conversation:")
            for msg in history[-10:]:  # Last 10 messages for context
                role = msg.get('role', 'user')
                content = msg.get('content', '')[:500]  # Limit content length
                context_parts.append(f"{role.title()}: {content}")

        # Add current query
        context_parts.append(f"\nCurrent Query: {current_query}")

        # If this is an iteration > 1, include previous response for improvement
        if iteration > 1 and previous_response:
            context_parts.append(f"\nPrevious Response (Iteration {iteration-1}): {previous_response[:500]}")
            context_parts.append("\nPlease improve this response or provide additional insights.")

        return "\n".join(context_parts)

    def _generate_gemini_response(self, context: str) -> str:
        """Generate response using Google Gemini API"""
        try:
            # Configure generation parameters for financial analysis
            generation_config = genai.types.GenerationConfig(
                temperature=0.7,
                top_p=0.9,
                max_output_tokens=2048,  # Increased from 500 to 2048 for more comprehensive responses
                candidate_count=1
            )

            # Generate response
            response = self.gemini_model.generate_content(
                context,
                generation_config=generation_config
            )

            if response and response.text:
                return response.text.strip()
            else:
                return "I apologize, but I couldn't generate a response. Please try rephrasing your question."

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return "I apologize, but I encountered an error generating a response. Please try again."

    def _evaluate_response_quality(self, response: str, query: str, context: str) -> bool:
        """Enhanced evaluation - check if response is comprehensive and well-structured"""
        if len(response.strip()) < 100:  # Increased minimum length
            return False

        # Check for financial keywords in response if query is financial
        financial_keywords = ['payment', 'bank', 'finance', 'regulatory', 'compliance', 'transaction']
        query_lower = query.lower()
        response_lower = response.lower()

        has_financial_content = any(keyword in response_lower for keyword in financial_keywords)
        is_relevant = len(set(query_lower.split()) & set(response_lower.split())) > 0
        
        # Check for structured content (tables, lists, headings)
        has_structure = any(indicator in response for indicator in ['|', '**', '- ', '1.', '2.', '###', '##'])
        
        # Check for comprehensive coverage
        has_multiple_points = response.count('\n') > 3 or response.count('.') > 5

        return (has_financial_content or is_relevant) and (has_structure or has_multiple_points)

    def _check_completion_condition(self, response: str, query: str) -> bool:
        """Check if response adequately answers the query"""
        response_lower = response.lower()
        query_lower = query.lower()

        # Enhanced heuristics for completion
        min_length = len(response.strip()) > 200  # Increased minimum length
        has_structure = any(indicator in response for indicator in ['|', '**', '- ', '1.', '2.', '###', '##', '•'])
        addresses_key_terms = len(set(query_lower.split()) & set(response_lower.split())) >= 2
        has_multiple_sections = response.count('\n\n') > 1 or response.count('**') > 2
        
        # Check for comprehensive coverage
        is_comprehensive = min_length and (has_structure or has_multiple_sections) and addresses_key_terms

        return is_comprehensive

    def analyze_financial_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze financial sentiment using Gemini API"""
        if not self.gemini_model:
            return {"sentiment": "neutral", "confidence": 0.5}

        try:
            prompt = f"""Analyze the sentiment of this financial text and respond with only a JSON object containing 'sentiment' (positive/negative/neutral) and 'confidence' (0.0-1.0):

Text: {text[:1000]}

Response format: {{"sentiment": "positive", "confidence": 0.85}}"""

            response = self.gemini_model.generate_content(prompt)

            if response and response.text:
                # Try to parse JSON response
                import json
                try:
                    result = json.loads(response.text.strip())
                    return result
                except json.JSONDecodeError:
                    # Fallback parsing
                    text_lower = response.text.lower()
                    if "positive" in text_lower:
                        return {"sentiment": "positive", "confidence": 0.7}
                    elif "negative" in text_lower:
                        return {"sentiment": "negative", "confidence": 0.7}
                    else:
                        return {"sentiment": "neutral", "confidence": 0.6}

            return {"sentiment": "neutral", "confidence": 0.5}

        except Exception as e:
            logger.error(f"Gemini sentiment analysis error: {e}")
            return {"sentiment": "neutral", "confidence": 0.5}

    def is_available(self) -> bool:
        """Check if Gemini API is available"""
        return self.gemini_model is not None
