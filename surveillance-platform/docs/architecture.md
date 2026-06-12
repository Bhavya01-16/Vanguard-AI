# Architecture & Design Decisions Document

This document outlines the system architecture, technology choices, database design, and key engineering decisions made for the AI-Powered CCTV Surveillance & ReID Platform.

---

## 1. System Architecture Overview

The system is designed with a decoupled, asynchronous microservices architecture to support ingestion at scale (up to 500 videos of 2 hours duration) without blocking web servers or user interaction.

```mermaid
graph TD
    UserClient([User Client Dashboard]) -->|HTTP / SPA| Frontend[Nginx React Frontend]
    UserClient -->|REST API Requests| Backend[FastAPI Application Server]
    
    Backend -->|Enqueue Video Processing Task| Redis[(Redis Message Broker)]
    Redis -->|Dispatch Task| Worker[Celery Processing Worker]
    
    Worker -->|Read Video Stream| Volumes[(Shared Storage Volumes)]
    Worker -->|Inference YOLOv8 / OSNet| ML[Deep Learning Pipelines]
    Worker -->|Write Tracks / Embeddings| DB[(PostgreSQL + pgvector)]
    
    Backend -->|Read Tracks / Search ReID| DB
```

---

## 2. Key Components

### A. Frontend Application (React + Leaflet)
* **Role**: Single-page application providing map-based visualizations, trace path tracking controls, and simulation commands.
* **Design Decisions**:
  * **Vanilla CSS Glassmorphism**: Provides a premium, high-visibility visual aesthetic without introducing heavy component libraries.
  * **Leaflet & CartoDB tiles**: Dynamic map interface loaded with a dark/light mode toggle. Voyager tiles are served for maximum readability in light mode, and Dark Matter tiles are served in dark mode.
  * **SVG Vector Markers**: Custom inline SVG camera markers that load instantly offline and respond dynamically to theme color configurations.

### B. REST API Layer (FastAPI)
* **Role**: Lightweight web application server exposing routes for camera management, video upload, ReID person search, and simulation seeding.
* **Design Decisions**:
  * **FastAPI**: Selected for native asynchronous support, auto-generated OpenAPI (Swagger) documentation, and fast execution speeds.
  * **Relational Endpoints**: Directly interfaces with PostgreSQL database sessions via SQLAlchemy ORM.

### C. Task Queuing & Orchestration (Celery + Redis)
* **Role**: Asynchronous job broker to run heavy deep-learning computer vision pipelines in the background.
* **Design Decisions**:
  * **Redis**: Acts as an in-memory message broker to queue tasks and store task states.
  * **Celery**: Allows horizontal scaling. By spawning additional celery worker containers, processing capacity can be increased linearly.

### D. Computer Vision Pipeline (YOLOv8 + ByteTrack + Torchreid)
* **Role**: Frame-by-frame analysis of ingested surveillance videos.
* **Design Decisions**:
  * **YOLOv8 (Ultralytics)**: Offers state-of-the-art accuracy/speed trade-offs for multi-class detection (Person, Car, Truck, Bus, Motorcycle).
  * **ByteTrack**: Tracking-by-detection algorithm integrated directly within YOLOv8's tracker module. It preserves IDs across frames by utilizing kalman filtering and association heuristics.
  * **Torchreid (OSNet)**: Deep Re-Identification network trained to extract 512-dimensional feature maps (embeddings) from person crops. OSNet is lightweight, robust to scale/lighting variations, and optimized for cross-camera matching.

---

## 3. Database Design & Vector Search

The relational database is powered by PostgreSQL. To support high-dimensional vector similarity matching without introducing a standalone vector database (like Pinecone or Milvus), we utilize the **`pgvector`** extension.

```mermaid
erDiagram
    CAMERAS ||--o{ VIDEOS : contains
    CAMERAS ||--o{ TRACKS : registers
    VIDEOS ||--o{ TRACKS : contains
    TRACKS ||--o{ REID_MATCHES : generates
    CAMERAS ||--o{ MOVEMENT_HISTORY : records
```

### Table Schema Details:
1. **`cameras`**: Stores camera identifiers, coordinate markers (Latitude, Longitude), and geographical labels.
2. **`videos`**: Tracks uploaded security clips, mapping duration and local file paths.
3. **`tracks`**: Registers continuous object tracks detected by YOLOv8, containing class types (`person`, `car`, etc.) and duration boundaries.
4. **`reid_matches`**: Holds the `global_person_id` and the average 512-dimensional normalized embedding vector. The column is defined using the `Vector(512)` type.
5. **`movement_history`**: Indexes tracking instances of a specific person across coordinate markers at given timestamps.

### Rationale for pgvector over separate Vector DBs:
* **Relational Integrity**: By using PostgreSQL with `pgvector`, we keep track information, camera metadata, and feature vectors in the same ACID-compliant database. This eliminates complex sync logic between a relational DB and a vector store.
* **Performance**: Indexing can be added via HNSW (Hierarchical Navigable Small World) or IVFFlat indexes in `pgvector` directly, ensuring sub-millisecond retrieval times for cosine similarity query searches.

---

## 4. Scalability & Operational Readiness

To support the assignment requirement of **up to 500 CCTV videos (each up to 2 hours)**:
1. **Streaming Processing**: Celery workers load and process frames sequentially utilizing generator streaming (`stream=True` in YOLOv8). This avoids loading huge video frames directly into RAM, maintaining a constant memory footprint.
2. **Periodic Crop Extraction**: Instead of running deep feature extraction on every single frame a person is visible (which would bottleneck CPU/GPU resources), the crop extraction is done periodically (once every 10 frames). Detections are averaged to create a single high-quality embedding vector per track.
3. **Worker Autoscaling**: Workers can be deployed on specialized GPU nodes, while the web server runs on CPU instances, minimizing hosting costs.
