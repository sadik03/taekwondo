"""
FastAPI Main Application for Taekwondo Video Analysis System
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import shutil
import uuid
from pathlib import Path
from typing import Dict, Optional
import logging

from config import (
    UPLOAD_FOLDER,
    RESULTS_FOLDER,
    MAX_FILE_SIZE_BYTES,
    SUPPORTED_FORMATS,
    ALLOWED_ORIGINS,
    DEBUG,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO if not DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Taekwondo Video Analysis API",
    description="API for analyzing Taekwondo techniques using pose detection",
    version="1.0.0",
    debug=DEBUG,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving results
app.mount("/results", StaticFiles(directory=str(RESULTS_FOLDER)), name="results")

# In-memory job store (in production, use Redis or database)
jobs: Dict[str, Dict] = {}


@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "Taekwondo Video Analysis API",
        "status": "operational",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "upload_folder": str(UPLOAD_FOLDER),
        "results_folder": str(RESULTS_FOLDER),
    }


@app.post("/api/upload")
async def upload_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload a video file for analysis
    
    Args:
        file: Video file to upload
        
    Returns:
        job_id: Unique identifier for tracking the processing job
    """
    # Validate file exists
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Validate file format
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Create job-specific upload path
    upload_path = UPLOAD_FOLDER / f"{job_id}.{file_ext}"
    
    try:
        # Save uploaded file
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = upload_path.stat().st_size
        
        # Validate file size
        if file_size > MAX_FILE_SIZE_BYTES:
            upload_path.unlink()  # Delete file
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES / (1024*1024):.0f}MB"
            )
        
        # Create job entry
        jobs[job_id] = {
            "job_id": job_id,
            "status": "uploaded",
            "filename": file.filename,
            "upload_path": str(upload_path),
            "file_size": file_size,
            "progress": 0,
            "current_stage": "uploaded",
            "error": None,
            "result_path": None,
        }
        
        logger.info(f"File uploaded successfully: {job_id} - {file.filename}")
        
        return {
            "job_id": job_id,
            "status": "uploaded",
            "message": "File uploaded successfully. Call /api/process/{job_id} to start processing."
        }
        
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        # Clean up on error
        if upload_path.exists():
            upload_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


def process_video_background(job_id: str):
    """
    Background task to process video through the pipeline
    
    Args:
        job_id: Job identifier
    """
    from video_pipeline import process_video as pipeline_process
    
    job = jobs[job_id]
    
    # Progress callback
    def progress_callback(stage: str, progress: float):
        job["current_stage"] = stage
        job["progress"] = progress
        logger.debug(f"Job {job_id}: {stage} - {progress:.1f}%")
    
    try:
        # Run pipeline
        result = pipeline_process(
            video_path=job["upload_path"],
            output_dir=str(RESULTS_FOLDER),
            job_id=job_id,
            progress_callback=progress_callback
        )
        
        if result["success"]:
            # Update job with results
            job["status"] = "completed"
            job["progress"] = 100
            job["current_stage"] = "completed"
            job["result_path"] = result["output_files"]["annotated_video"]
            job["analysis"] = {
                "overall_score": result["overall_score"],
                "overall_grade": result["overall_grade"],
                "techniques_detected": result["techniques_detected"],
                "summary_feedback": result["summary_feedback"],
            }
            logger.info(f"Job {job_id} completed successfully")
        else:
            # Processing failed
            job["status"] = "failed"
            job["error"] = result["error"]
            job["current_stage"] = result.get("stage", "unknown")
            logger.error(f"Job {job_id} failed: {result['error']}")
            
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        job["status"] = "failed"
        job["error"] = str(e)
        job["current_stage"] = "failed"


