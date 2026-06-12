from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.session import Base, get_db
from app.models.domain import Camera

# Setup in-memory sqlite db for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_camera():
    response = client.post(
        "/cameras/",
        json={"camera_id": "TEST_CAM_01", "camera_name": "Front Door", "latitude": 40.7, "longitude": -74.0, "location": "Entrance"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["camera_id"] == "TEST_CAM_01"

def test_get_cameras():
    response = client.get("/cameras/")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_search_person_not_found():
    response = client.get("/search/person/INVALID_PERSON")
    assert response.status_code == 404

def test_upload_video():
    with open("test_video.mp4", "wb") as f:
        f.write(b"dummy video content")
        
    with open("test_video.mp4", "rb") as f:
        response = client.post(
            "/videos/upload",
            data={"camera_id": "TEST_CAM_01"},
            files={"file": ("test_video.mp4", f, "video/mp4")}
        )
    assert response.status_code == 200
    assert "video_id" in response.json()
    
    import os
    os.remove("test_video.mp4")

def test_demo_seed():
    response = client.post("/demo/seed")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "seeded" in data
    assert data["seeded"]["cameras"] == 3

def test_demo_simulate_upload_success():
    client.post("/demo/seed")
    response = client.post(
        "/demo/simulate-upload",
        data={"camera_id": "CAM-DEMO-01", "demo_type": "P1001"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "video_id" in data

def test_demo_simulate_upload_camera_not_found():
    response = client.post(
        "/demo/simulate-upload",
        data={"camera_id": "INVALID-CAMERA-ID", "demo_type": "P1001"}
    )
    assert response.status_code == 404
