# Use Python 3.10 slim version as the base image
FROM python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements first for better Docker caching
COPY . .
# COPY requirements.txt requirements.txt

# Install dependencies
RUN pip install -r requirements.txt
# RUN pip install --proxy=http://sauravkumarroy:Saurav9000%40%23@172.16.24.44:3128 \
#     --trusted-host pypi.org \
#     --trusted-host files.pythonhosted.org \
#     --trusted-host pythonhosted.org \
#     -r requirements.txt


# Copy the user service recursively
ENV PYTHONUNBUFFERED=1

# Run FastAPI using Uvicorn
CMD ["python", "main.py"]