@app.post("/api/analyze")
async def analyze_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload and analyze a video in one step (single-person analysis)
    
    Args:
        file: Video file to upload and analyze
        
    Returns:
        job_id: Unique identifier for tracking the processing job
    """
    # Validate file exists
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Validate file format
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Create job-specific upload path
    upload_path = UPLOAD_FOLDER / f"{job_id}.{file_ext}"
    
    try:
        # Save uploaded file
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = upload_path.stat().st_size
        
        # Validate file size
        if file_size > MAX_FILE_SIZE_BYTES:
            upload_path.unlink()  # Delete file
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES / (1024*1024):.0f}MB"
            )
        
        # Create job entry
        jobs[job_id] = {
            "job_id": job_id,
            "status": "processing",
            "filename": file.filename,
            "upload_path": str(upload_path),
            "file_size": file_size,
            "progress": 0,
            "current_stage": "initializing",
            "error": None,
            "result_path": None,
            "analysis_type": "single",
        }
        
        logger.info(f"File uploaded and processing started: {job_id} - {file.filename}")
        
        # Add background task for video processing
        background_tasks.add_task(process_video_background, job_id)
        
        return {
            "job_id": job_id,
            "status": "processing",
            "message": "Video uploaded and analysis started. Use /api/status/{job_id} to check progress."
        }
        
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        # Clean up on error
        if upload_path.exists():
            upload_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


def process_multi_person_video_background(job_id: str):
    """
    Background task to process video through the multi-person pipeline
    
    Args:
        job_id: Job identifier
    """
    from multi_person_pipeline import MultiPersonPipeline
    
    job = jobs[job_id]
    
    # Progress callback
    def progress_callback(stage: str, progress: float):
        job["current_stage"] = stage
        job["progress"] = progress
        logger.debug(f"Job {job_id}: {stage} - {progress:.1f}%")
    
    try:
        # Initialize and run pipeline
        pipeline = MultiPersonPipeline(
            video_path=job["upload_path"],
            results_dir=str(RESULTS_FOLDER),
            progress_callback=progress_callback
        )
        
        result = pipeline.process_video()
        
        if result.get("success"):
            # Update job with results
            job["status"] = "completed"
            job["progress"] = 100
            job["current_stage"] = "completed"
            job["result_path"] = result.get("annotated_video_path")
            job["person_data"] = result.get("person_data", {})
            job["video_info"] = result.get("video_info", {})
            job["person_count"] = result.get("person_count", 0)
            job["visualization_files"] = result.get("visualization_files", [])
            logger.info(f"Multi-person job {job_id} completed successfully")
        else:
            # Processing failed
            job["status"] = "failed"
            job["error"] = result.get("error", "Unknown error")
            job["current_stage"] = "failed"
            logger.error(f"Job {job_id} failed: {result.get('error')}")
            
    except Exception as e:
        logger.error(f"Error processing multi-person job {job_id}: {str(e)}")
        job["status"] = "failed"
        job["error"] = str(e)
        job["current_stage"] = "failed"


@app.post("/api/analyze-multi-person")
async def analyze_multi_person_video(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None
):
    """
    Upload and analyze a video with multi-person detection
    
    Args:
        file: Video file to upload and analyze
        
    Returns:
        job_id: Unique identifier for tracking the processing job
    """
    # Validate file exists
    if not file:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Validate file format
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Create job-specific upload path
    upload_path = UPLOAD_FOLDER / f"{job_id}.{file_ext}"
    
    try:
        # Save uploaded file
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Get file size
        file_size = upload_path.stat().st_size
        
        # Validate file size
        if file_size > MAX_FILE_SIZE_BYTES:
            upload_path.unlink()  # Delete file
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES / (1024*1024):.0f}MB"
            )
        
        # Create job entry
        jobs[job_id] = {
            "job_id": job_id,
            "status": "processing",
            "filename": file.filename,
            "upload_path": str(upload_path),
            "file_size": file_size,
            "progress": 0,
            "current_stage": "initializing",
            "error": None,
            "result_path": None,
            "analysis_type": "multi",
            "person_data": {},
            "visualization_files": [],
        }
        
        logger.info(f"Multi-person analysis started: {job_id} - {file.filename}")
        
        # Add background task for multi-person video processing
        background_tasks.add_task(process_multi_person_video_background, job_id)
        
        return {
            "job_id": job_id,
            "status": "processing",
            "message": "Video uploaded and multi-person analysis started. Use /api/status/{job_id} to check progress."
        }
        
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        # Clean up on error
        if upload_path.exists():
            upload_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@app.post("/api/process/{job_id}")
async def process_video(job_id: str, background_tasks: BackgroundTasks):
    """
    Start processing a video that has been uploaded
    
    Args:
        job_id: Job identifier from upload
        
    Returns:
        Processing status
    """
    # Check if job exists
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    # Check if already processing
    if job["status"] in ["processing", "completed"]:
        return {
            "job_id": job_id,
            "status": job["status"],
            "message": f"Job is already {job['status']}"
        }
    
    # Update job status
    job["status"] = "processing"
    job["current_stage"] = "initializing"
    job["progress"] = 0
    job["analysis"] = None
    
    logger.info(f"Starting processing for job: {job_id}")
    
    # Add background task for video processing
    background_tasks.add_task(process_video_background, job_id)
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Video processing started. Use /api/status/{job_id} to check progress."
    }


@app.get("/api/status/{job_id}")
async def get_job_status(job_id: str):
    """
    Get the current status of a processing job
    
    Args:
        job_id: Job identifier
        
    Returns:
        Current job status and progress
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    response = {
        "job_id": job_id,
        "status": job["status"],
        "progress": job["progress"],
        "stage": job["current_stage"],
        "error": job["error"],
    }
    
    # If completed, include results
    if job["status"] == "completed" and "analysis" in job:
        response["results"] = job.get("analysis", {})
    
    return response


