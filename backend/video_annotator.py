"""
Video Annotation and Overlay System
Draws skeletons, angles, scores, and feedback on video frames
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path

from pose_detector import PoseFrame, PoseDetector
from biomechanics import FrameBiomechanics
from scoring_engine import VideoAnalysisResult, TechniqueScore

logger = logging.getLogger(__name__)


class VideoAnnotator:
    """
    Annotate video frames with pose skeleton, measurements, and scores
    """
    
    # Color scheme
    COLORS = {
        "excellent": (0, 255, 0),      # Green
        "good": (0, 200, 255),          # Light blue
        "acceptable": (0, 165, 255),    # Orange
        "needs_improvement": (0, 0, 255),  # Red
        "skeleton": (255, 255, 255),    # White
        "text_bg": (0, 0, 0),           # Black
        "angle_arc": (255, 255, 0),     # Cyan
    }
    
    # MediaPipe pose connections
    POSE_CONNECTIONS = [
        # Face
        (0, 1), (1, 2), (2, 3), (3, 7),
        (0, 4), (4, 5), (5, 6), (6, 8),
        (9, 10),
        # Upper body
        (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21),
        (12, 14), (14, 16), (16, 18), (16, 20), (16, 22),
        (11, 23), (12, 24), (23, 24),
        # Lower body
        (23, 25), (25, 27), (27, 29), (27, 31),
        (24, 26), (26, 28), (28, 30), (28, 32),
    ]
    
    def __init__(self, video_width: int, video_height: int):
        """
        Initialize video annotator
        
        Args:
            video_width: Video width in pixels
            video_height: Video height in pixels
        """
        self.video_width = video_width
        self.video_height = video_height
        self.pose_detector = PoseDetector()
        logger.info(f"VideoAnnotator initialized for {video_width}x{video_height}")
    
    def _denormalize_point(self, x: float, y: float) -> Tuple[int, int]:
        """
        Convert normalized coordinates to pixel coordinates
        
        Args:
            x: Normalized x (0-1)
            y: Normalized y (0-1)
            
        Returns:
            (pixel_x, pixel_y)
        """
        return (int(x * self.video_width), int(y * self.video_height))
    
    def _get_grade_color(self, grade: str) -> Tuple[int, int, int]:
        """Get color based on grade"""
        return self.COLORS.get(grade, self.COLORS["skeleton"])
    
    def draw_skeleton(
        self,
        frame: np.ndarray,
        pose_frame: PoseFrame,
        color: Optional[Tuple[int, int, int]] = None,
        thickness: int = 2
    ) -> np.ndarray:
        """
        Draw pose skeleton on frame
        
        Args:
            frame: Video frame
            pose_frame: PoseFrame with landmarks
            color: Optional color override
            thickness: Line thickness
            
        Returns:
            Annotated frame
        """
        if not pose_frame.detected:
            return frame
        
        if color is None:
            color = self.COLORS["skeleton"]
        
        landmarks = pose_frame.landmarks
        landmark_positions = {}
        
        # Draw landmarks as circles
        for name, landmark in landmarks.items():
            if landmark.visibility > 0.5:
                x, y = self._denormalize_point(landmark.x, landmark.y)
                landmark_positions[name] = (x, y)
                cv2.circle(frame, (x, y), 5, color, -1)
        
        # Draw connections
        landmark_names = list(self.pose_detector.LANDMARK_NAMES)
        for connection in self.POSE_CONNECTIONS:
            idx1, idx2 = connection
            name1 = landmark_names[idx1]
            name2 = landmark_names[idx2]
            
            if name1 in landmark_positions and name2 in landmark_positions:
                pt1 = landmark_positions[name1]
                pt2 = landmark_positions[name2]
                cv2.line(frame, pt1, pt2, color, thickness)
        
        return frame
    
    def draw_angle(
        self,
        frame: np.ndarray,
        pose_frame: PoseFrame,
        point1_name: str,
        point2_name: str,  # Vertex
        point3_name: str,
        angle_value: float,
        label: str = None,
        color: Tuple[int, int, int] = None
    ) -> np.ndarray:
        """
        Draw angle measurement with arc
        
        Args:
            frame: Video frame
            pose_frame: PoseFrame with landmarks
            point1_name: First point landmark name
            point2_name: Vertex landmark name
            point3_name: Third point landmark name
            angle_value: Angle value in degrees
            label: Optional label text
            color: Optional color
            
        Returns:
            Annotated frame
        """
        if not pose_frame.detected:
            return frame
        
        landmarks = pose_frame.landmarks
        if not all(p in landmarks for p in [point1_name, point2_name, point3_name]):
            return frame
        
        if color is None:
            color = self.COLORS["angle_arc"]
        
        # Get points
        p1 = landmarks[point1_name]
        p2 = landmarks[point2_name]  # Vertex
        p3 = landmarks[point3_name]
        
        # Convert to pixel coordinates
        x1, y1 = self._denormalize_point(p1.x, p1.y)
        x2, y2 = self._denormalize_point(p2.x, p2.y)
        x3, y3 = self._denormalize_point(p3.x, p3.y)
        
        # Draw angle arc
        # Calculate angle for arc
        v1 = np.array([x1 - x2, y1 - y2])
        v2 = np.array([x3 - x2, y3 - y2])
        
        angle1 = np.degrees(np.arctan2(v1[1], v1[0]))
        angle2 = np.degrees(np.arctan2(v2[1], v2[0]))
        
        # Draw arc
        arc_radius = 30
        cv2.ellipse(
            frame,
            (x2, y2),
            (arc_radius, arc_radius),
            0,
            angle1,
            angle2,
            color,
            2
        )
        
        # Draw text
        text = f"{angle_value:.0f}°"
        if label:
            text = f"{label}: {text}"
        
        text_pos = (x2 + 10, y2 - 10)
        self._draw_text_with_background(frame, text, text_pos, color)
        
        return frame
    
    def draw_score_overlay(
        self,
        frame: np.ndarray,
        score: float,
        grade: str,
        position: str = "top_left"
    ) -> np.ndarray:
        """
        Draw score overlay on frame
        
        Args:
            frame: Video frame
            score: Score value (0-100)
            grade: Grade string
            position: Position on frame ("top_left", "top_right", etc.)
            
        Returns:
            Annotated frame
        """
        color = self._get_grade_color(grade)
        
        # Determine position
        if position == "top_left":
            x, y = 20, 50
        elif position == "top_right":
            x, y = self.video_width - 200, 50
        elif position == "bottom_left":
            x, y = 20, self.video_height - 50
        else:  # bottom_right
            x, y = self.video_width - 200, self.video_height - 50
        
        # Draw background
        overlay = frame.copy()
        cv2.rectangle(overlay, (x-10, y-35), (x+180, y+10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw score text
        score_text = f"Score: {score:.1f}"
        cv2.putText(frame, score_text, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Draw grade text
        grade_text = f"Grade: {grade.upper()}"
        cv2.putText(frame, grade_text, (x, y+5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame
    
    def draw_feedback_overlay(
        self,
        frame: np.ndarray,
        feedback_messages: List[str],
        max_messages: int = 3
    ) -> np.ndarray:
        """
        Draw feedback messages on frame
        
        Args:
            frame: Video frame
            feedback_messages: List of feedback strings
            max_messages: Maximum number of messages to display
            
        Returns:
            Annotated frame
        """
        if not feedback_messages:
            return frame
        
        # Position at bottom of frame
        y_start = self.video_height - 150
        x = 20
        
        # Draw semi-transparent background
        overlay = frame.copy()
        bg_height = min(len(feedback_messages), max_messages) * 30 + 20
        cv2.rectangle(
            overlay,
            (x-10, y_start-10),
            (self.video_width - 20, y_start + bg_height),
            (0, 0, 0),
            -1
        )
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw feedback messages
        for i, message in enumerate(feedback_messages[:max_messages]):
            y = y_start + i * 30
            # Truncate long messages
            if len(message) > 80:
                message = message[:77] + "..."
            cv2.putText(
                frame,
                message,
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )
        
        return frame
    
    def draw_technique_label(
        self,
        frame: np.ndarray,
        technique_name: str,
        position: Tuple[int, int] = None
    ) -> np.ndarray:
        """
        Draw technique label on frame
        
        Args:
            frame: Video frame
            technique_name: Name of detected technique
            position: Optional position (default: top center)
            
        Returns:
            Annotated frame
        """
        if position is None:
            position = (self.video_width // 2 - 100, 30)
        
        # Draw background
        text_size = cv2.getTextSize(technique_name, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        x, y = position
        
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x - 10, y - 30),
            (x + text_size[0] + 10, y + 5),
            (0, 100, 200),
            -1
        )
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw text
        cv2.putText(
            frame,
            technique_name,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )
        
        return frame
    
    def _draw_text_with_background(
        self,
        frame: np.ndarray,
        text: str,
        position: Tuple[int, int],
        color: Tuple[int, int, int]
    ):
        """Draw text with semi-transparent background"""
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        thickness = 1
        
        # Get text size
        text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
        
        # Draw background
        x, y = position
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x - 2, y - text_size[1] - 2),
            (x + text_size[0] + 2, y + 2),
            self.COLORS["text_bg"],
            -1
        )
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Draw text
        cv2.putText(frame, text, position, font, font_scale, color, thickness)
    
    def annotate_frame(
        self,
        frame: np.ndarray,
        pose_frame: PoseFrame,
        frame_biomechanics: FrameBiomechanics,
        frame_score: float,
        frame_grade: str,
        current_technique: Optional[TechniqueScore] = None,
        show_angles: bool = True,
        show_skeleton: bool = True
    ) -> np.ndarray:
        """
        Annotate a single frame with all information
        
        Args:
            frame: Video frame
            pose_frame: PoseFrame with landmarks
            frame_biomechanics: FrameBiomechanics with measurements
            frame_score: Frame score
            frame_grade: Frame grade
            current_technique: Currently detected technique (if any)
            show_angles: Whether to show angle measurements
            show_skeleton: Whether to show skeleton
            
        Returns:
            Fully annotated frame
        """
        annotated = frame.copy()
        
        if not pose_frame.detected:
            # Draw "No pose detected" message
            cv2.putText(
                annotated,
                "No pose detected",
                (self.video_width // 2 - 100, self.video_height // 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )
            return annotated
        
        # Determine skeleton color based on grade
        skeleton_color = self._get_grade_color(frame_grade)
        
        # Draw skeleton
        if show_skeleton:
            annotated = self.draw_skeleton(annotated, pose_frame, skeleton_color, thickness=2)
        
        # Draw key angles
        if show_angles and frame_biomechanics.angles:
            # Left knee
            if "left_knee_angle" in frame_biomechanics.angles:
                annotated = self.draw_angle(
                    annotated,
                    pose_frame,
                    "left_hip",
                    "left_knee",
                    "left_ankle",
                    frame_biomechanics.angles["left_knee_angle"],
                    label="L Knee"
                )
            
            # Right knee
            if "right_knee_angle" in frame_biomechanics.angles:
                annotated = self.draw_angle(
                    annotated,
                    pose_frame,
                    "right_hip",
                    "right_knee",
                    "right_ankle",
                    frame_biomechanics.angles["right_knee_angle"],
                    label="R Knee"
                )
        
        # Draw score overlay
        annotated = self.draw_score_overlay(annotated, frame_score, frame_grade, "top_right")
        
        # Draw technique label if detected
        if current_technique:
            technique_display = current_technique.technique_name.replace("_", " ").title()
            annotated = self.draw_technique_label(annotated, technique_display)
            
            # Draw technique feedback
            if current_technique.feedback:
                annotated = self.draw_feedback_overlay(annotated, current_technique.feedback)
        
        return annotated
    
    def annotate_video(
        self,
        input_video_path: str,
        output_video_path: str,
        pose_frames: List[PoseFrame],
        biomechanics_frames: List[FrameBiomechanics],
        analysis_result: VideoAnalysisResult,
        progress_callback: Optional[callable] = None
    ) -> bool:
        """
        Annotate entire video with analysis results
        
        Args:
            input_video_path: Path to input video
            output_video_path: Path to save annotated video
            pose_frames: List of PoseFrame objects
            biomechanics_frames: List of FrameBiomechanics
            analysis_result: VideoAnalysisResult with scores
            progress_callback: Optional callback(current, total)
            
        Returns:
            True if successful
        """
        logger.info(f"Annotating video: {input_video_path} -> {output_video_path}")
        
        # Open input video
        cap = cv2.VideoCapture(input_video_path)
        if not cap.isOpened():
            logger.error(f"Could not open video: {input_video_path}")
            return False
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Create output video writer with H.264 codec for web compatibility
        # Try H264 first, fallback to mp4v if not available
        fourcc_options = [
            ('avc1', 'H.264 - best web compatibility'),
            ('H264', 'H.264 alternative'),
            ('X264', 'x264 codec'),
            ('mp4v', 'MPEG-4 fallback')
        ]
        
        out = None
        for fourcc_code, description in fourcc_options:
            try:
                fourcc = cv2.VideoWriter_fourcc(*fourcc_code)
                out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
                
                if out.isOpened():
                    logger.info(f"Using {fourcc_code} codec ({description})")
                    break
                else:
                    out.release()
            except Exception as e:
                logger.warning(f"Failed to use {fourcc_code} codec: {e}")
        
        if not out or not out.isOpened():
            logger.error(f"Could not create output video: {output_video_path}")
            cap.release()
            return False
        
        logger.info(f"Processing {total_frames} frames at {fps} fps")
        
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Get corresponding data for this frame
            pose_frame = pose_frames[frame_idx] if frame_idx < len(pose_frames) else None
            bio_frame = biomechanics_frames[frame_idx] if frame_idx < len(biomechanics_frames) else None
            
            # Determine frame score and grade
            if bio_frame and bio_frame.detected:
                frame_score = bio_frame.balance_metrics.get("balance_score", 0.5) * 100
                if frame_score >= 80:
                    frame_grade = "good"
                elif frame_score >= 60:
                    frame_grade = "acceptable"
                else:
                    frame_grade = "needs_improvement"
            else:
                frame_score = 0
                frame_grade = "needs_improvement"
            
            # Find current technique (if any)
            current_technique = None
            for technique in analysis_result.techniques_detected:
                start, end = technique.frame_range
                if start <= frame_idx <= end:
                    current_technique = technique
                    break
            
            # Annotate frame
            if pose_frame and bio_frame:
                annotated_frame = self.annotate_frame(
                    frame,
                    pose_frame,
                    bio_frame,
                    frame_score,
                    frame_grade,
                    current_technique,
                    show_angles=True,
                    show_skeleton=True
                )
            else:
                annotated_frame = frame
            
            # Write frame
            out.write(annotated_frame)
            
            # Progress callback
            if progress_callback:
                progress_callback(frame_idx, total_frames)
            
            frame_idx += 1
        
        # Release resources
        cap.release()
        out.release()
        
        logger.info(f"Video annotation complete: {output_video_path}")
        return True
    
    def close(self):
        """Release resources"""
        if self.pose_detector:
            self.pose_detector.close()
            logger.info("VideoAnnotator closed")


if __name__ == "__main__":
    # Test video annotator
    print("Testing VideoAnnotator...")
    
    annotator = VideoAnnotator(640, 480)
    print(f"✓ VideoAnnotator initialized for 640x480")
    
    # Create a test frame
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Add score overlay test
    test_frame = annotator.draw_score_overlay(test_frame, 85.5, "good")
    
    # Add feedback overlay test
    feedback = [
        "Good balance!",
        "Increase kick height",
        "Keep support leg straight"
    ]
    test_frame = annotator.draw_feedback_overlay(test_frame, feedback)
    
    # Add technique label test
    test_frame = annotator.draw_technique_label(test_frame, "Front Kick")
    
    # Save test frame
    cv2.imwrite("test_annotation.jpg", test_frame)
    print("✓ Saved test annotation to test_annotation.jpg")
    
    annotator.close()
    print("\n✓ VideoAnnotator test complete!")
