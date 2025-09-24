# Use official Python image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && \
apt-get install -y build-essential libxml2-dev libxslt1-dev && \
rm -rf /var/lib/apt/lists/*
COPY . .

# Install Python dependencies
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy project

# Create a non-root user
RUN useradd -m appuser
USER appuser

# Start FastAPI app with uvicorn
CMD ["python", "main.py"]


