# Multi-Person Analysis + Advanced Visualizations - Implementation Guide

## Overview
This guide provides complete implementation for:
1. Multi-person detection and tracking (YOLO + Centroid Tracking)
2. Advanced visualizations (graphs, 3D skeleton, heatmaps, comparisons)

## Prerequisites
- Current system is working (single-person analysis)
- Python 3.10+, Node.js 18+
- Backend running on port 8000
- Frontend running on port 5173

---

## Phase 1: Backend - Multi-Person Detection

### Step 1.1: Install Dependencies

Run in backend directory:
```bash
cd backend
.\venv\Scripts\activate
pip install ultralytics scipy pillow matplotlib plotly reportlab
```

### Step 1.2: Create person_detector.py

**File:** `backend/person_detector.py`

See: `IMPLEMENTATION_FILES/person_detector.py`

Key Features:
- Uses YOLOv8 for person detection
- Returns bounding boxes with confidence scores
- Calculates centroid for tracking

### Step 1.3: Create person_tracker.py

**File:** `backend/person_tracker.py`

See: `IMPLEMENTATION_FILES/person_tracker.py`

Key Features:
- Centroid-based tracking algorithm
- Handles person disappearance/reappearance
- Maintains consistent person IDs across frames

### Step 1.4: Update pose_detector.py

**File:** `backend/pose_detector.py`

Changes needed:
1. Add new dataclasses: `PersonPose`, `MultiPersonPoseFrame`
2. Add method: `process_frame_multi_person()`
3. Update landmark coordinates from crop to full frame

See: `IMPLEMENTATION_FILES/pose_detector_updates.py`

### Step 1.5: Update biomechanics.py

**File:** `backend/biomechanics.py`

Changes needed:
1. Add dataclasses: `PersonBiomechanics`, `MultiPersonFrameBiomechanics`
2. Add function: `analyze_multi_person_biomechanics()`

See: `IMPLEMENTATION_FILES/biomechanics_updates.py`

### Step 1.6: Update scoring_engine.py

**File:** `backend/scoring_engine.py`

Changes needed:
1. Add dataclasses: `ComparisonMetrics`, `MultiPersonAnalysisResult`
2. Add method: `analyze_multi_person()`
3. Add method: `_compare_two_persons()`

See: `IMPLEMENTATION_FILES/scoring_engine_updates.py`

### Step 1.7: Update video_annotator.py

**File:** `backend/video_annotator.py`

Changes needed:
1. Add color palette for different persons
2. Add method: `annotate_multi_person_frame()`
3. Draw labels and bounding boxes

See: `IMPLEMENTATION_FILES/video_annotator_updates.py`

### Step 1.8: Create visualization_generator.py

**File:** `backend/visualization_generator.py`

New file with methods:
- `generate_angle_graphs()` - Plotly time-series graphs
- `generate_trajectory_overlay()` - Movement trails
- `generate_movement_heatmap()` - Activity heatmap

See: `IMPLEMENTATION_FILES/visualization_generator.py`

### Step 1.9: Create report_generator.py

**File:** `backend/report_generator.py`

New file with method:
- `generate_multi_person_report()` - PDF export

See: `IMPLEMENTATION_FILES/report_generator.py`

### Step 1.10: Update video_pipeline.py

**File:** `backend/video_pipeline.py`

Major changes:
1. Integrate PersonDetector and PersonTracker
2. Use multi-person pose detection
3. Generate visualizations
4. Handle multi-person results

See: `IMPLEMENTATION_FILES/video_pipeline_updates.py`

### Step 1.11: Update main.py API

**File:** `backend/main.py`

Changes needed:
1. Update `/api/results/{job_id}` to return multi-person format
2. Add endpoint `/api/download-report/{job_id}` for PDF
3. Add endpoint `/api/visualizations/{job_id}` for graphs

See: `IMPLEMENTATION_FILES/main_updates.py`

---

## Phase 2: Frontend - Multi-Person UI

### Step 2.1: Install Dependencies

Run in frontend directory:
```bash
cd frontend
npm install three @react-three/fiber @react-three/drei recharts react-player
```

### Step 2.2: Update ResultsViewer.jsx

**File:** `frontend/src/components/ResultsViewer.jsx`

Changes needed:
1. Handle multi-person results structure
2. Add person selector dropdown
3. Display comparison metrics

See: `IMPLEMENTATION_FILES/ResultsViewer_updates.jsx`

### Step 2.3: Create PersonSelector.jsx

**File:** `frontend/src/components/PersonSelector.jsx`

