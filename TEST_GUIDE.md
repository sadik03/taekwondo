# Testing Guide - Complete System Check

## System Status ✓
- **Backend:** Running on http://localhost:8000 
- **Frontend:** Running on http://localhost:5174
- **All files:** Updated and ready

## Quick Test Steps

### 1. Open the App
Navigate to: **http://localhost:5174**

### 2. Upload a Video
1. Click **"Upload"** tab in bottom navigation
2. Select **"Multi-Person"** analysis type (should be selected by default)
3. Click the upload area or drag a video file
4. Click **"Start Analysis"** button

### 3. Watch Progress
You should see:
- "Uploading video..."
- "Detecting persons..."
- "Extracting poses..."
- "Analyzing biomechanics..."
- "Scoring techniques..."
- "Creating visualizations..." ← **NEW! This generates HTML charts**
- "Generating report..."
- Progress bar from 0-100%

### 4. View Analysis Results
After completion, you'll automatically navigate to the Analysis page showing:
- Overall scores for each detected fighter
- Fighter selector cards (if multiple people detected)
- Technique breakdowns
- Key insights
- Two action buttons

### 5. **VIEW VISUALIZATIONS** (Main Fix!)
Click the **"View Visualizations"** button

You should see:
- **Categorized visualization grid:**
  - Angles (knee angles, multi-angle comparisons)
  - 3D (skeleton visualizations)
  - Heatmaps (movement patterns)
  - Comparisons (multi-person charts)
- Click any visualization card to view it
- Interactive Plotly charts displayed in iframe
- Download button for each visualization

### 6. Test Navigation
- Click back arrow to return to Analysis page
- Navigate to other tabs using bottom navigation
- All data should persist during the session

## What Was Fixed

### Before ❌
- `/api/analyze-multi-person` endpoint didn't exist → 404 errors
- Visualizations generated but not tracked
- "View Visualizations" button did nothing
- No way to see the beautiful Plotly charts that were being created

### After ✅
- Multi-person endpoint working
- All visualizations tracked and served
- Complete visualization viewer page
- Interactive charts with download functionality

## Visualization Files Generated

When analysis completes, check:
```
backend/results/
```

You should see HTML files like:
- `angle_left_knee_person_0.html`
- `angle_right_knee_person_0.html`
- `multi_angle_comparison_person_0.html`
- `skeleton_3d_frame_XXX_person_0.html`
- `movement_heatmap_person_0.html`
- `person_comparison_left_knee.html` (if multiple people)
- `score_comparison.html` (if multiple people)

## API Testing (Optional)

### Check Multi-Person Endpoint
```bash
curl -X POST http://localhost:8000/api/analyze-multi-person \
  -F "file=@your_video.mp4"
```

Should return:
```json
{
  "job_id": "uuid-here",
  "status": "processing",
  "message": "Video uploaded and multi-person analysis started..."
}
```

### Check Status
```bash
curl http://localhost:8000/api/status/{job_id}
```

Returns progress:
```json
{
  "job_id": "uuid",
  "status": "processing",
  "progress": 0.5,
  "stage": "generating_visualizations",
  "error": null
}
```

### Get Results with Visualizations
```bash
curl http://localhost:8000/api/results/{job_id}
```

Returns:
```json
{
  "job_id": "uuid",
  "status": "completed",
  "analysis_type": "multi",
  "person_count": 2,
  "video_url": "/results/uuid_annotated.mp4",
  "visualization_files": [
    "angle_left_knee_person_0.html",
    "angle_right_knee_person_0.html",
    ...
  ],
  "person_data": { ... }
}
```

## Troubleshooting

### If visualizations don't appear:
1. Check browser console for errors (F12)
2. Verify backend logs show "Generated X visualizations"
3. Check `backend/results/` folder for HTML files
4. Ensure job completed successfully (not failed)

### If analysis fails:
1. Check video format (MP4, MOV, AVI supported)
2. Check video size (max 500MB)
3. View backend terminal for error logs
4. Try with a simpler/shorter video first

### If 404 errors:
1. Ensure backend reloaded (should auto-reload in debug mode)
2. Restart backend manually if needed
3. Clear browser cache

## Success Indicators

✅ Upload completes without errors
✅ Progress updates smoothly
✅ Analysis page loads with scores
✅ "View Visualizations" button appears
✅ Visualization page shows categories
✅ Charts load in iframe
✅ Can navigate between visualizations
✅ Download button works

## Demo Video Recommendation

For best testing results, use a video with:
- At least 2 people visible (to test multi-person features)
- Clear visibility of bodies
- Good lighting
- 720p or higher resolution
- 10-30 seconds duration (faster processing)
- Taekwondo kicks or movements

Enjoy your fully working multi-person Taekwondo analysis system! 🥋
