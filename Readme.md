# 🚀 Data Pipeline Project (Flask Mock Server → FastAPI Pipeline → PostgreSQL)

This project runs a simple data pipeline using Docker Compose:

- **PostgreSQL** → Database storage
- **mock-server (Flask)** → Provides customer JSON API
- **pipeline-service (FastAPI)** → Ingests data from mock-server into PostgreSQL

---

# 📦 Prerequisites

Make sure your system already has:

- Docker installed → https://docs.docker.com/get-docker/
- Docker Compose installed (usually included with Docker Desktop)

Check installation:

docker --version  
docker compose version  

---

# 📁 Project Structure

project-root/
- docker-compose.yml
- mock-server/
- pipeline-service/

---

# ⚙️ Environment Overview

## PostgreSQL
- User: postgres
- Password: password
- Database: customer_db
- Port: 5432

## Mock Server (Flask)
- URL: http://localhost:5000
- Health check: /api/health

## Pipeline Service (FastAPI)
- URL: http://localhost:8000
- Connects to:
  - PostgreSQL via internal Docker network
  - Mock server via http://mock-server:5000

---

# 🚀 How to Run

## 1. Clone or open project folder

cd project-root

## 2. Build and start all services

docker compose up --build

## 3. Run in background (optional)

docker compose up -d --build

---

# 🔍 Check Services

## PostgreSQL
Should be running on:

localhost:5432

## Mock Server
Open in browser:

http://localhost:5000/api/health

Expected response:
{"status": "healthy"}

## Pipeline Service (FastAPI)
Open:

http://localhost:8000/docs