New component:
- Dropdown to switch between fighters
- Shows color indicator per person

See: `IMPLEMENTATION_FILES/PersonSelector.jsx`

### Step 2.4: Create AngleChart.jsx

**File:** `frontend/src/components/AngleChart.jsx`

New component:
- Interactive line charts using Recharts
- Shows angle changes over time for both people

See: `IMPLEMENTATION_FILES/AngleChart.jsx`

### Step 2.5: Create Skeleton3D.jsx

**File:** `frontend/src/components/Skeleton3D.jsx`

New component:
- 3D skeleton visualization using Three.js
- Rotatable, scrubable through frames

See: `IMPLEMENTATION_FILES/Skeleton3D.jsx`

### Step 2.6: Create ComparisonDashboard.jsx

**File:** `frontend/src/components/ComparisonDashboard.jsx`

New component:
- Radar chart comparing multiple metrics
- Score comparison
- Winner display

See: `IMPLEMENTATION_FILES/ComparisonDashboard.jsx`

### Step 2.7: Create FrameComparison.jsx

**File:** `frontend/src/components/FrameComparison.jsx`

New component:
- Synchronized video playback
- Frame-by-frame metrics display

See: `IMPLEMENTATION_FILES/FrameComparison.jsx`

### Step 2.8: Update api.js

**File:** `frontend/src/api.js`

Add new API calls:
- `getVisualization(jobId)` - Fetch graphs
- `downloadReport(jobId)` - Download PDF

See: `IMPLEMENTATION_FILES/api_updates.js`

---

## Testing Plan

### Test 1: Single Person (Backward Compatibility)
**Goal:** Ensure single-person videos still work

Steps:
1. Upload single-person video
2. Verify analysis completes
3. Check results show 1 person
4. Verify annotated video looks correct

Expected: Same as before, no regression

### Test 2: Two People Detection
**Goal:** Verify both people are detected

Steps:
1. Upload video with 2 fighters
2. Check logs for "Detected 2 persons"
3. Verify both bounding boxes in annotated video
4. Check person IDs remain consistent

Expected: Both people detected and tracked

### Test 3: Multi-Person Analysis
**Goal:** Verify separate analysis for each person

Steps:
1. Process 2-person video
2. Check JSON results have person_results[0] and person_results[1]
3. Verify scores are different for each person
4. Check comparison metrics present

Expected: Independent analysis + comparison

### Test 4: Visualizations
**Goal:** Verify all visualizations generate

Steps:
1. Process 2-person video
2. Check for angle_graphs.html file
3. Check for heatmap.png file
4. Check for trajectory_video.mp4 file
5. Check for report.pdf file

Expected: All visualization files created

### Test 5: Frontend Display
**Goal:** Verify UI shows multi-person results

Steps:
1. Open results in browser
2. See person selector dropdown
3. Switch between Fighter 1 and Fighter 2
4. View comparison dashboard
5. Interact with 3D skeleton

Expected: Smooth UI, clear comparison

---

## Deployment Checklist

### Backend
- [ ] All new dependencies installed
- [ ] YOLO model downloaded (yolov8n.pt)
- [ ] MediaPipe model present (pose_landmarker_lite.task)
- [ ] All new files created in backend/
- [ ] video_pipeline.py updated
- [ ] main.py API endpoints updated
- [ ] Server restarts without errors

### Frontend
- [ ] All new dependencies installed
- [ ] New components created
- [ ] ResultsViewer.jsx updated
- [ ] api.js updated
- [ ] Frontend builds without errors
- [ ] UI displays correctly

### Integration
- [ ] Upload 2-person video
- [ ] Processing completes successfully
- [ ] Results show both people
- [ ] Visualizations generated
- [ ] PDF downloads correctly
- [ ] No console errors

---

## Performance Optimization

### If Processing is Slow:

1. **Reduce YOLO model size:**
   Change `yolov8n.pt` to `yolov8n.pt` (already smallest)
   Or skip frames: `frame_skip = 2`

2. **Reduce visualization resolution:**
   In video_annotator.py, reduce output resolution

3. **Parallelize person processing:**
   Use multiprocessing to analyze both people simultaneously

4. **Cache YOLO detections:**
   Save detections to avoid reprocessing

### If Memory is an Issue:

1. **Process in batches:**
   Process 50 frames at a time instead of all at once

2. **Reduce MediaPipe model:**
   Already using 'lite' model (smallest)

3. **Clear trajectories periodically:**
   Keep only last 30 frames of trajectory

---

## Troubleshooting

