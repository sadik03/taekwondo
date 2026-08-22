# ⚡ Optimization & Performance Guide

Performance optimization strategies and best practices for the Taekwondo Video Analysis System.

## 🎯 Current Performance Baseline

### Processing Times (i5/i7 CPU, 8GB RAM)
- **30-second video**: 1-2 minutes
- **1-minute video**: 2-4 minutes
- **5-minute video**: 10-20 minutes

### Resource Usage
- **CPU**: 50-100% during processing
- **RAM**: 1-3GB peak usage
- **Disk**: Temporary storage = 2x video size

## 🚀 Backend Optimizations

### 1. Frame Sampling Strategy

**Current**: Process every frame (`FRAME_SAMPLE_RATE=1`)

**Optimization**:
```python
# In config.py
FRAME_SAMPLE_RATE = 2  # Process every 2nd frame
# Reduces processing time by ~50%
# Minimal impact on accuracy for most techniques
```

**Advanced**: Adaptive sampling
```python
# Process more frames during motion, fewer during static poses
def adaptive_frame_rate(velocity):
    if velocity > threshold:
        return 1  # Process every frame
    else:
        return 3  # Skip frames during static poses
```

### 2. Video Resolution Adjustment

**Current**: Process at original resolution

**Optimization**:
```python
# In video_pipeline.py
def resize_for_processing(frame, max_width=640):
    """Resize large frames for faster processing"""
    height, width = frame.shape[:2]
    if width > max_width:
        scale = max_width / width
        new_width = max_width
        new_height = int(height * scale)
        return cv2.resize(frame, (new_width, new_height))
    return frame
```

**Benefits**:
- 1080p → 720p: 40% faster
- 4K → 1080p: 75% faster
- Minimal accuracy loss for pose detection

### 3. MediaPipe Model Complexity

**Current**: `MEDIAPIPE_MODEL_COMPLEXITY = 1`

**Options**:
```python
# config.py
MEDIAPIPE_MODEL_COMPLEXITY = 0  # Fastest, less accurate
MEDIAPIPE_MODEL_COMPLEXITY = 1  # Balanced (recommended)
MEDIAPIPE_MODEL_COMPLEXITY = 2  # Slowest, most accurate
```

**Trade-offs**:
- Model 0: 2x faster, good for quick previews
- Model 1: Best balance for production
- Model 2: Best for competition analysis

### 4. Parallel Processing

**Current**: Single-threaded processing

**Optimization**: Process multiple videos in parallel
```python
# Add to main.py
from concurrent.futures import ProcessPoolExecutor

executor = ProcessPoolExecutor(max_workers=2)

@app.post("/api/process/{job_id}")
async def process_video(job_id: str):
    # Submit to process pool
    executor.submit(process_video_background, job_id)
```

**Benefits**:
- Process 2-3 videos simultaneously
- Better CPU utilization
- Reduced wait times for multiple users

### 5. Caching Results

**Implementation**:
```python
# Add to video_pipeline.py
import hashlib
import pickle

def get_video_hash(video_path):
    """Generate hash of video for caching"""
    with open(video_path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

def cache_results(video_hash, results):
    """Cache processing results"""
    cache_path = f"cache/{video_hash}.pkl"
    with open(cache_path, 'wb') as f:
        pickle.dump(results, f)

def load_cached_results(video_hash):
    """Load cached results if available"""
    cache_path = f"cache/{video_hash}.pkl"
    if os.path.exists(cache_path):
        with open(cache_path, 'rb') as f:
            return pickle.load(f)
    return None
```

**Benefits**:
- Instant results for re-uploaded videos
- Reduces server load
- Better user experience

### 6. Database for Job Tracking

**Current**: In-memory dictionary

**Optimization**: Use Redis or SQLite
```python
# Using Redis
import redis

redis_client = redis.Redis(host='localhost', port=6379)

def save_job(job_id, job_data):
    redis_client.set(f"job:{job_id}", json.dumps(job_data))

def get_job(job_id):
    data = redis_client.get(f"job:{job_id}")
    return json.loads(data) if data else None
```

**Benefits**:
- Persistent storage
- Survives server restarts
- Better for production

### 7. Video Encoding Optimization

**Current**: Default OpenCV encoding

**Optimization**: Use H.264 with optimized settings
```python
# In video_annotator.py
fourcc = cv2.VideoWriter_fourcc(*'avc1')  # H.264 codec
out = cv2.VideoWriter(
    output_path, 
    fourcc, 
    fps, 
    (width, height),
    params=[
        cv2.VIDEOWRITER_PROP_QUALITY, 80,  # Quality 0-100
    ]
)
```

**Benefits**:
- Smaller output files (50-70% reduction)
- Faster encoding
- Better compatibility

## ⚛️ Frontend Optimizations

### 1. Lazy Loading Components

**Implementation**:
```javascript
// In App.jsx
import { lazy, Suspense } from 'react';

const ProcessingStatus = lazy(() => import('./components/ProcessingStatus'));
const ResultsViewer = lazy(() => import('./components/ResultsViewer'));

function App() {
  return (
    <Suspense fallback={<div>Loading...</div>}>
      {/* Components */}
    </Suspense>
  );
}
```

**Benefits**:
- Faster initial load
- Smaller initial bundle
- Better performance on slow connections

