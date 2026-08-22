import { useState, useEffect } from 'react'
import { ArrowLeft, Download, BarChart3 } from 'lucide-react'
import './VisualizationsPage.css'

function VisualizationsPage({ jobId, onBack }) {
  const [visualizations, setVisualizations] = useState([])
  const [selectedViz, setSelectedViz] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchVisualizations()
  }, [jobId])

  const fetchVisualizations = async () => {
    try {
      setLoading(true)
      const response = await fetch(`http://localhost:8000/api/results/${jobId}`)
      
      if (!response.ok) throw new Error('Failed')
      
      const data = await response.json()
      const vizFiles = data.visualization_files || []
      
      const formatted = vizFiles.map(filename => ({
        filename,
        url: `http://localhost:8000/results/${filename}`,
        title: filename.replace('.html', '').replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
      }))
      
      setVisualizations(formatted)
      if (formatted.length > 0) {
        setSelectedViz(formatted[0])
      }
      setLoading(false)
    } catch (err) {
      setError('Failed to load visualizations')
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="visualizations-page">
        <div className="loading">
          <div className="spinner" />
          <p>Loading visualizations...</p>
        </div>
      </div>
    )
  }

  if (error || visualizations.length === 0) {
    return (
      <div className="visualizations-page">
        <div className="viz-header">
          <button className="back-btn" onClick={onBack}>
            <ArrowLeft size={20} />
            Back
          </button>
        </div>
        <div className="error">
          <BarChart3 size={48} style={{ color: 'var(--text-muted)', marginBottom: '1rem' }} />
          <p>{error || 'No visualizations available'}</p>
          <button className="btn btn-secondary" onClick={onBack} style={{ marginTop: '1rem' }}>
            Go Back
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="visualizations-page">
      {/* Header */}
      <div className="viz-header">
        <button className="back-btn" onClick={onBack}>
          <ArrowLeft size={20} />
          Back
        </button>
        <h2>Visualizations</h2>
      </div>

      {/* Grid */}
      <div className="viz-grid">
        {/* Sidebar */}
        <div className="viz-sidebar">
          <ul className="viz-list">
            {visualizations.map((viz, index) => (
              <li
                key={index}
                className={`viz-item ${selectedViz?.filename === viz.filename ? 'active' : ''}`}
                onClick={() => setSelectedViz(viz)}
              >
                <BarChart3 size={20} />
                <span>{viz.title}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Display */}
        {selectedViz && (
          <div className="viz-display">
            <div className="viz-display-header">
              <h3>{selectedViz.title}</h3>
              <a href={selectedViz.url} download className="download-btn">
                <Download size={16} />
                Download
              </a>
            </div>
            <iframe
              src={selectedViz.url}
              title={selectedViz.title}
              className="viz-frame"
            />
          </div>
        )}
      </div>
    </div>
  )
}

export default VisualizationsPage
