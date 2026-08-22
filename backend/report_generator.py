"""
PDF Report Generator for Multi-Person Analysis
Generates comprehensive PDF reports with analysis summaries
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate PDF reports for pose analysis"""
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Section heading
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495E'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Subsection heading
        self.styles.add(ParagraphStyle(
            name='SubsectionHeading',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#7F8C8D'),
            spaceAfter=6
        ))
    
    def generate_report(
        self,
        person_data: Dict[str, any],
        video_info: Dict[str, any],
        output_filename: str = "analysis_report.pdf"
    ) -> str:
        """
        Generate comprehensive PDF report
        
        Args:
            person_data: Multi-person analysis data
            video_info: Video metadata
            output_filename: Output PDF filename
            
        Returns:
            Path to generated PDF
        """
        try:
            output_path = self.output_dir / output_filename
            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            story = []
            
            # Title page
            story.extend(self._create_title_page(video_info))
            story.append(PageBreak())
            
            # Summary
            story.extend(self._create_summary(person_data, video_info))
            story.append(PageBreak())
            
            # Per-person analysis
            for person_id in sorted(person_data.keys()):
                story.extend(self._create_person_analysis(person_id, person_data[person_id]))
                story.append(PageBreak())
            
            # Comparison (if multiple people)
            if len(person_data) > 1:
                story.extend(self._create_comparison_section(person_data))
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"Generated PDF report: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            return None
    
    def _create_title_page(self, video_info: Dict) -> List:
        """Create title page content"""
        content = []
        
        # Title
        content.append(Spacer(1, 2*inch))
        content.append(Paragraph(
            "Taekwondo Video Analysis Report",
            self.styles['CustomTitle']
        ))
        content.append(Spacer(1, 0.5*inch))
        
        # Video info
        info_text = f"""
        <para alignment="center">
        <b>Video:</b> {video_info.get('filename', 'N/A')}<br/>
        <b>Duration:</b> {video_info.get('duration', 0):.2f} seconds<br/>
        <b>Frames:</b> {video_info.get('total_frames', 0)}<br/>
        <b>Resolution:</b> {video_info.get('width', 0)} x {video_info.get('height', 0)}<br/>
        <b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </para>
        """
        content.append(Paragraph(info_text, self.styles['Normal']))
        
        return content
    
    def _create_summary(self, person_data: Dict, video_info: Dict) -> List:
        """Create summary section"""
        content = []
        
        content.append(Paragraph("Analysis Summary", self.styles['SectionHeading']))
        content.append(Spacer(1, 12))
        
        # Summary table
        table_data = [
            ['Metric', 'Value'],
            ['Total Persons Detected', str(len(person_data))],
            ['Total Frames Analyzed', str(video_info.get('total_frames', 0))],
            ['Video Duration', f"{video_info.get('duration', 0):.2f} seconds"],
        ]
        
        # Add detection rates
        for person_id in sorted(person_data.keys()):
            if "landmarks" in person_data[person_id]:
                detected = sum(1 for f in person_data[person_id]["landmarks"] if f.get("detected", False))
                total = len(person_data[person_id]["landmarks"])
                rate = (detected / total * 100) if total > 0 else 0
                table_data.append([f'{person_id} Detection Rate', f'{rate:.1f}%'])
        
        table = Table(table_data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495E')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        content.append(table)
        content.append(Spacer(1, 20))
        
        return content
    
    def _create_person_analysis(self, person_id: str, data: Dict) -> List:
        """Create per-person analysis section"""
        content = []
        
        content.append(Paragraph(
            f"Analysis: {person_id.replace('_', ' ').title()}",
            self.styles['SectionHeading']
        ))
        content.append(Spacer(1, 12))
        
        # Detection statistics
        if "landmarks" in data:
            content.append(Paragraph("Detection Statistics", self.styles['SubsectionHeading']))
            
            detected = sum(1 for f in data["landmarks"] if f.get("detected", False))
            total = len(data["landmarks"])
            rate = (detected / total * 100) if total > 0 else 0
            
            stats_text = f"""
            Frames with pose detected: {detected} / {total} ({rate:.1f}%)<br/>
            """
            content.append(Paragraph(stats_text, self.styles['Normal']))
            content.append(Spacer(1, 12))
        
        # Scoring summary
        if "scoring" in data:
            content.append(Paragraph("Performance Scores", self.styles['SubsectionHeading']))
            
            scoring = data["scoring"]
            scores_data = [
                ['Metric', 'Score'],
                ['Overall Score', f"{scoring.get('overall_score', 0):.1f}/100"],
            ]
            
            if "technique_scores" in scoring:
                for tech, score in scoring["technique_scores"].items():
                    scores_data.append([tech.replace('_', ' ').title(), f"{score:.1f}/100"])
            
            scores_table = Table(scores_data, colWidths=[3*inch, 2*inch])
            scores_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4ECDC4')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            content.append(scores_table)
            content.append(Spacer(1, 12))
        
        # Biomechanics summary
        if "biomechanics" in data and len(data["biomechanics"]) > 0:
            content.append(Paragraph("Biomechanics Summary", self.styles['SubsectionHeading']))
            
            # Calculate average angles
            angle_sums = {}
            angle_counts = {}
            
            for frame_data in data["biomechanics"]:
                if "angles" in frame_data:
                    for angle_name, angle_value in frame_data["angles"].items():
                        if angle_value is not None:
                            angle_sums[angle_name] = angle_sums.get(angle_name, 0) + angle_value
                            angle_counts[angle_name] = angle_counts.get(angle_name, 0) + 1
            
            if angle_sums:
                bio_data = [['Joint', 'Average Angle']]
                for angle_name in sorted(angle_sums.keys()):
                    avg_angle = angle_sums[angle_name] / angle_counts[angle_name]
                    bio_data.append([angle_name.replace('_', ' ').title(), f"{avg_angle:.1f}°"])
                
                bio_table = Table(bio_data, colWidths=[3*inch, 2*inch])
                bio_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#95A5A6')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                
                content.append(bio_table)
                content.append(Spacer(1, 12))
        
        return content
    
    def _create_comparison_section(self, person_data: Dict) -> List:
        """Create multi-person comparison section"""
        content = []
        
        content.append(Paragraph("Multi-Person Comparison", self.styles['SectionHeading']))
        content.append(Spacer(1, 12))
        
        # Score comparison
        content.append(Paragraph("Performance Comparison", self.styles['SubsectionHeading']))
        
        comp_data = [['Person', 'Overall Score']]
        for person_id in sorted(person_data.keys()):
            if "scoring" in person_data[person_id]:
                score = person_data[person_id]["scoring"].get("overall_score", 0)
                comp_data.append([person_id.replace('_', ' ').title(), f"{score:.1f}/100"])
        
        comp_table = Table(comp_data, colWidths=[3*inch, 2*inch])
        comp_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E74C3C')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FADBD8')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        content.append(comp_table)
        content.append(Spacer(1, 20))
        
        return content
