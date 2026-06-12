# Vanguard AI-Powered CCTV Surveillance & ReID Platform

This is a production-ready AI surveillance platform that ingests CCTV video streams, detects and tracks multiple entities (people, cars, trucks, motorcycles, buses), and performs cross-camera Re-Identification (ReID) utilizing a deep feature extractor coupled with a PostgreSQL `pgvector` similarity search database.

---

## Key Features

1. **AI Object Detection & Tracking**:
   * Uses pretrained YOLOv8 for precise multi-class classification (Person, Car, Truck, Bus, Motorcycle).
   * Incorporates real-time tracking utilizing ByteTrack state estimation.
2. **Cross-Camera Re-Identification (ReID)**:
   * Extracts robust 512-dimensional person descriptors using the Torchreid OSNet architecture.
   * Matches embeddings across distinct camera views using cosine similarity via the `pgvector` PostgreSQL extension.
3. **Asynchronous Background Processing**:
   * Decoupled ingest pipelines offload compute-heavy neural inference tasks onto a horizontally scalable pool of Celery worker nodes backed by Redis queues.
4. **Interactive Dashboard**:
   * Premium glassmorphism React dashboard integrating high-visibility vector markers on a Leaflet map.
   * Dynamic **Light / Dark Mode** toggle mapping theme-specific map layouts.
   * Chronological sidebar path history tracking movements.
5. **Zero-File Interactive Simulation Control**:
   * Built-in simulated pipeline to seed data, camera routes, and demo tracks.
   * Background task simulations for instant verification without needing manual video files.

---

## Architectural Layout

```mermaid
graph TD
    User([User Browser]) -->|HTTP / Webpage| Frontend[React + Leaflet Dashboard]
    User -->|REST Request| API[FastAPI Web server]
    API -->|Write metadata / query matches| DB[(PostgreSQL + pgvector)]
    API -->|Enqueue Video Processing| Redis[(Redis Queue)]
    Redis -->|Fetch tasks| Worker[Celery YOLOv8 + OSNet Worker]
    Worker -->|Read video / compute features| Storage[(Shared Volume Storage)]
    Worker -->|Save tracks & embeddings| DB
```

---

## Setup & Running the Platform

### 1. Prerequisites
Ensure you have the following installed on your machine:
* Docker
* Docker Compose

### 2. Quick Start

1. Start all containers in detached mode:
   ```bash
   docker-compose up --build -d
   ```
2. Apply database schemas and alembic migrations:
   ```bash
   docker-compose exec api alembic upgrade head
   ```
3. Access the dashboard or API Swagger documentation:
   * **Frontend Dashboard**: [http://localhost](http://localhost)
   * **REST API Documentation (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Interactive Walkthrough (Zero-File Simulation)

For review or evaluation purposes, you don't need to manually source and upload security footage. Follow these steps for an instant demo:

1. Open the dashboard at [http://localhost](http://localhost).
2. Click the **"Seed Demo Environment"** button in the sidebar. This instantly configures a 3-camera grid (Main Gate, Central Plaza, South Parking Lot) and creates chronological motion trails for simulated individuals.
3. In the **"Search & ReID Trace"** box, type `P1001` (or `P1002`) and click **"Trace Path"**. 
4. The map will draw a polyline connecting their path, fit the boundaries, and display matching timestamp details.
5. Toggle between **"Light Mode"** and **"Dark Mode"** in the top-right corner to see high-contrast map themes and responsive elements.
6. Try simulating a video detection in real-time: under **"Video Ingestion"**, select a camera, pick a scenario, and click **"Run Simulated Ingest"** to see background queue ingestion in action.

---

## Running Automated Tests

A comprehensive integration and unit test suite covers health diagnostics, camera registration, file uploading, database seeding, and simulation pipelines:

Run pytest inside the backend API container:
```bash
docker-compose exec api env PYTHONPATH=. pytest
```

---

## Assignment Deliverables Checklist

* **Source Code**: Full React, FastAPI, pgvector, and Celery codebase.
* **Docker Setup**: Structured [docker-compose.yml](file:///c:/Users/bhavy/Downloads/Camera/surveillance-platform/docker-compose.yml) environment.
* **README.md**: Comprehensive setup and walkthrough guides.
* **Automated Test Suite**: Integrated test cases inside [backend/tests/test_api.py](file:///c:/Users/bhavy/Downloads/Camera/surveillance-platform/backend/tests/test_api.py).
* **Architecture & Design Document**: Documented diagrams and technology decisions in [docs/architecture.md](file:///c:/Users/bhavy/Downloads/Camera/surveillance-platform/docs/architecture.md).
* **Postman Collection**: Pre-configured REST API requests in [docs/postman_collection.json](file:///c:/Users/bhavy/Downloads/Camera/surveillance-platform/docs/postman_collection.json).

