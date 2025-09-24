FROM python:3.10-slim

WORKDIR /app

# Use correct requirements file

COPY . .

# Install dependencies without pip cache
RUN pip install -r requirements.txt
# RUN pip install --proxy=http://sauravkumarroy:Saurav9000%40%23@172.16.24.44:3128 \
#     --trusted-host pypi.org \
#     --trusted-host files.pythonhosted.org \
#     --trusted-host pythonhosted.org \
#     -r requirements.txt
# Copy the service code
ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