### 2. Optimize Images and Assets

**Current**: CSS gradients (already optimized)

**Additional**:
- Use WebP for any images
- Optimize CSS delivery
- Minify production builds

### 3. Service Worker for Offline Support

**Implementation**:
```javascript
// In src/sw.js
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open('tkd-v1').then((cache) => {
      return cache.addAll([
        '/',
        '/index.html',
        '/src/main.jsx',
        // Static assets
      ]);
    })
  );
});
```

### 4. Debounce Status Polling

**Current**: Poll every 2 seconds

**Optimization**: Exponential backoff
```javascript
// In ProcessingStatus.jsx
const getPollingInterval = (attempt) => {
  // Start fast, slow down over time
  return Math.min(2000 + (attempt * 500), 5000);
};
```

### 5. Video Streaming Instead of Download

**Implementation**:
```javascript
// Use HLS or DASH for large videos
<video>
  <source src={`/api/stream/${jobId}`} type="application/x-mpegURL" />
</video>
```

## 🗄️ Database Optimization (Future)

### Recommended Schema

```sql
CREATE TABLE jobs (
    job_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36),
    status VARCHAR(20),
    progress INT,
    current_stage VARCHAR(50),
    upload_path TEXT,
    result_path TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
);

CREATE TABLE analysis_results (
    id INT PRIMARY KEY AUTO_INCREMENT,
    job_id VARCHAR(36),
    overall_score FLOAT,
    overall_grade VARCHAR(20),
    techniques_detected INT,
    analysis_json JSON,
    FOREIGN KEY (job_id) REFERENCES jobs(job_id)
);
```

## 📊 Monitoring & Profiling

### 1. Backend Profiling

**Using cProfile**:
```bash
python -m cProfile -o output.prof main.py
# Analyze with snakeviz
pip install snakeviz
snakeviz output.prof
```

### 2. Memory Profiling

**Using memory_profiler**:
```python
from memory_profiler import profile

@profile
def process_video(video_path):
    # Your code here
```

### 3. API Performance Monitoring

**Add timing middleware**:
```python
# In main.py
import time

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response
```

### 4. Frontend Performance

**Use React DevTools Profiler**:
```javascript
import { Profiler } from 'react';

function onRenderCallback(
  id, phase, actualDuration, baseDuration, startTime, commitTime
) {
  console.log(`${id} took ${actualDuration}ms`);
}

<Profiler id="App" onRender={onRenderCallback}>
  <App />
</Profiler>
```

## 🎯 Optimization Priority Matrix

### High Priority (Do First)
1. ✅ Frame sampling rate adjustment
2. ✅ Video resolution scaling
3. ✅ Proper video encoding
4. ✅ Frontend code splitting

### Medium Priority (Do Next)
1. ⏳ Parallel processing
2. ⏳ Result caching
3. ⏳ Database integration
4. ⏳ Adaptive sampling

### Low Priority (Nice to Have)
1. 📋 Advanced profiling
2. 📋 Service workers
3. 📋 Video streaming
4. 📋 Load balancing

## 📈 Performance Goals

### Target Performance
- **30-second video**: < 1 minute
- **1-minute video**: < 2 minutes
- **5-minute video**: < 5 minutes

### Resource Targets
- **CPU**: < 80% sustained
- **RAM**: < 2GB peak
- **Response time**: < 100ms for API calls

## 🔍 Performance Testing Tools

### Backend
- **Locust**: Load testing
- **cProfile**: CPU profiling
- **memory_profiler**: Memory analysis
- **py-spy**: Sampling profiler

### Frontend
- **Lighthouse**: Performance audit
- **WebPageTest**: Load time analysis
- **React DevTools**: Component profiling
- **Chrome DevTools**: Network analysis

## 💡 Best Practices

### Code Optimization
- ✅ Use NumPy vectorization
- ✅ Avoid unnecessary loops
- ✅ Cache expensive calculations
- ✅ Use appropriate data structures
- ✅ Profile before optimizing

### Video Processing
- ✅ Process at minimum required resolution
- ✅ Use GPU acceleration if available (OpenCV CUDA)
- ✅ Batch operations when possible
- ✅ Stream large files
- ✅ Clean up temporary files

### API Design
- ✅ Use async/await properly
- ✅ Implement proper caching
- ✅ Add rate limiting
- ✅ Use compression (gzip)
- ✅ Optimize query patterns

## 🚀 Scaling Strategy

### Vertical Scaling (Single Machine)
1. Increase CPU cores
2. Add more RAM
3. Use SSD storage
4. Enable GPU processing

### Horizontal Scaling (Multiple Machines)
1. Add load balancer
2. Deploy multiple workers
3. Use message queue (RabbitMQ)
4. Shared file storage (S3)
5. Database clustering

## 📝 Optimization Checklist

Before deployment:
- [ ] Profile critical code paths
- [ ] Optimize hot spots
- [ ] Test with various video sizes
- [ ] Verify memory doesn't leak
- [ ] Check CPU usage patterns
- [ ] Test concurrent users
- [ ] Measure API response times
- [ ] Optimize database queries (if added)
- [ ] Enable production optimizations
- [ ] Monitor in staging environment

---

**Status**: 🟢 Optimization Guide Complete

**Last Updated**: [Date]
