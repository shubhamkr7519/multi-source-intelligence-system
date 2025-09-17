# Finance Intelligence Chat System - Backend

A FastAPI-based backend service providing document processing, web intelligence, vector search, and AI-powered chat capabilities for the financial industry.

## Features

### Core Services

- **Document Processing**: Multi-format support (PDF, DOCX, Excel) with intelligent chunking
- **Web Intelligence**: Content extraction and theme analysis for payment integration
- **Vector Search**: Semantic search using ChromaDB with Gemini embeddings
- **AI Chat**: Role-based responses with conversation memory and iterative improvement
- **Theme Detection**: Advanced website analysis for payment system customization

### API Capabilities

- **Authentication**: JWT-based authentication with role-based access control
- **Document Management**: Upload, process, and query financial documents
- **Web Scraping**: Extract and analyze website content with theme detection
- **Chat Interface**: Multi-modal chat with document RAG and web search
- **Search Engine**: Semantic and temporal search across all data sources

## Technology Stack

- **FastAPI**: High-performance web framework with automatic API documentation
- **PostgreSQL**: Relational database for structured data storage
- **ChromaDB**: Vector database for semantic search operations
- **Google Gemini API**: LLM for financial domain expertise
- **SQLAlchemy**: Database ORM with async support
- **BeautifulSoup**: Web scraping and HTML parsing
- **Pydantic**: Data validation and serialization

## Project Structure

```
backend/
├── app/
│   ├── api/                 # API endpoints
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── chat.py         # Chat endpoints
│   │   ├── documents.py    # Document management
│   │   ├── search.py       # Search endpoints
│   │   └── theme_detection.py # Theme analysis
│   ├── core/               # Core configuration
│   │   ├── config.py       # Application settings
│   │   └── database.py     # Database configuration
│   ├── models/             # Database models
│   │   ├── chat.py         # Chat and message models
│   │   ├── document.py     # Document models
│   │   └── user.py         # User models
│   ├── services/           # Business logic
│   │   ├── simple_chatbot.py # Main chatbot orchestrator
│   │   ├── rag_service.py  # RAG implementation
│   │   ├── web_scraper.py  # Web scraping service
│   │   ├── llm_service.py  # Gemini API integration
│   │   ├── theme_detection_service.py # Theme analysis
│   │   └── google_search_service.py # Enhanced web search
│   └── main.py             # Application entry point
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container configuration
└── README.md              # This file
```

## Installation & Setup

### Docker Setup (Recommended)

```bash
# From project root
docker-compose up --build
```

### Local Setup

1. **Prerequisites**
   - Python 3.8+
   - PostgreSQL 12+

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Database Setup**
   ```bash
   createdb rag_db
   # Tables are created automatically on first run
   ```

5. **Start the Server**
   ```bash
   python -m app.main
   ```

## Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_db

# Vector Database
CHROMA_PERSIST_DIR=./data/chroma_db

# Google Gemini API (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# Google Custom Search API (Optional)
GOOGLE_SEARCH_API_KEY=your_google_search_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id

# Application Settings
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./uploads
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/profile` - Get user profile

### Chat
- `POST /api/v1/chat/` - Send chat message (supports multiple modes)
- `GET /api/v1/chat/` - List user chats
- `GET /api/v1/chat/{chat_id}/messages` - Get chat history
- `DELETE /api/v1/chat/{chat_id}` - Delete chat

### Documents
- `POST /api/v1/documents/upload` - Upload and process document
- `GET /api/v1/documents/` - List all documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document

### Search
- `POST /api/v1/search/semantic` - Semantic search
- `POST /api/v1/search/temporal` - Temporal search
- `POST /api/v1/search/cross-source` - Cross-source search

### Theme Detection
- `POST /api/v1/theme-detection/analyze` - Analyze website theme

## Usage Examples

### Chat Request
```bash
curl -X POST "http://localhost:8000/api/v1/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How does UPI payment processing work?",
    "mode": "web_search",
    "user_role": "tech_lead"
  }'
```

### Document Upload
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

### Theme Analysis
```bash
curl -X POST "http://localhost:8000/api/v1/theme-detection/analyze" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Architecture Details

### Service Layer Design

1. **SimpleChatbot**: Central orchestrator that coordinates all chat modes
2. **RAG Service**: Handles document processing and vector search
3. **Web Scraper**: Content extraction with theme analysis
4. **LLM Service**: Gemini API integration with iterative improvement
5. **Theme Detection**: Advanced website analysis for payment integration

### Data Flow

1. **Document Processing**: Upload → Text Extraction → Chunking → Embedding → Storage
2. **Web Intelligence**: URL → Content Extraction → Theme Analysis → Storage
3. **Chat Processing**: Query → Context Retrieval → LLM Generation → Response

### Performance Optimizations

- **Async Operations**: Non-blocking I/O for better concurrency
- **Connection Pooling**: Database connection optimization
- **Vector Search**: Efficient similarity search with ChromaDB
- **Caching**: Intelligent response caching strategies

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Input Validation**: Pydantic models for request validation
- **SQL Injection Protection**: SQLAlchemy ORM prevents injection
- **File Upload Security**: Size limits and type validation
- **CORS Configuration**: Controlled cross-origin requests

## Monitoring

- **Health Check**: `/health` endpoint for system status
- **API Documentation**: `/docs` endpoint for interactive API docs
- **Logging**: Comprehensive logging for debugging and monitoring
- **Metrics**: Built-in FastAPI metrics for performance tracking

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in .env

2. **ChromaDB Error**
   - Ensure CHROMA_PERSIST_DIR exists
   - Check write permissions

3. **Gemini API Error**
   - Verify GEMINI_API_KEY is correct
   - Check internet connection

4. **File Upload Error**
   - Check MAX_FILE_SIZE setting
   - Verify UPLOAD_DIR permissions

### Debug Mode

Set `DEBUG=true` in .env for detailed error messages and auto-reload.

## Development

### Running Tests
```bash
pytest
pytest --cov=app  # With coverage
```

### Code Quality
```bash
black .  # Code formatting
flake8 .  # Linting
mypy .  # Type checking
```

## Deployment

### Docker
```bash
docker build -t finance-backend .
docker run -p 8000:8000 finance-backend
```

### Production Considerations
- Use environment-specific configuration
- Set up proper logging and monitoring
- Configure reverse proxy (nginx)
- Set up SSL/TLS certificates
- Implement rate limiting and security headers

---

Built with FastAPI and modern Python technologies for the financial industry.