@app.get("/api/results/{job_id}")
async def get_results(job_id: str):
    """
    Get the results of a completed processing job
    
    Args:
        job_id: Job identifier
        
    Returns:
        Analysis results and annotated video path
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet. Current status: {job['status']}"
        )
    
    if job["error"]:
        raise HTTPException(status_code=500, detail=f"Job failed: {job['error']}")
    
    # Build response based on analysis type
    analysis_type = job.get("analysis_type", "single")
    
    if analysis_type == "multi":
        # Multi-person analysis results
        return {
            "job_id": job_id,
            "status": job["status"],
            "analysis_type": "multi",
            "video_url": f"/results/{job_id}_annotated.mp4",
            "result_path": job["result_path"],
            "person_count": job.get("person_count", 0),
            "person_data": job.get("person_data", {}),
            "video_info": job.get("video_info", {}),
            "visualization_files": job.get("visualization_files", []),
        }
    else:
        # Single-person analysis results
        return {
            "job_id": job_id,
            "status": job["status"],
            "analysis_type": "single",
            "video_url": f"/results/{job_id}_annotated.mp4",
            "result_path": job["result_path"],
            "analysis": job.get("analysis", {
                "overall_score": 0,
                "overall_grade": "unknown",
                "techniques_detected": 0,
                "summary_feedback": []
            })
        }


@app.get("/api/video/{filename}")
async def stream_video(filename: str):
    """
    Stream video file with proper headers for video playback
    
    Args:
        filename: Video filename in results folder
        
    Returns:
        Video file with streaming support
    """
    video_path = RESULTS_FOLDER / filename
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail=f"Video file not found: {filename}")
    
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        headers={
            "Accept-Ranges": "bytes",
            "Content-Type": "video/mp4",
        }
    )


@app.get("/api/download/{job_id}")
async def download_result(job_id: str):
    """
    Download the annotated video
    
    Args:
        job_id: Job identifier
        
    Returns:
        Annotated video file
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Job is not completed yet")
    
    result_path = Path(job["result_path"])
    
    if not result_path.exists():
        raise HTTPException(status_code=404, detail="Result file not found")
    
    return FileResponse(
        path=str(result_path),
        media_type="video/mp4",
        filename=f"taekwondo_analysis_{job_id}.mp4"
    )


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a job and its associated files
    
    Args:
        job_id: Job identifier
        
    Returns:
        Deletion confirmation
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    # Delete upload file
    upload_path = Path(job["upload_path"])
    if upload_path.exists():
        upload_path.unlink()
    
    # Delete result file if exists
    if job["result_path"]:
        result_path = Path(job["result_path"])
        if result_path.exists():
            result_path.unlink()
    
    # Remove job from store
    del jobs[job_id]
    
    logger.info(f"Job deleted: {job_id}")
    
    return {"message": f"Job {job_id} deleted successfully"}


@app.get("/api/jobs")
async def list_jobs():
    """
    List all jobs in the system
    
    Returns:
        List of all jobs with their status
    """
    return {
        "total_jobs": len(jobs),
        "jobs": [
            {
                "job_id": job_id,
                "status": job["status"],
                "filename": job["filename"],
                "progress": job["progress"],
            }
            for job_id, job in jobs.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    from config import HOST, PORT
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG,
        log_level="info"
    )
