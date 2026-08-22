"""
Video Processing Pipeline Orchestrator
Coordinates the complete video analysis workflow
"""
import cv2
import json
from pathlib import Path
from typing import Dict, Callable, Optional
import logging
from dataclasses import asdict
import traceback

from pose_detector import PoseDetector, detect_pose_in_video
from biomechanics import BiomechanicsCalculator, analyze_pose_biomechanics
from scoring_engine import ScoringEngine
from video_annotator import VideoAnnotator
from config import FRAME_SAMPLE_RATE

logger = logging.getLogger(__name__)


class ProcessingStage:
    """Processing stage identifiers"""
    INITIALIZING = "initializing"
    VALIDATING = "validating"
    EXTRACTING_POSE = "extracting_pose"
    ANALYZING_BIOMECHANICS = "analyzing_biomechanics"
    SCORING = "scoring"
    ANNOTATING = "annotating"
    FINALIZING = "finalizing"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoPipeline:
    """
    Complete video processing pipeline orchestrator
    
    Pipeline stages:
    1. Validation - Check video format, duration, size
    2. Pose Detection - Extract landmarks from all frames
    3. Biomechanics Analysis - Calculate angles, velocities, etc.
    4. Scoring - Score techniques against thresholds
    5. Annotation - Draw overlays on video frames
    6. Finalization - Save results and cleanup
    """
    
    def __init__(
        self,
        video_path: str,
        output_dir: str,
        job_id: str,
        progress_callback: Optional[Callable[[str, float], None]] = None
    ):
        """
        Initialize video processing pipeline
        
        Args:
            video_path: Path to input video file
            output_dir: Directory for output files
            job_id: Unique job identifier
            progress_callback: Optional callback(stage, progress_percent)
        """
        self.video_path = Path(video_path)
        self.output_dir = Path(output_dir)
        self.job_id = job_id
        self.progress_callback = progress_callback
        
        # Output paths
        self.landmarks_json_path = self.output_dir / f"{job_id}_landmarks.json"
        self.analysis_json_path = self.output_dir / f"{job_id}_analysis.json"
        self.annotated_video_path = self.output_dir / f"{job_id}_annotated.mp4"
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Video properties (set during validation)
        self.video_info = {}
        
        logger.info(f"VideoPipeline initialized for job {job_id}")
        logger.info(f"Input: {video_path}")
        logger.info(f"Output: {self.output_dir}")
    
    def _update_progress(self, stage: str, progress: float):
        """Update progress via callback"""
        if self.progress_callback:
            try:
                self.progress_callback(stage, progress)
            except Exception as e:
                logger.error(f"Error in progress callback: {str(e)}")
    
    def validate_video(self) -> bool:
        """
        Validate video file
        
        Returns:
            True if valid, False otherwise
        """
        logger.info("Stage 1: Validating video")
        self._update_progress(ProcessingStage.VALIDATING, 0)
        
        try:
            # Check file exists
            if not self.video_path.exists():
                logger.error(f"Video file not found: {self.video_path}")
                return False
            
            # Open video to check properties
            cap = cv2.VideoCapture(str(self.video_path))
            if not cap.isOpened():
                logger.error(f"Could not open video: {self.video_path}")
                return False
            
            # Get video properties
            self.video_info = {
                "total_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                "fps": cap.get(cv2.CAP_PROP_FPS),
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "duration": 0,
            }
            
            if self.video_info["fps"] > 0:
                self.video_info["duration"] = self.video_info["total_frames"] / self.video_info["fps"]
            
            cap.release()
            
            # Validation checks
            if self.video_info["total_frames"] == 0:
                logger.error("Video has no frames")
                return False
            
            if self.video_info["fps"] == 0:
                logger.error("Invalid video FPS")
                return False
            
            logger.info(
                f"Video validated: {self.video_info['total_frames']} frames, "
                f"{self.video_info['fps']:.2f} fps, "
                f"{self.video_info['width']}x{self.video_info['height']}, "
                f"{self.video_info['duration']:.2f}s"
            )
            
            self._update_progress(ProcessingStage.VALIDATING, 100)
            return True
            
        except Exception as e:
            logger.error(f"Error validating video: {str(e)}")
            return False
    
    def extract_pose_landmarks(self) -> bool:
        """
        Extract pose landmarks from video
        
        Returns:
            True if successful
        """
        logger.info("Stage 2: Extracting pose landmarks")
        self._update_progress(ProcessingStage.EXTRACTING_POSE, 0)
        
        try:
            # Progress callback for pose detection
            def pose_progress(current, total):
                progress = (current / total) * 100
                self._update_progress(ProcessingStage.EXTRACTING_POSE, progress)
            
            # Detect pose in video
            self.pose_frames, pose_video_info = detect_pose_in_video(
                str(self.video_path),
                output_json_path=str(self.landmarks_json_path),
                frame_skip=FRAME_SAMPLE_RATE,
                progress_callback=pose_progress
            )
            
            # Update video info with pose detection results
            self.video_info.update(pose_video_info)
            
            logger.info(
                f"Pose extraction complete: {len(self.pose_frames)} frames processed, "
                f"{self.video_info['frames_detected']} poses detected "
                f"({self.video_info['detection_rate']:.1%})"
            )
            
            self._update_progress(ProcessingStage.EXTRACTING_POSE, 100)
            return True
            
        except Exception as e:
            logger.error(f"Error extracting pose landmarks: {str(e)}")
            logger.error(traceback.format_exc())
            return False
    
    def analyze_biomechanics(self) -> bool:
        """
        Analyze biomechanics from pose landmarks
        
        Returns:
            True if successful
        """
        logger.info("Stage 3: Analyzing biomechanics")
        self._update_progress(ProcessingStage.ANALYZING_BIOMECHANICS, 0)
        
        try:
            # Create biomechanics calculator
            calculator = BiomechanicsCalculator(
                self.video_info["width"],
                self.video_info["height"]
            )
            
            # Analyze video
            self.biomechanics_frames = calculator.analyze_video(
                self.pose_frames,
                fps=self.video_info["fps"]
            )
            
            # Calculate average metrics
            self.average_metrics = calculator.get_average_metrics(self.biomechanics_frames)
            
            logger.info(
                f"Biomechanics analysis complete: {len(self.biomechanics_frames)} frames analyzed"
            )
            
            self._update_progress(ProcessingStage.ANALYZING_BIOMECHANICS, 100)
            return True
            
        except Exception as e:
            logger.error(f"Error analyzing biomechanics: {str(e)}")
            logger.error(traceback.format_exc())
            return False
    
    def score_techniques(self) -> bool:
        """
        Score techniques using rule-based engine
        
        Returns:
            True if successful
        """
        logger.info("Stage 4: Scoring techniques")
        self._update_progress(ProcessingStage.SCORING, 0)
        
        try:
            # Create scoring engine
            scoring_engine = ScoringEngine()
            
            # Analyze video and generate scores
            self.analysis_result = scoring_engine.analyze_video(
                self.biomechanics_frames,
                self.video_info
            )
            
            logger.info(
                f"Scoring complete: Overall score {self.analysis_result.overall_score:.1f} "
                f"({self.analysis_result.overall_grade}), "
                f"{len(self.analysis_result.techniques_detected)} techniques detected"
            )
            
            # Save analysis to JSON
            analysis_data = {
                "job_id": self.job_id,
                "video_info": self.video_info,
                "overall_score": self.analysis_result.overall_score,
                "overall_grade": self.analysis_result.overall_grade,
                "techniques_detected": [
                    {
                        "technique_type": t.technique_type,
                        "technique_name": t.technique_name,
                        "score": t.score,
                        "grade": t.grade,
                        "criteria_scores": t.criteria_scores,
                        "feedback": t.feedback,
                        "frame_range": t.frame_range,
                        "confidence": t.confidence,
                    }
                    for t in self.analysis_result.techniques_detected
                ],
                "summary_feedback": self.analysis_result.summary_feedback,
                "average_metrics": self.average_metrics,
            }
            
            with open(self.analysis_json_path, 'w') as f:
                json.dump(analysis_data, f, indent=2)
            
            logger.info(f"Analysis saved to {self.analysis_json_path}")
            
            self._update_progress(ProcessingStage.SCORING, 100)
            return True
            
        except Exception as e:
            logger.error(f"Error scoring techniques: {str(e)}")
            logger.error(traceback.format_exc())
            return False
    
    def annotate_video(self) -> bool:
        """
        Annotate video with analysis results
        
        Returns:
            True if successful
        """
        logger.info("Stage 5: Annotating video")
        self._update_progress(ProcessingStage.ANNOTATING, 0)
        
        try:
            # Create video annotator
            annotator = VideoAnnotator(
                self.video_info["width"],
                self.video_info["height"]
            )
            
            # Progress callback for annotation
            def annotation_progress(current, total):
                progress = (current / total) * 100
                self._update_progress(ProcessingStage.ANNOTATING, progress)
            
            # Annotate video
            success = annotator.annotate_video(
                str(self.video_path),
                str(self.annotated_video_path),
                self.pose_frames,
                self.biomechanics_frames,
                self.analysis_result,
                progress_callback=annotation_progress
            )
            
            annotator.close()
            
            if success:
                logger.info(f"Video annotation complete: {self.annotated_video_path}")
                self._update_progress(ProcessingStage.ANNOTATING, 100)
                return True
            else:
                logger.error("Video annotation failed")
                return False
            
        except Exception as e:
            logger.error(f"Error annotating video: {str(e)}")
            logger.error(traceback.format_exc())
            return False
    
    def process(self) -> Dict:
        """
        Run complete processing pipeline
        
        Returns:
            Results dictionary with paths and analysis data
        """
        logger.info(f"Starting video processing pipeline for job {self.job_id}")
        self._update_progress(ProcessingStage.INITIALIZING, 0)
        
        try:
            # Stage 1: Validation
            if not self.validate_video():
                return {
                    "success": False,
                    "error": "Video validation failed",
                    "stage": ProcessingStage.VALIDATING
                }
            
            # Stage 2: Pose Detection
            if not self.extract_pose_landmarks():
                return {
                    "success": False,
                    "error": "Pose detection failed",
                    "stage": ProcessingStage.EXTRACTING_POSE
                }
            
            # Stage 3: Biomechanics Analysis
            if not self.analyze_biomechanics():
                return {
                    "success": False,
                    "error": "Biomechanics analysis failed",
                    "stage": ProcessingStage.ANALYZING_BIOMECHANICS
                }
            
            # Stage 4: Scoring
            if not self.score_techniques():
                return {
                    "success": False,
                    "error": "Technique scoring failed",
                    "stage": ProcessingStage.SCORING
                }
            
            # Stage 5: Annotation
            if not self.annotate_video():
                return {
                    "success": False,
                    "error": "Video annotation failed",
                    "stage": ProcessingStage.ANNOTATING
                }
            
            # Finalization
            logger.info("Stage 6: Finalizing")
            self._update_progress(ProcessingStage.FINALIZING, 100)
            self._update_progress(ProcessingStage.COMPLETED, 100)
            
            # Return results
            results = {
                "success": True,
                "job_id": self.job_id,
                "video_info": self.video_info,
                "overall_score": self.analysis_result.overall_score,
                "overall_grade": self.analysis_result.overall_grade,
                "techniques_detected": len(self.analysis_result.techniques_detected),
                "summary_feedback": self.analysis_result.summary_feedback,
                "output_files": {
                    "annotated_video": str(self.annotated_video_path),
                    "landmarks_json": str(self.landmarks_json_path),
                    "analysis_json": str(self.analysis_json_path),
                }
            }
            
            logger.info(f"Processing pipeline completed successfully for job {self.job_id}")
            return results
            
        except Exception as e:
            error_msg = f"Pipeline error: {str(e)}"
            logger.error(error_msg)
            logger.error(traceback.format_exc())
            self._update_progress(ProcessingStage.FAILED, 0)
            
            return {
                "success": False,
                "error": error_msg,
                "stage": ProcessingStage.FAILED,
                "traceback": traceback.format_exc()
            }


