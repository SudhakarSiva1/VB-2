# 🤖 AI-Powered RAG Application

A production-ready AI application with Retrieval-Augmented Generation (RAG) and vision capabilities, built with FastAPI, Next.js, and GPT-4.

## ✨ Features

### 🧠 AI Capabilities
- **GPT-4 Chat**: Intelligent conversations with context awareness
- **RAG System**: Upload and query documents (PDF, TXT, DOCX)
- **Vision Analysis**: Image understanding with GPT-4 Vision
- **Smart Embeddings**: FAISS vector database with OpenAI embeddings

### 🏗️ Technical Stack
- **Backend**: FastAPI with Python 3.11
- **Frontend**: Next.js 14 with TypeScript & Tailwind CSS
- **AI Models**: OpenAI GPT-4, GPT-4 Vision, text-embedding-ada-002
- **Vector DB**: FAISS (with Pinecone support)
- **Deployment**: Docker, docker-compose, Nginx, SSL/HTTPS

### 🚀 Production Features
- **Scalable Architecture**: Microservices with Docker
- **Security**: SSL/HTTPS, rate limiting, input validation
- **Performance**: Caching, compression, optimized builds
- **Monitoring**: Health checks, logging, error handling
- **Responsive UI**: Mobile-friendly design with smooth animations

## 📋 Prerequisites

- Docker & Docker Compose
- OpenAI API key
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd ai-rag-application
```

### 2. Environment Configuration

Create `.env` file in the root directory:

```bash
# Copy example environment file
cp backend/env.example .env

# Edit with your API keys
nano .env
```

Required environment variables:
```env
OPENAI_API_KEY=your_openai_api_key_here
VECTOR_DB_TYPE=faiss
EMBEDDINGS_MODEL=text-embedding-ada-002
CHAT_MODEL=gpt-4
VISION_MODEL=gpt-4-vision-preview
CHUNK_SIZE=1000
CHUNK_OVERLAP=100
MAX_TOKENS=2048
```

### 3. Run with Docker (Recommended)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🛠️ Development Setup

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### Docker Development Mode

```bash
# Use development docker-compose
docker-compose -f docker-compose.dev.yml up -d
```

## 📖 Usage Guide

### 1. Upload Documents

1. Navigate to the **Upload** tab
2. Drag & drop or select PDF, TXT, or DOCX files
3. Files are automatically processed and chunked
4. Embeddings are generated and stored in the vector database

### 2. Chat with Documents

1. Go to the **Chat** tab
2. Ask questions about your uploaded documents
3. The AI retrieves relevant context and provides informed answers
4. View source references for transparency

### 3. Image Analysis

1. Switch to the **Vision** tab
2. Upload JPG, PNG, or WEBP images
3. Ask questions about the image content
4. Get detailed AI-powered analysis

### Example Queries

**Document Chat:**
- "What are the main topics covered in the uploaded documents?"
- "Summarize the key findings from the research paper"
- "What does the document say about climate change?"

**Vision Analysis:**
- "Describe what you see in this image"
- "What objects are present in the photo?"
- "What is the mood or atmosphere of this image?"

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Nginx       │    │    Frontend     │    │     Backend     │
│  (Reverse Proxy)│ ── │   (Next.js)     │ ── │   (FastAPI)     │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       ▼
         │                       │              ┌─────────────────┐
         │                       │              │   AI Services   │
         │                       │              │  - OpenAI GPT-4 │
         │                       │              │  - Embeddings   │
         │                       │              │  - Vision API   │
         │                       │              └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│      SSL        │    │     Cache       │    │  Vector Store   │
│ (Let's Encrypt) │    │    (Redis)      │    │    (FAISS)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Directory Structure

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── main.py         # Main application
│   │   ├── models/         # Pydantic models
│   │   └── services/       # Business logic
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile         # Backend container
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # App router pages
│   │   ├── components/    # React components
│   │   └── lib/          # Utilities & API
│   ├── package.json      # Node dependencies
│   └── Dockerfile        # Frontend container
├── nginx/                 # Reverse proxy config
│   ├── nginx.conf        # Main config
│   └── conf.d/           # Server configs
├── docker-compose.yml    # Production compose
└── README.md            # This file
```

## 🔧 Configuration

### Backend Configuration

Environment variables in `backend/.env`:

```env
# AI Configuration
OPENAI_API_KEY=your_key_here
CHAT_MODEL=gpt-4
VISION_MODEL=gpt-4-vision-preview
EMBEDDINGS_MODEL=text-embedding-ada-002

# Vector Database
VECTOR_DB_TYPE=faiss  # or pinecone
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENVIRONMENT=your_environment

# Processing Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=100
MAX_TOKENS=2048
```

