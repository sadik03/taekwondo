import React, { useState, useRef } from 'react';
import { uploadVideo, startProcessing } from '../api';
import './VideoUpload.css';

const VideoUpload = ({ onUploadComplete }) => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const SUPPORTED_FORMATS = ['mp4', 'avi', 'mov', 'mkv'];
  const MAX_FILE_SIZE = 500 * 1024 * 1024; // 500MB

  const validateFile = (file) => {
    // Check file type
    const extension = file.name.split('.').pop().toLowerCase();
    if (!SUPPORTED_FORMATS.includes(extension)) {
      return `Unsupported file format. Please upload: ${SUPPORTED_FORMATS.join(', ')}`;
    }

    // Check file size
    if (file.size > MAX_FILE_SIZE) {
      return `File size exceeds ${MAX_FILE_SIZE / (1024 * 1024)}MB limit`;
    }

    return null;
  };

  const handleFileSelect = (file) => {
    setError(null);
    
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    setSelectedFile(file);
  };

  const handleFileInput = (e) => {
    const file = e.target.files[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleDragEnter = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a video file');
      return;
    }

    setUploading(true);
    setError(null);
    setUploadProgress(0);

    try {
      // Upload video
      const uploadResult = await uploadVideo(selectedFile, (progress) => {
        setUploadProgress(progress);
      });

      console.log('Upload complete:', uploadResult);

      // Start processing
      const processResult = await startProcessing(uploadResult.job_id);
      console.log('Processing started:', processResult);

      // Notify parent component
      if (onUploadComplete) {
        onUploadComplete(uploadResult.job_id);
      }

    } catch (err) {
      console.error('Upload error:', err);
      setError(err.response?.data?.detail || 'Upload failed. Please try again.');
      setUploading(false);
    }
  };

  const handleBrowse = () => {
    fileInputRef.current?.click();
  };

  const handleClear = () => {
    setSelectedFile(null);
    setError(null);
    setUploadProgress(0);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="video-upload">
      <div className="upload-header">
        <h2>Upload Taekwondo Video</h2>
        <p>Upload your training video for AI-powered analysis</p>
      </div>

      <div
        className={`drop-zone ${isDragging ? 'dragging' : ''} ${selectedFile ? 'has-file' : ''}`}
        onDragEnter={handleDragEnter}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={!selectedFile && !uploading ? handleBrowse : undefined}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".mp4,.avi,.mov,.mkv"
          onChange={handleFileInput}
          style={{ display: 'none' }}
          disabled={uploading}
        />

        {!selectedFile ? (
          <>
            <div className="upload-icon">📹</div>
            <p className="drop-text">
              Drag and drop your video here or <span className="browse-link">browse</span>
            </p>
            <p className="format-info">
              Supported formats: {SUPPORTED_FORMATS.join(', ')} (max {MAX_FILE_SIZE / (1024 * 1024)}MB)
            </p>
          </>
        ) : (
          <div className="file-info">
            <div className="file-icon">🎬</div>
            <div className="file-details">
              <p className="file-name">{selectedFile.name}</p>
              <p className="file-size">{formatFileSize(selectedFile.size)}</p>
            </div>
            {!uploading && (
              <button className="clear-btn" onClick={handleClear}>
                ✕
              </button>
            )}
          </div>
        )}
      </div>

      {uploading && (
        <div className="progress-container">
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
          <p className="progress-text">
            {uploadProgress < 100 ? `Uploading: ${uploadProgress}%` : 'Starting analysis...'}
          </p>
        </div>
      )}

      {error && (
        <div className="error-message">
          <span className="error-icon">⚠️</span>
          {error}
        </div>
      )}

      {selectedFile && !uploading && (
        <div className="upload-actions">
          <button className="upload-btn" onClick={handleUpload}>
            Analyze Video
          </button>
        </div>
      )}

      <div className="info-section">
        <h3>What happens next?</h3>
        <ul>
          <li>🎯 AI detects your body pose in each frame</li>
          <li>📐 Calculates angles, balance, and technique metrics</li>
          <li>⭐ Scores your techniques against Taekwondo standards</li>
          <li>🎥 Generates annotated video with feedback</li>
        </ul>
      </div>
    </div>
  );
};

export default VideoUpload;