def process_video(
    video_path: str,
    output_dir: str,
    job_id: str,
    progress_callback: Optional[Callable[[str, float], None]] = None
) -> Dict:
    """
    Convenience function to process a video through the complete pipeline
    
    Args:
        video_path: Path to input video
        output_dir: Directory for output files
        job_id: Unique job identifier
        progress_callback: Optional callback(stage, progress_percent)
        
    Returns:
        Results dictionary
    """
    pipeline = VideoPipeline(video_path, output_dir, job_id, progress_callback)
    return pipeline.process()


if __name__ == "__main__":
    # Test the pipeline
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python video_pipeline.py <video_path> <output_dir> <job_id>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_dir = sys.argv[2]
    job_id = sys.argv[3]
    
    print(f"Processing video: {video_path}")
    print(f"Output directory: {output_dir}")
    print(f"Job ID: {job_id}")
    print()
    
    def progress_callback(stage, progress):
        print(f"[{stage}] {progress:.1f}%")
    
    result = process_video(video_path, output_dir, job_id, progress_callback)
    
    print("\n" + "="*50)
    if result["success"]:
        print("✓ Processing completed successfully!")
        print(f"Overall Score: {result['overall_score']:.1f} ({result['overall_grade']})")
        print(f"Techniques Detected: {result['techniques_detected']}")
        print(f"\nOutput files:")
        for name, path in result["output_files"].items():
            print(f"  - {name}: {path}")
    else:
        print("✗ Processing failed!")
        print(f"Error: {result['error']}")
        print(f"Stage: {result.get('stage', 'unknown')}")
    print("="*50)
