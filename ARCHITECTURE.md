# 🏗️ System Architecture

Comprehensive architecture documentation for the Taekwondo Video Analysis System.

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         USER                                 │
│                      (Web Browser)                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTP/REST API
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                   FRONTEND (React + Vite)                    │
│  ┌───────────┐  ┌────────────┐  ┌──────────────┐           │
│  │  Upload   │  │ Processing │  │   Results    │           │
│  │ Component │→ │   Status   │→ │    Viewer    │           │
│  └───────────┘  └────────────┘  └──────────────┘           │
│         │              │                  │                  │
│         └──────────────┴──────────────────┘                 │
│                        │                                     │
│                   ┌────▼─────┐                              │
│                   │ API      │                              │
│                   │ Service  │                              │
│                   └────┬─────┘                              │
└────────────────────────┼─────────────────────────────────────┘
                         │
                         │ REST API (axios)
                         │
┌────────────────────────▼─────────────────────────────────────┐
│              BACKEND (FastAPI + Python)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  API Endpoints                        │   │
│  │  /upload  /process  /status  /results  /download    │   │
│  └────────┬─────────────────────────────────────────────┘   │
│           │                                                  │
│  ┌────────▼──────────────────────────────────────────────┐  │
│  │            Video Processing Pipeline                   │  │
│  │  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  │  │
│  │  │Valid.│→ │Pose  │→ │Bio   │→ │Score │→ │Anno  │  │  │
│  │  │      │  │Detect│  │Mech  │  │      │  │tate  │  │  │
│  │  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘  │  │
│  └────────────────────────────────────────────────────────┘  │
│           │           │           │           │              │
│  ┌────────▼───────┐  │  ┌────────▼────────┐ │              │
│  │  MediaPipe     │  │  │  Biomechanics   │ │              │
│  │  Pose          │  │  │  Calculator     │ │              │
│  │  Detector      │  │  └─────────────────┘ │              │
│  └────────────────┘  │                       │              │
│                      │  ┌────────▼────────┐  │              │
│  ┌────────────────┐  │  │  Scoring        │  │              │
│  │  OpenCV        │  │  │  Engine         │  │              │
│  │  Video         │←─┴──┴─────────────────┘  │              │
│  │  Processing    │                           │              │
│  └────────────────┘                           │              │
│           │                                    │              │
│  ┌────────▼────────────────────────────────────▼──────────┐  │
│  │         File Storage (uploads/, results/)              │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow

### 1. Video Upload Flow

```
User → VideoUpload Component
    ↓
    Drag/Drop or Click to select video
    ↓
    File validation (format, size)
    ↓
    POST /api/upload (FormData with video file)
    ↓
Backend receives file → Saves to uploads/
    ↓
    Returns job_id
    ↓
Frontend receives job_id
    ↓
    Navigates to ProcessingStatus
```

### 2. Processing Flow

```
ProcessingStatus Component
    ↓
    POST /api/process/{job_id}
    ↓
Backend starts background task (VideoPipeline)
    │
    ├─► Stage 1: Validation
    │     • Check file exists
    │     • Verify format
    │     • Extract video properties
    │
    ├─► Stage 2: Pose Detection (MediaPipe)
    │     • Extract frames
    │     • Detect 33 landmarks per frame
    │     • Save landmarks to JSON
    │
    ├─► Stage 3: Biomechanics Analysis
    │     • Calculate angles (joints)
    │     • Calculate velocities
    │     • Calculate balance metrics
    │
    ├─► Stage 4: Scoring
    │     • Detect techniques (kicks, stances)
    │     • Compare against thresholds
    │     • Generate scores and feedback
    │
    └─► Stage 5: Video Annotation
          • Draw skeleton on frames
          • Add angle measurements
          • Add score overlays
          • Compile annotated video
    ↓
Save results to results/ folder
    ↓
Update job status to "completed"
```

### 3. Results Display Flow

```
ProcessingStatus polls GET /api/status/{job_id}
    ↓
    When status == "completed"
    ↓
    GET /api/results/{job_id}
    ↓
Backend returns analysis results
    ↓
Frontend navigates to ResultsViewer
    ↓
Display score, video, feedback
```

## 📦 Backend Components

### 1. main.py (FastAPI Application)

**Purpose**: HTTP server and API endpoints

**Key Endpoints**:
- `POST /api/upload`: Upload video file
- `POST /api/process/{job_id}`: Start processing
- `GET /api/status/{job_id}`: Get processing status
- `GET /api/results/{job_id}`: Get analysis results
- `GET /api/download/{job_id}`: Download annotated video

**Technologies**:
- FastAPI for REST API
- BackgroundTasks for async processing
- CORS middleware for frontend communication

### 2. video_pipeline.py (Processing Orchestrator)

**Purpose**: Coordinate the complete analysis workflow

**Class**: `VideoPipeline`

**Stages**:
1. **Validation**: Verify video file
2. **Pose Detection**: Extract landmarks
3. **Biomechanics Analysis**: Calculate measurements
4. **Scoring**: Evaluate techniques
5. **Annotation**: Create annotated video

**Features**:
- Progress tracking with callbacks
- Error handling at each stage
- JSON output generation

### 3. pose_detector.py (MediaPipe Integration)

**Purpose**: Detect body pose in video frames

**Class**: `PoseDetector`

**Key Methods**:
- `process_frame()`: Detect pose in single frame
- `process_video()`: Process entire video
- `draw_landmarks()`: Draw skeleton on frame
- `save_landmarks_json()`: Save to file

**Output**: 33 body landmarks with (x, y, z, visibility)

**Landmarks**:
- 0-10: Face (nose, eyes, ears, mouth)
- 11-22: Upper body (shoulders, elbows, wrists, hands)
- 23-32: Lower body (hips, knees, ankles, feet)

### 4. biomechanics.py (Analysis Engine)

**Purpose**: Calculate biomechanical measurements

**Class**: `BiomechanicsCalculator`

**Calculations**:
- **Angles**: Joint angles (elbow, knee, hip, ankle)
- **Distances**: Kick height, stance width
- **Velocities**: Frame-to-frame movement
- **Balance**: Hip-ankle alignment

**Key Methods**:
- `calculate_angle()`: 2D/3D angle between 3 points
- `calculate_distance()`: Euclidean distance
- `calculate_velocity()`: Velocity between frames
- `analyze_frame()`: Complete frame analysis
- `analyze_video()`: Process all frames

### 5. scoring_engine.py (Rule-Based Scoring)

**Purpose**: Score techniques against standards

**Class**: `ScoringEngine`

**Key Methods**:
- `detect_technique()`: Identify kicks/stances/punches
- `score_kick()`: Score kick techniques
- `score_stance()`: Score stance positions
- `_score_criterion()`: Compare value to threshold
- `analyze_video()`: Complete video analysis

**Scoring Grades**:
- Excellent: 90-100
- Good: 75-89
- Acceptable: 60-74
- Needs Improvement: <60

### 6. video_annotator.py (Visualization)

**Purpose**: Draw annotations on video frames

**Class**: `VideoAnnotator`

**Drawing Functions**:
- `draw_skeleton()`: Color-coded skeleton
- `draw_angle()`: Angle measurements with arcs
- `draw_score_overlay()`: Score display
- `draw_feedback_overlay()`: Feedback messages
- `draw_technique_label()`: Technique name

**Color Coding**:
- Green: Excellent (90+)
- Blue: Good (75-89)
- Orange: Acceptable (60-74)
- Red: Needs Improvement (<60)

### 7. thresholds.json (Configuration)

**Purpose**: Define scoring criteria for each technique

**Structure**:
```json
{
  "kicks": {
    "front_kick": {
      "criteria": {
        "kick_height": { "excellent": 0.4, ... },
        "knee_angle_chamber": { "excellent": [80, 100], ... }
      }
    }
  },
  "stances": { ... },
  "punches": { ... }
}
```

## ⚛️ Frontend Components

### 1. App.jsx (Main Application)

**Purpose**: Application shell and routing

**State Management**:
- `currentPage`: 'upload' | 'processing' | 'results'
- `jobId`: Current job identifier
- `results`: Analysis results

**Navigation Flow**:
```
Upload → Processing → Results
   ↑         ↓           ↓
   └─────────────────────┘
```

### 2. VideoUpload.jsx

**Purpose**: Video file upload interface

**Features**:
- Drag and drop support
- File validation
- Upload progress tracking
- Format/size checking

**Validation**:
- Formats: mp4, avi, mov, mkv
- Max size: 500MB

### 3. ProcessingStatus.jsx

**Purpose**: Display processing progress

**Features**:
- Status polling (every 2 seconds)
- Progress bar
- Stage indicators
- Error handling

