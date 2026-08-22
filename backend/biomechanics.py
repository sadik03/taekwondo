"""
Biomechanics Calculation Engine for Taekwondo Analysis
Calculates angles, distances, velocities, and other biomechanical measurements
"""
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from dataclasses import dataclass, asdict
from pose_detector import PoseFrame, Landmark

logger = logging.getLogger(__name__)


@dataclass
class AngleMeasurement:
    """Angle measurement between three points"""
    name: str  # e.g., "left_knee_angle"
    angle: float  # Angle in degrees
    point1: str  # First landmark name
    point2: str  # Vertex landmark name
    point3: str  # Third landmark name
    frame_number: int
    timestamp: float


@dataclass
class DistanceMeasurement:
    """Distance measurement between two points"""
    name: str
    distance: float  # Normalized distance
    point1: str
    point2: str
    frame_number: int
    timestamp: float


@dataclass
class VelocityMeasurement:
    """Velocity measurement for a landmark"""
    name: str
    velocity: float  # Pixels per second
    velocity_x: float
    velocity_y: float
    landmark_name: str
    frame_number: int
    timestamp: float


@dataclass
class FrameBiomechanics:
    """Complete biomechanics analysis for a single frame"""
    frame_number: int
    timestamp: float
    angles: Dict[str, float]  # angle_name -> angle_value
    distances: Dict[str, float]  # distance_name -> distance_value
    velocities: Dict[str, float]  # landmark_name -> velocity_value
    balance_metrics: Dict[str, float]
    detected: bool


