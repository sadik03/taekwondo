"""
Person Detection Module using YOLOv8
Detects people in video frames and returns bounding boxes
"""
from ultralytics import YOLO
import cv2
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


@dataclass
class PersonBoundingBox:
    """Bounding box for detected person"""
    person_id: int  # Will be assigned by tracker
    bbox: Tuple[int, int, int, int]  # (x1, y1, x2, y2)
    confidence: float
    center: Tuple[float, float]  # (cx, cy) centroid


class PersonDetector:
    """
    Detect people in video frames using YOLOv8
    """
    
    def __init__(self, model_size='yolov8n.pt', confidence_threshold=0.5):
        """
        Initialize YOLO person detector
        
        Args:
            model_size: YOLO model size (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
                       n=nano (fastest), x=extra large (most accurate)
            confidence_threshold: Minimum confidence for detection (0.0-1.0)
        """
        self.model = YOLO(model_size)
        self.confidence_threshold = confidence_threshold
        logger.info(f"PersonDetector initialized with model={model_size}, confidence={confidence_threshold}")
    
    def detect_persons(self, frame: np.ndarray) -> List[PersonBoundingBox]:
        """
        Detect all people in a frame
        
        Args:
            frame: Input frame (BGR format from OpenCV)
            
        Returns:
            List of PersonBoundingBox objects
        """
        # Run YOLO detection (class 0 = person)
        results = self.model(frame, classes=[0], verbose=False)
        
        persons = []
        
        # Extract bounding boxes
        if len(results) > 0 and results[0].boxes is not None:
            for box in results[0].boxes:
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = box.conf[0].cpu().numpy()
                
                # Filter by confidence
                if confidence < self.confidence_threshold:
                    continue
                
                # Calculate centroid
                cx = (x1 + x2) / 2
                cy = (y1 + y2) / 2
                
                persons.append(PersonBoundingBox(
                    person_id=-1,  # Will be assigned by tracker
                    bbox=(int(x1), int(y1), int(x2), int(y2)),
                    confidence=float(confidence),
                    center=(cx, cy)
                ))
        
        logger.debug(f"Detected {len(persons)} persons in frame")
        return persons
    
    def draw_detections(
        self,
        frame: np.ndarray,
        persons: List[PersonBoundingBox],
        draw_labels: bool = True
    ) -> np.ndarray:
        """
        Draw bounding boxes on frame for visualization
        
        Args:
            frame: Input frame
            persons: List of detected persons
            draw_labels: Whether to draw labels with confidence
            
        Returns:
            Frame with bounding boxes drawn
        """
        annotated = frame.copy()
        
        for person in persons:
            x1, y1, x2, y2 = person.bbox
            
            # Draw bounding box
            color = (0, 255, 0)  # Green
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            if draw_labels:
                label = f"Person {person.person_id}: {person.confidence:.2f}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                label_y = max(y1 - 10, label_size[1])
                cv2.putText(
                    annotated, label, (x1, label_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2
                )
            
            # Draw centroid
            cx, cy = person.center
            cv2.circle(annotated, (int(cx), int(cy)), 5, (255, 0, 0), -1)
        
        return annotated


def test_person_detector():
    """Test person detector on sample image"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python person_detector.py <image_or_video_path>")
        return
    
    path = sys.argv[1]
    detector = PersonDetector()
    
    # Test on image
    if path.endswith(('.jpg', '.jpeg', '.png')):
        frame = cv2.imread(path)
        if frame is None:
            print(f"Error: Could not read image {path}")
            return
        
        persons = detector.detect_persons(frame)
        print(f"Detected {len(persons)} persons")
        
        for i, person in enumerate(persons):
            print(f"  Person {i}: bbox={person.bbox}, confidence={person.confidence:.2f}")
        
        # Draw and save
        annotated = detector.draw_detections(frame, persons)
        output_path = path.replace('.', '_detected.')
        cv2.imwrite(output_path, annotated)
        print(f"Saved annotated image to {output_path}")
    
    # Test on video
    elif path.endswith(('.mp4', '.avi', '.mov')):
        cap = cv2.VideoCapture(path)
        
        frame_count = 0
        total_detections = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            persons = detector.detect_persons(frame)
            total_detections += len(persons)
            frame_count += 1
            
            if frame_count % 30 == 0:
                print(f"Frame {frame_count}: {len(persons)} persons detected")
        
        cap.release()
        print(f"\nProcessed {frame_count} frames")
        print(f"Average detections per frame: {total_detections / frame_count:.2f}")
    
    else:
        print("Unsupported file format. Use .jpg, .png, .mp4, .avi, or .mov")


if __name__ == "__main__":
    test_person_detector()
