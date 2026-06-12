import cv2
import uuid
from datetime import datetime, timedelta
import numpy as np

from ultralytics import YOLO
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.domain import Video, Track, ReIDMatch, MovementHistory, Camera
from app.cv_pipeline.reid import ReIDExtractor, compute_cosine_similarity

# Constants
CONFIDENCE_THRESHOLD = 0.5
TARGET_CLASSES = [0, 2, 3, 5, 7]  # Person(0), Car(2), Motorcycle(3), Bus(5), Truck(7) in COCO

class VideoProcessor:
    def __init__(self, video_id: str, file_path: str):
        self.video_id = video_id
        self.file_path = file_path
        # Initialize YOLOv8 and ByteTrack (bytetrack is built into ultralytics)
        self.yolo_model = YOLO("yolov8x.pt")
        self.reid_extractor = ReIDExtractor()
        
    def process(self):
        db: Session = SessionLocal()
        try:
            video = db.query(Video).filter(Video.video_id == self.video_id).first()
            if not video:
                print(f"Video {self.video_id} not found in DB")
                return
            
            camera = db.query(Camera).filter(Camera.camera_id == video.camera_id).first()
            if not camera:
                print("Camera not found")
                return

            # Keep track of local track states
            # map: track_id_local -> { 'type': str, 'frames_seen': int, 'embeddings': list, 'start_time': datetime, 'end_time': datetime }
            local_tracks = {}

            # Process video using YOLOv8 tracking
            # We use ByteTrack by specifying tracker="bytetrack.yaml"
            results = self.yolo_model.track(
                source=self.file_path,
                tracker="bytetrack.yaml",
                conf=CONFIDENCE_THRESHOLD,
                classes=TARGET_CLASSES,
                stream=True,
                verbose=False
            )

            # We need to compute timestamps based on fps
            cap = cv2.VideoCapture(self.file_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 30 # fallback
            
            # Update duration in DB if not set
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = int(frame_count / fps) if fps > 0 else 0
            if video.duration is None:
                video.duration = duration
                db.commit()

            base_time = video.upload_time or datetime.utcnow()
            
            frame_idx = 0
            
            for r in results:
                # r is a Results object for a single frame
                current_time = base_time + timedelta(seconds=(frame_idx / fps))
                
                boxes = r.boxes
                if boxes is not None and boxes.id is not None:
                    # extract boxes, classes, track ids
                    for box, cls, track_id in zip(boxes.xyxy, boxes.cls, boxes.id):
                        x1, y1, x2, y2 = map(int, box.tolist())
                        cls_id = int(cls.item())
                        t_id = int(track_id.item())
                        
                        cls_name = self.yolo_model.names[cls_id]
                        
                        if t_id not in local_tracks:
                            local_tracks[t_id] = {
                                "type": cls_name,
                                "frames_seen": 0,
                                "embeddings": [],
                                "start_time": current_time,
                                "end_time": current_time,
                                "db_track_id": f"{self.video_id}_T{t_id}"
                            }
                        
                        local_tracks[t_id]["frames_seen"] += 1
                        local_tracks[t_id]["end_time"] = current_time
                        
                        # If person, crop and extract embedding periodically (e.g. every 10 frames to save compute)
                        if cls_name == "person" and local_tracks[t_id]["frames_seen"] % 10 == 1:
                            # Original image is r.orig_img
                            crop = r.orig_img[max(0, y1):min(r.orig_img.shape[0], y2), max(0, x1):min(r.orig_img.shape[1], x2)]
                            if crop.size > 0:
                                # Convert BGR to RGB
                                crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                                emb = self.reid_extractor.extract([crop_rgb])[0]
                                local_tracks[t_id]["embeddings"].append(emb)

                frame_idx += 1

            cap.release()

            # Now save all tracks to DB and perform ReID matching
            for t_id, t_info in local_tracks.items():
                # Save Track
                new_track = Track(
                    track_id=t_info["db_track_id"],
                    camera_id=video.camera_id,
                    video_id=video.video_id,
                    object_type=t_info["type"],
                    start_time=t_info["start_time"],
                    end_time=t_info["end_time"],
                    frames_seen=t_info["frames_seen"]
                )
                db.add(new_track)
                
                # If it's a person, do ReID
                if t_info["type"] == "person" and t_info["embeddings"]:
                    # Compute average embedding for this track
                    avg_embedding = np.mean(t_info["embeddings"], axis=0)
                    avg_embedding = avg_embedding / np.linalg.norm(avg_embedding) # L2 normalize
                    
                    # Match with existing ReIDMatches
                    all_matches = db.query(ReIDMatch).all()
                    best_match_id = None
                    best_score = -1.0
                    
                    for m in all_matches:
                        # Vector in pgvector is a python list
                        m_vec = np.array(m.embedding_vector)
                        score = compute_cosine_similarity(avg_embedding, m_vec)
                        if score > best_score:
                            best_score = score
                            best_match_id = m.global_person_id
                    
                    # Threshold for ReID (e.g., 0.7)
                    if best_match_id and best_score > 0.7:
                        global_id = best_match_id
                    else:
                        global_id = f"P{uuid.uuid4().hex[:8].upper()}"
                        
                    # Save ReIDMatch
                    new_reid = ReIDMatch(
                        global_person_id=global_id,
                        track_id=t_info["db_track_id"],
                        embedding_vector=avg_embedding.tolist()
                    )
                    db.add(new_reid)
                    
                    # Save MovementHistory (we'll save one entry per track for simplicity, representing the path)
                    # Alternatively, could save multiple points. We'll save the midpoint time.
                    mid_time = t_info["start_time"] + (t_info["end_time"] - t_info["start_time"]) / 2
                    mh = MovementHistory(
                        global_person_id=global_id,
                        camera_id=video.camera_id,
                        timestamp=mid_time,
                        latitude=camera.latitude,
                        longitude=camera.longitude
                    )
                    db.add(mh)

            db.commit()
            print(f"Finished processing video: {self.video_id}")
            
        except Exception as e:
            print(f"Error processing video {self.video_id}: {e}")
            db.rollback()
        finally:
            db.close()
