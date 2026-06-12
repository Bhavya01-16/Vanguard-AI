from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.models.domain import Camera
from app.schemas.domain import CameraCreate, CameraResponse

router = APIRouter(prefix="/cameras", tags=["Cameras"])

@router.post("/", response_model=CameraResponse)
def create_camera(camera_in: CameraCreate, db: Session = Depends(get_db)):
    db_camera = db.query(Camera).filter(Camera.camera_id == camera_in.camera_id).first()
    if db_camera:
        raise HTTPException(status_code=400, detail="Camera ID already exists")
    
    new_camera = Camera(**camera_in.model_dump())
    db.add(new_camera)
    db.commit()
    db.refresh(new_camera)
    return new_camera

@router.get("/", response_model=List[CameraResponse])
def get_cameras(db: Session = Depends(get_db)):
    return db.query(Camera).all()
