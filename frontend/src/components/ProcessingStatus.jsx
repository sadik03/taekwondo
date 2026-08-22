import React, { useState, useEffect, useRef } from 'react';
import { getStatus } from '../api';
import './ProcessingStatus.css';

const ProcessingStatus = ({ jobId, onComplete, onBack }) => {
  const [status, setStatus] = useState({
    status: 'processing',
    progress: 0,
    current_stage: 'initializing',
    error: null,
  });
  const [isPolling, setIsPolling] = useState(true);
  const pollIntervalRef = useRef(null);

  const stageLabels = {
    initializing: 'Initializing...',
    validating: 'Validating video...',
    extracting_pose: 'Detecting poses...',
    analyzing_biomechanics: 'Analyzing biomechanics...',
    scoring: 'Scoring techniques...',
    annotating: 'Creating annotated video...',
    finalizing: 'Finalizing...',
    completed: 'Complete!',
    failed: 'Failed',
  };

  const stageEmojis = {
    initializing: '⚙️',
    validating: '✅',
    extracting_pose: '🕺',
    analyzing_biomechanics: '📐',
    scoring: '⭐',
    annotating: '🎨',
    finalizing: '🎬',
    completed: '✨',
    failed: '❌',
  };

  useEffect(() => {
    // Start polling for status
    const pollStatus = async () => {
      try {
        const statusData = await getStatus(jobId);
        setStatus(statusData);

        // Check if processing is complete
        if (statusData.status === 'completed') {
          setIsPolling(false);
          // Fetch results and notify parent
          const { getResults } = await import('../api');
          const results = await getResults(jobId);
          onComplete(results);
        } else if (statusData.status === 'failed') {
          setIsPolling(false);
        }
      } catch (error) {
        console.error('Error polling status:', error);
        // Continue polling even on error
      }
    };

    if (isPolling) {
      // Poll immediately
      pollStatus();

      // Then poll every 2 seconds
      pollIntervalRef.current = setInterval(pollStatus, 2000);
    }

    // Cleanup
    return () => {
      if (pollIntervalRef.current) {
        clearInterval(pollIntervalRef.current);
      }
    };
  }, [jobId, isPolling, onComplete]);

  const handleRetry = () => {
    if (onBack) {
      onBack();
    }
  };

  const currentStageLabel = stageLabels[status.current_stage] || 'Processing...';
  const currentStageEmoji = stageEmojis[status.current_stage] || '⚙️';

  return (
    <div className="processing-status">
      <div className="status-container">
        <div className="status-header">
          <h2>
            {status.status === 'failed' ? '❌ Processing Failed' : '🎬 Analyzing Your Video'}
          </h2>
          {status.status === 'processing' && (
            <p>This may take a few minutes depending on video length...</p>
          )}
        </div>

        {status.status === 'processing' && (
          <>
            <div className="stage-indicator">
              <div className="stage-emoji">{currentStageEmoji}</div>
              <div className="stage-text">{currentStageLabel}</div>
            </div>

            <div className="progress-section">
              <div className="progress-bar-container">
                <div
                  className="progress-bar-fill"
                  style={{ width: `${status.progress}%` }}
                >
                  <span className="progress-text">{Math.round(status.progress)}%</span>
                </div>
              </div>
            </div>

            <div className="stages-list">
              <div className={`stage-item ${status.current_stage === 'validating' ? 'active' : ''} ${isStageComplete('validating', status.current_stage) ? 'complete' : ''}`}>
                <div className="stage-icon">{stageEmojis.validating}</div>
                <div className="stage-label">Validating Video</div>
              </div>
              <div className={`stage-item ${status.current_stage === 'extracting_pose' ? 'active' : ''} ${isStageComplete('extracting_pose', status.current_stage) ? 'complete' : ''}`}>
                <div className="stage-icon">{stageEmojis.extracting_pose}</div>
                <div className="stage-label">Detecting Poses</div>
              </div>
              <div className={`stage-item ${status.current_stage === 'analyzing_biomechanics' ? 'active' : ''} ${isStageComplete('analyzing_biomechanics', status.current_stage) ? 'complete' : ''}`}>
                <div className="stage-icon">{stageEmojis.analyzing_biomechanics}</div>
                <div className="stage-label">Analyzing Biomechanics</div>
              </div>
              <div className={`stage-item ${status.current_stage === 'scoring' ? 'active' : ''} ${isStageComplete('scoring', status.current_stage) ? 'complete' : ''}`}>
                <div className="stage-icon">{stageEmojis.scoring}</div>
                <div className="stage-label">Scoring Techniques</div>
              </div>
              <div className={`stage-item ${status.current_stage === 'annotating' ? 'active' : ''} ${isStageComplete('annotating', status.current_stage) ? 'complete' : ''}`}>
                <div className="stage-icon">{stageEmojis.annotating}</div>
                <div className="stage-label">Creating Annotated Video</div>
              </div>
            </div>

            <div className="loading-animation">
              <div className="spinner"></div>
            </div>
          </>
        )}

        {status.status === 'failed' && (
          <div className="error-section">
            <div className="error-icon">⚠️</div>
            <p className="error-message">
              {status.error || 'An error occurred during processing'}
            </p>
            <div className="error-actions">
              <button className="retry-btn" onClick={handleRetry}>
                ← Try Another Video
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// Helper function to check if a stage is complete
const isStageComplete = (stage, currentStage) => {
  const stageOrder = [
    'initializing',
    'validating',
    'extracting_pose',
    'analyzing_biomechanics',
    'scoring',
    'annotating',
    'finalizing',
    'completed',
  ];

  const stageIndex = stageOrder.indexOf(stage);
  const currentIndex = stageOrder.indexOf(currentStage);

  return currentIndex > stageIndex;
};

export default ProcessingStatus;
