# Use Python 3.11 with more pre-installed dependencies
FROM python:3.11

# Set working directory
WORKDIR /app

# Install essential system dependencies only
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Playwright browsers (minimal)
RUN pip install playwright==1.40.0 && \
    playwright install chromium

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies (before creating user)
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app

# Copy application code (after user creation)
COPY --chown=app:app src/ ./src/
COPY --chown=app:app tests/ ./tests/
COPY --chown=app:app templates/ ./templates/
COPY --chown=app:app static/ ./static/

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run the application (matches railway.toml startCommand)
CMD ["python", "main.py"]




