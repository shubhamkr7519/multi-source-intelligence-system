"""
Enhanced Chatbot Service for Finance Intelligence System
Supports simple chat, document RAG, and web search modes
"""

from typing import List, Dict, Any, Optional
from .rag_service import RAGService
from .web_scraper import WebScraperService
from .google_search_service import google_search_service
from .llm_service import LLMService


class SimpleChatbot:
    """Simple chatbot without heavy model dependencies"""
    
    def __init__(self):
        # Initialize services
        self.rag_service = RAGService()
        self.web_scraper = WebScraperService()
        self.llm_service = LLMService()
        
        # Payment-specific knowledge base
        self.payment_entities = {
            "upi_ids": ["@paytm", "@gpay", "@phonepe", "@bharatpe"],
            "banks": ["SBI", "HDFC", "ICICI", "Axis", "Kotak", "PNB"],
            "payment_methods": ["UPI", "NEFT", "RTGS", "IMPS", "Card", "Wallet"],
            "compliance_terms": ["KYC", "AML", "PCI-DSS", "RBI", "NPCI", "GST"],
            "fintech_terms": ["API", "SDK", "webhook", "reconciliation", "settlement"]
        }
        
        # Role-specific prompts
        self.role_prompts = {
            "product_lead": {
                "focus": "user experience, conversion rates, payment success rates, market trends",
                "expertise": "payment UX, checkout optimization, user journey analysis"
            },
            "tech_lead": {
                "focus": "API integration, system architecture, security, performance",
                "expertise": "payment gateway integration, webhook handling, error handling"
            },
            "compliance_lead": {
                "focus": "regulatory compliance, risk assessment, audit trails",
                "expertise": "RBI guidelines, PCI-DSS compliance, KYC/AML processes"
            },
            "bank_alliance_lead": {
                "focus": "bank partnerships, integration requirements, settlement processes",
                "expertise": "bank API integration, settlement reconciliation, partnership management"
            },
            "user": {
                "focus": "general information and assistance",
                "expertise": "basic payment concepts and guidance"
            }
        }
        
        print("✅ Enhanced chatbot initialized with RAG and Web Scraping services")
    
    
    async def simple_chat(self, query: str, user_role: str = "user", session_id: str = "default",
                        conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """Agent chat mode with memory and iterative improvement"""
        try:
            # Analyze query for financial context
            financial_context = self._analyze_financial_context(query)

            # Get role-specific context
            role_context = self.role_prompts.get(user_role, self.role_prompts["user"])

            # Build role context
            role_info = f"User role: {user_role}, Focus: {role_context.get('focus', 'general')}"

            # Generate response using agent LLM with memory and loops
            response = self.llm_service.generate_response(
                query=query,
                context=role_info,
                is_financial=financial_context["is_financial"],
                conversation_history=conversation_history,
                max_iterations=3  # Allow up to 3 iterations for improvement
            )

            # No sources for simple chat mode
            sources_used = []

            # Add agent metadata
            agent_info = {
                "iterations_used": 3,  # Could be made dynamic
                "memory_context": len(conversation_history) if conversation_history else 0,
                "financial_focus": financial_context["is_financial"]
            }

            return {
                "response": response,
                "sources_used": sources_used,
                "session_id": session_id,
                "user_role": user_role,
                "mode": "agent",  # Changed from "simple" to "agent"
                "total_sources_found": len(sources_used),
                "web_search_enabled": False,
                "llm_used": self.llm_service.is_available(),
                "agent_info": agent_info
            }
            
        except Exception as e:
            print(f"Error in simple_chat: {e}")
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}",
                "sources_used": [],
                "session_id": session_id,
                "user_role": user_role,
                "mode": "simple",
                "total_sources_found": 0,
                "web_search_enabled": False,
                "llm_used": False
            }
    
    async def document_chat(self, query: str, user_role: str = "user", session_id: str = "default", document_ids: List[int] = None) -> Dict[str, Any]:
        """Enhanced document chat mode with Gemini-powered RAG"""
        try:
            # Analyze financial context
            financial_context = self._analyze_financial_context(query)
            
            # Get role-specific context
            role_context = self.role_prompts.get(user_role, self.role_prompts["user"])
            
            # Search documents using RAG service
            document_sources = []
            if document_ids:
                document_sources = await self.rag_service.search_documents(query, document_ids, top_k=8)  # Increased from 5 to 8
            
            # Generate response with document context
            if document_sources:
                response = await self._generate_intelligent_document_response(
                    query, financial_context, role_context, document_sources, user_role
                )
            else:
                response = f"I couldn't find relevant information in your uploaded documents for the query: '{query}'. Please make sure you have uploaded relevant documents or try rephrasing your question."
            
            return {
                "response": response,
                "sources_used": document_sources,
                "session_id": session_id,
                "user_role": user_role,
                "mode": "document",
                "total_sources_found": len(document_sources),
                "web_search_enabled": False,
                "llm_used": self.llm_service.is_available()
            }
            
        except Exception as e:
            print(f"❌ Error in document_chat: {e}")
            return {
                "response": f"I apologize, but I encountered an error while searching your documents: {str(e)}",
                "sources_used": [],
                "session_id": session_id,
                "user_role": user_role,
                "mode": "document",
                "total_sources_found": 0,
                "web_search_enabled": False,
                "llm_used": False
            }
    
    async def web_search_chat(self, query: str, user_role: str = "user", session_id: str = "default") -> Dict[str, Any]:
        """Enhanced web search chat mode using Google Custom Search API"""
        try:
            # Analyze financial context
            financial_context = self._analyze_financial_context(query)
            
            # Get role-specific context
            role_context = self.role_prompts.get(user_role, self.role_prompts["user"])
            
            # Perform enhanced web search using Google Custom Search API
            web_sources = await google_search_service.search(
                query=query,
                num_results=5,
                include_content=True,
                financial_focus=True
            )
            
            # Convert SearchResult objects to dict format for compatibility
            formatted_sources = []
            for source in web_sources:
                formatted_sources.append({
                    "title": source.title,
                    "content": source.content or source.snippet,
                    "url": source.url,
                    "type": "web",
                    "relevance": source.relevance_score,
                    "financial_relevance": source.financial_relevance,
                    "domain": source.domain,
                    "snippet": source.snippet
                })
            
            # Generate response with enhanced web context
            if formatted_sources:
                response = self._generate_enhanced_web_response(query, financial_context, role_context, formatted_sources)
            else:
                response = f"I couldn't find relevant web information for your query: '{query}'. Please try rephrasing your question or check if the topic is related to finance and payments."
            
            return {
                "response": response,
                "sources_used": formatted_sources,
                "session_id": session_id,
                "user_role": user_role,
                "mode": "web_search",
                "total_sources_found": len(formatted_sources),
                "web_search_enabled": True,
                "search_engine": "Google Custom Search API"
            }
            
        except Exception as e:
            print(f"❌ Error in enhanced web_search_chat: {e}")
            # Fallback to old web scraper if Google Search fails
            try:
                web_sources = await self.web_scraper.search_web(query, max_results=5)
                if web_sources:
                    response = self._generate_web_response(query, financial_context, role_context, web_sources)
                else:
                    response = f"I couldn't find relevant web information for your query: '{query}'. Please try rephrasing your question."
                
                return {
                    "response": response,
                    "sources_used": web_sources,
                    "session_id": session_id,
                    "user_role": user_role,
                    "mode": "web_search_fallback",
                    "total_sources_found": len(web_sources),
                    "web_search_enabled": True,
                    "search_engine": "Fallback Web Scraper"
                }
            except Exception as fallback_error:
                print(f"❌ Fallback web search also failed: {fallback_error}")
                return {
                    "response": f"I apologize, but I encountered an error while searching the web: {str(e)}",
                    "sources_used": [],
                    "session_id": session_id,
                    "user_role": user_role,
                    "mode": "web_search",
                    "total_sources_found": 0,
                    "web_search_enabled": False
                }
    
    def _analyze_financial_context(self, query: str) -> Dict[str, Any]:
        """Analyze query for financial/payment context"""
        query_lower = query.lower()
        
        # Check for payment methods
        payment_methods_found = []
        for method in self.payment_entities["payment_methods"]:
            if method.lower() in query_lower:
                payment_methods_found.append(method)
        
        # Check for banks
        banks_found = []
        for bank in self.payment_entities["banks"]:
            if bank.lower() in query_lower:
                banks_found.append(bank)
        
        # Check for compliance terms
        compliance_found = []
        for term in self.payment_entities["compliance_terms"]:
            if term.lower() in query_lower:
                compliance_found.append(term)
        
        return {
            "is_financial": len(payment_methods_found) > 0 or len(banks_found) > 0 or len(compliance_found) > 0,
            "payment_methods": payment_methods_found,
            "banks": banks_found,
            "compliance_terms": compliance_found,
            "query_type": self._classify_query_type(query_lower)
        }
    
    def _classify_query_type(self, query: str) -> str:
        """Classify the type of query"""
        if any(word in query for word in ["how", "what", "why", "when", "where"]):
            return "question"
        elif any(word in query for word in ["help", "support", "assist"]):
            return "help_request"
        elif any(word in query for word in ["error", "problem", "issue", "bug"]):
            return "troubleshooting"
        elif any(word in query for word in ["api", "integration", "code", "technical"]):
            return "technical"
        else:
            return "general"
    
    
    
    async def _generate_intelligent_document_response(self, query: str, financial_context: Dict, role_context: Dict, document_sources: List[Dict], user_role: str) -> str:
        """Generate intelligent response using Gemini for document analysis"""
        try:
            # Prepare document context for Gemini
            document_context = self._prepare_document_context(document_sources)
            
            # Build enhanced system prompt for document analysis
            system_prompt = f"""You are a Financial Intelligence Agent specializing in document analysis and retrieval-augmented generation (RAG).

Your expertise includes:
- Payment processing and gateways
- Banking regulations and compliance  
- Financial technology trends
- Risk assessment and fraud prevention
- Regulatory compliance (RBI, PCI-DSS, AML/KYC)

User Role: {user_role}
Role Focus: {role_context.get('focus', 'general')}
Role Expertise: {role_context.get('expertise', 'basic guidance')}

You have access to the following document sources. Analyze them intelligently and provide a comprehensive response to the user's query.

When presenting information, use:
- **Bold text** for important concepts
- Tables for structured data comparisons
- Bullet points for lists
- Code blocks for technical examples
- Clear headings to organize information
- Proper citations with source references

Format your responses in Markdown for better readability."""

            # Build the full context for Gemini
            full_context = f"{system_prompt}\n\nDocument Sources:\n{document_context}\n\nUser Query: {query}"
            
            # Use Gemini to generate intelligent response
            response = self.llm_service.generate_response(
                query=query,
                context=full_context,
                is_financial=financial_context["is_financial"],
                conversation_history=None,  # Could be added for conversation context
                max_iterations=2  # Allow some iteration for better responses
            )
            
            return response
            
        except Exception as e:
            print(f"❌ Error in intelligent document response generation: {e}")
            # Fallback to basic response
            return self._generate_basic_document_response(query, financial_context, role_context, document_sources)
    
    def _prepare_document_context(self, document_sources: List[Dict]) -> str:
        """Prepare document sources for Gemini analysis"""
        context_parts = []
        
        for i, source in enumerate(document_sources, 1):
            title = source.get('title', f'Document {i}')
            content = source.get('content', '')
            relevance = source.get('relevance', 0)
            doc_id = source.get('document_id', 'Unknown')
            chunk_idx = source.get('chunk_index', 0)
            
            context_parts.append(f"**Source {i}: {title}**")
            context_parts.append(f"Document ID: {doc_id}, Chunk: {chunk_idx}")
            context_parts.append(f"Relevance Score: {relevance:.3f}")
            context_parts.append(f"Content: {content}")
            context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def _generate_basic_document_response(self, query: str, financial_context: Dict, role_context: Dict, document_sources: List[Dict]) -> str:
        """Fallback basic document response"""
        response_parts = []
        
        response_parts.append("Based on your uploaded documents and question, here's what I found:")
        
        if document_sources:
            response_parts.append(f"\n**Document Analysis:**")
            for i, source in enumerate(document_sources[:3], 1):  # Show top 3 sources
                response_parts.append(f"{i}. {source.get('title', 'Document')} (Relevance: {source.get('relevance', 0):.2f})")
                response_parts.append(f"   {source.get('content', '')[:200]}...")
        
        # Add role-specific analysis
        response_parts.append(f"\n**From a {role_context['expertise']} perspective:**")
        response_parts.append(f"Based on the document content and your role, here are the key insights:")
        
        # Add specific guidance based on documents
        if document_sources:
            response_parts.append("- The documents provide relevant context for your question")
            response_parts.append("- Consider the compliance and regulatory aspects mentioned")
            response_parts.append("- Review the technical implementation details if applicable")
        
        return "\n".join(response_parts)
    
    def _generate_web_response(self, query: str, financial_context: Dict, role_context: Dict, web_sources: List[Dict]) -> str:
        """Generate response for web search mode with theme analysis"""
        response_parts = []
        
        response_parts.append("Based on the latest web information and theme analysis, here's what I found:")
        
        if web_sources:
            response_parts.append(f"\n**Latest Information:**")
            for i, source in enumerate(web_sources[:3], 1):  # Show top 3 sources
                response_parts.append(f"{i}. {source.get('title', 'Web Source')}")
                response_parts.append(f"   URL: {source.get('url', '')}")
                response_parts.append(f"   Content: {source.get('content', '')[:200]}...")
                
                # Add theme analysis if available
                if 'theme' in source:
                    theme = source['theme']
                    response_parts.append(f"   **Theme Analysis:**")
                    if theme.get('colors'):
                        response_parts.append(f"   - Color scheme: {', '.join(theme['colors'][:3])}")
                    if theme.get('design_style'):
                        response_parts.append(f"   - Design style: {theme['design_style']}")
                    if theme.get('financial_focus'):
                        focus_areas = [k for k, v in theme['financial_focus'].items() if v > 0]
                        if focus_areas:
                            response_parts.append(f"   - Financial focus: {', '.join(focus_areas)}")
        
        # Add role-specific analysis
        response_parts.append(f"\n**From a {role_context['expertise']} perspective:**")
        response_parts.append("Based on the current market information and your role, here are the key insights:")
        
        if web_sources:
            response_parts.append("- The latest information provides current market context")
            response_parts.append("- Consider how recent developments affect your area of expertise")
            response_parts.append("- Review regulatory updates and compliance requirements")
            
            # Add theme-based insights
            response_parts.append("\n**Design and Theme Insights:**")
            response_parts.append("- Analyze the visual themes and design patterns from financial websites")
            response_parts.append("- Consider how color schemes and layouts affect user trust and engagement")
            response_parts.append("- Review how different financial institutions present their services")
        
        return "\n".join(response_parts)
    
    def _generate_enhanced_web_response(self, query: str, financial_context: Dict, role_context: Dict, web_sources: List[Dict]) -> str:
        """Generate enhanced response for web search mode using Google Custom Search results"""
        response_parts = []
        
        response_parts.append("🔍 **Enhanced Web Search Results**")
        response_parts.append("Based on the latest information from trusted financial sources, here's what I found:")
        
        if web_sources:
            # Sort sources by relevance and financial relevance
            sorted_sources = sorted(web_sources, key=lambda x: (x.get('relevance', 0) + x.get('financial_relevance', 0)), reverse=True)
            
            response_parts.append(f"\n**📊 Top {len(sorted_sources[:3])} Results sources found:**")
            
            for i, source in enumerate(sorted_sources[:3], 1):  # Show top 3 sources
                response_parts.append(f"\n**{i}. {source.get('title', 'Web Source')}**")
                response_parts.append(f"   🌐 **Source:** {source.get('domain', 'Unknown domain')}")
                response_parts.append(f"   🔗 **URL:** {source.get('url', '')}")
                response_parts.append(f"   📈 **Relevance:** {source.get('relevance', 0):.2f} | **Financial Focus:** {source.get('financial_relevance', 0):.2f}")
                
                # Add content snippet
                content = source.get('content', source.get('snippet', ''))
                if content:
                    response_parts.append(f"   📝 **Summary:** {content[:300]}{'...' if len(content) > 300 else ''}")
                
                # Add financial context analysis
                if source.get('financial_relevance', 0) > 0.5:
                    response_parts.append(f"   💰 **High financial relevance** - This source is particularly relevant for financial topics")
        
        # Add role-specific insights
        response_parts.append(f"\n**🎯 From a {role_context['expertise']} perspective:**")
        response_parts.append("Based on the current market information and your role, here are the key insights:")
        
        if web_sources:
            response_parts.append("- ✅ **Current Market Context:** The latest information provides up-to-date market insights")
            response_parts.append("- 🔍 **Source Quality:** Results are from trusted financial domains and authoritative sources")
            response_parts.append("- 📊 **Relevance Analysis:** Sources are ranked by both general relevance and financial focus")
            
            # Add specific insights based on financial context
            if financial_context.get('payment_methods_found'):
                response_parts.append(f"- 💳 **Payment Methods:** Found information about {', '.join(financial_context['payment_methods_found'])}")
            if financial_context.get('compliance_terms_found'):
                response_parts.append(f"- 📋 **Compliance:** Found regulatory information about {', '.join(financial_context['compliance_terms_found'])}")
            if financial_context.get('fintech_terms_found'):
                response_parts.append(f"- 🚀 **Fintech:** Found technical information about {', '.join(financial_context['fintech_terms_found'])}")
            
            response_parts.append("\n**💡 Recommendations:**")
            response_parts.append("- Review the top sources for the most current and relevant information")
            response_parts.append("- Consider how recent developments affect your specific area of expertise")
            response_parts.append("- Use the source URLs to access full articles for detailed analysis")
        else:
            response_parts.append("- ❌ No relevant sources found for this query")
            response_parts.append("- 💡 Try rephrasing your question or using more specific financial terms")
        
        return "\n".join(response_parts)
    
    async def process_document(self, file_path: str, document_id: int, filename: str) -> Dict[str, Any]:
        """Process uploaded document using RAG service"""
        return await self.rag_service.process_document(file_path, document_id, filename)
    
    async def delete_document(self, document_id: int) -> bool:
        """Delete document from RAG service"""
        return await self.rag_service.delete_document(document_id)
