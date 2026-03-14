FROM python:3.9-slim

# Install system dependencies for Whisper (ffmpeg) and build tools
RUN apt-get update && apt-get install -y ffmpeg gcc g++ cmake && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose Streamlit default port 8080 (Cloud Run preferred)
EXPOSE 8080

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8080", "--server.address=0.0.0.0"]
