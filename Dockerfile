# Use Python 3.13 slim image
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY simple_tg.py .
COPY README.md .

# Expose port 8080 (required by Google Cloud Run)
EXPOSE 8080

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the FastAPI app with uvicorn
CMD ["uvicorn", "simple_tg:app", "--host", "0.0.0.0", "--port", "8080"]
