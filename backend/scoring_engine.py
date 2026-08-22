"""
Rule-Based Scoring Engine for Taekwondo Technique Analysis
Detects techniques and scores them based on biomechanics against thresholds
"""
import json
import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import logging

from biomechanics import FrameBiomechanics

logger = logging.getLogger(__name__)


@dataclass
class TechniqueScore:
    """Score for a detected technique"""
    technique_type: str  # e.g., "kick", "punch", "stance"
    technique_name: str  # e.g., "front_kick", "roundhouse_kick"
    score: float  # Overall score 0-100
    grade: str  # "excellent", "good", "acceptable", "needs_improvement"
    criteria_scores: Dict[str, Dict]  # Detailed scores per criterion
    feedback: List[str]  # List of feedback messages
    frame_range: Tuple[int, int]  # (start_frame, end_frame)
    confidence: float  # Confidence in technique detection 0-1


@dataclass
class FrameScore:
    """Score for a single frame"""
    frame_number: int
    timestamp: float
    detected_technique: Optional[str]
    score: float
    feedback: List[str]


@dataclass
class VideoAnalysisResult:
    """Complete analysis result for a video"""
    total_frames: int
    analyzed_frames: int
    overall_score: float
    overall_grade: str
    techniques_detected: List[TechniqueScore]
    frame_scores: List[FrameScore]
    summary_feedback: List[str]
    average_metrics: Dict[str, float]


