from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from app.database.session import get_db
from app.models.domain import Camera, Track, ReIDMatch, MovementHistory

router = APIRouter(prefix="/search", tags=["Search"])

@router.get("/person/{person_id}")
def search_person(person_id: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    # Find all tracks for this person_id
    matches = db.query(ReIDMatch).filter(ReIDMatch.global_person_id == person_id).all()
    if not matches:
        raise HTTPException(status_code=404, detail="Person not found")
        
    track_ids = [m.track_id for m in matches]
    tracks = db.query(Track).filter(Track.track_id.in_(track_ids)).all()
    
    locations = []
    for track in tracks:
        camera = db.query(Camera).filter(Camera.camera_id == track.camera_id).first()
        locations.append({
            "camera_id": camera.camera_id,
            "camera_name": camera.camera_name,
            "latitude": camera.latitude,
            "longitude": camera.longitude,
            "start_time": track.start_time,
            "end_time": track.end_time
        })
        
    # Sort locations chronologically
    locations.sort(key=lambda x: x["start_time"])
    
    return {
        "person_id": person_id,
        "locations": locations
    }

@router.get("/movement-map/{person_id}")
def get_movement_map(person_id: str, db: Session = Depends(get_db)):
    history = db.query(MovementHistory).filter(MovementHistory.global_person_id == person_id).order_by(MovementHistory.timestamp).all()
    
    if not history:
        raise HTTPException(status_code=404, detail="No movement history found for this person")
        
    path = []
    for h in history:
        path.append({
            "camera_id": h.camera_id,
            "timestamp": h.timestamp,
            "latitude": h.latitude,
            "longitude": h.longitude
        })
        
    return {
        "person_id": person_id,
        "path": path
    }

@router.get("/track/{track_id}")
def get_track(track_id: str, db: Session = Depends(get_db)):
    track = db.query(Track).filter(Track.track_id == track_id).first()
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    return track
