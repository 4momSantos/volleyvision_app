# Dockerfile for VolleyVision GPU API Service
# Optimized for NVIDIA GPU cloud deployment

FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    git \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY gpu_api_service/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . /app/

# Set Python path to include Stage directories
ENV PYTHONPATH=/app:/app/Stage\ I\ -\ Volleyball:/app/Stage\ III\ -\ Court\ Detection

# Create necessary directories
RUN mkdir -p /app/temp

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python3 -c "import requests; requests.get('http://localhost:8000/')"

# Run the API
CMD ["python3", "-m", "uvicorn", "gpu_api_service.app:app", "--host", "0.0.0.0", "--port", "8000"]