class ScoringEngine:
    """
    Rule-based scoring engine for Taekwondo techniques
    """
    
    def __init__(self, thresholds_path: str = "thresholds.json"):
        """
        Initialize scoring engine with thresholds
        
        Args:
            thresholds_path: Path to thresholds JSON file
        """
        self.thresholds_path = Path(thresholds_path)
        self.thresholds = self._load_thresholds()
        logger.info(f"ScoringEngine initialized with thresholds from {thresholds_path}")
    
    def _load_thresholds(self) -> Dict:
        """Load thresholds from JSON file"""
        try:
            with open(self.thresholds_path, 'r') as f:
                thresholds = json.load(f)
            logger.info(f"Loaded thresholds version {thresholds.get('version', 'unknown')}")
            return thresholds
        except Exception as e:
            logger.error(f"Error loading thresholds: {str(e)}")
            raise
    
    def _score_criterion(
        self,
        value: float,
        criterion: Dict,
        is_range: bool = False
    ) -> Tuple[float, str]:
        """
        Score a single criterion against thresholds
        
        Args:
            value: Measured value
            criterion: Criterion thresholds dict
            is_range: Whether criterion is a range [min, max]
            
        Returns:
            Tuple of (score 0-100, grade)
        """
        if is_range:
            # Value should be within a range
            excellent = criterion.get("excellent", [0, 180])
            good = criterion.get("good", [0, 180])
            acceptable = criterion.get("acceptable", [0, 180])
            
            if excellent[0] <= value <= excellent[1]:
                return 100.0, "excellent"
            elif good[0] <= value <= good[1]:
                return 80.0, "good"
            elif acceptable[0] <= value <= acceptable[1]:
                return 60.0, "acceptable"
            else:
                # Calculate how far off we are
                if value < acceptable[0]:
                    diff = acceptable[0] - value
                else:
                    diff = value - acceptable[1]
                # Score decreases based on distance from acceptable range
                score = max(0, 60 - diff * 2)
                return score, "needs_improvement"
        else:
            # Value should exceed a threshold
            excellent = criterion.get("excellent", 0)
            good = criterion.get("good", 0)
            acceptable = criterion.get("acceptable", 0)
            
            if value >= excellent:
                return 100.0, "excellent"
            elif value >= good:
                return 80.0, "good"
            elif value >= acceptable:
                return 60.0, "acceptable"
            else:
                # Score based on how close to acceptable
                if acceptable > 0:
                    score = (value / acceptable) * 60
                else:
                    score = 0
                return max(0, min(score, 59)), "needs_improvement"
    
    def detect_technique(
        self,
        biomechanics_frames: List[FrameBiomechanics],
        frame_window: int = 15
    ) -> List[Dict]:
        """
        Detect techniques from biomechanics data
        
        Args:
            biomechanics_frames: List of FrameBiomechanics
            frame_window: Window size for technique detection
            
        Returns:
            List of detected technique segments
        """
        detected_techniques = []
        
        # Simple technique detection based on movement patterns
        for i, frame in enumerate(biomechanics_frames):
            if not frame.detected:
                continue
            
            # Check for kicks (high foot velocity and kick height)
            if frame.velocities:
                left_ankle_vel = frame.velocities.get("left_ankle", 0)
                right_ankle_vel = frame.velocities.get("right_ankle", 0)
                
                left_kick_height = frame.distances.get("left_kick_height", 0)
                right_kick_height = frame.distances.get("right_kick_height", 0)
                
                # Detect left kick
                if left_ankle_vel > 200 or left_kick_height > 0.2:
                    detected_techniques.append({
                        "type": "kick",
                        "side": "left",
                        "frame": i,
                        "velocity": left_ankle_vel,
                        "height": left_kick_height
                    })
                
                # Detect right kick
                if right_ankle_vel > 200 or right_kick_height > 0.2:
                    detected_techniques.append({
                        "type": "kick",
                        "side": "right",
                        "frame": i,
                        "velocity": right_ankle_vel,
                        "height": right_kick_height
                    })
            
            # Check for punches (high wrist velocity)
            if frame.velocities:
                left_wrist_vel = frame.velocities.get("left_wrist", 0)
                right_wrist_vel = frame.velocities.get("right_wrist", 0)
                
                if left_wrist_vel > 300:
                    detected_techniques.append({
                        "type": "punch",
                        "side": "left",
                        "frame": i,
                        "velocity": left_wrist_vel
                    })
                
                if right_wrist_vel > 300:
                    detected_techniques.append({
                        "type": "punch",
                        "side": "right",
                        "frame": i,
                        "velocity": right_wrist_vel
                    })
            
            # Check for stances (static position with specific angles)
            if frame.angles:
                left_knee = frame.angles.get("left_knee_angle", 180)
                right_knee = frame.angles.get("right_knee_angle", 180)
                
                # Both knees bent = possible horse stance
                if 80 <= left_knee <= 110 and 80 <= right_knee <= 110:
                    detected_techniques.append({
                        "type": "stance",
                        "name": "horse_stance",
                        "frame": i,
                        "left_knee": left_knee,
                        "right_knee": right_knee
                    })
                
                # Front knee bent, back straight = front stance
                elif (80 <= left_knee <= 120 and right_knee > 150) or \
                     (80 <= right_knee <= 120 and left_knee > 150):
                    detected_techniques.append({
                        "type": "stance",
                        "name": "front_stance",
                        "frame": i,
                        "left_knee": left_knee,
                        "right_knee": right_knee
                    })
        
        return detected_techniques
    
    def score_kick(
        self,
        biomechanics_frames: List[FrameBiomechanics],
        frame_range: Tuple[int, int],
        kick_type: str = "front_kick"
    ) -> TechniqueScore:
        """
        Score a kick technique
        
        Args:
            biomechanics_frames: List of frame biomechanics
            frame_range: (start_frame, end_frame) of the kick
            kick_type: Type of kick to score against
            
        Returns:
            TechniqueScore object
        """
        start, end = frame_range
        frames = biomechanics_frames[start:end+1]
        
        # Get thresholds for this kick type
        kick_thresholds = self.thresholds["kicks"].get(kick_type, {})
        criteria = kick_thresholds.get("criteria", {})
        
        criteria_scores = {}
        feedback = []
        
        # Get peak values during kick
        max_kick_height = 0
        knee_angles = []
        support_leg_angles = []
        balance_scores = []
        
        for frame in frames:
            if not frame.detected:
                continue
            
            # Kick height
            left_height = frame.distances.get("left_kick_height", 0)
            right_height = frame.distances.get("right_kick_height", 0)
            max_kick_height = max(max_kick_height, left_height, right_height)
            
            # Knee angles
            left_knee = frame.angles.get("left_knee_angle", 180)
            right_knee = frame.angles.get("right_knee_angle", 180)
            knee_angles.append(min(left_knee, right_knee))
            
            # Support leg (the more straight one)
            support_leg_angles.append(max(left_knee, right_knee))
            
            # Balance
            balance = frame.balance_metrics.get("balance_score", 0)
            balance_scores.append(balance)
        
        # Score kick height
        if "kick_height" in criteria:
            score, grade = self._score_criterion(
                max_kick_height,
                criteria["kick_height"],
                is_range=False
            )
            criteria_scores["kick_height"] = {
                "value": max_kick_height,
                "score": score,
                "grade": grade,
                "description": criteria["kick_height"]["description"]
            }
            
            if grade == "needs_improvement":
                target = criteria["kick_height"]["excellent"]
                feedback.append(
                    f"Kick height is {max_kick_height:.2f}. Try to reach at least {target:.2f} (hip level or higher)"
                )
        
        # Score knee angle during chamber
        if "knee_angle_chamber" in criteria and knee_angles:
            avg_knee = np.mean(knee_angles)
            score, grade = self._score_criterion(
                avg_knee,
                criteria["knee_angle_chamber"],
                is_range=True
            )
            criteria_scores["knee_angle_chamber"] = {
                "value": avg_knee,
                "score": score,
                "grade": grade,
                "description": criteria["knee_angle_chamber"]["description"]
            }
            
            if grade != "excellent":
                target = criteria["knee_angle_chamber"]["excellent"]
                feedback.append(
                    f"Chamber knee angle is {avg_knee:.1f}°. Aim for {target[0]}-{target[1]}° for better form"
                )
        
        # Score support leg
        if "support_leg_straight" in criteria and support_leg_angles:
            avg_support = np.mean(support_leg_angles)
            score, grade = self._score_criterion(
                avg_support,
                criteria["support_leg_straight"],
                is_range=True
            )
            criteria_scores["support_leg_straight"] = {
                "value": avg_support,
                "score": score,
                "grade": grade,
                "description": criteria["support_leg_straight"]["description"]
            }
            
            if grade != "excellent":
                feedback.append(
                    f"Support leg angle is {avg_support:.1f}°. Keep it straighter (170-180°) for better balance"
                )
        
        # Score balance
        if "balance_score" in criteria and balance_scores:
            avg_balance = np.mean(balance_scores)
            score, grade = self._score_criterion(
                avg_balance,
                criteria["balance_score"],
                is_range=False
            )
            criteria_scores["balance_score"] = {
                "value": avg_balance,
                "score": score,
                "grade": grade,
                "description": criteria["balance_score"]["description"]
            }
            
            if grade != "excellent":
                feedback.append(
                    "Focus on maintaining balance - keep your center of mass over your support foot"
                )
        
        # Calculate overall score
        if criteria_scores:
            overall_score = np.mean([cs["score"] for cs in criteria_scores.values()])
        else:
            overall_score = 0
        
        # Determine overall grade
        if overall_score >= 90:
            overall_grade = "excellent"
        elif overall_score >= 75:
            overall_grade = "good"
        elif overall_score >= 60:
            overall_grade = "acceptable"
        else:
            overall_grade = "needs_improvement"
        
        return TechniqueScore(
            technique_type="kick",
            technique_name=kick_type,
            score=overall_score,
            grade=overall_grade,
            criteria_scores=criteria_scores,
            feedback=feedback,
            frame_range=frame_range,
            confidence=0.8  # Placeholder confidence
        )
    
    def score_stance(
        self,
        frame_biomechanics: FrameBiomechanics,
        stance_type: str = "front_stance"
    ) -> TechniqueScore:
        """
        Score a stance
        
        Args:
            frame_biomechanics: Single frame biomechanics
            stance_type: Type of stance to score against
            
        Returns:
            TechniqueScore object
        """
        # Get thresholds for this stance type
        stance_thresholds = self.thresholds["stances"].get(stance_type, {})
        criteria = stance_thresholds.get("criteria", {})
        
        criteria_scores = {}
        feedback = []
        
        if not frame_biomechanics.detected:
            return TechniqueScore(
                technique_type="stance",
                technique_name=stance_type,
                score=0,
                grade="needs_improvement",
                criteria_scores={},
                feedback=["Pose not detected in frame"],
                frame_range=(frame_biomechanics.frame_number, frame_biomechanics.frame_number),
                confidence=0.0
            )
        
        # Score based on stance type
        if stance_type == "horse_stance":
            # Left knee angle
            if "knee_angle_left" in criteria:
                left_knee = frame_biomechanics.angles.get("left_knee_angle", 180)
                score, grade = self._score_criterion(
                    left_knee,
                    criteria["knee_angle_left"],
                    is_range=True
                )
                criteria_scores["knee_angle_left"] = {
                    "value": left_knee,
                    "score": score,
                    "grade": grade,
                    "description": criteria["knee_angle_left"]["description"]
                }
            
            # Right knee angle
            if "knee_angle_right" in criteria:
                right_knee = frame_biomechanics.angles.get("right_knee_angle", 180)
                score, grade = self._score_criterion(
                    right_knee,
                    criteria["knee_angle_right"],
                    is_range=True
                )
                criteria_scores["knee_angle_right"] = {
                    "value": right_knee,
                    "score": score,
                    "grade": grade,
                    "description": criteria["knee_angle_right"]["description"]
                }
        
        elif stance_type == "front_stance":
            # Determine which is front leg
            left_knee = frame_biomechanics.angles.get("left_knee_angle", 180)
            right_knee = frame_biomechanics.angles.get("right_knee_angle", 180)
            
            # Front leg is the one with smaller angle
            if left_knee < right_knee:
                front_knee, back_knee = left_knee, right_knee
            else:
                front_knee, back_knee = right_knee, left_knee
            
            # Score front knee
            if "front_knee_angle" in criteria:
                score, grade = self._score_criterion(
                    front_knee,
                    criteria["front_knee_angle"],
                    is_range=True
                )
                criteria_scores["front_knee_angle"] = {
                    "value": front_knee,
                    "score": score,
                    "grade": grade,
                    "description": criteria["front_knee_angle"]["description"]
                }
            
            # Score back leg
            if "back_leg_straight" in criteria:
                score, grade = self._score_criterion(
                    back_knee,
                    criteria["back_leg_straight"],
                    is_range=True
                )
                criteria_scores["back_leg_straight"] = {
                    "value": back_knee,
                    "score": score,
                    "grade": grade,
                    "description": criteria["back_leg_straight"]["description"]
                }
        
        # Score hip level (common to all stances)
        if "hip_level" in criteria:
            hip_tilt = frame_biomechanics.balance_metrics.get("hip_tilt", 0)
            score, grade = self._score_criterion(
                hip_tilt,
                criteria["hip_level"],
                is_range=True
            )
            criteria_scores["hip_level"] = {
                "value": hip_tilt,
                "score": score,
                "grade": grade,
                "description": criteria["hip_level"]["description"]
            }
        
        # Calculate overall score
        if criteria_scores:
            overall_score = np.mean([cs["score"] for cs in criteria_scores.values()])
        else:
            overall_score = 0
        
        # Determine overall grade
        if overall_score >= 90:
            overall_grade = "excellent"
            feedback.append("Excellent stance! Keep it up!")
        elif overall_score >= 75:
            overall_grade = "good"
            feedback.append("Good stance. Minor adjustments needed.")
        elif overall_score >= 60:
            overall_grade = "acceptable"
            feedback.append("Acceptable stance. Practice to improve form.")
        else:
            overall_grade = "needs_improvement"
            feedback.append("Stance needs improvement. Focus on the feedback points.")
        
        return TechniqueScore(
            technique_type="stance",
            technique_name=stance_type,
            score=overall_score,
            grade=overall_grade,
            criteria_scores=criteria_scores,
            feedback=feedback,
            frame_range=(frame_biomechanics.frame_number, frame_biomechanics.frame_number),
            confidence=0.85
        )
    
    def analyze_video(
        self,
        biomechanics_frames: List[FrameBiomechanics],
        video_info: Dict
    ) -> VideoAnalysisResult:
        """
        Analyze complete video and generate scores
        
        Args:
            biomechanics_frames: List of FrameBiomechanics for all frames
            video_info: Video metadata
            
        Returns:
            VideoAnalysisResult with complete analysis
        """
        logger.info(f"Analyzing video with {len(biomechanics_frames)} frames")
        
        # Detect techniques
        detected_techniques_raw = self.detect_technique(biomechanics_frames)
        
        techniques_detected = []
        frame_scores = []
        
        # Group detected techniques by type and proximity
        # For now, score generic kicks and stances
        
        # Find kick sequences
        kick_frames = [d for d in detected_techniques_raw if d["type"] == "kick"]
        if kick_frames:
            # Group nearby kicks
            kick_groups = []
            current_group = [kick_frames[0]]
            
            for i in range(1, len(kick_frames)):
                if kick_frames[i]["frame"] - current_group[-1]["frame"] < 10:
                    current_group.append(kick_frames[i])
                else:
                    kick_groups.append(current_group)
                    current_group = [kick_frames[i]]
            kick_groups.append(current_group)
            
            # Score each kick group
            for group in kick_groups:
                start_frame = group[0]["frame"]
                end_frame = group[-1]["frame"]
                
                # Determine kick type based on height
                avg_height = np.mean([k.get("height", 0) for k in group])
                if avg_height > 0.4:
                    kick_type = "roundhouse_kick"  # High kick
                else:
                    kick_type = "front_kick"
                
                technique_score = self.score_kick(
                    biomechanics_frames,
                    (start_frame, end_frame),
                    kick_type
                )
                techniques_detected.append(technique_score)
        
        # Find and score stances
        stance_frames = [d for d in detected_techniques_raw if d["type"] == "stance"]
        stance_sample_frames = stance_frames[::30]  # Sample every 30 frames
        
        for stance_info in stance_sample_frames:
            frame_idx = stance_info["frame"]
            stance_type = stance_info.get("name", "front_stance")
            
            technique_score = self.score_stance(
                biomechanics_frames[frame_idx],
                stance_type
            )
            techniques_detected.append(technique_score)
        
        # Generate frame-by-frame scores
        for i, frame_bio in enumerate(biomechanics_frames):
            if frame_bio.detected:
                # Simple scoring based on balance
                balance = frame_bio.balance_metrics.get("balance_score", 0.5)
                frame_score = balance * 100
                
                frame_scores.append(FrameScore(
                    frame_number=i,
                    timestamp=frame_bio.timestamp,
                    detected_technique=None,
                    score=frame_score,
                    feedback=[]
                ))
        
        # Calculate overall score
        if techniques_detected:
            overall_score = np.mean([t.score for t in techniques_detected])
        elif frame_scores:
            overall_score = np.mean([f.score for f in frame_scores])
        else:
            overall_score = 0
        
        # Overall grade
        if overall_score >= 90:
            overall_grade = "excellent"
        elif overall_score >= 75:
            overall_grade = "good"
        elif overall_score >= 60:
            overall_grade = "acceptable"
        else:
            overall_grade = "needs_improvement"
        
        # Summary feedback
        summary_feedback = []
        if techniques_detected:
            summary_feedback.append(f"Detected {len(techniques_detected)} techniques")
            
            excellent_count = sum(1 for t in techniques_detected if t.grade == "excellent")
            if excellent_count > 0:
                summary_feedback.append(f"{excellent_count} techniques performed excellently")
            
            needs_improvement = [t for t in techniques_detected if t.grade == "needs_improvement"]
            if needs_improvement:
                summary_feedback.append(
                    f"{len(needs_improvement)} techniques need improvement - review detailed feedback"
                )
        else:
            summary_feedback.append("No specific techniques detected. Ensure clear technique execution.")
        
        # Calculate average metrics
        average_metrics = {}
        detected_frames = [f for f in biomechanics_frames if f.detected]
        if detected_frames:
            # Average angles
            all_angles = {}
            for frame in detected_frames:
                for angle_name, angle_value in frame.angles.items():
                    if angle_name not in all_angles:
                        all_angles[angle_name] = []
                    all_angles[angle_name].append(angle_value)
            
            for angle_name, values in all_angles.items():
                average_metrics[f"avg_{angle_name}"] = float(np.mean(values))
        
        return VideoAnalysisResult(
            total_frames=len(biomechanics_frames),
            analyzed_frames=len([f for f in biomechanics_frames if f.detected]),
            overall_score=overall_score,
            overall_grade=overall_grade,
            techniques_detected=techniques_detected,
            frame_scores=frame_scores,
            summary_feedback=summary_feedback,
            average_metrics=average_metrics
        )


if __name__ == "__main__":
    # Test scoring engine
    print("Testing ScoringEngine...")
    
    engine = ScoringEngine()
    print(f"✓ Loaded thresholds: {engine.thresholds['version']}")
    print(f"✓ Available kick types: {list(engine.thresholds['kicks'].keys())}")
    print(f"✓ Available stance types: {list(engine.thresholds['stances'].keys())}")
    print("\n✓ ScoringEngine test complete!")
