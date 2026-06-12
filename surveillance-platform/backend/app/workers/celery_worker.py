import os
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "surveillance_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(bind=True, max_retries=3)
def process_video_task(self, video_id: str, file_path: str):
    """
    Background task to process a video for object detection, tracking, and ReID.
    """
    print(f"Starting to process video: {video_id} at {file_path}")
    
    from app.cv_pipeline.processor import VideoProcessor
    processor = VideoProcessor(video_id=video_id, file_path=file_path)
    processor.process()
    
    return {"status": "Processing completed", "video_id": video_id}

@celery_app.task(bind=True)
def process_simulated_video_task(self, video_id: str, camera_id: str, demo_type: str = "P1001"):
    """
    Simulated background task to 'process' a video and auto-generate tracks.
    """
    import time
    from app.database.session import SessionLocal
    from app.models.domain import Video, Track, ReIDMatch, MovementHistory, Camera
    from datetime import datetime, timedelta
    import random
    import uuid

    print(f"Starting simulated video processing for {video_id} (camera: {camera_id}, type: {demo_type})")
    
    # Sleep for 3 seconds to simulate complex AI models running
    time.sleep(3)
    
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.video_id == video_id).first()
        if not video:
            print("Video not found in simulated processing")
            return {"status": "failed", "reason": "video not found"}
            
        camera = db.query(Camera).filter(Camera.camera_id == camera_id).first()
        if not camera:
            print("Camera not found in simulated processing")
            return {"status": "failed", "reason": "camera not found"}
            
        video.duration = 15
        
        # Base timestamp for this processing
        base_time = datetime.utcnow()
        
        # 1. Register a vehicle track (e.g. car)
        car_track_id = f"{video_id}_T1"
        db.add(Track(
            track_id=car_track_id,
            camera_id=camera_id,
            video_id=video_id,
            object_type="car",
            start_time=base_time,
            end_time=base_time + timedelta(seconds=12),
            frames_seen=360
        ))
        
        # 2. Register a person track based on demo_type
        if demo_type == "P1001":
            global_id = "P1001"
        elif demo_type == "P1002":
            global_id = "P1002"
        else:
            global_id = f"P{uuid.uuid4().hex[:8].upper()}"
            
        person_track_id = f"{video_id}_T2"
        db.add(Track(
            track_id=person_track_id,
            camera_id=camera_id,
            video_id=video_id,
            object_type="person",
            start_time=base_time + timedelta(seconds=2),
            end_time=base_time + timedelta(seconds=10),
            frames_seen=240
        ))
        
        db.add(ReIDMatch(
            global_person_id=global_id,
            track_id=person_track_id,
            embedding_vector=[random.uniform(-0.1, 0.1) for _ in range(512)]
        ))
        
        db.add(MovementHistory(
            global_person_id=global_id,
            camera_id=camera_id,
            timestamp=base_time + timedelta(seconds=6),
            latitude=camera.latitude,
            longitude=camera.longitude
        ))
        
        db.commit()
        print(f"Simulated processing complete for {video_id}. Registered person: {global_id}")
        return {"status": "success", "video_id": video_id, "person_detected": global_id}
        
    except Exception as e:
        db.rollback()
        print(f"Error in simulated task execution: {e}")
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()

