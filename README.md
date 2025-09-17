# Finance Intelligence Chat System

A sophisticated AI-powered chat system designed specifically for financial and payment industry queries. This system combines Retrieval-Augmented Generation (RAG), web intelligence, and theme detection to provide context-aware, role-based responses for financial professionals.

## System Overview

The Finance Intelligence Chat System is built as a microservices architecture that processes financial documents, analyzes web content, and provides intelligent responses through multiple chat modes. It's designed to serve different stakeholders in the financial industry with tailored insights and information.

### Key Features

- **Multi-Modal Chat**: Simple chat, document-based RAG, and web search modes
- **Role-Based Responses**: Tailored responses for Product Lead, Tech Lead, Compliance Lead, and Bank Alliance Lead
- **Document Processing**: Upload and query PDFs, DOCX, Excel files with intelligent chunking
- **Web Intelligence**: Real-time web scraping with theme analysis for payment integration
- **Vector Search**: Semantic search using ChromaDB with Gemini embeddings
- **Theme Detection**: Advanced website analysis for payment system customization

## Architecture

The system follows a layered microservices architecture:

```
Frontend (React) → API Gateway (FastAPI) → Service Layer → Data Layer
```

### Core Components

1. **SimpleChatbot Service**: Central orchestrator for all chat modes
2. **RAG Service**: Document processing and vector search
3. **Web Scraper Service**: Content extraction and theme analysis
4. **LLM Service**: Google Gemini integration with iterative improvement
5. **Theme Detection Service**: Website analysis for payment integration

### Technology Stack

**Backend:**
- FastAPI for high-performance API framework
- PostgreSQL for relational data storage
- ChromaDB for vector database operations
- Google Gemini API for LLM capabilities
- SQLAlchemy for database ORM

**Frontend:**
- React with modern hooks and functional components
- Vanilla JavaScript for core functionality
- Responsive design with mobile-first approach

**Infrastructure:**
- Docker and Docker Compose for containerization
- Async/await patterns for optimal performance
- JWT authentication with role-based access control

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### Docker Setup (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/shubhamkr7519/multi-source-intelligence-system.git
   cd multi-source-intelligence-system 
   ```

2. **Environment Configuration**
   ```bash
   cp backend/env.example backend/.env
   # Edit backend/.env with your API keys
   ```

3. **Start the system**
   ```bash
   docker-compose up --build
   ```
   
   **Note**: Initial build may take 30-60 minutes to download dependencies and build images.

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Setup (Alternative)

If you prefer local development:

1. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp env.example .env
   # Edit .env with your configuration
   python -m app.main
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Database Setup**
   ```bash
   createdb rag_db
   # Database tables are created automatically on first run
   ```

## Configuration

### Required Environment Variables

Create a `.env` file in the backend directory:

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_db

# Vector Database
CHROMA_PERSIST_DIR=./data/chroma_db

# Google Gemini API (Required for LLM functionality)
GEMINI_API_KEY=your_gemini_api_key_here

# Google Custom Search API (Required for web search functionality)
GOOGLE_SEARCH_API_KEY=your_google_search_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id

# Application Settings
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production
MAX_FILE_SIZE=10485760
```

### API Keys Setup

