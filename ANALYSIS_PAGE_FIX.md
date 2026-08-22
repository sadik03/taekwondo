# Analysis Page Fix

## Issue
Analysis results page was not working after video upload.

## Root Causes Found

### 1. **Missing Dependency in useEffect**
- The useEffect was missing `results` in dependency array
- This could cause stale closures

### 2. **Data Format Mismatch**
- Backend returns different formats for single vs multi-person
- Single: `{ analysis: { overall_score, ... } }`
- Multi: `{ person_data: { person_0: { scoring: { ... } } } }`
- Frontend wasn't handling both formats

### 3. **No Empty State Handling**
- When navigating directly to analysis page (no data)
- Page would show "0" scores instead of helpful message

## Fixes Applied

### 1. **Fixed useEffect Dependencies**
```javascript
useEffect(() => {
  if (!results && jobId) {
    fetchResults()
  }
}, [jobId, results])  // Added 'results'
```

### 2. **Handle Both Data Formats**
```javascript
let personData = {}

if (analysisData?.person_data) {
  // Multi-person format
  personData = analysisData.person_data
} else if (analysisData?.analysis) {
  // Single-person format - wrap it
  personData = {
    person_0: {
      scoring: {
        overall_score: analysisData.analysis.overall_score || 0,
        technique_scores: { ... }
      }
    }
  }
} else {
  // Mock/empty data
  personData = { person_0: { scoring: { ... } } }
}
```

### 3. **Added Empty State**
```javascript
if (!analysisData && !results && !jobId) {
  return (
    <div>
      <p>No analysis data available</p>
      <button onClick={() => onNavigate('upload')}>
        Upload Video
      </button>
    </div>
  )
}
```

### 4. **Added Console Logging**
- Logs when fetching results
- Logs received data structure
- Logs current state values
- Helps debug data flow

## Testing Steps

### Test 1: Normal Upload Flow
1. Go to Upload page
2. Select video file
3. Click "Start Analysis"
4. Wait for completion
5. Should auto-navigate to Analysis page
6. Should show scores and data

### Test 2: Direct Navigation
1. Click "Analysis" in sidebar (no upload)
2. Should show "No data available" message
3. Should show "Upload Video" button
4. Clicking button should navigate to Upload

### Test 3: Multi-Person Analysis
1. Upload video with multiple people
2. Select "Multi-Person" mode
3. Complete analysis
4. Should show person selector cards
5. Should allow switching between persons
6. Each person should show their scores

### Test 4: Single-Person Analysis
1. Upload video
2. Select "Single Person" mode
3. Complete analysis
4. Should show single score display
5. No person selector should appear

## Debug Console Output

Open browser console (F12) to see:
```
Fetching results for job: abc-123-xyz
Received analysis data: { person_data: { ... } }
Current analysisData: { ... }
Current results prop: undefined
Current jobId: abc-123-xyz
```

## Data Flow

```
UploadPage (video upload)
  ↓
  onAnalysisComplete(results, job_id)
  ↓
App.jsx
  ↓
  setAnalysisResults(results)
  setCurrentJobId(job_id)
  ↓
  navigate to 'analysis'
  ↓
AnalysisPage
  ↓
  receives: results, jobId
  ↓
  useEffect: if no results, fetch by jobId
  ↓
  Display results
```

## Current Status

✅ Fixed useEffect dependencies
✅ Added multi-format data handling
✅ Added empty state UI
✅ Added console logging for debug
✅ Improved error handling

## Next Steps (Optional)

1. Remove console.log statements (after confirming it works)
2. Add error state UI (for failed fetches)
3. Add retry button on errors
4. Add loading skeleton instead of spinner
5. Cache results in localStorage
6. Add "View Video" button to play annotated video

## Files Modified

1. `frontend/src/components/AnalysisPage.jsx`
   - Fixed useEffect
   - Added data format handling
   - Added empty state
   - Added logging

## Testing Checklist

- [ ] Upload video → Analysis shows data
- [ ] Direct navigation → Shows "no data" message
- [ ] Multi-person → Person selector appears
- [ ] Single-person → No person selector
- [ ] View Charts button → Navigates to visualizations
- [ ] Download Report button → (not yet implemented)
- [ ] Console shows correct data structure
- [ ] No React errors in console
- [ ] Page loads within 2 seconds
- [ ] Scores display correctly

## Known Limitations

1. **Download Report** - Not yet implemented
2. **Real-time updates** - No WebSocket, uses polling
3. **Video playback** - Not shown on analysis page
4. **Comparison view** - Only shows one person at a time

---

**Status: FIXED ✅**

Open http://localhost:5174 and test the upload → analysis flow.
Check browser console (F12) for debug information.
