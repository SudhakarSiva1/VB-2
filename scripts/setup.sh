#!/bin/bash

# AI RAG Application Setup Script
# This script helps set up the development environment

set -e

echo "🚀 Setting up AI RAG Application..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    print_status "Checking Docker installation..."
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if required files exist
check_files() {
    print_status "Checking required files..."
    
    if [ ! -f "docker-compose.yml" ]; then
        print_error "docker-compose.yml not found"
        exit 1
    fi
    
    if [ ! -f "backend/requirements.txt" ]; then
        print_error "backend/requirements.txt not found"
        exit 1
    fi
    
    if [ ! -f "frontend/package.json" ]; then
        print_error "frontend/package.json not found"
        exit 1
    fi
    
    print_success "All required files found"
}

# Setup environment file
setup_env() {
    print_status "Setting up environment variables..."
    
    if [ ! -f ".env" ]; then
        if [ -f "backend/env.example" ]; then
            cp backend/env.example .env
            print_warning "Created .env file from template. Please update with your API keys."
        else
            print_error "No environment template found. Please create .env file manually."
            exit 1
        fi
    else
        print_success "Environment file already exists"
    fi
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p backend/data/embeddings
    mkdir -p backend/logs
    mkdir -p nginx/logs
    mkdir -p nginx/ssl
    mkdir -p nginx/certbot/www
    
    print_success "Directories created"
}

# Build Docker images
build_images() {
    print_status "Building Docker images..."
    
    docker-compose build --no-cache
    
    print_success "Docker images built successfully"
}

# Check API keys
check_api_keys() {
    print_status "Checking API keys..."
    
    if [ -f ".env" ]; then
        source .env
        
        if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
            print_warning "OpenAI API key not set. Please update .env file with your API key."
        else
            print_success "OpenAI API key is configured"
        fi
    fi
}

# Test application
test_application() {
    print_status "Starting application for testing..."
    
    docker-compose up -d
    
    # Wait for services to start
    sleep 30
    
    print_status "Testing backend health..."
    if curl -f http://localhost:8000/ > /dev/null 2>&1; then
        print_success "Backend is running"
    else
        print_error "Backend health check failed"
        docker-compose logs backend
        return 1
    fi
    
    print_status "Testing frontend..."
    if curl -f http://localhost:3000/ > /dev/null 2>&1; then
        print_success "Frontend is running"
    else
        print_error "Frontend health check failed"
        docker-compose logs frontend
        return 1
    fi
    
    print_success "Application is running successfully!"
    print_status "Frontend: http://localhost:3000"
    print_status "Backend API: http://localhost:8000"
    print_status "API Docs: http://localhost:8000/docs"
}

# Cleanup function
cleanup() {
    print_status "Stopping services..."
    docker-compose down
}

# Development setup
setup_development() {
    print_status "Setting up development environment..."
    
    # Backend setup
    if [ -d "backend" ]; then
        print_status "Setting up backend virtual environment..."
        cd backend
        
        if [ ! -d "venv" ]; then
            python3 -m venv venv
        fi
        
        source venv/bin/activate
        pip install -r requirements.txt
        cd ..
        
        print_success "Backend development environment ready"
    fi
    
    # Frontend setup
    if [ -d "frontend" ]; then
        print_status "Installing frontend dependencies..."
        cd frontend
        npm install
        cd ..
        
        print_success "Frontend development environment ready"
    fi
}

# Main setup function
main() {
    echo "🤖 AI RAG Application Setup"
    echo "=========================="
    
    # Parse command line arguments
    case "${1:-}" in
        "dev")
            print_status "Setting up development environment..."
            check_docker
            check_files
            setup_env
            create_directories
            setup_development
            print_success "Development environment setup complete!"
            echo ""
            echo "To start development servers:"
            echo "Backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
            echo "Frontend: cd frontend && npm run dev"
            ;;
        "test")
            print_status "Testing application..."
            check_docker
            check_files
            setup_env
            create_directories
            build_images
            test_application
            ;;
        "build")
            print_status "Building application..."
            check_docker
            check_files
            setup_env
            create_directories
            build_images
            print_success "Build complete!"
            ;;
        *)
            print_status "Setting up production environment..."
            check_docker
            check_files
            setup_env
            create_directories
            build_images
            check_api_keys
            
            print_success "Setup complete!"
            echo ""
            echo "Next steps:"
            echo "1. Update .env file with your OpenAI API key"
            echo "2. Run: docker-compose up -d"
            echo "3. Access the application at http://localhost:3000"
            echo ""
            echo "For development setup, run: ./scripts/setup.sh dev"
            echo "For testing, run: ./scripts/setup.sh test"
            ;;
    esac
}

# Run main function with all arguments
main "$@"