1. **Google Gemini API**: Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. **Google Custom Search API**: Required for web search functionality. Get your API key from [Google Cloud Console](https://console.cloud.google.com/) and create a custom search engine at [Google Custom Search](https://cse.google.com/cse/)

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User authentication
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/profile` - Get user profile

### Chat
- `POST /api/v1/chat/` - Main chat endpoint (supports multiple modes)
- `GET /api/v1/chat/` - List user chats
- `GET /api/v1/chat/{chat_id}/messages` - Get chat history

### Documents
- `POST /api/v1/documents/upload` - Upload and process documents
- `GET /api/v1/documents/` - List all documents
- `DELETE /api/v1/documents/{id}` - Delete document

### Search
- `POST /api/v1/search/semantic` - Semantic search across all sources
- `POST /api/v1/search/temporal` - Time-based search
- `POST /api/v1/search/cross-source` - Multi-source search

### Theme Detection
- `POST /api/v1/theme-detection/analyze` - Analyze website theme for payment integration

## Usage Examples

### Chat Modes

1. **Simple Chat**: General financial queries
   ```json
   {
     "message": "How does UPI payment processing work?",
     "mode": "simple"
   }
   ```

2. **Document Chat**: Query uploaded documents
   ```json
   {
     "message": "What are the compliance requirements?",
     "mode": "document",
     "document_ids": [1, 2, 3]
   }
   ```

3. **Web Search Chat**: Real-time web information
   ```json
   {
     "message": "Latest RBI guidelines on digital payments",
     "mode": "web_search"
   }
   ```

### User Roles

The system supports different user roles with tailored responses:

- **Product Lead**: Focus on UX, metrics, market trends
- **Tech Lead**: Technical architecture, performance, security
- **Compliance Lead**: Regulatory compliance, risk assessment
- **Bank Alliance Lead**: Banking partnerships, payment systems

## Design Decisions

### Architecture Choices

1. **FastAPI Framework**: Chosen for its high performance, automatic API documentation, and modern Python features
2. **Microservices Pattern**: Each service has a single responsibility for better maintainability and scalability
3. **ChromaDB**: Selected for its simplicity, performance, and seamless Python integration
4. **Google Gemini API**: Provides superior financial domain understanding compared to local models

### RAG Implementation

1. **Smart Chunking**: Breaks documents at semantic boundaries (paragraphs, sentences) rather than arbitrary positions
2. **Hybrid Embeddings**: Uses Gemini embeddings with SentenceTransformer fallback for reliability
3. **Metadata Enrichment**: Stores document type, financial relevance, and chunk information
4. **Relevance Scoring**: Multiple factors including semantic similarity and financial context

### Web Intelligence

1. **Dual Search Strategy**: Google Custom Search API with BeautifulSoup fallback
2. **Financial Domain Prioritization**: Prioritizes RBI, SEBI, and financial news sources
3. **Theme Analysis**: Extracts color schemes, typography, and layout patterns for payment integration
4. **Content Processing**: Full article extraction with relevance scoring

## Performance Metrics

- **Document Processing**: 2-5 seconds per document
- **Website Scraping**: 3-8 seconds per website
- **Chat Response**: 1-3 seconds per query
- **Vector Search**: 100-500ms per query

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents injection attacks
- **File Upload Security**: Size limits and type validation
- **CORS Configuration**: Controlled cross-origin requests

## Future Enhancements

### Scaling and Performance

1. **Horizontal Scaling**: Multiple backend instances behind load balancer
2. **Database Optimization**: Read replicas and connection pooling
3. **Caching Layer**: Redis for session and result caching
4. **CDN Integration**: Static asset delivery optimization

### Advanced Features

1. **Fine-tuned Models**: Domain-specific model fine-tuning for financial industry
2. **Real-time Chat**: WebSocket implementation for live conversations
3. **Advanced Analytics**: Usage metrics and performance dashboards
4. **Multi-language Support**: Internationalization for global users

### Deployment and Infrastructure

1. **AWS Deployment**: 
   - ECS/EKS for container orchestration
   - RDS for managed PostgreSQL
   - ElastiCache for Redis caching
   - CloudFront for CDN
   - Application Load Balancer for traffic distribution

2. **Security and Compliance**:
   - VPC with private subnets
   - WAF for application protection
   - CloudTrail for audit logging
   - KMS for encryption key management
   - IAM roles with least privilege access

3. **Monitoring and Observability**:
   - CloudWatch for metrics and logging
   - X-Ray for distributed tracing
   - Custom dashboards for business metrics
   - Automated alerting for system health

### Integration Capabilities

1. **Payment Gateway Integration**: Direct integration with major payment processors
2. **Banking APIs**: Integration with banking APIs for real-time data
3. **Regulatory Compliance**: Automated compliance checking and reporting
4. **Third-party Services**: Integration with financial data providers

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues:
- Check the API documentation at `/docs` endpoint
- Review the troubleshooting section in the backend README
- Create an issue in the repository

---

Built with modern technologies and designed for the financial industry's specific needs.