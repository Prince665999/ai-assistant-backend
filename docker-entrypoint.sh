#!/bin/bash
set -e

echo "=========================================="
echo "🚀 Starting Nexus AI Backend"
echo "=========================================="

# Function to wait for database
wait_for_db() {
    echo "⏳ Waiting for database to be ready..."
    max_retries=30
    retry_count=0
    
    while ! pg_isready -d "${DATABASE_URL}" -t 1 > /dev/null 2>&1; do
        retry_count=$((retry_count + 1))
        if [ $retry_count -ge $max_retries ]; then
            echo "❌ Database connection failed after ${max_retries} attempts"
            exit 1
        fi
        echo "   Database not ready (attempt ${retry_count}/${max_retries})..."
        sleep 2
    done
    echo "✅ Database is ready!"
}

# Wait for database to be ready
wait_for_db

# Run database migrations
echo "🔄 Running database migrations..."
alembic upgrade head

echo "✅ All ready! Starting application..."

# Start the application
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload