# Quick Start: Multi-Person Analysis Implementation

## Overview
This guide will help you implement multi-person detection and advanced visualizations in ~30 hours.

## Prerequisites Check
- [x] Current system working (single-person analysis)
- [ ] Python 3.10+ installed
- [ ] Node.js 18+ installed
- [ ] 10GB free disk space (for YOLO models)
- [ ] Git installed (optional, for version control)

---

## Phase 1: Setup & Dependencies (1 hour)

### Step 1: Install Backend Dependencies

Open PowerShell in `backend/` directory:

```powershell
cd backend
.\venv\Scripts\activate
pip install ultralytics scipy pillow matplotlib plotly reportlab kaleido
```

**Verify installation:**
```powershell
python -c "import ultralytics; print('✓ YOLOv8 installed')"
python -c "import scipy; print('✓ SciPy installed')"
python -c "import plotly; print('✓ Plotly installed')"
python -c "import reportlab; print('✓ ReportLab installed')"
```

### Step 2: Download YOLO Model

```powershell
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt'); print('✓ YOLO model downloaded')"
```

This downloads ~6MB model file to C:\Users\{user}\.cache\ultralytics\

### Step 3: Install Frontend Dependencies

Open new PowerShell in `frontend/` directory:

```powershell
cd frontend
npm install three @react-three/fiber @react-three/drei recharts react-player
```

**Verify installation:**
```powershell
npm list three @react-three/fiber recharts
```

---

## Phase 2: Core Implementation (8 hours)

### Step 1: Add Person Detector (1 hour)

1. Copy `IMPLEMENTATION_FILES\person_detector.py` to `backend\`
   ```powershell
   copy IMPLEMENTATION_FILES\person_detector.py backend\
   ```

2. Test it:
   ```powershell
   cd backend
   python person_detector.py uploads\{any_video}.mp4
   ```

**Expected Output:**
```
Detected 2 persons in frame 0
Detected 2 persons in frame 30
...
Average detections per frame: 2.0
```

### Step 2: Add Person Tracker (1 hour)

1. Copy `IMPLEMENTATION_FILES\person_tracker.py` to `backend\`
   ```powershell
   copy IMPLEMENTATION_FILES\person_tracker.py backend\
   ```

2. Test it:
   ```powershell
   python person_tracker.py
   ```

**Expected Output:**
```
=== Frame 0 ===
Detections: [(100, 100), (200, 200)]
Tracked objects: 2
  ID 0: (100, 100)
  ID 1: (200, 200)
```

### Step 3: Update pose_detector.py (2 hours)

**Goal:** Add multi-person pose detection support

**What to add:**

1. At top, add new dataclasses:
```python
@dataclass
class PersonPose:
    person_id: int
    landmarks: Dict[str, Landmark]
    bbox: Tuple[int, int, int, int]
    detected: bool

@dataclass
class MultiPersonPoseFrame:
    frame_number: int
    timestamp: float
    persons: List[PersonPose]
```

2. Add new method to `PoseDetector` class:
```python
def process_frame_multi_person(
    self,
    frame: np.ndarray,
    person_boxes: List[PersonBoundingBox],
    frame_number: int,
    timestamp: float
) -> MultiPersonPoseFrame:
    # Implementation in IMPLEMENTATION_FILES/pose_detector_updates.py
```

**Test:**
```powershell
python test_multi_person_pose.py  # Create simple test
```

### Step 4: Update biomechanics.py (1 hour)

**What to add:**

1. New dataclasses at top:
```python
@dataclass
class PersonBiomechanics:
    person_id: int
    angles: Dict[str, float]
    distances: Dict[str, float]
    velocities: Dict[str, float]
    balance_metrics: Dict[str, float]
    detected: bool

@dataclass
class MultiPersonFrameBiomechanics:
    frame_number: int
    timestamp: float
    persons: List[PersonBiomechanics]
```

2. New function:
```python
def analyze_multi_person_biomechanics(
    pose_frames: List[MultiPersonPoseFrame],
    video_width: int,
    video_height: int
) -> List[MultiPersonFrameBiomechanics]:
    # Implementation in IMPLEMENTATION_FILES/biomechanics_updates.py
```

### Step 5: Update scoring_engine.py (1 hour)

**What to add:**

1. New dataclasses:
```python
@dataclass
class ComparisonMetrics:
    better_technique: int
    angle_differences: Dict[str, float]
    speed_comparison: Dict[str, str]
    balance_comparison: Dict[str, str]
    overall_difference: float

@dataclass
class MultiPersonAnalysisResult:
    total_frames: int
    analyzed_frames: int
    person_results: Dict[int, VideoAnalysisResult]
    comparison: Optional[ComparisonMetrics]
```

2. New methods to `ScoringEngine`:
```python
def analyze_multi_person(self, multi_person_biomechanics): ...
def _compare_two_persons(self, result1, result2, id1, id2): ...
```

### Step 6: Update video_annotator.py (1 hour)

**What to add:**

1. Color palette at top:
```python
PERSON_COLORS = {
    0: (0, 255, 0),      # Green
    1: (255, 0, 0),      # Blue
    2: (0, 0, 255),      # Red
}

PERSON_LABELS = {
    0: "Fighter 1",
    1: "Fighter 2",
}
```

2. New method to `VideoAnnotator`:
```python
def annotate_multi_person_frame(
    self,
    frame: np.ndarray,
    multi_pose_frame: MultiPersonPoseFrame,
    show_labels: bool = True
) -> np.ndarray:
    # Implementation in IMPLEMENTATION_FILES/video_annotator_updates.py
```

### Step 7: Update video_pipeline.py (2 hours)

**Major changes needed:**

1. Import new modules at top:
```python
from person_detector import PersonDetector, PersonBoundingBox
from person_tracker import CentroidTracker
```

2. Add to `__init__`:
```python
self.person_detector = PersonDetector()
self.person_tracker = CentroidTracker()
```

3. Modify `extract_pose_landmarks` method to:
   - Detect people with YOLO
   - Track with centroid tracker
   - Run MediaPipe on each person
   - Return multi-person results

**Full implementation in:** `IMPLEMENTATION_FILES/video_pipeline_updates.py`

---

## Phase 3: Visualizations (8 hours)

### Step 1: Add visualization_generator.py (3 hours)

Copy file and test each function:

```powershell
copy IMPLEMENTATION_FILES\visualization_generator.py backend\
python test_visualizations.py
```

**Functions to implement:**
- `generate_angle_graphs()` - Plotly graphs
- `generate_trajectory_overlay()` - Movement trails
- `generate_movement_heatmap()` - Activity heatmap

### Step 2: Add report_generator.py (2 hours)

```powershell
copy IMPLEMENTATION_FILES\report_generator.py backend\
```

**Test:**
```powershell
python test_report.py
# Should generate test.pdf
```

### Step 3: Update main.py API (1 hour)

**Add new endpoints:**
```python
@app.get("/api/visualizations/{job_id}")
async def get_visualizations(job_id: str):
    # Return paths to all visualization files

@app.get("/api/download-report/{job_id}")
async def download_report(job_id: str):
    # Return PDF file
