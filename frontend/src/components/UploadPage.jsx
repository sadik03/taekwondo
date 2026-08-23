import { useState, useRef } from 'react'
import { Upload, Video, Users, User, X, Zap, Check } from 'lucide-react'
import './UploadPage.css'

function UploadPage({ onVideoUploaded, onNavigate, onAnalysisComplete }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [analysisType, setAnalysisType] = useState('single')
  const [isUploading, setIsUploading] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [stage, setStage] = useState('')
  const fileInputRef = useRef(null)

  // Athlete information state
  const [athlete1, setAthlete1] = useState({
    name: '',
    age: '',
    weight: ''
  })

  const [athlete2, setAthlete2] = useState({
    name: '',
    age: '',
    weight: ''
  })

  const handleFileSelect = (event) => {
    const file = event.target.files[0]
    if (file && file.type.startsWith('video/')) {
      setSelectedFile(file)
      setPreview(URL.createObjectURL(file))
    }
  }

  const handleDrop = (event) => {
    event.preventDefault()
    const file = event.dataTransfer.files[0]
    if (file && file.type.startsWith('video/')) {
      setSelectedFile(file)
      setPreview(URL.createObjectURL(file))
    }
  }

  const handleDragOver = (event) => {
    event.preventDefault()
  }

  const clearFile = () => {
    setSelectedFile(null)
    setPreview(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const validateForm = () => {
    if (!selectedFile) {
      alert('Please select a video file')
      return false
    }
    
    // Validate athlete 1
    if (!athlete1.name || !athlete1.age || !athlete1.weight) {
      alert('Please fill all Athlete 1 information (Name, Age, Weight)')
      return false
    }

    // Validate athlete 2 for multi-person
    if (analysisType === 'multi') {
      if (!athlete2.name || !athlete2.age || !athlete2.weight) {
        alert('Please fill all Athlete 2 information (Name, Age, Weight)')
        return false
      }
    }

    return true
  }

  const handleAnalyze = async () => {
    if (!validateForm()) return

    setIsUploading(true)
    setProgress(0)
    setStage('Uploading video...')

    const formData = new FormData()
    formData.append('file', selectedFile)
    
    // Add athlete metadata
    const metadata = {
      analysis_type: analysisType,
      athlete1: {
        name: athlete1.name,
        age: parseInt(athlete1.age),
        weight: athlete1.weight,
        country: 'IND'
      }
    }

    if (analysisType === 'multi') {
      metadata.athlete2 = {
        name: athlete2.name,
        age: parseInt(athlete2.age),
        weight: athlete2.weight,
        country: 'IND'
      }
    }

    formData.append('metadata', JSON.stringify(metadata))

    try {
      const endpoint = analysisType === 'multi'
        ? 'http://localhost:8000/api/analyze-multi-person'
        : 'http://localhost:8000/api/analyze'

      const response = await fetch(endpoint, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) throw new Error('Upload failed')

      const { job_id } = await response.json()
      setIsUploading(false)
      setIsAnalyzing(true)
      setStage('Processing video...')

      const pollInterval = setInterval(async () => {
        try {
          const statusResponse = await fetch(`http://localhost:8000/api/status/${job_id}`)
          const status = await statusResponse.json()

          if (status.status === 'completed') {
            clearInterval(pollInterval)
            setProgress(100)
            setStage('Analysis Complete!')
            
            setTimeout(() => {
              onAnalysisComplete(status.results, job_id)
              onVideoUploaded(selectedFile)
              onNavigate('analysis', { jobId: job_id })
            }, 1000)
          } else if (status.status === 'failed') {
            clearInterval(pollInterval)
            setIsAnalyzing(false)
            setStage('Analysis Failed')
            alert('Analysis failed. Please try again with a different video.')
          } else if (status.status === 'processing') {
            // Backend sends progress as 0-1, multiply by 100 and cap at 100
            const progressValue = Math.min((status.progress || 0) * 100, 100)
            setProgress(progressValue)
            setStage(status.current_stage || 'Processing...')
          }
        } catch (error) {
          console.error('Status check error:', error)
        }
      }, 1000)

    } catch (error) {
      setIsUploading(false)
      setIsAnalyzing(false)
      setStage('Upload Failed')
      alert('Upload failed. Please check your connection and try again.')
      console.error('Upload error:', error)
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  }

  return (
    <div className="upload-page">
      <div className="upload-header">
        <h1 className="upload-title">📹 Upload Training Video</h1>
        <p className="upload-subtitle">AI-powered taekwondo technique analysis with pose detection</p>
      </div>

      {/* Analysis Type Selector */}
      <div className="analysis-type-selector">
        <button
          className={`type-btn ${analysisType === 'single' ? 'active' : ''}`}
          onClick={() => setAnalysisType('single')}
          disabled={isUploading || isAnalyzing}
        >
          <User size={20} />
          <span>Single Person</span>
        </button>
        <button
          className={`type-btn ${analysisType === 'multi' ? 'active' : ''}`}
          onClick={() => setAnalysisType('multi')}
          disabled={isUploading || isAnalyzing}
        >
          <Users size={20} />
          <span>Multi-Person (2 Athletes)</span>
        </button>
      </div>

      <div className="upload-container">
        {/* Left Side - Video Upload */}
        <div className="upload-section">
          <h3 className="section-title">
            <Video size={18} />
            Video Upload
          </h3>

          {!selectedFile ? (
            <div
              className="upload-dropzone"
              onDrop={handleDrop}
              onDragOver={handleDragOver}
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload size={48} className="upload-icon" />
              <p className="upload-text">Drop video here or click to browse</p>
              <p className="upload-hint">Supports MP4, AVI, MOV • Max 500MB</p>
              <input
                ref={fileInputRef}
                type="file"
                accept="video/*"
                onChange={handleFileSelect}
                style={{ display: 'none' }}
              />
            </div>
          ) : (
            <div className="video-preview-container">
              <video src={preview} controls className="preview-video" />
              <button className="clear-btn" onClick={clearFile} title="Remove video">
                <X size={16} />
              </button>
              <div className="file-info">
                <p className="file-name">{selectedFile.name}</p>
                <p className="file-size">{formatFileSize(selectedFile.size)}</p>
              </div>
            </div>
          )}
        </div>

        {/* Right Side - Athlete Information */}
        <div className="athlete-info-section">
          <h3 className="section-title">
            <User size={18} />
            Athlete Information
          </h3>

          {/* Athlete 1 Form */}
          <div className="athlete-form">
            <div className="form-header">
              <span className="athlete-badge primary">Athlete 1</span>
              {analysisType === 'single' && <span className="role-badge">Primary</span>}
            </div>

            <div className="form-grid">
              <div className="form-group full-width">
                <label>Full Name *</label>
                <input
                  type="text"
                  placeholder="e.g. Arjun Kumar"
                  value={athlete1.name}
                  onChange={(e) => setAthlete1({ ...athlete1, name: e.target.value })}
                  className="form-input"
                  disabled={isUploading || isAnalyzing}
                />
              </div>

              <div className="form-group">
                <label>Age *</label>
                <input
                  type="number"
                  placeholder="e.g. 24"
                  value={athlete1.age}
                  onChange={(e) => setAthlete1({ ...athlete1, age: e.target.value })}
                  className="form-input"
                  min="5"
                  max="100"
                  disabled={isUploading || isAnalyzing}
                />
              </div>

              <div className="form-group">
                <label>Weight *</label>
                <input
                  type="text"
                  placeholder="e.g. 68kg"
                  value={athlete1.weight}
                  onChange={(e) => setAthlete1({ ...athlete1, weight: e.target.value })}
                  className="form-input"
                  disabled={isUploading || isAnalyzing}
                />
              </div>
            </div>
          </div>

          {/* Athlete 2 Form (Multi-person only) */}
          {analysisType === 'multi' && (
            <div className="athlete-form opponent">
              <div className="form-header">
                <span className="athlete-badge opponent">Athlete 2</span>
                <span className="role-badge opponent">Opponent</span>
              </div>

              <div className="form-grid">
                <div className="form-group full-width">
                  <label>Full Name *</label>
                  <input
                    type="text"
                    placeholder="e.g. Rahul Singh"
                    value={athlete2.name}
                    onChange={(e) => setAthlete2({ ...athlete2, name: e.target.value })}
                    className="form-input"
                    disabled={isUploading || isAnalyzing}
                  />
                </div>

                <div className="form-group">
                  <label>Age *</label>
                  <input
                    type="number"
                    placeholder="e.g. 26"
                    value={athlete2.age}
                    onChange={(e) => setAthlete2({ ...athlete2, age: e.target.value })}
                    className="form-input"
                    min="5"
                    max="100"
                    disabled={isUploading || isAnalyzing}
                  />
                </div>

                <div className="form-group">
                  <label>Weight *</label>
                  <input
                    type="text"
                    placeholder="e.g. 68kg"
                    value={athlete2.weight}
                    onChange={(e) => setAthlete2({ ...athlete2, weight: e.target.value })}
                    className="form-input"
                    disabled={isUploading || isAnalyzing}
                  />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Progress Section */}
      {(isUploading || isAnalyzing) && (
        <div className="progress-section">
          <div className="progress-header">
            <span className="progress-stage">{stage}</span>
            <span className="progress-percent">{Math.round(Math.min(progress, 100))}%</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${Math.min(progress, 100)}%` }}></div>
          </div>
        </div>
      )}

      {/* Analyze Button */}
      <div className="upload-actions">
        <button
          className="analyze-btn"
          onClick={handleAnalyze}
          disabled={!selectedFile || isUploading || isAnalyzing}
        >
          {isUploading || isAnalyzing ? (
            <>
              <div className="spinner-small"></div>
              <span>{stage}</span>
            </>
          ) : (
            <>
              <Zap size={20} />
              <span>Start Analysis</span>
            </>
          )}
        </button>
      </div>
    </div>
  )
}

export default UploadPage
