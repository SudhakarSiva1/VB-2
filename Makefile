# AI RAG Application Makefile
# Provides convenient commands for development and deployment

.PHONY: help build up down logs clean dev test setup

# Default target
help:
	@echo "🤖 AI RAG Application Commands"
	@echo "=============================="
	@echo ""
	@echo "Setup & Development:"
	@echo "  setup          - Run initial setup"
	@echo "  setup-dev      - Setup development environment"
	@echo "  dev            - Start development servers"
	@echo "  dev-docker     - Start development with Docker"
	@echo ""
	@echo "Production:"
	@echo "  build          - Build Docker images"
	@echo "  up             - Start production services"
	@echo "  down           - Stop all services"
	@echo "  restart        - Restart all services"
	@echo ""
	@echo "Monitoring:"
	@echo "  logs           - View all service logs"
	@echo "  logs-backend   - View backend logs"
	@echo "  logs-frontend  - View frontend logs"
	@echo "  status         - Check service status"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean          - Clean Docker resources"
	@echo "  test           - Run tests"
	@echo "  ssl            - Setup SSL certificates"
	@echo ""

# Setup commands
setup:
	@./scripts/setup.sh

setup-dev:
	@./scripts/setup.sh dev

# Development commands
dev:
	@echo "Starting development servers..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	@echo "Press Ctrl+C to stop"
	@make -j2 dev-backend dev-frontend

dev-backend:
	@cd backend && source venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	@cd frontend && npm run dev

dev-docker:
	@docker-compose -f docker-compose.dev.yml up

# Production commands
build:
	@echo "Building Docker images..."
	@docker-compose build

up:
	@echo "Starting production services..."
	@docker-compose up -d
	@echo "Services started!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

down:
	@echo "Stopping services..."
	@docker-compose down

restart:
	@make down
	@make up

# Monitoring commands
logs:
	@docker-compose logs -f

logs-backend:
	@docker-compose logs -f backend

logs-frontend:
	@docker-compose logs -f frontend

logs-nginx:
	@docker-compose logs -f nginx

status:
	@docker-compose ps

# Maintenance commands
clean:
	@echo "Cleaning Docker resources..."
	@docker-compose down --volumes --remove-orphans
	@docker system prune -f
	@docker volume prune -f

test:
	@echo "Running tests..."
	@./scripts/setup.sh test

ssl:
	@echo "Setting up SSL certificates..."
	@read -p "Enter domain name: " domain; \
	read -p "Enter email: " email; \
	./nginx/setup-ssl.sh $$domain $$email

# Database commands
db-reset:
	@echo "Resetting vector database..."
	@docker-compose exec backend rm -rf /app/data/embeddings/*
	@echo "Database reset complete"

# Install dependencies
install-backend:
	@cd backend && pip install -r requirements.txt

install-frontend:
	@cd frontend && npm install

install: install-backend install-frontend

# Backup commands
backup:
	@echo "Creating backup..."
	@mkdir -p backups
	@tar -czf backups/backup-$(shell date +%Y%m%d-%H%M%S).tar.gz backend/data nginx/ssl
	@echo "Backup created in backups/ directory"

# Update commands
update:
	@echo "Updating application..."
	@git pull
	@make build
	@make restart
	@echo "Update complete!"

# Health check
health:
	@echo "Checking application health..."
	@curl -f http://localhost:8000/ > /dev/null 2>&1 && echo "✅ Backend is healthy" || echo "❌ Backend is down"
	@curl -f http://localhost:3000/ > /dev/null 2>&1 && echo "✅ Frontend is healthy" || echo "❌ Frontend is down"
