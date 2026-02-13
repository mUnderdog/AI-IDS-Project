# AI IDS Dockerfile
# Multi-stage build for optimized image size

FROM python:3.11-slim as base

# Install system dependencies for packet capture
RUN apt-get update && apt-get install -y \
    tshark \
    tcpdump \
    libpcap-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY run_ids.py .
COPY packet_sniffer/ ./packet_sniffer/
COPY ids_dashboard/ ./ids_dashboard/

# Copy ML model and metrics
COPY rf_cicids_binary.joblib .
COPY model_metrics01.json .

# Copy visualization files if they exist
COPY confusion_matrix.png . || true
COPY class_distribution.png . || true
COPY roc_curve_dos.png . || true

# Create directory for logs
RUN mkdir -p /app/logs

# Environment variables (can be overridden at runtime)
ENV NETWORK_INTERFACE=eth0
ENV STREAMLIT_PORT=8501
ENV OLLAMA_ENABLED=true
ENV PYTHONUNBUFFERED=1

# Expose Streamlit port
EXPOSE 8501

# Health check to ensure Streamlit is running
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Install curl for health check
RUN apt-get update && apt-get install -y curl && apt-get clean && rm -rf /var/lib/apt/lists/*

# Note: Container must run with --privileged and --network host for packet capture
# Run the IDS application
CMD ["python", "run_ids.py"]
