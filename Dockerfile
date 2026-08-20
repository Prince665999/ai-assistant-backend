# ============================================
# SIMPLE DOCKERFILE FOR DEVELOPMENT
# ============================================

# Use Python 3.11 as the base image
FROM python:3.11-slim

# Tell Python not to create .pyc files and to output logs immediately
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system tools needed for PostgreSQL
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create the working directory inside the container
WORKDIR /app

# Copy the requirements file first (for better caching)
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install -r requirements-dev.txt

# Copy your entire application code
COPY . .

# Make the entrypoint script executable
RUN chmod +x docker-entrypoint.sh

# Tell Docker which port your app uses
EXPOSE 8000

# What command to run when the container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]