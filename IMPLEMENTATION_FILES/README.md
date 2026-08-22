# Implementation Files for Multi-Person Analysis

## Files Created

✅ **person_detector.py** - YOLO-based person detection
✅ **person_tracker.py** - Centroid tracking algorithm

## Files to Create

Copy each file from this directory to the appropriate location:

### Backend Files (copy to `backend/`)

1. **visualization_generator.py** - Generate all visualizations
2. **report_generator.py** - PDF report generation

### Backend Files to Modify

3. **pose_detector_updates.py** - Add multi-person support to pose_detector.py
4. **biomechanics_updates.py** - Add multi-person support to biomechanics.py
5. **scoring_engine_updates.py** - Add multi-person scoring
6. **video_annotator_updates.py** - Draw multiple skeletons
7. **video_pipeline_updates.py** - Integrate all multi-person components
8. **main_updates.py** - Update API endpoints

### Frontend Files (copy to `frontend/src/components/`)

9. **PersonSelector.jsx** - Select which person to view
10. **AngleChart.jsx** - Interactive angle graphs
11. **Skeleton3D.jsx** - 3D skeleton visualization
12. **ComparisonDashboard.jsx** - Compare two fighters
13. **FrameComparison.jsx** - Frame-by-frame comparison

### Frontend Files to Modify

14. **ResultsViewer_updates.jsx** - Handle multi-person results
15. **api_updates.js** - New API calls

## Quick Start Implementation

### Step 1: Install Dependencies

**Backend:**
```bash
cd backend
.\venv\Scripts\activate
pip install ultralytics scipy pillow matplotlib plotly reportlab
```

**Frontend:**
```bash
cd frontend
npm install three @react-three/fiber @react-three/drei recharts react-player
```

### Step 2: Copy Core Files

```bash
# Copy person detector and tracker
copy IMPLEMENTATION_FILES\person_detector.py backend\
copy IMPLEMENTATION_FILES\person_tracker.py backend\
```

### Step 3: Test Person Detection

```bash
cd backend
python person_detector.py path\to\test_video.mp4
```

Expected output: "Detected X persons in frame Y"

### Step 4: Apply Updates

For each *_updates.py file:
1. Open the original file in backend/
2. Open the corresponding _updates.py file
3. Follow the comments to add/modify code sections
4. Test after each update

### Step 5: Create Visualization Files

```bash
copy IMPLEMENTATION_FILES\visualization_generator.py backend\
copy IMPLEMENTATION_FILES\report_generator.py backend\
```

### Step 6: Update Frontend

Copy all .jsx files to frontend/src/components/
Update api.js following api_updates.js

### Step 7: Test End-to-End

1. Start backend: `python main.py`
2. Start frontend: `npm run dev`
3. Upload 2-person video
4. Verify both people detected and analyzed

## Implementation Order

Follow this order for smooth implementation:

1. ✅ Install dependencies
2. ✅ Add person_detector.py and person_tracker.py
3. ⏳ Test detection on sample video
4. ⏳ Update pose_detector.py (multi-person)
5. ⏳ Update biomechanics.py (multi-person)
6. ⏳ Update scoring_engine.py (multi-person + comparison)
7. ⏳ Update video_annotator.py (dual skeleton drawing)
8. ⏳ Add visualization_generator.py
9. ⏳ Add report_generator.py
10. ⏳ Update video_pipeline.py (integrate all)
11. ⏳ Update main.py API
12. ⏳ Add frontend components
13. ⏳ End-to-end testing

## File Descriptions

### person_detector.py
- Uses YOLOv8 to detect people in frames
- Returns bounding boxes with confidence scores
- Calculates centroid for tracking

### person_tracker.py
- Implements centroid tracking algorithm
- Maintains consistent person IDs across frames
- Handles occlusion and reappearance

### visualization_generator.py
- `generate_angle_graphs()` - Plotly time-series graphs
- `generate_trajectory_overlay()` - Movement trails on video
- `generate_movement_heatmap()` - Activity intensity heatmap

### report_generator.py
- `generate_multi_person_report()` - Comprehensive PDF with:
  - Summary comparison
  - Per-person detailed analysis
  - Embedded graphs and images
  - Feedback and recommendations

### Updates Files
Each *_updates.py file contains:
- Code snippets to add
- Functions to modify
- Integration instructions
- Test cases

## Testing Strategy

### Test After Each Step:

**Step 3 - Person Detection:**
```bash
python person_detector.py test_video.mp4
# Expected: "Detected 2 persons" message
```

**Step 4 - Multi-Person Pose Detection:**
```bash
python test_pose_detector.py  # Create simple test script
# Expected: JSON with person_0 and person_1 landmarks
```

**Step 5 - Biomechanics:**
```bash
python test_biomechanics.py
# Expected: Separate biomechanics for each person
```

**Step 6 - Scoring:**
```bash
python test_scoring.py
# Expected: Scores + comparison metrics
```

**Step 11 - Full Pipeline:**
```bash
curl http://localhost:8000/api/upload -F "file=@test.mp4"
curl http://localhost:8000/api/process/{job_id}
curl http://localhost:8000/api/results/{job_id}
# Expected: Multi-person results JSON
```

## Troubleshooting

### YOLO Not Detecting People
- Lower confidence threshold: `PersonDetector(confidence_threshold=0.3)`
- Try different model: `PersonDetector(model_size='yolov8s.pt')`
- Check if people are clearly visible in frame

### Person IDs Switching
- Increase max_disappeared: `CentroidTracker(max_disappeared=100)`
- Increase max_distance: `CentroidTracker(max_distance=200)`
- Check for occlusion issues

### Coordinates Misaligned
- Verify bbox transformation in pose_detector.py
- Check crop coordinates are integers
- Ensure proper scaling from crop to full frame

### Frontend Not Showing Results
- Check API response format in browser console
- Verify person_results is Dict not List
- Check for JavaScript errors

## Performance Tips

### Speed Up Processing:
1. Use smaller YOLO model (yolov8n.pt is smallest)
2. Increase frame_skip in config (process every Nth frame)
3. Reduce output video resolution
4. Use GPU if available (CUDA)

### Reduce Memory Usage:
1. Process video in batches (50 frames at a time)
2. Clear trajectory history periodically
3. Use lite MediaPipe model (already default)

## Next Steps

After successful implementation:

1. **Optimize Performance**
   - Profile slow sections
   - Add caching where applicable
   - Parallelize person processing

2. **Add More Visualizations**
   - Velocity vectors
   - Center of mass trajectory
   - Angle heatmaps over time

3. **Improve Tracking**
   - Add ReID features
   - Use IOU matching
   - Handle complex occlusion

4. **Machine Learning**
   - Train technique classifier
   - Add DTW-based comparison
   - Implement LSTM for scoring

## Support

If you encounter issues:
1. Check logs in terminal/console
2. Verify all dependencies installed
3. Test individual components before integration
4. Review API response format
5. Check file paths are correct

## Success Criteria

Implementation is successful when:
- ✅ 2-person video uploads successfully
- ✅ Both people detected and tracked
- ✅ Separate pose landmarks for each person
- ✅ Independent biomechanics calculations
- ✅ Dual skeleton overlay with different colors
- ✅ Comparison metrics generated
- ✅ All visualizations created
- ✅ PDF report downloads
- ✅ Frontend displays results correctly

---

**Estimated Time:** 24-30 hours for complete implementation
**Difficulty:** Medium to Hard
**Prerequisites:** Working single-person system, Python/JavaScript knowledge

Good luck with implementation! 🚀
