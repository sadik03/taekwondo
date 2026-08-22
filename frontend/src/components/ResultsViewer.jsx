import React, { useState } from 'react';
import { getVideoUrl, getDownloadUrl } from '../api';
import './ResultsViewer.css';

const ResultsViewer = ({ jobId, results, onBack }) => {
  const [isVideoLoading, setIsVideoLoading] = useState(true);

  const videoUrl = getVideoUrl(jobId);
  const downloadUrl = getDownloadUrl(jobId);

  const gradeColors = {
    excellent: '#4caf50',
    good: '#2196f3',
    acceptable: '#ff9800',
    needs_improvement: '#f44336',
  };

  const gradeEmojis = {
    excellent: '🌟',
    good: '👍',
    acceptable: '⚡',
    needs_improvement: '💪',
  };

  const getGradeColor = (grade) => gradeColors[grade] || '#999';
  const getGradeEmoji = (grade) => gradeEmojis[grade] || '📊';

  const handleVideoLoad = () => {
    setIsVideoLoading(false);
  };

  const handleDownload = () => {
    window.open(downloadUrl, '_blank');
  };

  return (
    <div className="results-viewer">
      <div className="results-header">
        <button className="back-btn" onClick={onBack}>
          ← New Analysis
        </button>
        <h2>Analysis Results</h2>
      </div>

      <div className="results-container">
        {/* Overall Score Card */}
        <div className="score-card" style={{ borderColor: getGradeColor(results.analysis?.overall_grade) }}>
          <div className="score-header">
            <h3>Overall Performance</h3>
            <div className="score-emoji">{getGradeEmoji(results.analysis?.overall_grade)}</div>
          </div>
          <div className="score-value" style={{ color: getGradeColor(results.analysis?.overall_grade) }}>
            {results.analysis?.overall_score?.toFixed(1) || '0.0'}
          </div>
          <div className="score-grade" style={{ color: getGradeColor(results.analysis?.overall_grade) }}>
            {results.analysis?.overall_grade?.toUpperCase() || 'N/A'}
          </div>
          <div className="techniques-count">
            {results.analysis?.techniques_detected || 0} techniques detected
          </div>
        </div>

        {/* Video Player */}
        <div className="video-section">
          <h3>Annotated Video</h3>
          <div className="video-container">
            {isVideoLoading && (
              <div className="video-loader">
                <div className="spinner"></div>
                <p>Loading annotated video...</p>
              </div>
            )}
            <video
              controls
              className="analysis-video"
              onLoadedData={handleVideoLoad}
              style={{ display: isVideoLoading ? 'none' : 'block' }}
            >
              <source src={videoUrl} type="video/mp4" />
              Your browser does not support the video tag.
            </video>
          </div>
          <div className="video-actions">
            <button className="download-btn" onClick={handleDownload}>
              📥 Download Annotated Video
            </button>
          </div>
        </div>

        {/* Feedback Section */}
        {results.analysis?.summary_feedback && results.analysis.summary_feedback.length > 0 && (
          <div className="feedback-section">
            <h3>📝 Summary Feedback</h3>
            <div className="feedback-list">
              {results.analysis.summary_feedback.map((feedback, index) => (
                <div key={index} className="feedback-item">
                  <span className="feedback-bullet">•</span>
                  <span className="feedback-text">{feedback}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Legend */}
        <div className="legend-section">
          <h4>Color Legend</h4>
          <div className="legend-items">
            <div className="legend-item">
              <div className="legend-color" style={{ background: gradeColors.excellent }}></div>
              <span>Excellent (90-100)</span>
            </div>
            <div className="legend-item">
              <div className="legend-color" style={{ background: gradeColors.good }}></div>
              <span>Good (75-89)</span>
            </div>
            <div className="legend-item">
              <div className="legend-color" style={{ background: gradeColors.acceptable }}></div>
              <span>Acceptable (60-74)</span>
            </div>
            <div className="legend-item">
              <div className="legend-color" style={{ background: gradeColors.needs_improvement }}></div>
              <span>Needs Improvement (&lt;60)</span>
            </div>
          </div>
        </div>

        {/* Tips Section */}
        <div className="tips-section">
          <h3>💡 Tips for Improvement</h3>
          <div className="tips-grid">
            <div className="tip-card">
              <div className="tip-icon">🎯</div>
              <h4>Kick Height</h4>
              <p>Aim to get your kick foot at or above hip level for better scores</p>
            </div>
            <div className="tip-card">
              <div className="tip-icon">⚖️</div>
              <h4>Balance</h4>
              <p>Keep your center of mass over your support foot during techniques</p>
            </div>
            <div className="tip-card">
              <div className="tip-icon">📐</div>
              <h4>Angles</h4>
              <p>Maintain proper joint angles - knee at 90° during chamber, straight support leg</p>
            </div>
            <div className="tip-card">
              <div className="tip-icon">🔄</div>
              <h4>Practice</h4>
              <p>Record multiple sessions to track your progress over time</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResultsViewer;