```

### Step 4: Frontend Components (2 hours)

Copy all frontend files:

```powershell
copy IMPLEMENTATION_FILES\PersonSelector.jsx frontend\src\components\
copy IMPLEMENTATION_FILES\AngleChart.jsx frontend\src\components\
copy IMPLEMENTATION_FILES\Skeleton3D.jsx frontend\src\components\
copy IMPLEMENTATION_FILES\ComparisonDashboard.jsx frontend\src\components\
copy IMPLEMENTATION_FILES\FrameComparison.jsx frontend\src\components\
```

Update existing files:
- ResultsViewer.jsx
- api.js

---

## Phase 4: Integration & Testing (4 hours)

### Test 1: Backend Integration

1. Start backend:
```powershell
cd backend
.\venv\Scripts\activate
python main.py
```

2. Upload 2-person video via API:
```powershell
curl -X POST http://localhost:8000/api/upload -F "file=@test_2person.mp4"
```

3. Check logs for:
- "Detected 2 persons"
- "Person 0 tracked"
- "Person 1 tracked"
- "Generating visualizations"

**Expected:** No errors, job completes successfully

### Test 2: Frontend Integration

1. Start frontend:
```powershell
cd frontend
npm run dev
```

2. Open http://localhost:5173

3. Upload 2-person video

4. Check for:
- [ ] Video uploads successfully
- [ ] Processing shows progress
- [ ] Results load
- [ ] Person selector dropdown appears
- [ ] Can switch between Fighter 1 and Fighter 2
- [ ] Comparison dashboard displays
- [ ] 3D skeleton loads
- [ ] Graphs are interactive
- [ ] Download PDF button works

### Test 3: Edge Cases

Test with:
- Single-person video (should still work)
- 3+ people video (should handle gracefully)
- Video with occlusion (person temporarily hidden)
- Very short video (<2 seconds)
- Very long video (>5 minutes)

---

## Phase 5: Polish & Optimization (3 hours)

### Performance Optimization

1. **Profile slow sections:**
```powershell
python -m cProfile -o profile.stats main.py
```

2. **Add caching for YOLO detections:**
```python
# Cache detections to avoid reprocessing
detection_cache = {}
```

3. **Parallelize person processing:**
```python
from multiprocessing import Pool
# Process both people in parallel
```

### UI Polish

1. Add loading states
2. Add error messages
3. Add tooltips
4. Improve styling
5. Add keyboard shortcuts

### Documentation

Create:
- USER_GUIDE.md - How to use multi-person features
- API_DOCUMENTATION.md - Updated API docs
- TROUBLESHOOTING.md - Common issues

---

## Verification Checklist

### Backend ✓
- [ ] person_detector.py working
- [ ] person_tracker.py working
- [ ] Multi-person pose detection working
- [ ] Multi-person biomechanics working
- [ ] Multi-person scoring with comparison
- [ ] Dual skeleton video annotation
- [ ] All visualizations generating
- [ ] PDF report generating
- [ ] API endpoints returning correct format

### Frontend ✓
- [ ] Person selector component working
- [ ] Can switch between people
- [ ] Comparison dashboard displays
- [ ] Angle graphs interactive
- [ ] 3D skeleton rotatable
- [ ] All visualizations loading
- [ ] PDF downloads correctly
- [ ] No console errors

### Integration ✓
- [ ] Single-person videos still work
- [ ] 2-person videos analyzed correctly
- [ ] Both skeletons visible with different colors
- [ ] Comparison metrics accurate
- [ ] All files generated in results/
- [ ] Performance acceptable (<30s per minute of video)

---

## Common Issues & Solutions

### Issue: "Module 'ultralytics' not found"
**Solution:**
```powershell
.\venv\Scripts\activate
pip install ultralytics
```

### Issue: "YOLO not detecting people"
**Solution:**
- Lower confidence threshold to 0.3
- Check if people are clearly visible
- Try yolov8s.pt (more accurate but slower)

### Issue: "Person IDs keep switching"
**Solution:**
- Increase max_disappeared to 100
- Increase max_distance to 200
- Check video for occlusion issues

### Issue: "Coordinates misaligned in multi-person"
**Solution:**
- Verify bbox transformation in pose_detector.py
- Check crop coordinates are integers
- Add debug logging to see bbox values

### Issue: "Frontend not showing multi-person results"
**Solution:**
- Open browser console (F12)
- Check for JavaScript errors
- Verify API response format
- Ensure person_results is Dict not List

### Issue: "Visualizations not generating"
**Solution:**
- Check file paths are writable
- Install kaleido: `pip install kaleido`
- Check logs for specific errors

---

## Time Tracking

Track your progress:

| Phase | Estimated | Actual | Status |
|-------|-----------|--------|--------|
| Setup & Dependencies | 1h | ___ | ⏳ |
| Core Implementation | 8h | ___ | ⏳ |
| Visualizations | 8h | ___ | ⏳ |
| Integration & Testing | 4h | ___ | ⏳ |
| Polish & Optimization | 3h | ___ | ⏳ |
| **Total** | **24h** | ___ | ⏳ |

---

## Next Steps After Completion

1. **Deploy to Production**
   - Set up cloud server (AWS/GCP)
   - Configure SSL
   - Set up database for results
   - Add user authentication

2. **Add More Features**
   - Real-time webcam analysis
   - Mobile app version
   - ML-based technique classification
   - Reference video comparison (DTW)

3. **Improve Accuracy**
   - Fine-tune YOLO on Taekwondo videos
   - Add temporal smoothing (Kalman filter)
   - Train custom scoring model
   - Add more biomechanics metrics

---

## Support & Resources

### Documentation:
- [YOLOv8 Docs](https://docs.ultralytics.com/)
- [MediaPipe Docs](https://developers.google.com/mediapipe)
- [Three.js Docs](https://threejs.org/docs/)
- [Plotly Docs](https://plotly.com/python/)

### Helpful Commands:
```powershell
# Check backend running
curl http://localhost:8000/

# Check frontend running
curl http://localhost:5173/

# View backend logs
cd backend
python main.py  # Watch terminal output

# View frontend logs
# Open browser console (F12)

# Test person detection
python person_detector.py test.mp4

# Test tracking
python person_tracker.py
```

---

## Success!

When you see:
- ✅ 2 fighters detected and tracked
- ✅ Green skeleton on Fighter 1
- ✅ Blue skeleton on Fighter 2
- ✅ Comparison showing "Fighter 1: 85/100, Fighter 2: 78/100"
- ✅ All graphs and visualizations loading
- ✅ PDF report downloads successfully

**🎉 Congratulations! You've successfully implemented multi-person analysis!**

---

**Need Help?**
- Check IMPLEMENTATION_FILES/README.md for detailed instructions
- Review individual *_updates.py files for code snippets
- Check logs for specific error messages
- Test individual components before full integration

**Ready to start? Begin with Phase 1! 🚀**
