from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class CameraBase(BaseModel):
    camera_name: str
    latitude: float
    longitude: float
    location: Optional[str] = None

class CameraCreate(CameraBase):
    camera_id: str

class CameraResponse(CameraBase):
    camera_id: str
    
    class Config:
        from_attributes = True

class VideoResponse(BaseModel):
    video_id: str
    camera_id: str
    upload_time: datetime
    file_path: str
    duration: Optional[int] = None
    
    class Config:
        from_attributes = True

class TrackResponse(BaseModel):
    track_id: str
    camera_id: str
    object_type: str
    start_time: datetime
    end_time: datetime
    frames_seen: int

    class Config:
        from_attributes = True
