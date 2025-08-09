#!/bin/bash

# SSL Setup Script for Production
# This script sets up Let's Encrypt SSL certificates using Certbot

set -e

DOMAIN=${1:-localhost}
EMAIL=${2:-admin@example.com}

echo "Setting up SSL for domain: $DOMAIN"
echo "Email: $EMAIL"

# Create necessary directories
mkdir -p nginx/ssl
mkdir -p nginx/certbot/www

# Install certbot if not present
if ! command -v certbot &> /dev/null; then
    echo "Installing certbot..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y certbot python3-certbot-nginx
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install certbot
    else
        echo "Please install certbot manually for your OS"
        exit 1
    fi
fi

# Stop nginx if running
docker-compose down nginx 2>/dev/null || true

# Create temporary nginx config for certbot challenge
cat > nginx/conf.d/certbot.conf << 'EOF'
server {
    listen 80;
    server_name DOMAIN_PLACEHOLDER;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://$server_name$request_uri;
    }
}
EOF

# Replace domain placeholder
sed -i "s/DOMAIN_PLACEHOLDER/$DOMAIN/g" nginx/conf.d/certbot.conf

# Start nginx with basic config
docker-compose up -d nginx

# Wait for nginx to start
sleep 10

# Generate SSL certificate
echo "Generating SSL certificate..."
docker run -it --rm \
    -v "$(pwd)/nginx/certbot/www:/var/www/certbot" \
    -v "$(pwd)/nginx/ssl:/etc/letsencrypt" \
    certbot/certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN

# Copy certificates to nginx ssl directory
sudo cp nginx/ssl/live/$DOMAIN/fullchain.pem nginx/ssl/cert.pem
sudo cp nginx/ssl/live/$DOMAIN/privkey.pem nginx/ssl/key.pem

# Update nginx configuration to enable SSL
sed -i 's/# ssl_certificate/ssl_certificate/g' nginx/conf.d/default.conf
sed -i 's/# ssl_/ssl_/g' nginx/conf.d/default.conf

# Remove temporary certbot config
rm nginx/conf.d/certbot.conf

# Restart services with SSL
docker-compose down
docker-compose up -d

echo "SSL setup complete!"
echo "Your application is now available at https://$DOMAIN"

# Setup automatic renewal
echo "Setting up automatic SSL renewal..."
(crontab -l 2>/dev/null; echo "0 12 * * * docker run --rm -v \"$(pwd)/nginx/certbot/www:/var/www/certbot\" -v \"$(pwd)/nginx/ssl:/etc/letsencrypt\" certbot/certbot renew --quiet") | crontab -

echo "Automatic renewal configured!"
echo ""
echo "To manually renew certificates, run:"
echo "docker run --rm -v \"$(pwd)/nginx/certbot/www:/var/www/certbot\" -v \"$(pwd)/nginx/ssl:/etc/letsencrypt\" certbot/certbot renew"
