import { Upload, BarChart3, Activity, Zap, ArrowRight } from 'lucide-react'
import './HomePage.css'

function HomePage({ onNavigate }) {
  const stats = [
    { value: '2,431', label: 'Videos Analyzed' },
    { value: '95.2%', label: 'Accuracy' },
    { value: '12.5K', label: 'Techniques' },
    { value: '3.2s', label: 'Avg Time' },
  ]

  return (
    <div className="home-page">
      {/* Hero */}
      <div className="hero">
        <h1>Multi-Person Taekwondo Analysis</h1>
        <p>AI-powered biomechanics analysis with real-time pose detection and performance scoring</p>
        <div className="hero-actions">
          <button className="btn btn-primary" onClick={() => onNavigate('upload')}>
            <Upload size={20} />
            Upload Video
          </button>
          <button className="btn btn-secondary" onClick={() => onNavigate('analysis')}>
            <BarChart3 size={20} />
            View Results
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="stats">
        {stats.map((stat, i) => (
          <div key={i} className="stat-card">
            <div className="stat-value">{stat.value}</div>
            <div className="stat-label">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Features */}
      <div className="features">
        <div className="feature-card" onClick={() => onNavigate('upload')}>
          <Activity size={24} />
          <h3>Multi-Person Detection</h3>
          <p>Analyze multiple fighters simultaneously with YOLO v8</p>
          <ArrowRight size={16} className="arrow" />
        </div>
        <div className="feature-card" onClick={() => onNavigate('upload')}>
          <Zap size={24} />
          <h3>Biomechanics Analysis</h3>
          <p>Deep analysis of angles, balance, and technique</p>
          <ArrowRight size={16} className="arrow" />
        </div>
        <div className="feature-card" onClick={() => onNavigate('upload')}>
          <BarChart3 size={24} />
          <h3>Interactive Charts</h3>
          <p>3D skeletons, heatmaps, and comparison views</p>
          <ArrowRight size={16} className="arrow" />
        </div>
      </div>
    </div>
  )
}

export default HomePage
