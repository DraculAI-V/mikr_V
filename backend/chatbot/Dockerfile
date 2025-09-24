# Use the base image that we just built
FROM chatbot-base-image:latest 

# Set the working directory inside the container
WORKDIR /app
RUN pip uninstall nympy
RUN pip install numpy==1.26.4 rank_bm25
RUN pip install matplotlib sentence_transformers orjson seaborn langchain_openai
# Copy the application-specific files into the container
COPY . .
ENV PYTHONUNBUFFERED=1

# Expose port (if necessary)
EXPOSE 8600

# Run FastAPI using Uvicorn
CMD ["python", "main.py"]
