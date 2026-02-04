InsightPulse – Product Analytics Backend

InsightPulse is a lightweight, self-hosted product analytics backend, inspired by platforms like Mixpanel and Amplitude.
It enables teams to track events, analyze user behavior, and visualize insights through real-time and aggregated analytics APIs.

The system is designed to be simple, scalable, and deployable using Docker, making it suitable for learning, internal tooling, and production-ready analytics foundations.

🚀 Key Features

Event ingestion API (similar to Mixpanel track)

Time-based analytics (events over time)

Aggregated analytics (events by type)

API key–based authentication

PostgreSQL-backed persistence

Chart.js-based analytics dashboard

Fully Dockerized deployment

Environment-based configuration

🏗️ Architecture Overview

InsightPulse follows a modular backend architecture optimized for scalability and clarity.

Core Components
1. FastAPI Backend

Handles event ingestion and analytics queries

Provides REST APIs for analytics consumption

Implements API key authentication

Exposes health and database checks

2. PostgreSQL Database

Stores raw event data

Stores API keys and project metadata

Optimized for time-based aggregation queries

3. Queue / Worker Layer

Decouples event ingestion from request handling

Prevents API blocking under load

Enables asynchronous event processing

4. Analytics UI

Static HTML + Chart.js dashboard

Displays line and bar charts

Consumes analytics APIs from the backend

5. Dockerized Deployment

Backend packaged as a Docker image

Environment variables control runtime behavior

Consistent across development and production

Architecture Flow
Client App
   ↓
Event Ingestion API
   ↓
Queue / Worker
   ↓
PostgreSQL Database
   ↓
Analytics APIs
   ↓
Chart.js Dashboard

🔐 Authentication

All ingestion and analytics APIs are protected using API keys.

Required Header
x-api-key: <your-api-key>

📡 API Usage Examples
Health Check
GET /health


Response:

{
  "status": "ok"
}

Database Health
GET /health/db


Response:

{
  "db": "ok"
}

Event Ingestion
POST /ingest/event


Request:

{
  "event_type": "login",
  "timestamp": "2026-02-04T10:30:00Z"
}


Response:

{
  "status": "accepted"
}

Events Over Time (Line Chart)
GET /analytics/events-line?minutes=30


Response:

{
  "data": [
    { "time": "10:00", "count": 5 },
    { "time": "10:05", "count": 8 }
  ]
}

Events by Type (Bar Chart)
GET /analytics/events-bar


Response:

{
  "data": [
    { "event": "login", "count": 12 },
    { "event": "logout", "count": 4 }
  ]
}

📊 Analytics Dashboard

The UI dashboard visualizes:

Events over time (line chart)

Events grouped by type (bar chart)

The dashboard fetches data from backend analytics APIs and updates automatically as new events are ingested.

Access:

http://localhost:8000/ui/index.html

⚙️ Environment Configuration

Runtime configuration is handled using environment variables.

Example (.env.example):

DB_HOST=host.docker.internal
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your_password

API_KEY=your_api_key_here


⚠️ .env files are excluded from version control for security.

🐳 Docker Deployment
Build Image
docker build -t insight-pulse .

Run Container
docker run -p 8000:8000 --env-file .env insight-pulse


Backend will be available at:

http://localhost:8000

📈 Scaling Strategy

InsightPulse is designed for horizontal scalability.

API Layer

FastAPI is stateless

Multiple instances can run behind a load balancer

Docker enables easy replication

Database Layer

Indexed timestamp columns for fast analytics

Read replicas for analytics-heavy workloads

Connection pooling for efficiency

Event Ingestion

Queue-based ingestion avoids blocking requests

Can be extended to Redis / Kafka for high throughput

Caching (Future)

Analytics results can be cached using Redis

Reduces repeated aggregation queries

Improves performance under load

Caching (Future)

Analytics results can be cached using Redis

Reduces repeated aggregation queries

Improves performance under load

Orchestration (Future)

Docker containers can be orchestrated with Kubernetes

Auto-scaling based on traffic

Zero-downtime deployments

🧪 Development & Testing

Interactive API docs available at:

http://localhost:8000/docs


Health checks validate service and DB readiness

Modular code structure enables easy extension
