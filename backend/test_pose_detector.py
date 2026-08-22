"""
Test script for PoseDetector module
"""
import cv2
import numpy as np
from pose_detector import PoseDetector, detect_pose_in_video
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_test_video(output_path: str = "test_video.mp4", duration_seconds: int = 3):
    """
    Create a simple test video with a moving circle (simulating a person)
    
    Args:
        output_path: Path to save test video
        duration_seconds: Duration of video in seconds
    """
    width, height = 640, 480
    fps = 30
    total_frames = fps * duration_seconds
    
    # Define codec and create VideoWriter
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    logger.info(f"Creating test video: {output_path} ({duration_seconds}s, {total_frames} frames)")
    
    for i in range(total_frames):
        # Create blank frame
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Draw a moving circle (simulating a person)
        x = int(width * 0.3 + (width * 0.4) * (i / total_frames))
        y = height // 2
        cv2.circle(frame, (x, y), 50, (255, 255, 255), -1)
        
        # Add frame number
        cv2.putText(
            frame, 
            f"Frame {i}", 
            (10, 30), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            1, 
            (255, 255, 255), 
            2
        )
        
        out.write(frame)
    
    out.release()
    logger.info(f"Test video created: {output_path}")
    return output_path


def test_single_frame():
    """Test processing a single frame"""
    logger.info("=== Test 1: Single Frame Processing ===")
    
    # Create a test frame
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(frame, "Test Frame", (200, 240), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    
    # Initialize detector
    detector = PoseDetector()
    
    # Process frame
    pose_frame = detector.process_frame(frame, frame_number=0, timestamp=0.0)
    
    logger.info(f"Pose detected: {pose_frame.detected}")
    logger.info(f"Number of landmarks: {len(pose_frame.landmarks)}")
    
    if pose_frame.detected:
        # Print some landmark info
        for name in ["nose", "left_shoulder", "right_shoulder", "left_hip", "right_hip"]:
            if name in pose_frame.landmarks:
                lm = pose_frame.landmarks[name]
                logger.info(f"{name}: x={lm.x:.3f}, y={lm.y:.3f}, visibility={lm.visibility:.3f}")
    
    detector.close()
    logger.info("✓ Single frame test complete\n")


def test_video_processing():
    """Test processing a full video"""
    logger.info("=== Test 2: Video Processing ===")
    
    # Create test video
    video_path = create_test_video("test_video.mp4", duration_seconds=2)
    
    # Progress callback
    def progress_callback(current, total):
        if current % 10 == 0:
            percent = (current / total) * 100
            logger.info(f"Progress: {percent:.1f}%")
    
    # Process video
    pose_frames, video_info = detect_pose_in_video(
        video_path,
        output_json_path="test_landmarks.json",
        frame_skip=1,
        progress_callback=progress_callback
    )
    
    logger.info("\n--- Video Info ---")
    for key, value in video_info.items():
        logger.info(f"{key}: {value}")
    
    logger.info(f"\n--- Pose Frames ---")
    logger.info(f"Total pose frames: {len(pose_frames)}")
    logger.info(f"Detected frames: {sum(1 for pf in pose_frames if pf.detected)}")
    
    logger.info("✓ Video processing test complete\n")


def test_drawing_landmarks():
    """Test drawing landmarks on frames"""
    logger.info("=== Test 3: Drawing Landmarks ===")
    
    # Create a simple frame
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Initialize detector
    detector = PoseDetector()
    
    # Process frame
    pose_frame = detector.process_frame(frame, frame_number=0, timestamp=0.0)
    
    # Draw landmarks
    annotated_frame = detector.draw_landmarks(frame.copy(), pose_frame)
    
    # Save annotated frame
    cv2.imwrite("test_annotated_frame.jpg", annotated_frame)
    logger.info("Saved annotated frame to test_annotated_frame.jpg")
    
    detector.close()
    logger.info("✓ Drawing landmarks test complete\n")


def test_json_serialization():
    """Test saving and loading landmarks JSON"""
    logger.info("=== Test 4: JSON Serialization ===")
    
    # Create test video
    video_path = create_test_video("test_video.mp4", duration_seconds=1)
    
    detector = PoseDetector()
    
    # Process and save
    pose_frames, _ = detector.process_video(video_path, frame_skip=5)
    detector.save_landmarks_json(pose_frames, "test_landmarks.json")
    
    # Load back
    loaded_frames = detector.load_landmarks_json("test_landmarks.json")
    
    logger.info(f"Original frames: {len(pose_frames)}")
    logger.info(f"Loaded frames: {len(loaded_frames)}")
    logger.info(f"Match: {len(pose_frames) == len(loaded_frames)}")
    
    # Compare first frame
    if pose_frames and loaded_frames:
        orig = pose_frames[0]
        loaded = loaded_frames[0]
        logger.info(f"First frame - Original detected: {orig.detected}, Loaded detected: {loaded.detected}")
        logger.info(f"First frame - Original landmarks: {len(orig.landmarks)}, Loaded landmarks: {len(loaded.landmarks)}")
    
    detector.close()
    logger.info("✓ JSON serialization test complete\n")


if __name__ == "__main__":
    logger.info("Starting PoseDetector tests...\n")
    
    try:
        test_single_frame()
        test_video_processing()
        test_drawing_landmarks()
        test_json_serialization()
        
        logger.info("=" * 50)
        logger.info("All tests completed successfully!")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Test failed with error: {str(e)}", exc_info=True)
