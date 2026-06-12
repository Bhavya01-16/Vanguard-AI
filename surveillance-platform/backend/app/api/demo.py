from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
import uuid
from typing import Dict, Any

from app.database.session import get_db
from app.models.domain import Camera, Video, Track, ReIDMatch, MovementHistory
from app.workers.celery_worker import process_simulated_video_task

router = APIRouter(prefix="/demo", tags=["Demo"])

@router.post("/seed")
def seed_demo_data(db: Session = Depends(get_db)) -> Dict[str, Any]:
    try:
        # Clear existing demo movement history, reid matches, tracks, and videos
        db.query(MovementHistory).filter(
            MovementHistory.global_person_id.in_(["P1001", "P1002", "P1003"])
        ).delete(synchronize_session=False)
        
        db.query(ReIDMatch).filter(
            ReIDMatch.global_person_id.in_(["P1001", "P1002", "P1003"])
        ).delete(synchronize_session=False)
        
        demo_video_ids = db.query(Video.video_id).filter(
            Video.video_id.like("VID-DEMO%") | Video.video_id.like("VID-SIM%")
        ).all()
        demo_video_ids = [v[0] for v in demo_video_ids]
        
        if demo_video_ids:
            db.query(Track).filter(Track.video_id.in_(demo_video_ids)).delete(synchronize_session=False)
            db.query(Video).filter(Video.video_id.in_(demo_video_ids)).delete(synchronize_session=False)
            
        demo_cam_ids = ["CAM-DEMO-01", "CAM-DEMO-02", "CAM-DEMO-03"]
        db.query(Camera).filter(Camera.camera_id.in_(demo_cam_ids)).delete(synchronize_session=False)
        
        db.commit()

        # Add Demo Cameras
        cameras = [
            Camera(camera_id="CAM-DEMO-01", camera_name="Main Gate Entrance", latitude=40.7128, longitude=-74.0060, location="North Avenue Entrance"),
            Camera(camera_id="CAM-DEMO-02", camera_name="Central Plaza Courtyard", latitude=40.7150, longitude=-74.0090, location="Main Quadrangle"),
            Camera(camera_id="CAM-DEMO-03", camera_name="South Parking Lot", latitude=40.7180, longitude=-74.0040, location="Visitor Parking B")
        ]
        for c in cameras:
            db.add(c)
            
        # Add Demo Videos
        videos = [
            Video(video_id="VID-DEMO-01", camera_id="CAM-DEMO-01", file_path="/app/storage/videos/demo_gate.mp4", duration=60),
            Video(video_id="VID-DEMO-02", camera_id="CAM-DEMO-02", file_path="/app/storage/videos/demo_plaza.mp4", duration=60),
            Video(video_id="VID-DEMO-03", camera_id="CAM-DEMO-03", file_path="/app/storage/videos/demo_parking.mp4", duration=60)
        ]
        for v in videos:
            db.add(v)
            
        db.commit()
        
        # Seed Track History for Person P1001 (moving Gate -> Plaza -> Parking)
        base_time = datetime.utcnow() - timedelta(hours=1)
        
        # Gate Track
        t1 = Track(track_id="VID-DEMO-01_T1", camera_id="CAM-DEMO-01", video_id="VID-DEMO-01", object_type="person",
                   start_time=base_time, end_time=base_time + timedelta(seconds=20), frames_seen=500)
        db.add(t1)
        db.add(ReIDMatch(global_person_id="P1001", track_id="VID-DEMO-01_T1", embedding_vector=[0.01]*512))
        db.add(MovementHistory(global_person_id="P1001", camera_id="CAM-DEMO-01", timestamp=base_time + timedelta(seconds=10), latitude=40.7128, longitude=-74.0060))
        
        # Plaza Track
        t2 = Track(track_id="VID-DEMO-02_T1", camera_id="CAM-DEMO-02", video_id="VID-DEMO-02", object_type="person",
                   start_time=base_time + timedelta(minutes=5), end_time=base_time + timedelta(minutes=5, seconds=25), frames_seen=600)
        db.add(t2)
        db.add(ReIDMatch(global_person_id="P1001", track_id="VID-DEMO-02_T1", embedding_vector=[0.02]*512))
        db.add(MovementHistory(global_person_id="P1001", camera_id="CAM-DEMO-02", timestamp=base_time + timedelta(minutes=5, seconds=12), latitude=40.7150, longitude=-74.0090))
        
        # Parking Track
        t3 = Track(track_id="VID-DEMO-03_T1", camera_id="CAM-DEMO-03", video_id="VID-DEMO-03", object_type="person",
                   start_time=base_time + timedelta(minutes=12), end_time=base_time + timedelta(minutes=12, seconds=15), frames_seen=400)
        db.add(t3)
        db.add(ReIDMatch(global_person_id="P1001", track_id="VID-DEMO-03_T1", embedding_vector=[0.03]*512))
        db.add(MovementHistory(global_person_id="P1001", camera_id="CAM-DEMO-03", timestamp=base_time + timedelta(minutes=12, seconds=7), latitude=40.7180, longitude=-74.0040))
        
        # Seed Track History for Person P1002 (moving Parking -> Plaza -> Gate)
        # Parking
        t4 = Track(track_id="VID-DEMO-03_T2", camera_id="CAM-DEMO-03", video_id="VID-DEMO-03", object_type="person",
                   start_time=base_time + timedelta(minutes=2), end_time=base_time + timedelta(minutes=2, seconds=30), frames_seen=700)
        db.add(t4)
        db.add(ReIDMatch(global_person_id="P1002", track_id="VID-DEMO-03_T2", embedding_vector=[0.11]*512))
        db.add(MovementHistory(global_person_id="P1002", camera_id="CAM-DEMO-03", timestamp=base_time + timedelta(minutes=2, seconds=15), latitude=40.7180, longitude=-74.0040))
        
        # Plaza
        t5 = Track(track_id="VID-DEMO-02_T2", camera_id="CAM-DEMO-02", video_id="VID-DEMO-02", object_type="person",
                   start_time=base_time + timedelta(minutes=8), end_time=base_time + timedelta(minutes=8, seconds=18), frames_seen=450)
        db.add(t5)
        db.add(ReIDMatch(global_person_id="P1002", track_id="VID-DEMO-02_T2", embedding_vector=[0.12]*512))
        db.add(MovementHistory(global_person_id="P1002", camera_id="CAM-DEMO-02", timestamp=base_time + timedelta(minutes=8, seconds=9), latitude=40.7150, longitude=-74.0090))
        
        # Gate
        t6 = Track(track_id="VID-DEMO-01_T2", camera_id="CAM-DEMO-01", video_id="VID-DEMO-01", object_type="person",
                   start_time=base_time + timedelta(minutes=15), end_time=base_time + timedelta(minutes=15, seconds=22), frames_seen=550)
        db.add(t6)
        db.add(ReIDMatch(global_person_id="P1002", track_id="VID-DEMO-01_T2", embedding_vector=[0.13]*512))
        db.add(MovementHistory(global_person_id="P1002", camera_id="CAM-DEMO-01", timestamp=base_time + timedelta(minutes=15, seconds=11), latitude=40.7128, longitude=-74.0060))
        
        db.commit()
        return {
            "status": "success", 
            "message": "Simulated multi-camera database seeded successfully! Trace 'P1001' or 'P1002' to view their tracks.",
            "seeded": {
                "cameras": len(cameras),
                "tracks": 6,
                "people": ["P1001", "P1002"]
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database seeding failed: {str(e)}")

@router.post("/simulate-upload")
def simulate_upload(
    camera_id: str = Form(...),
    demo_type: str = Form("P1001"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    # Verify camera exists
    camera = db.query(Camera).filter(Camera.camera_id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found. Please load demo data first.")
        
    video_id = f"VID-SIM-{uuid.uuid4().hex[:6].upper()}"
    file_path = f"/app/storage/videos/simulated_{video_id}.mp4"
    
    new_video = Video(
        video_id=video_id,
        camera_id=camera_id,
        file_path=file_path
    )
    db.add(new_video)
    db.commit()
    db.refresh(new_video)
    
    # Enqueue simulated background task
    process_simulated_video_task.delay(video_id=video_id, camera_id=camera_id, demo_type=demo_type)
    
    return {
        "status": "success",
        "video_id": video_id,
        "message": f"Simulated video {video_id} registered and is processing in the background."
    }
