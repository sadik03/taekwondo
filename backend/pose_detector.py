"""
MediaPipe Pose Detection Module for Taekwondo Video Analysis
Detects 33 body landmarks from video frames using MediaPipe Tasks API
"""
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
from typing import List, Dict, Optional, Tuple, Callable
import logging
from dataclasses import dataclass, asdict
import json
import urllib.request
import os

from config import (
    MEDIAPIPE_MODEL_COMPLEXITY,
    MEDIAPIPE_MIN_DETECTION_CONFIDENCE,
    MEDIAPIPE_MIN_TRACKING_CONFIDENCE,
)

logger = logging.getLogger(__name__)


@dataclass
class Landmark:
    """Single landmark point"""
    x: float
    y: float
    z: float
    visibility: float


@dataclass
class PoseFrame:
    """Pose landmarks for a single frame"""
    frame_number: int
    timestamp: float
    landmarks: Dict[str, Landmark]
    detected: bool


class PoseDetector:
    """MediaPipe Pose Detector using Tasks API"""
    
    LANDMARK_NAMES = [
        "nose", "left_eye_inner", "left_eye", "left_eye_outer",
        "right_eye_inner", "right_eye", "right_eye_outer",
        "left_ear", "right_ear", "mouth_left", "mouth_right",
        "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
        "left_wrist", "right_wrist", "left_pinky", "right_pinky",
        "left_index", "right_index", "left_thumb", "right_thumb",
        "left_hip", "right_hip", "left_knee", "right_knee",
        "left_ankle", "right_ankle", "left_heel", "right_heel",
        "left_foot_index", "right_foot_index"
    ]
    
    MODEL_PATH = "pose_landmarker_lite.task"
    MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
    
    def __init__(
        self,
        model_complexity: int = MEDIAPIPE_MODEL_COMPLEXITY,
        min_detection_confidence: float = MEDIAPIPE_MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence: float = MEDIAPIPE_MIN_TRACKING_CONFIDENCE,
    ):
        """Initialize MediaPipe Pose detector using Tasks API"""
        if not os.path.exists(self.MODEL_PATH):
            logger.info(f"Downloading pose landmarker model from {self.MODEL_URL}")
            urllib.request.urlretrieve(self.MODEL_URL, self.MODEL_PATH)
            logger.info(f"Model downloaded to {self.MODEL_PATH}")
        
        base_options = python.BaseOptions(model_asset_path=self.MODEL_PATH)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            min_pose_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        
        self.detector = vision.PoseLandmarker.create_from_options(options)
        
        logger.info(
            f"PoseDetector initialized with detection_conf={min_detection_confidence}, "
            f"tracking_conf={min_tracking_confidence}"
        )
    
    def process_frame(
        self, 
        frame: np.ndarray, 
        frame_number: int, 
        timestamp: float
    ) -> PoseFrame:
        """Process a single frame and extract pose landmarks"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        detection_result = self.detector.detect(mp_image)
        
        if not detection_result.pose_landmarks or len(detection_result.pose_landmarks) == 0:
            return PoseFrame(
                frame_number=frame_number,
                timestamp=timestamp,
                landmarks={},
                detected=False
            )
        
        pose_landmarks = detection_result.pose_landmarks[0]
        landmarks = {}
        for idx, landmark in enumerate(pose_landmarks):
            if idx < len(self.LANDMARK_NAMES):
                landmarks[self.LANDMARK_NAMES[idx]] = Landmark(
                    x=landmark.x,
                    y=landmark.y,
                    z=landmark.z,
                    visibility=landmark.visibility if hasattr(landmark, 'visibility') else 1.0
                )
        
        return PoseFrame(
            frame_number=frame_number,
            timestamp=timestamp,
            landmarks=landmarks,
            detected=True
        )
    
    def draw_landmarks(
        self,
        frame: np.ndarray,
        pose_frame: PoseFrame,
        draw_connections: bool = True
    ) -> np.ndarray:
        """Draw pose landmarks on frame"""
        if not pose_frame.detected:
            return frame
        
        annotated_frame = frame.copy()
        height, width = frame.shape[:2]
        
        for name, landmark in pose_frame.landmarks.items():
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            color = (0, 255, 0) if landmark.visibility > 0.5 else (0, 165, 255)
            cv2.circle(annotated_frame, (x, y), 5, color, -1)
            cv2.circle(annotated_frame, (x, y), 6, (255, 255, 255), 1)
        
        if draw_connections:
            connections = self._get_pose_connections()
            for start_name, end_name in connections:
                if start_name in pose_frame.landmarks and end_name in pose_frame.landmarks:
                    start_lm = pose_frame.landmarks[start_name]
                    end_lm = pose_frame.landmarks[end_name]
                    
                    if start_lm.visibility > 0.5 and end_lm.visibility > 0.5:
                        start_point = (int(start_lm.x * width), int(start_lm.y * height))
                        end_point = (int(end_lm.x * width), int(end_lm.y * height))
                        cv2.line(annotated_frame, start_point, end_point, (0, 255, 0), 2)
        
        return annotated_frame
    
    def _get_pose_connections(self) -> List[Tuple[str, str]]:
        """Get list of landmark connections for drawing skeleton"""
        return [
            ("nose", "left_eye_inner"), ("left_eye_inner", "left_eye"),
            ("left_eye", "left_eye_outer"), ("left_eye_outer", "left_ear"),
            ("nose", "right_eye_inner"), ("right_eye_inner", "right_eye"),
            ("right_eye", "right_eye_outer"), ("right_eye_outer", "right_ear"),
            ("mouth_left", "mouth_right"),
            ("left_shoulder", "right_shoulder"), ("left_shoulder", "left_hip"),
            ("right_shoulder", "right_hip"), ("left_hip", "right_hip"),
            ("left_shoulder", "left_elbow"), ("left_elbow", "left_wrist"),
            ("left_wrist", "left_pinky"), ("left_wrist", "left_index"),
            ("left_wrist", "left_thumb"), ("left_pinky", "left_index"),
            ("right_shoulder", "right_elbow"), ("right_elbow", "right_wrist"),
            ("right_wrist", "right_pinky"), ("right_wrist", "right_index"),
            ("right_wrist", "right_thumb"), ("right_pinky", "right_index"),
            ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
            ("left_ankle", "left_heel"), ("left_ankle", "left_foot_index"),
            ("left_heel", "left_foot_index"),
            ("right_hip", "right_knee"), ("right_knee", "right_ankle"),
            ("right_ankle", "right_heel"), ("right_ankle", "right_foot_index"),
            ("right_heel", "right_foot_index"),
        ]
    
    def close(self):
        """Release resources"""
        if hasattr(self, 'detector'):
            self.detector.close()
        logger.info("PoseDetector closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def detect_pose_in_video(
    video_path: str,
    output_json_path: Optional[str] = None,
    output_dir: Optional[str] = None,
    max_frames: Optional[int] = None,
    frame_skip: int = 1,
    progress_callback: Optional[Callable[[int, int], None]] = None,
) -> Tuple[List[PoseFrame], Dict]:
    """Process entire video and extract pose landmarks from all frames"""
    logger.info(f"Starting pose detection on video: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = total_frames / fps if fps > 0 else 0
    
    if max_frames:
        total_frames = min(total_frames, max_frames)
    
    video_info = {
        "total_frames": total_frames,
        "fps": fps,
        "width": width,
        "height": height,
        "duration": duration,
    }
    
    logger.info(f"Video info: {total_frames} frames, {fps:.2f} fps, {width}x{height}, {duration:.2f}s")
    
    detector = PoseDetector()
    pose_frames = []
    
    try:
        frame_idx = 0
        processed_idx = 0
        while frame_idx < total_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Skip frames according to frame_skip
            if frame_idx % frame_skip == 0:
                timestamp = frame_idx / fps if fps > 0 else 0
                pose_frame = detector.process_frame(frame, frame_idx, timestamp)
                pose_frames.append(pose_frame)
                processed_idx += 1
                
                if progress_callback:
                    progress_callback(processed_idx, total_frames // frame_skip)
            
            frame_idx += 1
            
            if max_frames and frame_idx >= max_frames:
                break
        
        logger.info(f"Processed {len(pose_frames)} frames")
        
        detected_count = sum(1 for pf in pose_frames if pf.detected)
        detection_rate = detected_count / len(pose_frames) if pose_frames else 0
        logger.info(f"Pose detected in {detected_count}/{len(pose_frames)} frames ({detection_rate*100:.1f}%)")
        
        video_info["frames_processed"] = len(pose_frames)
        video_info["frames_detected"] = detected_count
        video_info["detection_rate"] = detection_rate
        
        # Save to JSON if path provided
        if output_json_path:
            save_pose_data(pose_frames, output_json_path, format="json")
        
        return pose_frames, video_info
        
    finally:
        cap.release()
        detector.close()


def save_pose_data(pose_frames: List[PoseFrame], output_path: str, format: str = "json"):
    """Save pose landmarks to file"""
    if format == "json":
        data = {
            "frames": [
                {
                    "frame_number": pf.frame_number,
                    "timestamp": pf.timestamp,
                    "detected": pf.detected,
                    "landmarks": {
                        name: asdict(landmark)
                        for name, landmark in pf.landmarks.items()
                    }
                }
                for pf in pose_frames
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Saved pose data to {output_path}")
    else:
        raise ValueError(f"Unsupported format: {format}")


def load_pose_data(input_path: str) -> List[PoseFrame]:
    """Load pose landmarks from JSON file"""
    with open(input_path, 'r') as f:
        data = json.load(f)
    
    pose_frames = []
    for frame_data in data["frames"]:
        landmarks = {
            name: Landmark(**lm_data)
            for name, lm_data in frame_data["landmarks"].items()
        }
        
        pose_frame = PoseFrame(
            frame_number=frame_data["frame_number"],
            timestamp=frame_data["timestamp"],
            landmarks=landmarks,
            detected=frame_data["detected"]
        )
        pose_frames.append(pose_frame)
    
    logger.info(f"Loaded {len(pose_frames)} frames from {input_path}")
    return pose_frames
