# 🧪 Testing Checklist

Comprehensive testing guide for the Taekwondo Video Analysis System.

## ✅ Pre-Testing Setup

- [ ] Python 3.8+ installed and working
- [ ] Node.js 16+ installed and working
- [ ] All backend dependencies installed
- [ ] All frontend dependencies installed
- [ ] Backend server starts without errors
- [ ] Frontend dev server starts without errors
- [ ] API documentation accessible at http://localhost:8000/docs

## 🔧 Backend Testing

### API Endpoint Tests

#### Health Check
- [ ] GET `/` returns API info
- [ ] GET `/health` returns health status with folder paths

#### Upload Endpoint
- [ ] POST `/api/upload` accepts valid MP4 file
- [ ] POST `/api/upload` accepts valid AVI file
- [ ] POST `/api/upload` accepts valid MOV file
- [ ] POST `/api/upload` rejects unsupported formats (e.g., .txt)
- [ ] POST `/api/upload` rejects files over 500MB
- [ ] POST `/api/upload` returns job_id
- [ ] Uploaded file saved to `uploads/` folder

#### Process Endpoint
- [ ] POST `/api/process/{job_id}` starts processing
- [ ] POST `/api/process/{job_id}` returns processing status
- [ ] POST `/api/process/{job_id}` handles invalid job_id (404)
- [ ] Background processing starts correctly

#### Status Endpoint
- [ ] GET `/api/status/{job_id}` returns current status
- [ ] GET `/api/status/{job_id}` shows progress percentage
- [ ] GET `/api/status/{job_id}` shows current stage
- [ ] GET `/api/status/{job_id}` handles invalid job_id (404)

#### Results Endpoint
- [ ] GET `/api/results/{job_id}` returns analysis results
- [ ] GET `/api/results/{job_id}` includes overall score
- [ ] GET `/api/results/{job_id}` includes techniques detected
- [ ] GET `/api/results/{job_id}` includes feedback
- [ ] GET `/api/results/{job_id}` returns 400 if not completed

#### Download Endpoint
- [ ] GET `/api/download/{job_id}` downloads annotated video
- [ ] Downloaded video plays correctly
- [ ] Downloaded video has proper filename

### Module Tests

#### Pose Detector (pose_detector.py)
- [ ] `PoseDetector` initializes correctly
- [ ] `process_frame()` detects pose in test frame
- [ ] `process_frame()` returns 33 landmarks
- [ ] `process_video()` processes test video
- [ ] `draw_landmarks()` draws skeleton correctly
- [ ] `save_landmarks_json()` creates valid JSON
- [ ] `load_landmarks_json()` reads JSON correctly

**Test Command**:
```bash
cd backend
python test_pose_detector.py
```

#### Biomechanics Calculator (biomechanics.py)
- [ ] `BiomechanicsCalculator` initializes
- [ ] `calculate_angle()` returns correct angles
- [ ] `calculate_distance()` returns correct distances
- [ ] `calculate_velocity()` calculates movement speed
- [ ] `analyze_frame()` returns all metrics
- [ ] `analyze_video()` processes all frames
- [ ] `get_average_metrics()` calculates averages

**Test Command**:
```bash
cd backend
python biomechanics.py
```

#### Scoring Engine (scoring_engine.py)
- [ ] `ScoringEngine` loads thresholds correctly
- [ ] `detect_technique()` identifies kicks
- [ ] `detect_technique()` identifies stances
- [ ] `score_kick()` returns TechniqueScore
- [ ] `score_stance()` returns TechniqueScore
- [ ] `_score_criterion()` applies thresholds correctly
- [ ] `analyze_video()` returns VideoAnalysisResult

**Test Command**:
```bash
cd backend
python scoring_engine.py
```

#### Video Annotator (video_annotator.py)
- [ ] `VideoAnnotator` initializes
- [ ] `draw_skeleton()` draws correctly
- [ ] `draw_angle()` shows angle measurements
- [ ] `draw_score_overlay()` displays scores
- [ ] `draw_feedback_overlay()` shows feedback
- [ ] `annotate_video()` creates output video
- [ ] Output video plays correctly

**Test Command**:
```bash
cd backend
python video_annotator.py
```

#### Video Pipeline (video_pipeline.py)
- [ ] `VideoPipeline` initializes
- [ ] `validate_video()` checks video properties
- [ ] `extract_pose_landmarks()` completes
- [ ] `analyze_biomechanics()` completes
- [ ] `score_techniques()` completes
- [ ] `annotate_video()` creates annotated video
- [ ] `process()` runs full pipeline successfully
- [ ] Progress callbacks fire correctly

**Test Command**:
```bash
cd backend
python video_pipeline.py test_video.mp4 results test_job
```

### Performance Tests

- [ ] 30-second video processes in under 3 minutes
- [ ] 1-minute video processes in under 6 minutes
- [ ] CPU usage stays under 100% (multi-threaded)
- [ ] Memory usage stays under 3GB
- [ ] No memory leaks during processing
- [ ] Multiple videos can be queued

### Error Handling Tests

- [ ] Corrupted video file handled gracefully
- [ ] Invalid video format rejected
- [ ] Missing file returns 404
- [ ] Large file (>500MB) rejected
- [ ] Network interruption during upload handled
- [ ] Processing errors logged properly

## ⚛️ Frontend Testing

### Component Tests