### Issue: YOLO not detecting both people
**Solution:**
- Lower confidence threshold in PersonDetector.__init__()
- Check if people are in same frame
- Try different YOLO model (yolov8s.pt for better accuracy)

### Issue: Person IDs switching
**Solution:**
- Increase max_disappeared in CentroidTracker
- Add IOU-based tracking for better matching
- Check if occlusion is causing issues

### Issue: Landmarks misaligned
**Solution:**
- Verify bounding box coordinates are correct
- Check coordinate transformation from crop to full frame
- Ensure x1,y1,x2,y2 are integers

### Issue: Visualizations not generating
**Solution:**
- Check file paths are writable
- Verify Plotly/Matplotlib installed correctly
- Check for errors in visualization_generator.py logs

### Issue: Frontend not showing multi-person results
**Solution:**
- Check API response format matches expected structure
- Verify person_results is Dict not List
- Check console for JavaScript errors

---

## Next Steps After Implementation

### Immediate Enhancements:
1. Add trajectory smoothing (Kalman filter)
2. Improve person identification (detect by position/color)
3. Add more comparison metrics
4. Optimize performance

### Future Features:
1. Real-time analysis from webcam
2. ML-based technique classification
3. Mobile app version
4. User accounts and history tracking
5. Reference video comparison (DTW)

---

## File Structure After Implementation

```
backend/
├── person_detector.py          [NEW]
├── person_tracker.py           [NEW]
├── visualization_generator.py  [NEW]
├── report_generator.py         [NEW]
├── pose_detector.py           [MODIFIED]
├── biomechanics.py            [MODIFIED]
├── scoring_engine.py          [MODIFIED]
├── video_annotator.py         [MODIFIED]
├── video_pipeline.py          [MODIFIED]
├── main.py                    [MODIFIED]
└── results/
    ├── {job_id}_annotated.mp4
    ├── {job_id}_trajectory.mp4    [NEW]
    ├── {job_id}_angles.html       [NEW]
    ├── {job_id}_heatmap.png       [NEW]
    ├── {job_id}_report.pdf        [NEW]
    └── {job_id}_landmarks.json

frontend/src/
├── components/
│   ├── PersonSelector.jsx         [NEW]
│   ├── AngleChart.jsx            [NEW]
│   ├── Skeleton3D.jsx            [NEW]
│   ├── ComparisonDashboard.jsx   [NEW]
│   ├── FrameComparison.jsx       [NEW]
│   └── ResultsViewer.jsx         [MODIFIED]
└── api.js                        [MODIFIED]
```

---

## Estimated Implementation Time

| Task | Time | Complexity |
|------|------|------------|
| Install dependencies | 30 min | Easy |
| PersonDetector + PersonTracker | 2-3 hours | Medium |
| Update pose_detector.py | 2 hours | Medium |
| Update biomechanics.py | 1 hour | Easy |
| Update scoring_engine.py | 2 hours | Medium |
| Update video_annotator.py | 1 hour | Easy |
| Create visualization_generator.py | 3-4 hours | Medium |
| Create report_generator.py | 2 hours | Medium |
| Update video_pipeline.py | 3 hours | Hard |
| Update main.py API | 1 hour | Easy |
| Frontend components | 4-5 hours | Medium |
| Testing & debugging | 3-4 hours | Medium |
| **Total** | **24-30 hours** | **3-4 days** |

---

## Support & Resources

### Documentation:
- YOLOv8: https://docs.ultralytics.com/
- MediaPipe: https://developers.google.com/mediapipe
- Three.js: https://threejs.org/docs/
- Recharts: https://recharts.org/
- ReportLab: https://www.reportlab.com/docs/

### Helpful Commands:
```bash
# Backend
cd backend
.\venv\Scripts\activate
python main.py  # Start server

# Frontend
cd frontend
npm run dev  # Start dev server

# Testing
cd backend
python test_multi_person.py  # Test multi-person detection

# Debugging
# Check backend logs in terminal
# Check frontend console (F12 in browser)
```

---

## Implementation Strategy

**Recommended Order:**
1. ✓ Install all dependencies first
2. ✓ Create PersonDetector and PersonTracker (foundation)
3. ✓ Update pose_detector.py for multi-person
4. ✓ Test detection on 2-person video (verify before continuing)
5. ✓ Update biomechanics and scoring
6. ✓ Update video_annotator
7. ✓ Create visualizations
8. ✓ Update pipeline
9. ✓ Update API
10. ✓ Frontend components
11. ✓ End-to-end testing

**Don't skip testing between steps!** Verify each component works before moving to next.

---

Ready to implement! Shall I create the detailed code files now?
