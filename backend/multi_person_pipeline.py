"""
Multi-Person Video Processing Pipeline
Handles detection, tracking, and analysis of multiple persons in videos
"""
import cv2
import json
from pathlib import Path
from typing import Dict, List, Callable, Optional
import logging
from dataclasses import asdict
import traceback

from person_detector import PersonDetector
from person_tracker import PersonTracker
from pose_detector import PoseDetector
from biomechanics import BiomechanicsCalculator
from scoring_engine import ScoringEngine
from video_annotator import VideoAnnotator
from visualization_generator import VisualizationGenerator
from report_generator import ReportGenerator
from config import FRAME_SAMPLE_RATE

logger = logging.getLogger(__name__)


class MultiPersonPipeline:
    """
    Multi-person video processing pipeline
    
    Pipeline stages:
    1. Person Detection - Detect all persons using YOLO
    2. Person Tracking - Track persons across frames
    3. Pose Detection - Extract landmarks for each person
    4. Biomechanics Analysis - Calculate angles, velocities
    5. Scoring - Score each person's technique
    6. Visualization - Generate charts and 3D views
    7. Annotation - Draw overlays on video
    8. Report Generation - Create PDF reports
    """
    
    def __init__(
        self,
        video_path: str,
        results_dir: str,
        progress_callback: Optional[Callable[[str, float], None]] = None
    ):
        self.video_path = Path(video_path)
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.progress_callback = progress_callback
        
        self.video_info = {}
        self.person_data = {}  # person_id -> {landmarks, biomechanics, scoring}
        self.visualization_files = []  # Track generated visualization HTML files
        
        # Initialize processors
        self.person_detector = PersonDetector()
        self.person_tracker = PersonTracker()
        self.pose_detector = PoseDetector()
        self.biomechanics_calc = BiomechanicsCalculator()
        self.scoring_engine = ScoringEngine()
        self.viz_generator = VisualizationGenerator(str(self.results_dir))
        self.report_generator = ReportGenerator(str(self.results_dir))
    
    def _update_progress(self, stage: str, progress: float):
        """Update progress through callback"""
        if self.progress_callback:
            self.progress_callback(stage, progress)
    
    def process_video(self) -> Dict:
        """
        Process video with multi-person analysis
        
        Returns:
            Dict with results for all detected persons
        """
        try:
            logger.info(f"Starting multi-person pipeline for {self.video_path}")
            
            # Stage 1: Validate video
            self._update_progress("validating", 0.0)
            if not self._validate_video():
                raise ValueError("Video validation failed")
            
            # Stage 2: Detect and track persons
            self._update_progress("detecting_persons", 0.1)
            self._detect_and_track_persons()
            
            # Stage 3: Extract pose landmarks for each person
            self._update_progress("extracting_poses", 0.3)
            self._extract_poses()
            
            # Stage 4: Analyze biomechanics
            self._update_progress("analyzing_biomechanics", 0.5)
            self._analyze_biomechanics()
            
            # Stage 5: Score techniques
            self._update_progress("scoring", 0.6)
            self._score_techniques()
            
            # Stage 6: Generate visualizations
            self._update_progress("generating_visualizations", 0.7)
            self._generate_visualizations()
            
            # Stage 7: Generate annotated video
            self._update_progress("annotating_video", 0.8)
            self._annotate_video()
            
            # Stage 8: Generate PDF report
            self._update_progress("generating_report", 0.9)
            self._generate_report()
            
            # Save results
            self._save_results()
            
            self._update_progress("completed", 1.0)
            logger.info("Multi-person pipeline completed successfully")
            
            # Get relative paths for visualization files
            viz_file_names = [Path(f).name for f in self.visualization_files if f and Path(f).exists()]
            
            return {
                "success": True,
                "video_info": self.video_info,
                "person_data": self.person_data,
                "person_count": len(self.person_data),
                "results_dir": str(self.results_dir),
                "annotated_video_path": str(self.results_dir / f"{self.video_path.stem}_annotated.mp4"),
                "visualization_files": viz_file_names,
            }
        
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            logger.error(traceback.format_exc())
            self._update_progress("failed", 0.0)
            return {
                "success": False,
                "error": str(e),
                "stage": "failed"
            }
    
    def _validate_video(self) -> bool:
        """Validate video file"""
        try:
            cap = cv2.VideoCapture(str(self.video_path))
            if not cap.isOpened():
                return False
            
            self.video_info = {
                "filename": self.video_path.name,
                "fps": cap.get(cv2.CAP_PROP_FPS),
                "total_frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "duration": cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
            }
            
            cap.release()
            logger.info(f"Video validated: {self.video_info}")
            return True
        
        except Exception as e:
            logger.error(f"Video validation error: {e}")
            return False
    
    def _detect_and_track_persons(self):
        """Detect and track all persons in video"""
        try:
            cap = cv2.VideoCapture(str(self.video_path))
            frame_number = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Detect persons in frame
                detections = self.person_detector.detect_persons(frame)
                
                # Update tracker
                tracked_persons = self.person_tracker.update(detections, frame_number)
                
                # Initialize person data structures
                for person_id in tracked_persons:
                    if person_id not in self.person_data:
                        self.person_data[person_id] = {
                            "landmarks": [],
                            "biomechanics": [],
                            "scoring": {},
                            "bboxes": []  # Bounding boxes for each frame
                        }
                    
                    self.person_data[person_id]["bboxes"].append({
                        "frame_number": frame_number,
                        "bbox": tracked_persons[person_id]
                    })
                
                frame_number += 1
                
                if frame_number % 30 == 0:
                    progress = 0.1 + (frame_number / self.video_info["total_frames"]) * 0.2
                    self._update_progress("detecting_persons", progress)
            
            cap.release()
            logger.info(f"Detected and tracked {len(self.person_data)} persons")
        
        except Exception as e:
            logger.error(f"Person detection/tracking error: {e}")
            raise
    
    def _extract_poses(self):
        """Extract pose landmarks for each tracked person"""
        try:
            cap = cv2.VideoCapture(str(self.video_path))
            frame_number = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process each tracked person
                for person_id, person_info in self.person_data.items():
                    # Find bbox for this frame
                    bbox_data = next((b for b in person_info["bboxes"] if b["frame_number"] == frame_number), None)
                    
                    if bbox_data:
                        bbox = bbox_data["bbox"]
                        x1, y1, x2, y2 = bbox
                        
                        # Crop person region
                        person_frame = frame[int(y1):int(y2), int(x1):int(x2)]
                        
                        if person_frame.size > 0:
                            # Detect pose
                            pose_result = self.pose_detector.detect_pose(person_frame)
                            
                            if pose_result:
                                person_info["landmarks"].append({
                                    "frame_number": frame_number,
                                    "timestamp": frame_number / self.video_info["fps"],
                                    "landmarks": pose_result.landmarks,
                                    "detected": pose_result.detected
                                })
                
                frame_number += 1
                
                if frame_number % 30 == 0:
                    progress = 0.3 + (frame_number / self.video_info["total_frames"]) * 0.2
                    self._update_progress("extracting_poses", progress)
            
            cap.release()
            logger.info("Pose extraction completed")
        
        except Exception as e:
            logger.error(f"Pose extraction error: {e}")
            raise
    
    def _analyze_biomechanics(self):
        """Analyze biomechanics for each person"""
        try:
            for person_id, person_info in self.person_data.items():
                biomech_results = []
                
                for frame_data in person_info["landmarks"]:
                    if frame_data["detected"]:
                        result = self.biomechanics_calc.analyze_frame(frame_data["landmarks"])
                        result["frame_number"] = frame_data["frame_number"]
                        biomech_results.append(result)
                
                person_info["biomechanics"] = biomech_results
            
            logger.info("Biomechanics analysis completed")
        
        except Exception as e:
            logger.error(f"Biomechanics analysis error: {e}")
            raise
    
    def _score_techniques(self):
        """Score techniques for each person"""
        try:
            for person_id, person_info in self.person_data.items():
                if person_info["biomechanics"]:
                    scores = self.scoring_engine.score_video(person_info["biomechanics"])
                    person_info["scoring"] = scores
            
            logger.info("Scoring completed")
        
        except Exception as e:
            logger.error(f"Scoring error: {e}")
            raise
    
    def _generate_visualizations(self):
        """Generate all visualizations"""
        try:
            person_ids = list(self.person_data.keys())
            
            # Per-person visualizations
            for person_id in person_ids:
                # Angle timelines
                viz_file = self.viz_generator.generate_angle_timeline(
                    self.person_data, "left_knee", person_id
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
                    
                viz_file = self.viz_generator.generate_angle_timeline(
                    self.person_data, "right_knee", person_id
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
                
                # Multi-angle comparison
                viz_file = self.viz_generator.generate_multi_angle_comparison(
                    self.person_data,
                    ["left_knee", "right_knee", "left_elbow", "right_elbow"],
                    person_id
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
                
                # 3D skeleton (mid-frame)
                mid_frame = self.video_info["total_frames"] // 2
                viz_file = self.viz_generator.generate_3d_skeleton(
                    self.person_data, mid_frame, person_id
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
                
                # Heatmap
                viz_file = self.viz_generator.generate_heatmap(self.person_data, person_id)
                if viz_file:
                    self.visualization_files.append(viz_file)
            
            # Multi-person comparisons
            if len(person_ids) > 1:
                viz_file = self.viz_generator.generate_person_comparison(
                    self.person_data, "left_knee", person_ids
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
                    
                viz_file = self.viz_generator.generate_score_comparison(
                    self.person_data, person_ids
                )
                if viz_file:
                    self.visualization_files.append(viz_file)
            
            logger.info(f"Generated {len(self.visualization_files)} visualizations")
        
        except Exception as e:
            logger.error(f"Visualization generation error: {e}")
            # Non-critical, continue
    
    def _annotate_video(self):
        """Generate annotated video with overlays"""
        try:
            # Implementation would use VideoAnnotator to draw skeletons
            # for all tracked persons with different colors
            logger.info("Video annotation skipped (placeholder)")
        
        except Exception as e:
            logger.error(f"Video annotation error: {e}")
            # Non-critical, continue
    
    def _generate_report(self):
        """Generate PDF report"""
        try:
            self.report_generator.generate_report(
                self.person_data,
                self.video_info,
                "multi_person_report.pdf"
            )
            logger.info("PDF report generated")
        
        except Exception as e:
            logger.error(f"Report generation error: {e}")
            # Non-critical, continue
    
    def _save_results(self):
        """Save all results to JSON"""
        try:
            output_file = self.results_dir / "multi_person_results.json"
            
            results = {
                "video_info": self.video_info,
                "person_data": self.person_data
            }
            
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            logger.info(f"Results saved to {output_file}")
        
        except Exception as e:
            logger.error(f"Error saving results: {e}")
