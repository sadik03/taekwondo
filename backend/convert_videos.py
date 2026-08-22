"""
Convert existing mp4v videos to H.264 for web compatibility
"""
import cv2
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def convert_video_to_h264(input_path: str, output_path: str = None) -> bool:
    """
    Convert video to H.264 codec for web browser compatibility
    
    Args:
        input_path: Input video file path
        output_path: Output video file path (if None, replaces input)
        
    Returns:
        True if successful, False otherwise
    """
    try:
        input_path = Path(input_path)
        
        if not input_path.exists():
            logger.error(f"Input file not found: {input_path}")
            return False
        
        # Read input video
        cap = cv2.VideoCapture(str(input_path))
        
        if not cap.isOpened():
            logger.error(f"Failed to open video: {input_path}")
            return False
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"Converting: {input_path.name}")
        logger.info(f"Properties: {width}x{height} @ {fps}fps, {total_frames} frames")
        
        # Create temporary output path
        if output_path is None:
            output_path = input_path.parent / f"{input_path.stem}_temp{input_path.suffix}"
        else:
            output_path = Path(output_path)
        
        # Try different codecs for web compatibility
        codecs = [
            ('avc1', 'H.264 (avc1)'),
            ('H264', 'H.264 (H264)'),
            ('X264', 'x264'),
            ('mp4v', 'MPEG-4')
        ]
        
        out = None
        used_codec = None
        
        for codec_code, codec_name in codecs:
            try:
                fourcc = cv2.VideoWriter_fourcc(*codec_code)
                test_out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
                
                if test_out.isOpened():
                    out = test_out
                    used_codec = codec_name
                    logger.info(f"✅ Using codec: {codec_name}")
                    break
                else:
                    test_out.release()
            except Exception as e:
                logger.warning(f"❌ Codec {codec_name} not available: {e}")
        
        if not out or not out.isOpened():
            logger.error("No suitable codec found")
            cap.release()
            return False
        
        # Process frames
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            out.write(frame)
            frame_count += 1
            
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                logger.info(f"Progress: {progress:.1f}% ({frame_count}/{total_frames})")
        
        cap.release()
        out.release()
        
        # Replace original file
        if output_path != input_path:
            if input_path.exists():
                input_path.unlink()
            output_path.rename(input_path)
        
        logger.info(f"✅ Conversion complete: {input_path.name} ({used_codec})")
        return True
        
    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        return False


def convert_all_results_videos(results_dir: str = "results"):
    """
    Convert all annotated videos in results directory
    
    Args:
        results_dir: Results directory path
    """
    results_path = Path(results_dir)
    
    if not results_path.exists():
        logger.error(f"Results directory not found: {results_path}")
        return
    
    videos = list(results_path.glob("*_annotated.mp4"))
    
    logger.info(f"Found {len(videos)} annotated videos")
    
    success_count = 0
    for video in videos:
        logger.info(f"\n{'='*60}")
        if convert_video_to_h264(str(video)):
            success_count += 1
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Conversion complete: {success_count}/{len(videos)} successful")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Convert specific file
        input_file = sys.argv[1]
        convert_video_to_h264(input_file)
    else:
        # Convert all videos in results folder
        convert_all_results_videos()
