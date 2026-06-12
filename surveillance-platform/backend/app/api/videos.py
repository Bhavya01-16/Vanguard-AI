import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.domain import Video, Camera
from app.schemas.domain import VideoResponse
from app.core.config import settings
from app.workers.celery_worker import process_video_task

router = APIRouter(prefix="/videos", tags=["Videos"])

@router.post("/upload")
async def upload_video(
    camera_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Check if camera exists
    camera = db.query(Camera).filter(Camera.camera_id == camera_id).first()
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")

    # Generate unique ID for the video
    video_id = f"VID{uuid.uuid4().hex[:8].upper()}"
    
    # Save file
    os.makedirs(settings.VIDEO_STORAGE_PATH, exist_ok=True)
    file_path = os.path.join(settings.VIDEO_STORAGE_PATH, f"{video_id}_{file.filename}")
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
        
    # Save to database
    new_video = Video(
        video_id=video_id,
        camera_id=camera_id,
        file_path=file_path,
    )
    db.add(new_video)
    db.commit()
    db.refresh(new_video)
    
    # Enqueue background task
    process_video_task.delay(video_id=video_id, file_path=file_path)
    
    return {"video_id": video_id}

@router.get("/", response_model=List[VideoResponse])
def get_videos(db: Session = Depends(get_db)):
    return db.query(Video).all()
