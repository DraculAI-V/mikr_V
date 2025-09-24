# Use Python 3.10 slim version as the base image
FROM node:trixie-slim

# Set the working directory inside the container
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Copy requirements first for better Docker caching
COPY . .

# Install dependencies
RUN npm install --force

# Copy the auth service recursively

# Expose port 8500
# Run FastAPI using Uvicorn
CMD ["npm", "start"]