**Stages Displayed**:
1. Validating
2. Detecting poses
3. Analyzing biomechanics
4. Scoring techniques
5. Creating annotated video

### 4. ResultsViewer.jsx

**Purpose**: Display analysis results

**Features**:
- Video player (annotated video)
- Overall score display
- Grade visualization
- Feedback messages
- Download button
- Improvement tips

### 5. api.js (API Service)

**Purpose**: Centralized API communication

**Methods**:
- `uploadVideo()`: Upload with progress
- `startProcessing()`: Trigger processing
- `getStatus()`: Poll status
- `getResults()`: Fetch results
- `getDownloadUrl()`: Get download link

**Configuration**:
- Base URL: `/api`
- Timeout: 5 minutes
- Proxy: Configured in vite.config.js

## 🔐 Security Considerations

### Current Implementation (Development)

- ✅ CORS enabled for localhost
- ✅ File type validation
- ✅ File size limits
- ✅ Input sanitization (basic)

### Production Recommendations

- 🔒 Add authentication (JWT)
- 🔒 Add authorization (user roles)
- 🔒 Rate limiting per IP
- 🔒 Input sanitization (comprehensive)
- 🔒 Use HTTPS
- 🔒 Secure file storage (S3)
- 🔒 Add CSRF protection
- 🔒 Implement API key management
- 🔒 Add request validation schemas
- 🔒 Sanitize file names

## 📊 Performance Considerations

### Backend Optimizations

1. **Frame Sampling**: Process every Nth frame (configurable)
2. **Async Processing**: BackgroundTasks for non-blocking
3. **Streaming**: Large file handling
4. **Caching**: (Future) Cache processing results

### Frontend Optimizations

1. **Code Splitting**: Vite automatic chunking
2. **Lazy Loading**: Components loaded on demand
3. **Optimized Images**: CSS gradients instead of images
4. **Minimal Dependencies**: Keeps bundle size small

### Processing Time

**Factors**:
- Video length
- Video resolution
- Frame sample rate
- CPU speed

**Estimates**:
- 30s video: 1-2 minutes
- 1min video: 2-4 minutes
- 5min video: 10-20 minutes

## 🔄 State Management

### Backend State

**Job Store**: In-memory dictionary
```python
jobs = {
  "job_id": {
    "status": "processing",
    "progress": 50,
    "current_stage": "scoring",
    "result_path": None,
    "error": None
  }
}
```

**Production Alternative**: Redis or database

### Frontend State

**React useState**: Component-level state
- No global state management (Redux/Context) needed
- Simple prop passing
- State lifted to App.jsx

## 🧪 Testing Strategy

### Backend Testing

1. **Unit Tests**: Individual functions
2. **Integration Tests**: Pipeline stages
3. **API Tests**: Endpoint responses
4. **Performance Tests**: Processing time

### Frontend Testing

1. **Component Tests**: React Testing Library
2. **Integration Tests**: User flows
3. **E2E Tests**: Cypress (future)
4. **Accessibility Tests**: axe-core

## 🚀 Deployment Architecture

### Development

```
Local Machine
├── Backend (localhost:8000)
└── Frontend (localhost:5173)
```

### Production (Recommended)

```
Cloud Provider (AWS/GCP/Azure)
├── Frontend (S3 + CloudFront / Vercel)
├── Backend (EC2 / App Engine / Container)
├── Storage (S3 / Cloud Storage)
└── Database (RDS / Cloud SQL)
```

## 📈 Scalability Considerations

### Current Limitations

- Single-machine processing
- In-memory job store
- No horizontal scaling
- No load balancing

### Scaling Strategy

1. **Queue System**: RabbitMQ/Redis Queue
2. **Worker Pool**: Multiple processing workers
3. **Database**: Persistent job storage
4. **Load Balancer**: Distribute requests
5. **CDN**: Serve static files
6. **Object Storage**: S3 for videos
7. **Caching**: Redis for results

## 🛠️ Technology Stack Summary

### Backend
- **Python 3.8+**: Core language
- **FastAPI**: Web framework
- **MediaPipe**: Pose detection
- **OpenCV**: Video processing
- **NumPy**: Numerical computations
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: UI library
- **Vite**: Build tool
- **Axios**: HTTP client
- **CSS3**: Styling

### Development
- **Git**: Version control
- **npm**: Package management
- **pip**: Python packages
- **venv**: Virtual environments

---

This architecture supports the current educational use case and provides a clear path for production deployment and scaling.
