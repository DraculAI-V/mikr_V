# Start all services
up:
	docker compose up

# Stop all services
down:
	docker compose down
	docker network prune -f

# Restart all services
restart: down
	docker compose up -d

# View logs
logs:
	docker compose logs -f

# Build chatbot-base-image only if necessary
chatbot-base-image: docker/Dockerfile.chatbotbase ../backend/requirements/chatbot.txt
	docker build -t chatbot-base-image -f docker/Dockerfile.chatbotbase ..
	touch chatbot-base-image 
# Build all images without using cache
build: chatbot-base-image
	docker compose build

# Show running services
ps:
	docker compose ps -a

# Remove all containers and volumes
clean:
	docker compose down --volumes --remove-orphans
	docker system prune -a -f  # Cleanup dangling images and containers
