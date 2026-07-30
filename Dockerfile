# We use a standard Python 3.11 slim image. 
# Docker will automatically pull the ARM64 version when you run this on your Oracle Cloud ARM instance!
FROM python:3.11-slim

# Set environment variables to prevent Python from writing .pyc files
# and to ensure stdout is unbuffered so our logs show up in Docker immediately.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Install system dependencies
# gcc and python3-dev are sometimes needed to compile ML libraries like sentence-transformers
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy only the requirements first to cache the pip install step
COPY requirements.txt .

# Install Python dependencies
# We use --no-cache-dir to keep the Docker image size smaller
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the standard FastMCP port (optional, depends on how you run the MCP transport)
# MCP over stdio doesn't strictly need an exposed port, but if you use SSE later, this is helpful.
EXPOSE 8000

# We use stdio transport for the MCP server by default
CMD ["python", "server.py"]