class BiomechanicsCalculator:
    """
    Calculate biomechanical measurements from pose landmarks
    """
    
    def __init__(self, video_width: int = 640, video_height: int = 480):
        """
        Initialize biomechanics calculator
        
        Args:
            video_width: Video width in pixels (for denormalizing coordinates)
            video_height: Video height in pixels
        """
        self.video_width = video_width
        self.video_height = video_height
        logger.info(f"BiomechanicsCalculator initialized with resolution {video_width}x{video_height}")
    
    @staticmethod
    def calculate_angle(
        point1: Landmark,
        point2: Landmark,  # Vertex
        point3: Landmark
    ) -> float:
        """
        Calculate angle between three points (in degrees)
        Point2 is the vertex of the angle
        
        Args:
            point1: First point
            point2: Vertex point
            point3: Third point
            
        Returns:
            Angle in degrees (0-180)
        """
        # Convert to numpy arrays
        p1 = np.array([point1.x, point1.y])
        p2 = np.array([point2.x, point2.y])
        p3 = np.array([point3.x, point3.y])
        
        # Calculate vectors
        vector1 = p1 - p2
        vector2 = p3 - p2
        
        # Calculate angle using dot product
        cos_angle = np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2) + 1e-6)
        cos_angle = np.clip(cos_angle, -1.0, 1.0)  # Clip to avoid numerical errors
        angle = np.arccos(cos_angle)
        
        # Convert to degrees
        return np.degrees(angle)
    
    @staticmethod
    def calculate_angle_3d(
        point1: Landmark,
        point2: Landmark,  # Vertex
        point3: Landmark
    ) -> float:
        """
        Calculate 3D angle between three points
        
        Args:
            point1: First point
            point2: Vertex point
            point3: Third point
            
        Returns:
            Angle in degrees (0-180)
        """
        # Convert to numpy arrays with z coordinate
        p1 = np.array([point1.x, point1.y, point1.z])
        p2 = np.array([point2.x, point2.y, point2.z])
        p3 = np.array([point3.x, point3.y, point3.z])
        
        # Calculate vectors
        vector1 = p1 - p2
        vector2 = p3 - p2
        
        # Calculate angle
        cos_angle = np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2) + 1e-6)
        cos_angle = np.clip(cos_angle, -1.0, 1.0)
        angle = np.arccos(cos_angle)
        
        return np.degrees(angle)
    
    @staticmethod
    def calculate_distance(point1: Landmark, point2: Landmark) -> float:
        """
        Calculate Euclidean distance between two points (normalized)
        
        Args:
            point1: First point
            point2: Second point
            
        Returns:
            Distance (normalized, 0-1)
        """
        dx = point1.x - point2.x
        dy = point1.y - point2.y
        return np.sqrt(dx**2 + dy**2)
    
    @staticmethod
    def calculate_distance_3d(point1: Landmark, point2: Landmark) -> float:
        """
        Calculate 3D Euclidean distance between two points
        
        Args:
            point1: First point
            point2: Second point
            
        Returns:
            Distance
        """
        dx = point1.x - point2.x
        dy = point1.y - point2.y
        dz = point1.z - point2.z
        return np.sqrt(dx**2 + dy**2 + dz**2)
    
    def calculate_velocity(
        self,
        landmark_name: str,
        current_frame: PoseFrame,
        previous_frame: PoseFrame,
        fps: float = 30.0
    ) -> Optional[VelocityMeasurement]:
        """
        Calculate velocity of a landmark between two frames
        
        Args:
            landmark_name: Name of the landmark
            current_frame: Current frame
            previous_frame: Previous frame
            fps: Frames per second
            
        Returns:
            VelocityMeasurement or None if landmark not found
        """
        if not (current_frame.detected and previous_frame.detected):
            return None
        
        if landmark_name not in current_frame.landmarks or landmark_name not in previous_frame.landmarks:
            return None
        
        curr_lm = current_frame.landmarks[landmark_name]
        prev_lm = previous_frame.landmarks[landmark_name]
        
        # Calculate displacement in pixels
        dx = (curr_lm.x - prev_lm.x) * self.video_width
        dy = (curr_lm.y - prev_lm.y) * self.video_height
        
        # Calculate time difference
        time_diff = current_frame.timestamp - previous_frame.timestamp
        if time_diff == 0:
            time_diff = 1.0 / fps
        
        # Calculate velocity (pixels per second)
        velocity_x = dx / time_diff
        velocity_y = dy / time_diff
        velocity = np.sqrt(velocity_x**2 + velocity_y**2)
        
        return VelocityMeasurement(
            name=f"{landmark_name}_velocity",
            velocity=velocity,
            velocity_x=velocity_x,
            velocity_y=velocity_y,
            landmark_name=landmark_name,
            frame_number=current_frame.frame_number,
            timestamp=current_frame.timestamp
        )
    
    def analyze_frame(self, pose_frame: PoseFrame) -> FrameBiomechanics:
        """
        Perform complete biomechanics analysis on a single frame
        
        Args:
            pose_frame: PoseFrame with detected landmarks
            
        Returns:
            FrameBiomechanics with all measurements
        """
        if not pose_frame.detected:
            return FrameBiomechanics(
                frame_number=pose_frame.frame_number,
                timestamp=pose_frame.timestamp,
                angles={},
                distances={},
                velocities={},
                balance_metrics={},
                detected=False
            )
        
        landmarks = pose_frame.landmarks
        angles = {}
        distances = {}
        balance_metrics = {}
        
        # Calculate joint angles
        # Left arm angles
        if all(k in landmarks for k in ["left_shoulder", "left_elbow", "left_wrist"]):
            angles["left_elbow_angle"] = self.calculate_angle(
                landmarks["left_shoulder"],
                landmarks["left_elbow"],
                landmarks["left_wrist"]
            )
        
        # Right arm angles
        if all(k in landmarks for k in ["right_shoulder", "right_elbow", "right_wrist"]):
            angles["right_elbow_angle"] = self.calculate_angle(
                landmarks["right_shoulder"],
                landmarks["right_elbow"],
                landmarks["right_wrist"]
            )
        
        # Left leg angles
        if all(k in landmarks for k in ["left_hip", "left_knee", "left_ankle"]):
            angles["left_knee_angle"] = self.calculate_angle(
                landmarks["left_hip"],
                landmarks["left_knee"],
                landmarks["left_ankle"]
            )
        
        # Right leg angles
        if all(k in landmarks for k in ["right_hip", "right_knee", "right_ankle"]):
            angles["right_knee_angle"] = self.calculate_angle(
                landmarks["right_hip"],
                landmarks["right_knee"],
                landmarks["right_ankle"]
            )
        
        # Hip angles (leg to torso)
        if all(k in landmarks for k in ["left_shoulder", "left_hip", "left_knee"]):
            angles["left_hip_angle"] = self.calculate_angle(
                landmarks["left_shoulder"],
                landmarks["left_hip"],
                landmarks["left_knee"]
            )
        
        if all(k in landmarks for k in ["right_shoulder", "right_hip", "right_knee"]):
            angles["right_hip_angle"] = self.calculate_angle(
                landmarks["right_shoulder"],
                landmarks["right_hip"],
                landmarks["right_knee"]
            )
        
        # Shoulder angles (arm to torso)
        if all(k in landmarks for k in ["left_elbow", "left_shoulder", "left_hip"]):
            angles["left_shoulder_angle"] = self.calculate_angle(
                landmarks["left_elbow"],
                landmarks["left_shoulder"],
                landmarks["left_hip"]
            )
        
        if all(k in landmarks for k in ["right_elbow", "right_shoulder", "right_hip"]):
            angles["right_shoulder_angle"] = self.calculate_angle(
                landmarks["right_elbow"],
                landmarks["right_shoulder"],
                landmarks["right_hip"]
            )
        
        # Ankle angles
        if all(k in landmarks for k in ["left_knee", "left_ankle", "left_foot_index"]):
            angles["left_ankle_angle"] = self.calculate_angle(
                landmarks["left_knee"],
                landmarks["left_ankle"],
                landmarks["left_foot_index"]
            )
        
        if all(k in landmarks for k in ["right_knee", "right_ankle", "right_foot_index"]):
            angles["right_ankle_angle"] = self.calculate_angle(
                landmarks["right_knee"],
                landmarks["right_ankle"],
                landmarks["right_foot_index"]
            )
        
        # Kick height angles (hip to knee to ankle for determining kick height)
        # This is important for Taekwondo kicks
        if all(k in landmarks for k in ["left_hip", "left_knee", "left_ankle"]):
            # Kick height is relative to hip level
            kick_height_y = landmarks["left_hip"].y - landmarks["left_ankle"].y
            distances["left_kick_height"] = abs(kick_height_y)
        
        if all(k in landmarks for k in ["right_hip", "right_knee", "right_ankle"]):
            kick_height_y = landmarks["right_hip"].y - landmarks["right_ankle"].y
            distances["right_kick_height"] = abs(kick_height_y)
        
        # Body alignment distances
        if all(k in landmarks for k in ["left_shoulder", "right_shoulder"]):
            distances["shoulder_width"] = self.calculate_distance(
                landmarks["left_shoulder"],
                landmarks["right_shoulder"]
            )
        
        if all(k in landmarks for k in ["left_hip", "right_hip"]):
            distances["hip_width"] = self.calculate_distance(
                landmarks["left_hip"],
                landmarks["right_hip"]
            )
        
        # Calculate balance metrics
        if all(k in landmarks for k in ["left_hip", "right_hip", "left_ankle", "right_ankle"]):
            # Hip center
            hip_center_x = (landmarks["left_hip"].x + landmarks["right_hip"].x) / 2
            hip_center_y = (landmarks["left_hip"].y + landmarks["right_hip"].y) / 2
            
            # Ankle center (center of balance)
            ankle_center_x = (landmarks["left_ankle"].x + landmarks["right_ankle"].x) / 2
            ankle_center_y = (landmarks["left_ankle"].y + landmarks["right_ankle"].y) / 2
            
            # Balance score (how aligned hip center is over ankle center)
            balance_offset_x = abs(hip_center_x - ankle_center_x)
            balance_offset_y = abs(hip_center_y - ankle_center_y)
            
            balance_metrics["hip_ankle_alignment_x"] = balance_offset_x
            balance_metrics["hip_ankle_alignment_y"] = balance_offset_y
            balance_metrics["balance_score"] = 1.0 - min(balance_offset_x * 2, 1.0)  # 0-1 score
        
        # Body tilt/rotation (shoulder-hip alignment)
        if all(k in landmarks for k in ["left_shoulder", "right_shoulder", "left_hip", "right_hip"]):
            shoulder_slope = landmarks["right_shoulder"].y - landmarks["left_shoulder"].y
            hip_slope = landmarks["right_hip"].y - landmarks["left_hip"].y
            balance_metrics["shoulder_tilt"] = abs(shoulder_slope)
            balance_metrics["hip_tilt"] = abs(hip_slope)
        
        return FrameBiomechanics(
            frame_number=pose_frame.frame_number,
            timestamp=pose_frame.timestamp,
            angles=angles,
            distances=distances,
            velocities={},  # Velocities need previous frame
            balance_metrics=balance_metrics,
            detected=True
        )
    
    def analyze_video(
        self,
        pose_frames: List[PoseFrame],
        fps: float = 30.0
    ) -> List[FrameBiomechanics]:
        """
        Analyze all frames in a video and calculate velocities
        
        Args:
            pose_frames: List of PoseFrame objects
            fps: Frames per second
            
        Returns:
            List of FrameBiomechanics
        """
        logger.info(f"Analyzing biomechanics for {len(pose_frames)} frames")
        
        biomechanics_frames = []
        
        for i, pose_frame in enumerate(pose_frames):
            frame_bio = self.analyze_frame(pose_frame)
            
            # Calculate velocities if we have a previous frame
            if i > 0 and pose_frame.detected and pose_frames[i-1].detected:
                key_landmarks = [
                    "left_wrist", "right_wrist",
                    "left_ankle", "right_ankle",
                    "left_knee", "right_knee"
                ]
                
                for landmark_name in key_landmarks:
                    vel = self.calculate_velocity(
                        landmark_name,
                        pose_frame,
                        pose_frames[i-1],
                        fps
                    )
                    if vel:
                        frame_bio.velocities[landmark_name] = vel.velocity
            
            biomechanics_frames.append(frame_bio)
        
        logger.info(f"Biomechanics analysis complete for {len(biomechanics_frames)} frames")
        return biomechanics_frames
    
    def get_average_metrics(
        self,
        biomechanics_frames: List[FrameBiomechanics]
    ) -> Dict[str, float]:
        """
        Calculate average metrics across all frames
        
        Args:
            biomechanics_frames: List of FrameBiomechanics
            
        Returns:
            Dictionary of average values
        """
        detected_frames = [fb for fb in biomechanics_frames if fb.detected]
        if not detected_frames:
            return {}
        
        # Collect all angle measurements
        all_angles = {}
        for fb in detected_frames:
            for angle_name, angle_value in fb.angles.items():
                if angle_name not in all_angles:
                    all_angles[angle_name] = []
                all_angles[angle_name].append(angle_value)
        
        # Calculate averages
        avg_metrics = {}
        for angle_name, values in all_angles.items():
            avg_metrics[f"avg_{angle_name}"] = np.mean(values)
            avg_metrics[f"max_{angle_name}"] = np.max(values)
            avg_metrics[f"min_{angle_name}"] = np.min(values)
        
        # Velocity averages
        all_velocities = {}
        for fb in detected_frames:
            for vel_name, vel_value in fb.velocities.items():
                if vel_name not in all_velocities:
                    all_velocities[vel_name] = []
                all_velocities[vel_name].append(vel_value)
        
        for vel_name, values in all_velocities.items():
            avg_metrics[f"avg_velocity_{vel_name}"] = np.mean(values)
            avg_metrics[f"max_velocity_{vel_name}"] = np.max(values)
        
        return avg_metrics


