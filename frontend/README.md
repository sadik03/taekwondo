# Frontend - Taekwondo Video Analysis

React-based frontend for the Taekwondo Video Analysis System.

## 🛠️ Tech Stack

- **React 18**: UI library
- **Vite**: Fast build tool and dev server
- **Axios**: HTTP client for API calls
- **React Router**: Navigation (if needed in future)
- **CSS3**: Custom styling with animations

## 📦 Installation

```bash
# Install dependencies
npm install
```

## 🚀 Development

```bash
# Start development server (with hot reload)
npm run dev
```

Server will start on **http://localhost:5173**

## 🏗️ Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## 📂 Project Structure

```
src/
├── components/
│   ├── VideoUpload.jsx         # File upload with drag & drop
│   ├── VideoUpload.css
│   ├── ProcessingStatus.jsx    # Processing progress display
│   ├── ProcessingStatus.css
│   ├── ResultsViewer.jsx       # Results and video player
│   └── ResultsViewer.css
├── App.jsx                     # Main app with routing
├── App.css
├── api.js                      # Backend API service
├── main.jsx                    # Entry point
└── index.css                   # Global styles
```

## 🔌 API Integration

All API calls are centralized in `src/api.js`:

```javascript
import { uploadVideo, startProcessing, getStatus, getResults } from './api';

// Upload video
const result = await uploadVideo(file, (progress) => {
  console.log(`Upload: ${progress}%`);
});

// Start processing
await startProcessing(result.job_id);

// Check status
const status = await getStatus(result.job_id);

// Get results
const results = await getResults(result.job_id);
```

## 🎨 Components

### VideoUpload
- Drag & drop file upload
- File validation (format, size)
- Upload progress tracking
- Supported formats: MP4, AVI, MOV, MKV

### ProcessingStatus
- Real-time status polling
- Progress bar with percentage
- Stage-by-stage indicators
- Error handling and retry

### ResultsViewer
- Video player for annotated video
- Overall score display with color coding
- Feedback messages
- Download button
- Improvement tips

## ⚙️ Configuration

Edit `vite.config.js` to change settings:

```javascript
export default defineConfig({
  server: {
    port: 5173,  // Change dev server port
    proxy: {
      '/api': {
        target: 'http://localhost:8000',  // Backend URL
        changeOrigin: true,
      }
    }
  }
})
```

## 🎯 Environment Variables

Create `.env` file if needed:

```env
VITE_API_URL=http://localhost:8000
```

Access in code:
```javascript
const apiUrl = import.meta.env.VITE_API_URL;
```

## 🎨 Styling

The app uses custom CSS with:
- CSS3 animations
- Responsive design (mobile-first)
- Gradient backgrounds
- Smooth transitions

Color scheme:
- Primary: `#667eea` (Purple)
- Secondary: `#764ba2` (Dark Purple)
- Success: `#4caf50` (Green)
- Warning: `#ff9800` (Orange)
- Error: `#f44336` (Red)

## 📱 Responsive Design

The app is fully responsive with breakpoints:
- Desktop: > 768px
- Mobile: ≤ 768px

## 🐛 Common Issues

**Issue**: Cannot connect to backend
```bash
# Ensure backend is running on port 8000
# Check proxy configuration in vite.config.js
```

**Issue**: CORS errors
```bash
# Backend must have CORS middleware configured
# Check backend/main.py CORS settings
```

**Issue**: Video won't play
```bash
# Ensure video file is accessible at /results/{job_id}_annotated.mp4
# Check browser console for errors
```

## 🧪 Testing Checklist

- [ ] File upload (drag & drop)
- [ ] File upload (click to browse)
- [ ] File validation (format, size)
- [ ] Upload progress display
- [ ] Processing status updates
- [ ] Video playback
- [ ] Download functionality
- [ ] Responsive design (mobile)
- [ ] Error handling
- [ ] Back navigation

## 📝 Code Style

- Use functional components with hooks
- Keep components small and focused
- Extract reusable logic to custom hooks
- Use meaningful variable names
- Add comments for complex logic

## 🔄 Future Improvements

- Add unit tests (Jest + React Testing Library)
- Implement loading skeletons
- Add keyboard shortcuts
- Implement dark mode
- Add accessibility features (ARIA labels)
- Add internationalization (i18n)
- Implement service workers for offline support

## 📚 Learn More

- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [Axios Documentation](https://axios-http.com/)
