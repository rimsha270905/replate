# ── RePlate Dockerfile ────────────────────────────────────────────────────────
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Install dependencies first (layer cached unless requirements change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend/ ./backend/
COPY database/ ./database/
COPY frontend/ ./frontend/

# Set the working directory to backend for running Flask
WORKDIR /app/backend

# Environment variables (override with docker-compose or -e flags)
ENV FLASK_ENV=production \
    DB_HOST=db \
    DB_USER=root \
    DB_PASSWORD=password \
    DB_NAME=replate_db

# Expose Flask port
EXPOSE 5000

CMD ["python", "app.py"]
