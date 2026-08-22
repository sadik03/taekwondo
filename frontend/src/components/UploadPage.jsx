import { useState, useRef } from 'react'
import { Upload, Video, Users, User, X, Zap } from 'lucide-react'
import './UploadPage.css'

function UploadPage({ onVideoUploaded, onNavigate, onAnalysisComplete }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [preview, setPreview] = useState(null)
  const [analysisType, setAnalysisType] = useState('multi')
  const [isUploading, setIsUploading] = useState(false)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [stage, setStage] = useState('')
  const fileInputRef = useRef(null)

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

  const handleAnalyze = async () => {
    if (!selectedFile) return

    setIsUploading(true)
    setProgress(0)
    setStage('Uploading...')

    const formData = new FormData()
    formData.append('file', selectedFile)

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
      setStage('Processing...')

      const pollInterval = setInterval(async () => {
        try {
          const statusResponse = await fetch(`http://localhost:8000/api/status/${job_id}`)
          const status = await statusResponse.json()

          if (status.status === 'completed') {
            clearInterval(pollInterval)
            setProgress(100)
            setStage('Complete!')
            
            setTimeout(() => {
              onAnalysisComplete(status.results, job_id)
              onVideoUploaded(selectedFile)
              onNavigate('analysis')
            }, 1000)
          } else if (status.status === 'failed') {
            clearInterval(pollInterval)
            setIsAnalyzing(false)
            setStage('Failed')
          } else if (status.status === 'processing') {
            setProgress(status.progress * 100)
            setStage(status.stage || 'Processing...')
          }
        } catch (error) {
          clearInterval(pollInterval)
          setIsAnalyzing(false)
          setStage('Error')
        }
      }, 1000)

    } catch (error) {
      setIsUploading(false)
      setIsAnalyzing(false)
      setStage('Upload failed')
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  }

  return (
    <div className="upload-page">
      {/* Analysis Type */}
      <div className="type-selector">
        <button
          className={`type-btn ${analysisType === 'single' ? 'active' : ''}`}
          onClick={() => setAnalysisType('single')}
        >
          <User size={20} />
          Single Person
        </button>
        <button
          className={`type-btn ${analysisType === 'multi' ? 'active' : ''}`}
          onClick={() => setAnalysisType('multi')}
        >
          <Users size={20} />
          Multi-Person
        </button>
      </div>

      {/* Upload Area */}
      {!selectedFile ? (
        <div
          className="upload-area"
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onClick={() => fileInputRef.current?.click()}
        >
          <div className="upload-icon">
            <Upload size={32} />
          </div>
          <h3>Drop video here or click to browse</h3>
          <p>Supports MP4, MOV, AVI • Max 500MB</p>
          <input
            ref={fileInputRef}
            type="file"
            accept="video/*"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />
        </div>
      ) : (
        <div className="preview">
          <video src={preview} className="video-preview" controls />
          <div className="file-info">
            <Video size={20} />
            <div className="file-details">
              <div className="file-name">{selectedFile.name}</div>
              <div className="file-size">{formatFileSize(selectedFile.size)}</div>
            </div>
            <button className="clear-btn" onClick={clearFile}>
              <X size={20} />
            </button>
          </div>
        </div>
      )}

      {/* Progress */}
      {(isUploading || isAnalyzing) && (
        <div className="progress-section">
          <div className="progress-header">
            <span className="progress-stage">{stage}</span>
            <span className="progress-percent">{Math.round(progress)}%</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
          <div className="spinner-container">
            <div className="spinner" />
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="actions">
        <button
          className="btn btn-primary"
          disabled={!selectedFile || isUploading || isAnalyzing}
          onClick={handleAnalyze}
        >
          <Zap size={20} />
          {isUploading || isAnalyzing ? 'Analyzing...' : 'Start Analysis'}
        </button>
      </div>
    </div>
  )
}

export default UploadPage
