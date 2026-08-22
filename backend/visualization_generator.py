"""
Advanced Visualization Generator for Multi-Person Analysis
Generates charts, 3D plots, heatmaps, and comparison views
"""
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from typing import Dict, List, Optional, Tuple
import json
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class VisualizationGenerator:
    """Generate advanced visualizations for pose analysis"""
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_angle_timeline(
        self,
        person_data: Dict[str, any],
        angle_name: str,
        person_id: str = "person_0"
    ) -> str:
        """
        Generate timeline chart for specific angle over time
        
        Args:
            person_data: Multi-person pose data
            angle_name: Name of angle to plot (e.g., "left_knee", "right_elbow")
            person_id: Person identifier
            
        Returns:
            Path to saved HTML file
        """
        try:
            biomechanics = person_data[person_id]["biomechanics"]
            frames = []
            angles = []
            
            for frame_data in biomechanics:
                if "angles" in frame_data and angle_name in frame_data["angles"]:
                    frames.append(frame_data["frame_number"])
                    angles.append(frame_data["angles"][angle_name])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=frames,
                y=angles,
                mode='lines+markers',
                name=angle_name.replace('_', ' ').title(),
                line=dict(color='#FF6B6B', width=2),
                marker=dict(size=4)
            ))
            
            fig.update_layout(
                title=f'{angle_name.replace("_", " ").title()} Angle Over Time',
                xaxis_title='Frame Number',
                yaxis_title='Angle (degrees)',
                template='plotly_white',
                hovermode='x unified',
                height=400
            )
            
            output_path = self.output_dir / f"angle_{angle_name}_{person_id}.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated angle timeline: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating angle timeline: {e}")
            return None
    
    def generate_multi_angle_comparison(
        self,
        person_data: Dict[str, any],
        angle_names: List[str],
        person_id: str = "person_0"
    ) -> str:
        """
        Generate comparison chart for multiple angles
        
        Args:
            person_data: Multi-person pose data
            angle_names: List of angle names to compare
            person_id: Person identifier
            
        Returns:
            Path to saved HTML file
        """
        try:
            biomechanics = person_data[person_id]["biomechanics"]
            
            fig = go.Figure()
            
            for angle_name in angle_names:
                frames = []
                angles = []
                
                for frame_data in biomechanics:
                    if "angles" in frame_data and angle_name in frame_data["angles"]:
                        frames.append(frame_data["frame_number"])
                        angles.append(frame_data["angles"][angle_name])
                
                if frames:
                    fig.add_trace(go.Scatter(
                        x=frames,
                        y=angles,
                        mode='lines',
                        name=angle_name.replace('_', ' ').title(),
                        line=dict(width=2)
                    ))
            
            fig.update_layout(
                title='Multi-Angle Comparison',
                xaxis_title='Frame Number',
                yaxis_title='Angle (degrees)',
                template='plotly_white',
                hovermode='x unified',
                height=500,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            output_path = self.output_dir / f"multi_angle_comparison_{person_id}.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated multi-angle comparison: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating multi-angle comparison: {e}")
            return None
    
    def generate_3d_skeleton(
        self,
        person_data: Dict[str, any],
        frame_number: int,
        person_id: str = "person_0"
    ) -> str:
        """
        Generate 3D skeleton visualization for specific frame
        
        Args:
            person_data: Multi-person pose data
            frame_number: Frame to visualize
            person_id: Person identifier
            
        Returns:
            Path to saved HTML file
        """
        try:
            landmarks_data = person_data[person_id]["landmarks"]
            frame_landmarks = None
            
            for frame_data in landmarks_data:
                if frame_data["frame_number"] == frame_number:
                    frame_landmarks = frame_data["landmarks"]
                    break
            
            if not frame_landmarks:
                logger.error(f"Frame {frame_number} not found")
                return None
            
            # Extract 3D coordinates
            points = []
            labels = []
            for name, landmark in frame_landmarks.items():
                points.append([landmark["x"], landmark["y"], landmark["z"]])
                labels.append(name)
            
            points = np.array(points)
            
            # Create 3D scatter plot
            fig = go.Figure(data=[go.Scatter3d(
                x=points[:, 0],
                y=points[:, 1],
                z=points[:, 2],
                mode='markers+text',
                marker=dict(size=5, color='red'),
                text=labels,
                textposition="top center",
                textfont=dict(size=8)
            )])
            
            # Add skeleton connections
            connections = [
                # Torso
                ("left_shoulder", "right_shoulder"),
                ("left_shoulder", "left_hip"),
                ("right_shoulder", "right_hip"),
                ("left_hip", "right_hip"),
                # Arms
                ("left_shoulder", "left_elbow"),
                ("left_elbow", "left_wrist"),
                ("right_shoulder", "right_elbow"),
                ("right_elbow", "right_wrist"),
                # Legs
                ("left_hip", "left_knee"),
                ("left_knee", "left_ankle"),
                ("right_hip", "right_knee"),
                ("right_knee", "right_ankle"),
            ]
            
            for start, end in connections:
                if start in frame_landmarks and end in frame_landmarks:
                    start_point = frame_landmarks[start]
                    end_point = frame_landmarks[end]
                    fig.add_trace(go.Scatter3d(
                        x=[start_point["x"], end_point["x"]],
                        y=[start_point["y"], end_point["y"]],
                        z=[start_point["z"], end_point["z"]],
                        mode='lines',
                        line=dict(color='blue', width=3),
                        showlegend=False
                    ))
            
            fig.update_layout(
                title=f'3D Skeleton - Frame {frame_number}',
                scene=dict(
                    xaxis_title='X',
                    yaxis_title='Y',
                    zaxis_title='Z',
                    aspectmode='data'
                ),
                height=600
            )
            
            output_path = self.output_dir / f"skeleton_3d_frame_{frame_number}_{person_id}.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated 3D skeleton: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating 3D skeleton: {e}")
            return None
    
    def generate_heatmap(
        self,
        person_data: Dict[str, any],
        person_id: str = "person_0"
    ) -> str:
        """
        Generate movement heatmap showing position density
        
        Args:
            person_data: Multi-person pose data
            person_id: Person identifier
            
        Returns:
            Path to saved HTML file
        """
        try:
            landmarks_data = person_data[person_id]["landmarks"]
            
            # Collect positions for center of mass (hip center)
            positions_x = []
            positions_y = []
            
            for frame_data in landmarks_data:
                landmarks = frame_data["landmarks"]
                if "left_hip" in landmarks and "right_hip" in landmarks:
                    hip_center_x = (landmarks["left_hip"]["x"] + landmarks["right_hip"]["x"]) / 2
                    hip_center_y = (landmarks["left_hip"]["y"] + landmarks["right_hip"]["y"]) / 2
                    positions_x.append(hip_center_x)
                    positions_y.append(hip_center_y)
            
            # Create 2D histogram heatmap
            fig = go.Figure(data=go.Histogram2d(
                x=positions_x,
                y=positions_y,
                colorscale='Hot',
                reversescale=True,
                nbinsx=30,
                nbinsy=30
            ))
            
            fig.update_layout(
                title='Movement Heatmap (Center of Mass)',
                xaxis_title='X Position',
                yaxis_title='Y Position',
                template='plotly_white',
                height=500
            )
            
            output_path = self.output_dir / f"movement_heatmap_{person_id}.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated movement heatmap: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating heatmap: {e}")
            return None
    
    def generate_person_comparison(
        self,
        person_data: Dict[str, any],
        angle_name: str,
        person_ids: List[str]
    ) -> str:
        """
        Generate comparison chart between multiple people
        
        Args:
            person_data: Multi-person pose data
            angle_name: Angle to compare
            person_ids: List of person IDs to compare
            
        Returns:
            Path to saved HTML file
        """
        try:
            fig = go.Figure()
            
            for person_id in person_ids:
                if person_id not in person_data:
                    continue
                
                biomechanics = person_data[person_id]["biomechanics"]
                frames = []
                angles = []
                
                for frame_data in biomechanics:
                    if "angles" in frame_data and angle_name in frame_data["angles"]:
                        frames.append(frame_data["frame_number"])
                        angles.append(frame_data["angles"][angle_name])
                
                if frames:
                    fig.add_trace(go.Scatter(
                        x=frames,
                        y=angles,
                        mode='lines+markers',
                        name=f'{person_id}',
                        line=dict(width=2),
                        marker=dict(size=4)
                    ))
            
            fig.update_layout(
                title=f'{angle_name.replace("_", " ").title()} - Multi-Person Comparison',
                xaxis_title='Frame Number',
                yaxis_title='Angle (degrees)',
                template='plotly_white',
                hovermode='x unified',
                height=500,
                legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
            )
            
            output_path = self.output_dir / f"person_comparison_{angle_name}.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated person comparison: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating person comparison: {e}")
            return None
    
    def generate_score_comparison(
        self,
        person_data: Dict[str, any],
        person_ids: List[str]
    ) -> str:
        """
        Generate score comparison bar chart
        
        Args:
            person_data: Multi-person pose data
            person_ids: List of person IDs to compare
            
        Returns:
            Path to saved HTML file
        """
        try:
            scores = []
            names = []
            
            for person_id in person_ids:
                if person_id in person_data and "scoring" in person_data[person_id]:
                    score_data = person_data[person_id]["scoring"]
                    if "overall_score" in score_data:
                        scores.append(score_data["overall_score"])
                        names.append(person_id)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=names,
                    y=scores,
                    marker_color='#4ECDC4',
                    text=scores,
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title='Overall Score Comparison',
                xaxis_title='Person',
                yaxis_title='Score',
                template='plotly_white',
                height=400,
                yaxis=dict(range=[0, 100])
            )
            
            output_path = self.output_dir / "score_comparison.html"
            fig.write_html(str(output_path))
            
            logger.info(f"Generated score comparison: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating score comparison: {e}")
            return None