### Frontend Configuration

Environment variables in `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Nginx Configuration

Key features in `nginx/conf.d/default.conf`:
- SSL/HTTPS support
- Rate limiting
- File upload optimization
- Static asset caching
- WebSocket support

## 🔒 Security Features

- **SSL/HTTPS**: Production-ready SSL configuration
- **Rate Limiting**: API endpoint protection
- **Input Validation**: Pydantic model validation
- **CORS**: Configured for security
- **File Validation**: Type and size restrictions
- **Error Handling**: Secure error responses

## 📊 Performance Optimizations

- **Docker Multi-stage Builds**: Optimized container sizes
- **Static Asset Caching**: Nginx caching configuration
- **Gzip Compression**: Reduced bandwidth usage
- **Connection Pooling**: Efficient database connections
- **Lazy Loading**: React component optimization

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f [service-name]

# Scale services
docker-compose up -d --scale backend=2

# Update services
docker-compose pull && docker-compose up -d

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v
```

## 🔍 Monitoring & Debugging

### Health Checks

```bash
# Check service health
curl http://localhost/health

# Backend health
curl http://localhost:8000/

# Frontend health
curl http://localhost:3000/
```

### Logs

```bash
# All service logs
docker-compose logs -f

# Specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx
```

### Database Inspection

```bash
# Access backend container
docker-compose exec backend bash

# Check vector database stats
curl http://localhost:8000/api/stats
```

## 🌐 Production Deployment

### SSL Setup

```bash
# Run SSL setup script
./nginx/setup-ssl.sh your-domain.com admin@your-domain.com

# Manual certificate generation
docker run --rm -v "$(pwd)/nginx/ssl:/etc/letsencrypt" \
  -v "$(pwd)/nginx/certbot/www:/var/www/certbot" \
  certbot/certbot certonly --webroot \
  -w /var/www/certbot -d your-domain.com
```

### Environment Variables for Production

```env
# Production settings
NODE_ENV=production
NEXT_PUBLIC_API_URL=https://your-domain.com

# Security
SSL_CERTIFICATE_PATH=/etc/nginx/ssl/cert.pem
SSL_PRIVATE_KEY_PATH=/etc/nginx/ssl/key.pem
```

### Deployment Checklist

- [ ] Configure domain DNS
- [ ] Set production environment variables
- [ ] Generate SSL certificates
- [ ] Update CORS settings
- [ ] Configure backup strategy
- [ ] Set up monitoring
- [ ] Test all endpoints
- [ ] Configure auto-renewal for SSL

## 📁 Sample Data

Try the application with sample documents:

### Sample PDF Upload
1. Create a sample document about AI/ML topics
2. Upload via the Upload tab
3. Ask questions like "What is machine learning?"

### Sample Vision Analysis
1. Upload an image (screenshot, photo, diagram)
2. Ask "What do you see in this image?"
3. Try specific questions about objects, colors, or content

## 🤝 API Endpoints

### Chat Endpoint
```bash
POST /api/chat
Content-Type: application/json

{
  "query": "What is the main topic of the document?",
  "max_tokens": 2048,
  "temperature": 0.7
}
```

### Upload Endpoint
```bash
POST /api/upload
Content-Type: multipart/form-data

file: <PDF/TXT/DOCX file>
```

### Vision Endpoint
```bash
POST /api/vision
Content-Type: multipart/form-data

file: <Image file>
prompt: "Describe this image"
```

## 🔧 Troubleshooting

### Common Issues

**Backend won't start:**
- Check OpenAI API key is set
- Verify Python dependencies installed
- Check port 8000 is available

**Frontend build fails:**
- Ensure Node.js 18+ is installed
- Run `npm install` in frontend directory
- Check for TypeScript errors

**Docker issues:**
- Ensure Docker daemon is running
- Check for port conflicts
- Verify .env file is present

**API connection fails:**
- Check network connectivity
- Verify backend is running
- Check CORS configuration

### Performance Issues

- **Slow uploads**: Increase Nginx client_max_body_size
- **Timeout errors**: Adjust proxy timeout settings
- **Memory issues**: Increase Docker memory limits
- **Vector search slow**: Consider switching to Pinecone

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [Docker Compose Guide](https://docs.docker.com/compose/)
- [Nginx Configuration](https://nginx.org/en/docs/)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♂️ Support

For support and questions:
1. Check the troubleshooting section
2. Review the logs for error messages
3. Open an issue with detailed information
4. Include environment details and error logs

---

**Happy AI Building! 🚀**
