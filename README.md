# 🥋 Taekwondo Video Analysis System

An AI-powered web application for analyzing Taekwondo techniques using pose detection, biomechanics analysis, and rule-based scoring.

![System Architecture](https://img.shields.io/badge/Stack-React%20%2B%20FastAPI%20%2B%20MediaPipe-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![License](https://img.shields.io/badge/License-Educational-orange)

## 🌟 Features

- **🎥 Video Upload**: Drag-and-drop interface for uploading training videos
- **🕺 Pose Detection**: MediaPipe-powered body landmark detection (33 points)
- **📐 Biomechanics Analysis**: Calculates angles, velocities, balance metrics
- **⭐ Rule-Based Scoring**: Scores techniques against Taekwondo standards
- **🎨 Video Annotation**: Generates annotated videos with skeleton overlay, angles, and scores
- **📊 Detailed Feedback**: Provides actionable feedback for improvement
- **📱 Responsive Design**: Works on desktop and mobile devices

## 🎯 Supported Techniques

### Kicks
- Front Kick (Ap Chagi)
- Roundhouse Kick (Dollyo Chagi)
- Side Kick (Yop Chagi)
- Back Kick (Dwi Chagi)
- Axe Kick (Naeryo Chagi)

### Stances
- Front Stance (Ap Seogi)
- Back Stance (Dwi Seogi)
- Horse Stance (Juchum Seogi)

### Punches
- Straight Punch (Jireugi)

## 🏗️ System Architecture

```
┌─────────────────┐
│  React Frontend │  (Vite + React)
│  Port: 5173     │
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Server │  (Python)
│  Port: 8000     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼──────┐
│ Pose │  │ Video   │
│ Det. │  │ Proc.   │
└───┬──┘  └──┬──────┘
    │        │
┌───▼────────▼───┐
│  MediaPipe     │
│  OpenCV        │
└────────────────┘
```

## 📋 Prerequisites

### Backend Requirements
- **Python 3.8 or higher**
- pip (Python package installer)

### Frontend Requirements
- **Node.js 16+ and npm**

### System Requirements
- Windows/macOS/Linux
- 4GB RAM minimum (8GB recommended)
- 500MB free disk space for video processing

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd taekwondo-analysis
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables (optional)
copy .env.example .env
```

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

## 🎮 Running the Application

### Start Backend Server

```bash
cd backend

# Make sure virtual environment is activated
# Windows:
.\venv\Scripts\activate

# Run the server
python main.py
```

The backend will start on **http://localhost:8000**

API Documentation available at: **http://localhost:8000/docs**

### Start Frontend Development Server

```bash
cd frontend

# Run development server
npm run dev
```

The frontend will start on **http://localhost:5173**

Open your browser and visit: **http://localhost:5173**

## 📖 Usage Guide

### 1. Upload Video
- Click or drag-and-drop your Taekwondo training video
- Supported formats: MP4, AVI, MOV, MKV
- Maximum size: 500MB
- Maximum duration: 5 minutes

### 2. Processing
- The system will analyze your video through multiple stages:
  - ✅ Validating video
  - 🕺 Detecting poses (33 body landmarks per frame)
  - 📐 Analyzing biomechanics (angles, velocities, balance)
  - ⭐ Scoring techniques
  - 🎨 Creating annotated video

### 3. View Results
- **Overall Score**: 0-100 with grade (Excellent/Good/Acceptable/Needs Improvement)
- **Annotated Video**: Watch your video with skeleton overlay, angles, and scores
- **Feedback**: Get specific suggestions for improvement
- **Download**: Save the annotated video for review

## 🎨 Score Interpretation

| Grade | Score Range | Color | Meaning |
|-------|-------------|-------|---------|
| **Excellent** | 90-100 | 🟢 Green | Outstanding technique |
| **Good** | 75-89 | 🔵 Blue | Good form with minor improvements |
| **Acceptable** | 60-74 | 🟠 Orange | Acceptable but needs practice |
| **Needs Improvement** | < 60 | 🔴 Red | Requires significant work |

## 📁 Project Structure

```
taekwondo-analysis/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py              # Configuration settings
│   ├── pose_detector.py       # MediaPipe pose detection
│   ├── biomechanics.py        # Biomechanics calculations
│   ├── scoring_engine.py      # Rule-based scoring
│   ├── video_annotator.py     # Video annotation
│   ├── video_pipeline.py      # Processing pipeline
│   ├── thresholds.json        # Technique thresholds
│   ├── requirements.txt       # Python dependencies
│   ├── uploads/              # Uploaded videos (created automatically)
│   └── results/              # Processed results (created automatically)
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── VideoUpload.jsx        # Upload component
│   │   │   ├── ProcessingStatus.jsx   # Processing status
│   │   │   └── ResultsViewer.jsx      # Results display
│   │   ├── App.jsx            # Main application
│   │   ├── api.js            # API service
│   │   └── main.jsx          # Entry point
│   ├── package.json          # npm dependencies
│   └── vite.config.js        # Vite configuration
│
└── README.md                 # This file
```

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env` to customize:

```env
# Server Settings
HOST=0.0.0.0
PORT=8000
DEBUG=True

# File Upload Settings
MAX_FILE_SIZE_MB=500
UPLOAD_FOLDER=uploads
RESULTS_FOLDER=results

# Video Processing
MAX_VIDEO_DURATION_SECONDS=300
FRAME_SAMPLE_RATE=1
```

### Frontend Configuration

Edit `frontend/vite.config.js` to change proxy settings or port.

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Test pose detector
python pose_detector.py test_video.mp4

# Test biomechanics
python biomechanics.py

# Test scoring engine
python scoring_engine.py

# Test video pipeline
python video_pipeline.py test_video.mp4 results test_job_123
```

### Frontend Tests

```bash
cd frontend

# Build for production
npm run build

# Preview production build
npm run preview
```

## 🐛 Troubleshooting

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'mediapipe'`
```bash
# Ensure virtual environment is activated and reinstall
pip install -r requirements.txt
```

**Issue**: Port 8000 already in use
```bash
# Change port in .env file or run with different port
uvicorn main:app --port 8001
```

**Issue**: Video processing fails
- Check video format is supported (MP4, AVI, MOV, MKV)
- Ensure video is not corrupted
- Check file size is under 500MB
- Verify MediaPipe is installed correctly

### Frontend Issues

**Issue**: Cannot connect to backend
- Ensure backend is running on port 8000
- Check proxy configuration in `vite.config.js`
- Verify CORS settings in backend

**Issue**: npm install fails
```bash
# Clear npm cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

## 🔒 Security Notes

- This is an educational project for local development
- For production deployment:
  - Add authentication and authorization
  - Implement rate limiting
  - Add input sanitization
  - Use HTTPS
  - Set up proper file storage (S3, etc.)
  - Add database for job tracking
  - Implement proper session management

## 🚀 Future Enhancements

- [ ] Real-time video analysis via webcam
- [ ] Multi-user support with user accounts
- [ ] Progress tracking over time
- [ ] Comparison with master techniques
- [ ] Mobile app (React Native)
- [ ] Cloud deployment support
- [ ] Advanced ML models for technique classification
- [ ] Custom threshold configuration per user
- [ ] Social features (share results, compare with friends)

## 📚 Technologies Used

### Backend
- **FastAPI**: Modern web framework for Python
- **MediaPipe**: Google's pose detection library
- **OpenCV**: Computer vision and video processing
- **NumPy**: Numerical computations
- **Uvicorn**: ASGI server

### Frontend
- **React**: UI library
- **Vite**: Fast build tool
- **Axios**: HTTP client
- **CSS3**: Styling with gradients and animations

## 📄 License

This project is for educational purposes only.

## 👥 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 🙏 Acknowledgments

- **MediaPipe** by Google for pose detection
- **OpenCV** for video processing
- **FastAPI** for the excellent web framework
- Taekwondo community for technique standards

## 📧 Support

For issues and questions:
1. Check the Troubleshooting section
2. Review API documentation at http://localhost:8000/docs
3. Open an issue on GitHub

---

**Built with ❤️ for the Taekwondo community**