# Convenience functions
def analyze_pose_biomechanics(
    pose_frames: List[PoseFrame],
    video_width: int = 640,
    video_height: int = 480,
    fps: float = 30.0
) -> List[FrameBiomechanics]:
    """
    Convenience function to analyze biomechanics from pose frames
    
    Args:
        pose_frames: List of PoseFrame objects
        video_width: Video width
        video_height: Video height
        fps: Frames per second
        
    Returns:
        List of FrameBiomechanics
    """
    calculator = BiomechanicsCalculator(video_width, video_height)
    return calculator.analyze_video(pose_frames, fps)


if __name__ == "__main__":
    # Test biomechanics calculator
    from pose_detector import PoseDetector, Landmark, PoseFrame
    
    print("Testing BiomechanicsCalculator...")
    
    # Create a test pose frame with some landmarks
    test_landmarks = {
        "left_shoulder": Landmark(0.3, 0.3, 0.0, 1.0),
        "left_elbow": Landmark(0.25, 0.5, 0.0, 1.0),
        "left_wrist": Landmark(0.2, 0.7, 0.0, 1.0),
        "right_shoulder": Landmark(0.7, 0.3, 0.0, 1.0),
        "right_elbow": Landmark(0.75, 0.5, 0.0, 1.0),
        "right_wrist": Landmark(0.8, 0.7, 0.0, 1.0),
        "left_hip": Landmark(0.35, 0.6, 0.0, 1.0),
        "right_hip": Landmark(0.65, 0.6, 0.0, 1.0),
        "left_knee": Landmark(0.35, 0.8, 0.0, 1.0),
        "right_knee": Landmark(0.65, 0.8, 0.0, 1.0),
        "left_ankle": Landmark(0.35, 0.95, 0.0, 1.0),
        "right_ankle": Landmark(0.65, 0.95, 0.0, 1.0),
        "left_foot_index": Landmark(0.37, 0.98, 0.0, 1.0),
        "right_foot_index": Landmark(0.67, 0.98, 0.0, 1.0),
    }
    
    pose_frame = PoseFrame(
        frame_number=0,
        timestamp=0.0,
        landmarks=test_landmarks,
        detected=True
    )
    
    # Calculate biomechanics
    calculator = BiomechanicsCalculator(640, 480)
    bio_frame = calculator.analyze_frame(pose_frame)
    
    print(f"\nFrame {bio_frame.frame_number} (t={bio_frame.timestamp:.2f}s)")
    print(f"Detected: {bio_frame.detected}")
    print(f"\nAngles:")
    for name, value in bio_frame.angles.items():
        print(f"  {name}: {value:.1f}°")
    print(f"\nDistances:")
    for name, value in bio_frame.distances.items():
        print(f"  {name}: {value:.3f}")
    print(f"\nBalance Metrics:")
    for name, value in bio_frame.balance_metrics.items():
        print(f"  {name}: {value:.3f}")
    
    print("\n✓ Biomechanics calculator test complete!")
