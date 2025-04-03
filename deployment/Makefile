# Start all services
up:
	docker compose up 

# Stop all services
down:
	docker compose down
	docker network prune

# Restart all services
restart:
	docker compose down && docker-compose up -d

# View logs
logs:
	docker compose logs -f

# Build images without using cache
build:
	docker compose build 

# Show running services
ps:
	docker compose ps

# Remove all containers and volumes
clean:
	docker compose down --volumes --remove-orphans
