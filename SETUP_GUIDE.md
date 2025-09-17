# Finance Intelligence Chat System - Setup Guide

This guide will help you set up the Finance Intelligence Chat System on your local machine or server.

## Prerequisites

### Required Software
- **Docker & Docker Compose** (Recommended)
- **Git** for cloning the repository
- **Internet connection** for downloading dependencies and API access

### Optional for Local Development
- **Python 3.8+** (if running locally)
- **Node.js 16+** (if running frontend locally)
- **PostgreSQL 12+** (if running database locally)

## Quick Start with Docker (Recommended)

### 1. Clone the Repository
```bash
git remote add origin https://github.com/shubhamkr7519/multi-source-intelligence-system.git
cd multi-source-intelligence-system 
```

### 2. Environment Configuration
```bash
# Copy the environment template
cp backend/env.example backend/.env

# Edit the environment file with your API keys
nano backend/.env  # or use your preferred editor
```

### 3. Required API Keys

#### Google Gemini API (Required)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file:
   ```bash
   GEMINI_API_KEY=your_actual_api_key_here
   ```

#### Google Custom Search API (Required for Web Search)
**Note**: This API is required for the web search functionality to work properly. Without it, web search will fall back to basic scraping which may not provide optimal results.

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the "Custom Search API"
4. Go to "Credentials" and create an API key
5. Create a custom search engine at [Google Custom Search](https://cse.google.com/cse/)
   - For better financial results, add these sites to your search engine:
     - `rbi.org.in` (Reserve Bank of India)
     - `sebi.gov.in` (Securities and Exchange Board of India)
     - `moneycontrol.com` (Financial news)
     - `economictimes.indiatimes.com` (Economic Times)
6. Add both to your `.env` file:
   ```bash
   GOOGLE_SEARCH_API_KEY=your_google_search_api_key
   GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id
   ```

### 4. Start the System
```bash
# Build and start all services
docker-compose up --build

# Note: Initial build may take 30-60 minutes
# This includes downloading dependencies and building images
```

### 5. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432 (PostgreSQL)

## Local Development Setup (Alternative)

If you prefer to run the system locally without Docker:

### 1. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Environment configuration
cp env.example .env
# Edit .env with your API keys

# Database setup
createdb rag_db  # or use your preferred method

# Start the backend
python -m app.main
```

### 2. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Environment configuration
echo "REACT_APP_API_URL=http://localhost:8000/api/v1" > .env

# Start the frontend
npm start
```

### 3. Database Setup
```bash
# Install PostgreSQL (if not already installed)
# Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib

# macOS (with Homebrew):
brew install postgresql

# Windows: Download from https://www.postgresql.org/download/windows/

# Create database
createdb rag_db

# The application will create tables automatically on first run
```

## Configuration Details

### Environment Variables

#### Required Variables
```bash
# Google Gemini API (Required for LLM functionality)
GEMINI_API_KEY=your_gemini_api_key_here

# Google Custom Search API (Required for web search functionality)
GOOGLE_SEARCH_API_KEY=your_google_search_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_db
```

#### Optional Variables
```bash
# Application settings
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production
MAX_FILE_SIZE=10485760
```

### Database Configuration

The system uses PostgreSQL for structured data and ChromaDB for vector storage:

- **PostgreSQL**: Stores user data, chat history, document metadata
- **ChromaDB**: Stores document embeddings for semantic search
- **File Storage**: Local file system for uploaded documents

### API Keys Setup

#### Google Gemini API
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key to your `.env` file

#### Google Custom Search API (Required for Web Search)
**Important**: This API is required for the web search functionality to work properly. Without it, web search will fall back to basic scraping which may not provide optimal results.

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the "Custom Search API"
4. Go to "Credentials" and create an API key
5. Visit [Google Custom Search Engine](https://cse.google.com/cse/)
6. Create a new search engine
   - For better financial results, add these recommended sites:
     - `rbi.org.in` (Reserve Bank of India)
     - `sebi.gov.in` (Securities and Exchange Board of India)
     - `moneycontrol.com` (Financial news)
     - `economictimes.indiatimes.com` (Economic Times)
7. Add both the API key and Search Engine ID to your `.env` file

## Testing the Setup

### 1. Health Check
```bash
# Check if backend is running
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected"
}
```

### 2. API Documentation
Visit http://localhost:8000/docs to see the interactive API documentation.

### 3. Frontend Access
Visit http://localhost:3000 to access the chat interface.

### 4. Test Chat
Try asking a financial question like:
- "How does UPI payment processing work?"
- "What are RBI guidelines for digital payments?"
- "Explain PCI-DSS compliance requirements"

## Troubleshooting

### Common Issues

#### 1. Docker Build Fails
```bash
# Clean up and rebuild
docker-compose down
docker system prune -a
docker-compose up --build
```

#### 2. Database Connection Error
- Check if PostgreSQL is running
- Verify DATABASE_URL in .env file
- Ensure database exists: `createdb rag_db`

#### 3. API Key Issues
- Verify API keys are correct in .env file
- Check if APIs are enabled in Google Cloud Console
- Ensure internet connection for API calls

#### 4. Port Conflicts
- Change ports in docker-compose.yml if needed
- Check if ports 3000, 8000, or 5432 are already in use

#### 5. Permission Issues
```bash
# Fix file permissions
sudo chown -R $USER:$USER .
chmod -R 755 .
```

### Debug Mode

Enable debug mode for detailed logging:
```bash
# In .env file
DEBUG=true
LOG_LEVEL=DEBUG
```

### Logs

#### Docker Logs
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
```

#### Local Development Logs
- Backend logs: Check console output
- Frontend logs: Check browser console
- Database logs: Check PostgreSQL logs

## Production Deployment

### Environment Variables for Production
```bash
# Production settings
DEBUG=false
SECRET_KEY=your-secure-production-secret-key
DATABASE_URL=postgresql://user:password@prod-db-host:5432/rag_db

# Security
CORS_ORIGINS=["https://yourdomain.com"]
JWT_SECRET_KEY=your-secure-jwt-secret

# Performance
WORKERS=4
LOG_LEVEL=WARNING
```

### Security Considerations
- Use strong, unique secret keys
- Enable HTTPS in production
- Configure proper CORS origins
- Set up firewall rules
- Regular security updates

### Scaling Considerations
- Use managed database services
- Implement load balancing
- Set up monitoring and alerting
- Configure backup strategies

## Support

### Getting Help
1. Check the troubleshooting section above
2. Review the API documentation at `/docs`
3. Check the logs for error messages
4. Create an issue in the repository

### Useful Commands
```bash
# Stop all services
docker-compose down

# Restart specific service
docker-compose restart backend

# View service status
docker-compose ps

# Execute command in container
docker-compose exec backend bash

# View resource usage
docker stats
```

---

For additional help, please refer to the main README.md file or create an issue in the repository.
