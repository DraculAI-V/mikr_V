# Use Python 3.10 slim version as the base image
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

RUN apt-get update && apt-get install -y libmagic1 && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker caching
COPY requirements/dms.txt requirements.txt
COPY base/verify_main.py .

# Install dependencies
RUN pip install -r requirements.txt
# RUN pip install --proxy=http://sauravkumarroy:Saurav9000%40%23@172.16.24.44:3128 \
#     --trusted-host pypi.org \
#     --trusted-host files.pythonhosted.org \
#     --trusted-host pythonhosted.org \
#     -r requirements.txt
# Copy the auth service recursively
COPY services/dms .
ENV PYTHONUNBUFFERED=1

# Expose port 8500
EXPOSE 8700

# Run FastAPI using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8700"]
