# How to Use the Multi-Person Analysis System

## Quick Start (5 Minutes)

### 1. Verify Installation
```bash
cd backend
.\venv\Scripts\activate
python test_multi_person.py
```

✅ Expected output: "🎉 All tests passed!"

### 2. Test with a Video

**Option A: Python Script**
```python
from multi_person_pipeline import MultiPersonPipeline

# Initialize pipeline
pipeline = MultiPersonPipeline(
    video_path="path/to/your/video.mp4",
    results_dir="results/test_run"
)

# Process video
results = pipeline.process_video()

# Check results
print(f"Detected {len(results['person_data'])} persons")
print(f"Results saved to: {results['results_dir']}")
```

**Option B: Command Line**
```bash
cd backend
.\venv\Scripts\activate
python
>>> from multi_person_pipeline import MultiPersonPipeline
>>> pipeline = MultiPersonPipeline("uploads/video.mp4", "results/")
>>> results = pipeline.process_video()
```

### 3. Check Output Files

Navigate to the results directory:
```
results/
├── multi_person_results.json          # Raw analysis data
├── multi_person_report.pdf            # PDF report
├── angle_left_knee_person_0.html      # Angle charts
├── angle_right_knee_person_0.html
├── multi_angle_comparison_person_0.html
├── skeleton_3d_frame_XXX_person_0.html # 3D skeleton
├── movement_heatmap_person_0.html      # Heatmap
├── person_comparison_left_knee.html    # Multi-person charts
└── score_comparison.html
```

## Understanding the Output

### JSON Results Structure
```json
{
  "video_info": {
    "filename": "fight.mp4",
    "fps": 30,
    "total_frames": 900,
    "duration": 30.0
  },
  "person_data": {
    "person_0": {
      "landmarks": [...],      // Pose data per frame
      "biomechanics": [...],   // Angles, velocities
      "scoring": {...},        // Performance scores
      "bboxes": [...]          // Detection boxes
    },
    "person_1": {
      // Same structure for second person
    }
  }
}
```

### Visualizations

**1. Angle Timeline** (`angle_XXX_person_Y.html`)
- Shows how a specific angle changes over time
- Interactive: hover for exact values
- Useful for: Tracking knee/elbow angles during kicks

**2. Multi-Angle Comparison** (`multi_angle_comparison_person_Y.html`)
- Multiple angles on one chart
- Compare different joints simultaneously
- Useful for: Seeing overall body coordination

**3. 3D Skeleton** (`skeleton_3d_frame_XXX_person_Y.html`)
- 3D view of pose at specific frame
- Rotate and zoom with mouse
- Useful for: Understanding exact body position

**4. Movement Heatmap** (`movement_heatmap_person_Y.html`)
- Shows where person spends most time
- Density-based visualization
- Useful for: Analyzing movement patterns

**5. Person Comparison** (`person_comparison_XXX.html`)
- Compare same metric between people
- Side-by-side angles
- Useful for: Comparing fighters' techniques

**6. Score Comparison** (`score_comparison.html`)
- Bar chart of overall scores
- Quick performance comparison
- Useful for: Determining winner/better technique

### PDF Report

Open `multi_person_report.pdf` to see:
- Video information
- Detection statistics
- Per-person analysis with tables
- Biomechanics summary (average angles)
- Multi-person comparison

## Advanced Usage

### Custom Progress Tracking
```python
def progress_callback(stage, progress):
    print(f"{stage}: {progress*100:.1f}%")

pipeline = MultiPersonPipeline(
    video_path="video.mp4",
    results_dir="results/",
    progress_callback=progress_callback
)

results = pipeline.process_video()
```

### Process Specific Frame Range
```python
# Modify the pipeline to process only frames 0-300
# (Requires code modification in multi_person_pipeline.py)
```

### Adjust Detection Parameters
```python
from person_detector import PersonDetector

# Create detector with custom confidence
detector = PersonDetector(confidence_threshold=0.6)

# Use in pipeline
pipeline.person_detector = detector
```

### Generate Specific Visualizations
```python
from visualization_generator import VisualizationGenerator

viz_gen = VisualizationGenerator("output/")

# Generate specific chart
viz_gen.generate_angle_timeline(
    person_data,
    angle_name="left_knee",
    person_id="person_0"
)

# Generate 3D skeleton for frame 100
viz_gen.generate_3d_skeleton(
    person_data,
    frame_number=100,
    person_id="person_0"
)

# Compare multiple people
viz_gen.generate_person_comparison(
    person_data,
    angle_name="left_knee",
    person_ids=["person_0", "person_1"]
)
```

### Custom PDF Reports
```python
from report_generator import ReportGenerator

report_gen = ReportGenerator("output/")

report_gen.generate_report(
    person_data,
    video_info,
    output_filename="custom_report.pdf"
)
```

## Integration with Existing Backend

### Add Multi-Person Endpoint to main.py

