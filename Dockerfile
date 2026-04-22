FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir google-genai rich requests

# Copy script and environment file
COPY .env .
COPY blackday.py .

# Load the env file and run the assistant
ENTRYPOINT ["/bin/sh", "-c", "export $(cat .env | xargs) && python3 blackday.py"]