# Backend Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation Steps

### 1. Create Virtual Environment

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate
```

### 2. Install Dependencies

```powershell
# Install all required packages
pip install -r requirements.txt
```

### 3. Configure Environment

```powershell
# Copy example environment file
copy .env.example .env

# Edit .env if needed (optional - defaults work fine)
```

### 4. Run the Server

```powershell
# Make sure virtual environment is activated
# Run with Python
python main.py

# OR run with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Verify Installation

Open your browser and visit:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## API Endpoints

### Health Check
- `GET /` - Root endpoint
- `GET /health` - Health check with system info

### Video Processing
- `POST /api/upload` - Upload video file
- `POST /api/process/{job_id}` - Start processing
- `GET /api/status/{job_id}` - Check processing status
- `GET /api/results/{job_id}` - Get analysis results
- `GET /api/download/{job_id}` - Download annotated video

### Job Management
- `GET /api/jobs` - List all jobs
- `DELETE /api/jobs/{job_id}` - Delete a job

## Testing the API

### Using curl (PowerShell)

```powershell
# Health check
curl http://localhost:8000/health

# Upload video
curl -X POST "http://localhost:8000/api/upload" -F "file=@path\to\video.mp4"
```

### Using the Swagger UI

Visit http://localhost:8000/docs for interactive API documentation.

## Troubleshooting

### Port already in use
```powershell
# Change port in .env file or run with different port
uvicorn main:app --reload --port 8001
```

### Module not found
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Permission errors
Run PowerShell as Administrator if you encounter permission issues.