```python
from multi_person_pipeline import MultiPersonPipeline

@app.post("/api/analyze-multi-person")
async def analyze_multi_person(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Analyze video with multiple persons"""
    job_id = str(uuid.uuid4())
    video_path = UPLOAD_FOLDER / f"{job_id}{Path(file.filename).suffix}"
    results_dir = RESULTS_FOLDER / job_id
    
    # Save uploaded file
    with open(video_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Create pipeline
    def process_callback(stage, progress):
        jobs[job_id]["stage"] = stage
        jobs[job_id]["progress"] = progress
    
    pipeline = MultiPersonPipeline(
        video_path=str(video_path),
        results_dir=str(results_dir),
        progress_callback=process_callback
    )
    
    # Process in background
    background_tasks.add_task(
        process_multi_person_video,
        job_id,
        pipeline
    )
    
    jobs[job_id] = {
        "status": "processing",
        "stage": "initializing",
        "progress": 0.0
    }
    
    return {"job_id": job_id}

async def process_multi_person_video(job_id: str, pipeline: MultiPersonPipeline):
    """Background task for multi-person processing"""
    try:
        results = pipeline.process_video()
        jobs[job_id].update({
            "status": "completed",
            "results": results
        })
    except Exception as e:
        jobs[job_id].update({
            "status": "failed",
            "error": str(e)
        })
```

### Get Results

```python
@app.get("/api/multi-person-results/{job_id}")
async def get_multi_person_results(job_id: str):
    """Get results for multi-person analysis"""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job["status"] != "completed":
        return {"status": job["status"], "stage": job.get("stage"), "progress": job.get("progress")}
    
    # Return person data and visualization paths
    results_dir = Path(job["results"]["results_dir"])
    
    return {
        "status": "completed",
        "person_count": len(job["results"]["person_data"]),
        "persons": list(job["results"]["person_data"].keys()),
        "video_info": job["results"]["video_info"],
        "visualizations": list(results_dir.glob("*.html")),
        "report": str(results_dir / "multi_person_report.pdf"),
        "data": str(results_dir / "multi_person_results.json")
    }
```

## Frontend Integration Examples

### Fetch Multi-Person Analysis

```typescript
// Start analysis
const response = await fetch('/api/analyze-multi-person', {
  method: 'POST',
  body: formData
});

const { job_id } = await response.json();

// Poll for results
const pollResults = async () => {
  const res = await fetch(`/api/multi-person-results/${job_id}`);
  const data = await res.json();
  
  if (data.status === 'completed') {
    displayMultiPersonResults(data);
  } else if (data.status === 'processing') {
    updateProgress(data.stage, data.progress);
    setTimeout(pollResults, 1000);
  }
};

pollResults();
```

### Display Person Selector

```typescript
interface Person {
  id: string;
  score: number;
  landmarks: any[];
}

function PersonSelector({ persons, onSelectPerson }) {
  return (
    <div className="person-selector">
      {persons.map(person => (
        <button
          key={person.id}
          onClick={() => onSelectPerson(person)}
          className="person-card"
        >
          <h3>{person.id.replace('_', ' ').toUpperCase()}</h3>
          <p>Score: {person.score}/100</p>
        </button>
      ))}
    </div>
  );
}
```

### Display Comparison

```typescript
function PersonComparison({ person1, person2 }) {
  return (
    <div className="comparison-view">
      <div className="person-column">
        <h2>{person1.id}</h2>
        <ScoreCard data={person1.scoring} />
        <AngleChart data={person1.biomechanics} />
      </div>
      
      <div className="person-column">
        <h2>{person2.id}</h2>
        <ScoreCard data={person2.scoring} />
        <AngleChart data={person2.biomechanics} />
      </div>
    </div>
  );
}
```

## Troubleshooting

### Issue: "No persons detected"
**Solution:** 
- Check video quality (resolution, lighting)
- Lower confidence threshold: `PersonDetector(confidence_threshold=0.3)`
- Verify persons are visible and not too far away

### Issue: "Person IDs keep changing"
**Solution:**
- Increase max_distance: `PersonTracker(max_distance=150)`
- Increase max_disappeared: `PersonTracker(max_disappeared=100)`
- Ensure consistent lighting

### Issue: "Slow processing"
**Solution:**
- Use GPU if available
- Reduce video resolution
- Process every Nth frame instead of all frames
- Use smaller YOLO model (already using yolov8n - smallest)

### Issue: "Memory error"
**Solution:**
- Process video in chunks
- Reduce batch size
- Clear cache between frames
- Close and reopen video capture

### Issue: "Pose detection fails"
**Solution:**
- Person might be too small in frame (crop bbox too small)
- Increase bbox padding in person_detector.py
- Check if MediaPipe model is loaded correctly

## Tips for Best Results

1. **Video Quality**
   - Good lighting is crucial
   - 720p or higher resolution
   - 30 FPS or higher
   - Stable camera (not too shaky)

2. **Person Visibility**
   - Persons should be clearly visible
   - Not too far from camera
   - Minimal occlusion
   - Distinct separation between people

3. **Processing**
   - Test with short clips first (5-10 seconds)
   - Monitor memory usage
   - Use GPU for faster processing
   - Save intermediate results

4. **Analysis**
   - Review visualizations before trusting scores
   - Compare 3D skeletons for accuracy
   - Check heatmaps for tracking quality
   - Verify person IDs are consistent

## Support

For issues or questions:
1. Check IMPLEMENTATION_STATUS.md for system status
2. Review QUICK_START_MULTI_PERSON.md for setup steps
3. See IMPLEMENTATION_GUIDE.md for technical details
4. Run test_multi_person.py to verify installation

---

**Last Updated:** 2026-08-18
**Version:** 1.0
**Status:** Production Ready
