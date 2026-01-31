FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user
RUN useradd -m -u 1000 alkinal && chown -R alkinal:alkinal /app
USER alkinal

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "src.alkinal.main:app", "--host", "0.0.0.0", "--port", "8000"]