#### VideoUpload Component
- [ ] Component renders correctly
- [ ] Drag and drop zone visible
- [ ] File input hidden but functional
- [ ] Click to browse opens file dialog
- [ ] Drag enter highlights drop zone
- [ ] Drag leave removes highlight
- [ ] File drop works correctly
- [ ] File validation runs on selection
- [ ] Valid file shows file info
- [ ] Invalid format shows error message
- [ ] Large file shows error message
- [ ] Upload progress bar displays
- [ ] Upload progress updates correctly
- [ ] Clear button removes file
- [ ] "Analyze Video" button appears with file
- [ ] Info section displays correctly

#### ProcessingStatus Component
- [ ] Component renders correctly
- [ ] Status polling starts automatically
- [ ] Progress bar updates
- [ ] Current stage displays
- [ ] Stage indicators update
- [ ] Active stage highlighted
- [ ] Completed stages marked
- [ ] Loading spinner animates
- [ ] Error state displays
- [ ] Retry button works
- [ ] Polling stops when complete
- [ ] Transitions to results

#### ResultsViewer Component
- [ ] Component renders correctly
- [ ] Video player displays
- [ ] Video loads and plays
- [ ] Score card shows correct score
- [ ] Grade displays with correct color
- [ ] Techniques count shows
- [ ] Feedback section displays
- [ ] All feedback items render
- [ ] Color legend displays
- [ ] Download button works
- [ ] Tips section displays
- [ ] Back button navigates to upload

### Integration Tests

#### Full User Flow
- [ ] App loads at upload page
- [ ] Upload video succeeds
- [ ] Navigates to processing page
- [ ] Processing status updates in real-time
- [ ] Transitions to results page
- [ ] Results display correctly
- [ ] Video plays in results
- [ ] Download works
- [ ] Back button returns to upload
- [ ] Can upload another video

### API Integration Tests

- [ ] Upload API call succeeds
- [ ] Start processing API call succeeds
- [ ] Status polling works
- [ ] Results API call succeeds
- [ ] Download URL correct
- [ ] Error responses handled
- [ ] Network errors handled
- [ ] Timeout handled

### Browser Compatibility

- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Safari (iOS)
- [ ] Chrome Mobile (Android)

### Responsive Design Tests

#### Desktop (>768px)
- [ ] Layout displays correctly
- [ ] All components visible
- [ ] No horizontal scroll
- [ ] Video player sized appropriately

#### Mobile (≤768px)
- [ ] Layout adapts to small screen
- [ ] Drop zone appropriately sized
- [ ] Video player responsive
- [ ] Buttons accessible
- [ ] Text readable
- [ ] No overflow issues

### Performance Tests

- [ ] Initial page load < 2 seconds
- [ ] Component transitions smooth
- [ ] No memory leaks
- [ ] No console errors
- [ ] Video streaming efficient
- [ ] UI remains responsive during upload

## 🎨 UI/UX Tests

### Visual Tests
- [ ] Colors consistent with design
- [ ] Fonts readable
- [ ] Icons appropriate
- [ ] Animations smooth
- [ ] Gradients render correctly
- [ ] Shadows display properly

### Interaction Tests
- [ ] Hover states work
- [ ] Click feedback visible
- [ ] Loading states clear
- [ ] Error messages visible
- [ ] Success states clear
- [ ] Transitions natural

### Accessibility Tests
- [ ] Keyboard navigation works
- [ ] Tab order logical
- [ ] Focus indicators visible
- [ ] Alt text for images (if any)
- [ ] ARIA labels present
- [ ] Color contrast sufficient (WCAG AA)
- [ ] Screen reader compatible (basic)

## 🔄 End-to-End Test Scenarios

### Scenario 1: Basic Flow (Happy Path)
1. [ ] User opens app
2. [ ] Uploads valid 30-second video
3. [ ] Clicks "Analyze Video"
4. [ ] Processing completes successfully
5. [ ] Views results
6. [ ] Downloads annotated video
7. [ ] Returns to upload new video

### Scenario 2: Invalid File
1. [ ] User opens app
2. [ ] Tries to upload .txt file
3. [ ] Error message displays
4. [ ] User can try again

### Scenario 3: Large File
1. [ ] User uploads 600MB video
2. [ ] Error message shows file too large
3. [ ] User uploads smaller video
4. [ ] Processing succeeds

### Scenario 4: Processing Error
1. [ ] User uploads corrupted video
2. [ ] Processing fails
3. [ ] Error message displays
4. [ ] User can retry with different video

### Scenario 5: Network Interruption
1. [ ] User starts upload
2. [ ] Network disconnects
3. [ ] Error handled gracefully
4. [ ] User can retry when reconnected

## 📊 Test Results Template

```
Date: _____________
Tester: _____________
Environment: _____________

Backend Tests: ___/50 passed
Frontend Tests: ___/40 passed
Integration Tests: ___/10 passed
Total: ___/100 passed

Critical Issues Found: _______
Minor Issues Found: _______
Notes: 
_________________________
_________________________
```

## 🐛 Bug Report Template

```markdown
**Title**: Brief description

**Severity**: Critical / High / Medium / Low

**Steps to Reproduce**:
1. 
2. 
3. 

**Expected Behavior**:


**Actual Behavior**:


**Environment**:
- OS: 
- Browser: 
- Python version: 
- Node version: 

**Screenshots/Logs**:


**Additional Context**:

```

## ✅ Sign-Off Checklist

Before considering the project complete:

- [ ] All critical tests pass
- [ ] No critical bugs
- [ ] Documentation complete
- [ ] README accurate
- [ ] Setup guide works
- [ ] Code commented
- [ ] No console errors
- [ ] No security vulnerabilities
- [ ] Performance acceptable
- [ ] User experience smooth

---

**Testing Status**: 🟡 Awaiting Testing

**Last Updated**: [Date]
