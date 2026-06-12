from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.session import Base
from pgvector.sqlalchemy import Vector # We'll need pgvector extension in postgres
from datetime import datetime

class Camera(Base):
    __tablename__ = "cameras"
    
    camera_id = Column(String, primary_key=True, index=True)
    camera_name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(String)
    
    videos = relationship("Video", back_populates="camera")
    tracks = relationship("Track", back_populates="camera")

class Video(Base):
    __tablename__ = "videos"
    
    video_id = Column(String, primary_key=True, index=True)
    camera_id = Column(String, ForeignKey("cameras.camera_id"))
    upload_time = Column(DateTime, default=datetime.utcnow)
    file_path = Column(String, nullable=False)
    duration = Column(Integer) # duration in seconds
    
    camera = relationship("Camera", back_populates="videos")
    tracks = relationship("Track", back_populates="video")

class Track(Base):
    __tablename__ = "tracks"
    
    track_id = Column(String, primary_key=True, index=True)
    camera_id = Column(String, ForeignKey("cameras.camera_id"))
    video_id = Column(String, ForeignKey("videos.video_id"))
    object_type = Column(String, nullable=False) # e.g. "person", "car"
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    frames_seen = Column(Integer, default=0)
    
    camera = relationship("Camera", back_populates="tracks")
    video = relationship("Video", back_populates="tracks")
    reid_matches = relationship("ReIDMatch", back_populates="track")

class ReIDMatch(Base):
    __tablename__ = "reid_matches"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    global_person_id = Column(String, index=True)
    track_id = Column(String, ForeignKey("tracks.track_id"))
    embedding_vector = Column(Vector(512)) # OSNet produces 512D embeddings by default
    
    track = relationship("Track", back_populates="reid_matches")

class MovementHistory(Base):
    __tablename__ = "movement_history"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    global_person_id = Column(String, index=True)
    camera_id = Column(String, ForeignKey("cameras.camera_id"))
    timestamp = Column(DateTime)
    latitude = Column(Float)
    longitude = Column(Float)
