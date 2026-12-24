# Use Python 3.11 slim image (Upgraded to support google-genai 3.x)
# FROM python:3.11-slim

# # Set working directory
# WORKDIR /app

# # Install system dependencies
# RUN apt-get update && apt-get install -y \
#     gcc \
#     && rm -rf /var/lib/apt/lists/*

# # Copy requirements first (for better Docker layer caching)
# COPY requirements.txt .

# # Install Python dependencies
# RUN pip install --no-cache-dir -r requirements.txt

# # Copy the rest of the application
# COPY . .

# # Expose Streamlit port
# EXPOSE 8501

# # Health check
# HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# # Run Streamlit
# CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

# Use Python 3.11 slim image
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

# Increased timeout to prevent ReadTimeoutError on large packages
RUN pip install --no-cache-dir --default-timeout=1000 -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"] 